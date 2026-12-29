"""Build the MeatClutch downloads without executing the Markdown examples."""
import argparse
import gzip
import hashlib
import io
import sys
import tarfile
import json
from pathlib import Path
import re
import uuid
import zipfile

from catalogue import VERSION, generated

ROOT = Path(__file__).resolve().parents[1]
PLAYBOOK = (
    "playbook/README.md", "playbook/CHANGELOG.md", "playbook/LICENSE.md",
    "playbook/LICENSES/CC-BY-4.0.txt", "playbook/LICENSES/MIT.txt",
    "playbook/principles.json", "playbook/PRINCIPLES.md",
    *(p.relative_to(ROOT).as_posix() for p in sorted((ROOT / "playbook/rules").glob("*.md"))),
)
sys.path.insert(0, str(ROOT / "scripts"))
from release import CODE, PREFIX, PAYLOADS, FILES, BOMS, release_record, members

SKILL = CODE["skill"]
PACKAGES = {"playbook": PLAYBOOK + ("playbook/QUESTIONS.md", "playbook/catalogue.json"),
            **{kind: paths + ("LICENSE.txt",) for kind, paths in CODE.items() if kind != "installer"}}
NPM = {"package.json": "npm/package.json", "bin/meatclutch.cjs": "npm/meatclutch.cjs",
       "README.md": "npm/README.md", "scripts/release.py": "scripts/release.py",
       "scripts/editions.py": "scripts/editions.py", "LICENSE.txt": "playbook/LICENSES/MIT.txt"}
INPUTS = sorted(set(PLAYBOOK + SKILL + CODE["mcp"]) | set(NPM.values()))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_sources():
    sources = {}
    for name in INPUTS:
        path = ROOT / name
        if path.resolve() != path or not path.is_file() or path.stat().st_mode & 0o111:
            raise ValueError(f"Expected a regular non-executable file at {name}")
        data = path.read_bytes()
        text = data.decode("utf-8")
        if not text.strip() or "\0" in text or "\r" in text:
            raise ValueError(f"Expected non-empty UTF-8 text with LF endings at {name}")
        sources[name] = data
    for directory in ("playbook", "agents", "scripts", "npm"):
        for path in (ROOT / directory).rglob("*"):
            if path.is_symlink() or (not path.is_dir() and path.relative_to(ROOT).as_posix() not in sources):
                raise ValueError(f"Unexpected package input {path.name}")
    sources.update(generated(ROOT))
    sources["LICENSE.txt"] = sources["playbook/LICENSES/MIT.txt"]
    return sources


def inventory(kind, archive, contents):
    components = []
    for name, data in sorted(contents.items()):
        entry = {"type": "file", "name": name, "hashes": [
            {"alg": "SHA-256", "content": digest(data)}]}
        if "/LICENSES/" not in name and not name.endswith("/LICENSE.txt"):
            if name.startswith("playbook/rules/"):
                entry["licenses"] = [{"expression": "CC-BY-4.0 AND MIT"}]
            else:
                software = kind != "playbook"
                entry["licenses"] = [{"license": {"id": "MIT" if software else "CC-BY-4.0"}}]
        components.append(entry)
    bom = {
        "bomFormat": "CycloneDX", "specVersion": "1.6", "version": 1,
        "metadata": {"component": {
            "type": "application" if kind != "playbook" else "data",
            "name": f"meatclutch-{kind}", "version": VERSION,
            "supplier": {"name": "Viewyonder"},
            "licenses": [{"expression": "MIT" if kind != "playbook" else "CC-BY-4.0 AND MIT"}],
            "hashes": [{"alg": "SHA-256", "content": digest(archive.read_bytes())}],
        }},
        "components": components,
    }
    # Identify the same inventory identically across independent rebuilds.
    canonical = json.dumps(bom, sort_keys=True, separators=(",", ":"))
    bom["serialNumber"] = uuid.uuid5(uuid.NAMESPACE_URL, "https://meatclutch.com/sbom/" + canonical).urn
    return bom


def installer(sources):
    result = io.BytesIO()
    with gzip.GzipFile(fileobj=result, mode="wb", mtime=0, compresslevel=0) as stream:
        with tarfile.open(fileobj=stream, mode="w", format=tarfile.USTAR_FORMAT) as archive:
            for name, path in sorted(NPM.items()):
                entry = tarfile.TarInfo("package/" + name)
                entry.mode = 0o755 if name.endswith(".cjs") else 0o644
                entry.size = len(sources[path])
                archive.addfile(entry, io.BytesIO(sources[path]))
    return result.getvalue()


def build(out, revision):
    if not re.fullmatch(r"UNPUBLISHED|[0-9a-f]{40}", revision):
        raise ValueError("Invalid source revision")
    sources = read_sources()
    out.mkdir(parents=True, exist_ok=False)
    (out / "RELEASE").write_bytes(release_record(revision))
    catalogue = json.loads(sources["playbook/catalogue.json"])
    status = "draft" if revision == "UNPUBLISHED" else "rehearsal" if revision == "1"*40 else "release"
    catalogue.update(source=revision, status=status)
    encoded = (json.dumps(catalogue, ensure_ascii=False, indent=2) + "\n").encode()
    sources["playbook/catalogue.json"] = encoded
    (out / "catalogue.json").write_bytes(encoded)
    for kind, names in PACKAGES.items():
        prefix = "" if kind == "playbook" else PREFIX[kind] + "/"
        with zipfile.ZipFile(out / FILES[kind], "x") as output:
            for name in sorted(names):
                info = zipfile.ZipInfo(prefix + name)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                output.writestr(info, sources[name])
    (out / FILES["installer"]).write_bytes(installer(sources))
    for kind, filename in FILES.items():
        archive = out / filename
        contents = members(kind, archive.read_bytes())
        bom = inventory(kind, archive, contents)
        (out / BOMS[kind]).write_bytes((json.dumps(bom, indent=2) + "\n").encode())
    checks = "".join(f"{digest((out / name).read_bytes())}  {name}\n" for name in sorted(PAYLOADS))
    (out / "SHA256SUMS").write_bytes(checks.encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    parser.add_argument("--revision", default="UNPUBLISHED")
    args = parser.parse_args()
    if not re.fullmatch(r"UNPUBLISHED|[0-9a-f]{40}", args.revision):
        parser.error("Use the full public Git commit or omit --revision for a local rehearsal")
    build(args.out, args.revision)
