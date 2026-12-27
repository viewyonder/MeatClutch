"""Read-only MCP over standard input/output. No network, project or library access."""
import argparse
import difflib
import io
import json
from pathlib import Path
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editions import HASH, decode, digest, match, regular, require, unpack

PROTOCOL = "2025-11-25"
SUPPORTED = (PROTOCOL, "2025-06-18", "2025-03-26", "2024-11-05")


class Server:
    def __init__(self, archives):
        self.books = {}
        self.resources = {}
        self.initialized = False
        for path, fingerprint in archives:
            raw = regular(Path(path))
            require(digest(raw) == match(HASH, fingerprint), "Archive fingerprint mismatch")
            version, _, rules, _ = unpack(raw)
            require(version not in self.books, "Duplicate edition")
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                doc = decode(z.read("playbook/catalogue.json"))
            indexed = {row["id"]: row for row in doc["rules"]}
            self.books[version] = (doc, indexed, rules)
            self.add(f"{version}/catalogue", doc)
            for key, data in rules.items():
                self.add(f"{version}/rules/{key}", data.decode())
        self.versions = sorted(self.books, key=lambda v: tuple(map(int, v.split("."))))
        self.ids = sorted({k for _, rows, _ in self.books.values() for k in rows})
        for key in self.ids:
            self.add("history/" + key, self.history(key))
        string = {"type": "string"}
        version = dict(string, enum=self.versions)
        rule = dict(string, enum=self.ids)
        self.tools = []
        for name, description, fields, required in [
            ("list_rules", "Find rules in one loaded edition, optionally by principle.",
             dict(version=version, principle=string), ["version"]),
            ("consult", "Read the exact guidance for a rule.", dict(version=version, id=rule), ["version", "id"]),
            ("compare", "Show a rule's changes between two loaded editions.",
             {"from": version, "to": version, "id": rule}, ["from", "to", "id"])]:
            self.tools.append(dict(name=name, description=description,
                inputSchema=dict(type="object", properties=fields, required=required, additionalProperties=False),
                annotations=dict(readOnlyHint=True, destructiveHint=False, openWorldHint=False)))

    def add(self, name, content):
        uri = "meatclutch://" + name
        text = isinstance(content, str)
        self.resources[uri] = dict(uri=uri, name=name, mimeType="text/markdown" if text else "application/json",
                                   text=content if text else json.dumps(content, ensure_ascii=False))

    def history(self, key):
        result = []
        previous = None
        for version in self.versions:
            doc, rows, _ = self.books[version]
            now = rows.get(key, {}).get("sha256")
            state = ("removed" if previous else "absent") if not now else (
                    "added" if not previous else "unchanged" if now == previous else "changed")
            result.append(dict(version=version, source=doc.get("source"), sha256=now, state=state))
            previous = now
        return result

    def call(self, name, args):
        tool = next((t for t in self.tools if t["name"] == name), None)
        require(tool and isinstance(args, dict), "Unknown tool")
        schema = tool["inputSchema"]
        require(set(schema["required"]) <= args.keys() <= schema["properties"].keys(), "Invalid arguments")
        for key, value in args.items():
            require(isinstance(value, str) and value in schema["properties"][key].get("enum", [value]),
                    "Unknown identifier or edition")
        key = args.get("id")
        if name == "compare":
            a, b = args["from"], args["to"]
            left, right = [self.books[v][2].get(key) for v in (a, b)]
            require(left or right, "Rule absent from both editions")
            delta = difflib.unified_diff((left or b"").decode().splitlines(True),
                                         (right or b"").decode().splitlines(True), fromfile=a, tofile=b)
            return dict(id=key, history=self.history(key), diff="".join(delta))
        version = args["version"]
        doc, rows, rules = self.books[version]
        result = dict(version=version, source=doc.get("source"), status=doc["status"],
                      catalogue=f"meatclutch://{version}/catalogue")
        if name == "consult":
            require(key in rows, "Rule absent from edition")
            return dict(result, rule=rows[key], markdown=rules[key].decode(),
                        uri=f"meatclutch://{version}/rules/{key}")
        principle = args.get("principle")
        require(principle is None or principle in doc["principles"], "Unknown principle")
        return dict(result, rules=[r for r in rows.values() if principle is None or principle in r["principles"]])

    def request(self, method, params):
        if method == "initialize":
            version = params.get("protocolVersion")
            return dict(protocolVersion=version if version in SUPPORTED else PROTOCOL,
                        capabilities={"tools": {}, "resources": {}},
                        serverInfo={"name": "meatclutch", "version": "0.1.0"})
        if method == "ping":
            return {}
        if method == "notifications/initialized":
            self.initialized = True
            return {}
        require(self.initialized, "Initialise first")
        if method == "tools/list":
            return {"tools": self.tools}
        if method == "tools/call":
            value = self.call(params["name"], params.get("arguments", {}))
            return {"content": [{"type": "text", "text": json.dumps(value, ensure_ascii=False)}]}
        if method == "resources/list":
            return {"resources": [{k: v for k, v in r.items() if k != "text"} for r in self.resources.values()]}
        if method == "resources/templates/list":
            return {"resourceTemplates": []}
        if method == "resources/read":
            item = self.resources[params["uri"]]
            return {"contents": [{k: v for k, v in item.items() if k != "name"}]}
        raise NotImplementedError

    def message(self, line):
        request_id = None
        try:
            msg = decode(line)
            if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
                raise TypeError
            request_id = msg.get("id")
            params = msg.get("params", {})
            require(isinstance(params, dict), "Invalid parameters")
            result = self.request(msg["method"], params)
            if request_id is None:
                return
            return dict(jsonrpc="2.0", id=request_id, result=result)
        except json.JSONDecodeError:
            code, reason = -32700, "Parse error"
        except NotImplementedError:
            code, reason = -32601, "Unknown method"
        except TypeError:
            code, reason = -32600, "Invalid request"
        except (ValueError, KeyError):
            code, reason = -32602, "Invalid arguments, resource or edition"
        if isinstance(locals().get("msg"), dict) and "method" in msg and "id" not in msg:
            return
        return dict(jsonrpc="2.0", id=request_id, error=dict(code=code, message=reason))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--archive", nargs=2, action="append", required=True, metavar=("ZIP", "SHA256"))
    service = Server(cli.parse_args().archive)
    for line in sys.stdin.buffer:
        reply = service.message(line)
        if reply:
            print(json.dumps(reply, ensure_ascii=False), flush=True)
