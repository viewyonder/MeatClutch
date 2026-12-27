"""Read references without executing their contents or inferring project policy."""
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile
import urllib.request
import zipfile

LIMIT = 16 * 1024 * 1024
ID = r"[A-Z]+-[0-9]{2}"
VERSION = r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
HASH = r"[a-f0-9]{64}"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def match(pattern, value):
    require(isinstance(value, str) and re.fullmatch(pattern, value), f"Invalid value: {value!r}")
    return value


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode()


def decode(raw):
    def unique(items):
        result = dict(items)
        require(len(result) == len(items), "Duplicate JSON key")
        return result
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def regular(path):
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_size <= LIMIT, f"Unsafe or oversized file: {path}")
    return path.read_bytes()


def directory(path):
    require(not path.is_symlink() and path.is_dir(), f"Expected an ordinary directory: {path}")
    return path


def markdown(data, key):
    text = data.decode()
    require("\0" not in text and re.findall(r"^\*\*([A-Z]+-\d+) · ", text, re.M) == [key],
            f"Missing or ambiguous rule identity: {key}")
    return text


def catalogue(data):
    doc = decode(data)
    match(VERSION, doc["version"])
    seen = set()
    for row in doc["rules"]:
        key = match(ID, row["id"])
        require(key not in seen and row["path"] == f"rules/{key}.md", f"Duplicate or unsafe rule: {key}")
        match(HASH, row["sha256"])
        seen.add(key)
    require(seen, "Empty catalogue")
    return doc


def unpack(raw):
    # Read only named entries into memory. Never extract supplied paths.
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        entries = z.infolist()
        require(len(entries) <= 1000 and sum(e.file_size for e in entries) <= LIMIT, "Oversized archive")
        names = set()
        for e in entries:
            name = e.filename
            require(e.orig_filename == name and name.casefold() not in names and
                    re.fullmatch(r"playbook/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+(?:\.[A-Za-z0-9]+)+", name)
                    and stat.S_ISREG(e.external_attr >> 16), f"Unsafe or duplicate entry: {name}")
            names.add(name.casefold())
        manifest = z.read("playbook/catalogue.json")
        doc = catalogue(manifest)
        fixed = {"README.md", "CHANGELOG.md", "LICENSE.md", "LICENSES/MIT.txt",
                 "LICENSES/CC-BY-4.0.txt", "PRINCIPLES.md", "principles.json",
                 "catalogue.json", "QUESTIONS.md"}
        paths = fixed | {r["path"] for r in doc["rules"]}
        require(set(z.namelist()) == {"playbook/" + p for p in paths}, "Unexpected or missing archive members")
        require(z.testzip() is None, "Corrupted ZIP")
        rules = {}
        for row in doc["rules"]:
            key = row["id"]
            data = z.read("playbook/" + row["path"])
            require(digest(data) == row["sha256"], f"Fingerprint mismatch: {key}")
            markdown(data, key)
            rules[key] = data
        notices = {p: z.read("playbook/" + p) for p in fixed if p.startswith("LICENSE")}
    return doc["version"], digest(manifest), rules, notices


def verify(raw, signature, key):
    # Optional detached signature for rehearsals. Never infer a trusted publisher.
    with tempfile.TemporaryDirectory() as tmp:
        message = Path(tmp) / "archive"
        message.write_bytes(raw)
        result = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(key),
                                 "-rawin", "-in", str(message), "-sigfile", str(signature)],
                                capture_output=True)
        require(result.returncode == 0, "Signature did not verify with the supplied key")


class Library:
    def __init__(self, home):
        self.home = home
        if home.exists() or home.is_symlink():
            directory(home)

    def preferred(self):
        return match(VERSION, regular(self.home / "preferred").decode().strip())

    def editions(self):
        if not self.home.exists():
            return []
        return sorted((match(VERSION, p.name) for p in self.home.iterdir()
                       if re.fullmatch(VERSION, p.name)), key=lambda v: tuple(map(int, v.split("."))))

    def add(self, path, checksum, signature, key):
        raw = regular(path)
        require(digest(raw) == match(HASH, checksum), "Archive fingerprint mismatch")
        require(bool(signature) == bool(key), "Supply both signature and public key")
        if key:
            verify(raw, signature, key)
        version, _, _, _ = unpack(raw)
        self.home.mkdir(mode=0o700, parents=True, exist_ok=True)
        dest = self.home / version
        require(not dest.exists() and not dest.is_symlink(), f"Already present: {version}")
        with tempfile.TemporaryDirectory(dir=self.home) as tmp:
            stage = Path(tmp) / "edition"
            stage.mkdir()
            (stage / "playbook.zip").write_bytes(raw)
            (stage / "sha256").write_text(checksum)
            if key:
                (stage / "signature").write_bytes(regular(signature))
                (stage / "public.pem").write_bytes(regular(key))
            stage.rename(dest)
        print("Added", version, "without changing your preference")
        print(self.load(version)[0]["evidence"])

    def load(self, version=None):
        version = match(VERSION, version or self.preferred())
        folder = directory(self.home / version)
        raw = regular(folder / "playbook.zip")
        require(digest(raw) == regular(folder / "sha256").decode(), "Library archive changed")
        actual, catalogue_hash, rules, notices = unpack(raw)
        require(actual == version, "Wrong edition")
        evidence = "Checksum matched. Publisher unverified."
        if (folder / "public.pem").exists() or (folder / "signature").exists():
            key = folder / "public.pem"
            fingerprint = digest(regular(key))
            regular(folder / "signature")
            verify(raw, folder / "signature", key)
            evidence = "Signature matched supplied key " + fingerprint + ". Publisher unverified."
        meta = dict(version=version, catalogue=catalogue_hash, archive=digest(raw),
                    evidence=evidence, available={k: digest(v) for k, v in rules.items()})
        return meta, rules, notices

    def remove(self, version, dest):
        version = match(VERSION, version)
        require(not os.path.lexists(dest) and not dest.resolve().is_relative_to(self.home.resolve()),
                "Choose a new backup path outside the library")
        require(not (self.home / "preferred").exists() or self.preferred() != version,
                "Select a different preferred edition before removal")
        directory(self.home / version).rename(dest)
        print("Preserved edition at", dest)

    def prefer(self, version):
        self.load(version)
        with tempfile.NamedTemporaryFile(dir=self.home, delete=False) as tmp:
            tmp.write((version + "\n").encode())
        os.replace(tmp.name, self.home / "preferred")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise ValueError("Reference request redirected")


def reference(library, key, version=None, supplied=None, online=None):
    match(ID, key)
    if supplied:
        directory(supplied)
        data = regular(directory(supplied / "rules") / (key + ".md"))
        source = "Supplied directory. Origin unknown."
        if (supplied / "catalogue.json").exists():
            doc = catalogue(regular(supplied / "catalogue.json"))
            expected = {r["id"]: r["sha256"] for r in doc["rules"]}
            source += " " + doc["version"] + (" matches supplied catalogue." if
                      digest(data) == expected.get(key) else " modified or unlisted.")
    elif online:
        base = "https://meatclutch.com/api/v1/" + match(VERSION, online) + "/"
        def get(path):
            with urllib.request.build_opener(NoRedirect).open(base + path, timeout=10) as response:
                body = response.read(LIMIT + 1)
                require(len(body) <= LIMIT, "Oversized response")
                return body
        doc = catalogue(get("catalogue.json"))
        rows = {r["id"]: r for r in doc["rules"]}
        require(doc["version"] == online and key in rows, "Missing rule or wrong edition")
        data = get(rows[key]["path"])
        require(digest(data) == rows[key]["sha256"], "Online content mismatch")
        source = f"Requested online edition {online}. Catalogue matched. Publisher unverified."
    else:
        meta, rules, _ = library.load(version)
        source = "Personal library " + meta["version"] + ". " + meta["evidence"]
        require(key in rules, f"No reference for {key}")
        data = rules[key]
    return source, markdown(data, key)
