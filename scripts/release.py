"""Verify all evidence before installing a selected component. No automatic updates."""
import argparse
import io
import os
from pathlib import Path
import stat
import subprocess
import sys
import tarfile
import tempfile
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editions import HASH, decode, digest, directory, match, regular, require, unpack

VERSION = "0.1.0"
REPO = "viewyonder/MeatClutch"
WORKFLOW = REPO + "/.github/workflows/build.yml"
KINDS = ("playbook", "skill", "manager", "mcp", "installer")
FILES = {k: f"meatclutch-{k}-v{VERSION}." + ("tgz" if k == "installer" else "zip") for k in KINDS}
BOMS = {k: f"meatclutch-{k}-v{VERSION}.cdx.json" for k in KINDS}
PAYLOADS = {"RELEASE", "catalogue.json", *FILES.values(), *BOMS.values()}
CHECKS = "SHA256SUMS"
SIGNATURE = CHECKS + ".sig"
SCRIPTS = ("scripts/agreement.py", "scripts/editions.py", "scripts/meatclutch.py", "GUIDE.md")
CODE = {"manager": SCRIPTS, "skill": ("SKILL.md", "agents/openai.yaml", *SCRIPTS),
        "mcp": ("scripts/mcp.py", "scripts/editions.py", "MCP.md"),
        "installer": ("bin/meatclutch.cjs", "package.json", "scripts/release.py",
                      "scripts/editions.py", "README.md")}
PREFIX = {"manager": "meatclutch-manager", "skill": "meatclutch", "mcp": "meatclutch-mcp",
          "installer": "package", "playbook": "playbook"}


def release_record(commit):
    return (f"MeatClutch v{VERSION}\nSource {commit}\n" +
            "".join(f"{k} {VERSION}\n" for k in KINDS)).encode()


def members(kind, raw):
    if kind == "playbook":
        version, _, _, _ = unpack(raw)
        require(version == VERSION, "Wrong playbook version")
    else:
        expected = {PREFIX[kind] + "/" + name for name in (*CODE[kind], "LICENSE.txt")}
    if kind == "installer":
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as archive:
            result = {}
            for item in archive:
                require(item.name in expected and item.name not in result and item.isreg()
                        and 0 <= item.size <= 1_000_000 and
                        item.mode == (0o755 if item.name.endswith(".cjs") else 0o644),
                        "Unsafe npm member")
                result[item.name] = archive.extractfile(item).read()
            manifest = decode(result["package/package.json"])
            require(manifest["name"] == "@viewyonder/meatclutch" and manifest["version"] == VERSION
                    and manifest["bin"] == {"meatclutch": "bin/meatclutch.cjs"}
                    and not any(k in manifest for k in ("scripts", "dependencies", "optionalDependencies")),
                    "Unexpected npm metadata")
    else:
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            if kind != "playbook":
                require(len(z.infolist()) == len(expected) and set(z.namelist()) == expected,
                        f"Unexpected {kind} members")
            require(all(e.filename == e.orig_filename and (e.external_attr >> 16) == stat.S_IFREG | 0o644
                        and e.file_size <= 1_000_000 for e in z.infolist()), "Unsafe ZIP member")
            result = {name: z.read(name) for name in z.namelist()}
    if kind != "playbook":
        require(result.keys() == expected, "Incomplete package")
    return result


def run(args):
    proc = subprocess.run(args, capture_output=True)
    require(proc.returncode == 0, f"{args[0]} verification failed: " + proc.stderr.decode(errors="replace")[:400])
    return proc.stdout


def attest(file, bundle, trusted_root, commit, inventory=None):
    command = ["gh", "attestation", "verify", file, "--repo", REPO, "--signer-workflow", WORKFLOW,
               "--source-ref", "refs/heads/main", "--source-digest", commit,
               "--deny-self-hosted-runners", "--bundle", bundle, "--custom-trusted-root", trusted_root,
               "--format", "json"]
    if inventory is not None:
        command += ["--predicate-type", "https://cyclonedx.org/bom"]
    results = decode(run(command))
    for result in results:
        statement = result["verificationResult"]["statement"]
        if not any(s["name"] == file.name and s["digest"]["sha256"] == digest(regular(file))
                   for s in statement["subject"]):
            continue
        if inventory is None or statement["predicate"] == inventory:
            return
    raise ValueError(f"No matching attestation for {file.name}")


def verify(folder, commit, key, fingerprint, trusted_root=None, rehearsal=False):
    directory(folder)
    match(r"[a-f0-9]{40}", commit)
    if rehearsal:
        require(commit == "1" * 40, "Rehearsal requires the synthetic revision")
    else:
        require(commit != "1" * 40, "Synthetic revision is not a release")
    pem = regular(key)
    require(digest(pem) == match(HASH, fingerprint), "Unexpected publisher key")
    names = PAYLOADS | {CHECKS, SIGNATURE}
    bundles = {"build.jsonl"} | {k + "-sbom.jsonl" for k in KINDS}
    if not rehearsal:
        require(trusted_root is not None, "Provide an independently trusted Sigstore root")
        regular(trusted_root)
        names |= bundles
    require({p.name for p in folder.iterdir()} == names, "Unexpected or missing release files")
    # Freeze inputs once so replacement of the download after verification cannot affect installation.
    raw = {name: regular(folder / name) for name in names}
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for name, content in raw.items():
            (work / name).write_bytes(content)
        pub = work / "key.pem"
        pub.write_bytes(pem)
        der = run(["openssl", "pkey", "-pubin", "-in", pub, "-outform", "DER"])
        require(len(der) == 44 and der.startswith(bytes.fromhex("302a300506032b6570032100")),
                "Expected Ed25519 public key")
        run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", pub, "-rawin", "-in", work / CHECKS,
             "-sigfile", work / SIGNATURE])
        expected = "".join(f"{digest(raw[n])}  {n}\n" for n in sorted(PAYLOADS)).encode()
        require(raw[CHECKS] == expected, "Signed inventory differs from downloads")
        require(raw["RELEASE"] == release_record(commit), "Wrong edition or source commit")
        if not rehearsal:
            for name in sorted(PAYLOADS | {CHECKS}):
                attest(work / name, work / "build.jsonl", trusted_root, commit)
        for kind in KINDS:
            payload = raw[FILES[kind]]
            content = members(kind, payload)
            bom = decode(raw[BOMS[kind]])
            product = bom["metadata"]["component"]
            hashes = lambda data: [{"alg": "SHA-256", "content": digest(data)}]
            require(bom["bomFormat"] == "CycloneDX" and bom["specVersion"] == "1.6"
                    and product["name"] == "meatclutch-" + kind and product["version"] == VERSION
                    and product["hashes"] == hashes(payload)
                    and [(c["type"], c["name"], c["hashes"]) for c in bom["components"]] ==
                    [("file", name, hashes(data)) for name, data in sorted(content.items())],
                    f"Invalid {kind} inventory")
            if kind == "playbook":
                require(content["playbook/catalogue.json"] == raw["catalogue.json"], "Catalogue mismatch")
                catalogue = decode(raw["catalogue.json"])
                require(catalogue["source"] == commit and catalogue["status"] == (
                    "rehearsal" if rehearsal else "release"), "Wrong catalogue")
            if not rehearsal:
                attest(work / FILES[kind], work / (kind + "-sbom.jsonl"), trusted_root, commit, bom)
    return raw


def install(raw, kind, destination, apply):
    target = directory(destination) / PREFIX[kind]
    require(not os.path.lexists(target), f"Destination exists. Preserve it first: {target}")
    content = members(kind, raw[FILES[kind]])
    receipt = digest(raw[CHECKS] + str(target.resolve()).encode() + kind.encode())
    print(f"{kind} {VERSION} · {len(content)} files in {target}")
    if not apply:
        print("Preview only. Repeat with --apply", receipt)
        return
    require(apply == receipt, "Different release, component or destination")
    with tempfile.TemporaryDirectory(dir=destination) as tmp:
        for name, data in content.items():
            path = Path(tmp) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            require(regular(path) == data, "Failed staging check")
        require(not os.path.lexists(target), "Destination changed")
        (Path(tmp) / PREFIX[kind]).rename(target)
    print("Installed. No rules activated.")


def options(cli):
    cli.add_argument("bundle", type=Path)
    cli.add_argument("--commit", required=True)
    cli.add_argument("--key", type=Path, required=True)
    cli.add_argument("--fingerprint", required=True, help="Independently trusted SHA-256 of public PEM bytes")
    cli.add_argument("--trusted-root", type=Path)
    cli.add_argument("--rehearsal", action="store_true", help="Local simulation only. Omits GitHub evidence.")


def fetch(args):
    """Acquire exact immutable release assets only on explicit request."""
    require(not args.rehearsal and args.trusted_root, "Fetching requires production verification")
    tag = "v" + VERSION
    metadata = decode(run(["gh", "api", f"repos/{REPO}/releases/tags/{tag}"]))
    require(metadata.get("immutable") is True and metadata["tag_name"] == tag
            and not metadata["draft"] and not metadata["prerelease"], "Expected immutable release")
    commit = decode(run(["gh", "api", f"repos/{REPO}/commits/{tag}"]))["sha"]
    require(commit == args.commit, "Release tag has unexpected source")
    run(["gh", "release", "verify", tag, "--repo", REPO])
    names = PAYLOADS | {CHECKS, SIGNATURE, "build.jsonl"} | {k + "-sbom.jsonl" for k in KINDS}
    require({a["name"] for a in metadata["assets"]} == names and all(
        a["size"] <= 16 * 1024 * 1024 for a in metadata["assets"]), "Unexpected release assets")
    require(not os.path.lexists(args.bundle), "Use a new bundle directory")
    with tempfile.TemporaryDirectory(dir=args.bundle.parent) as tmp:
        folder = Path(tmp) / "assets"
        folder.mkdir()
        run(["gh", "release", "download", tag, "--repo", REPO, "--dir", folder])
        for name in sorted(names):
            run(["gh", "release", "verify-asset", tag, folder / name, "--repo", REPO])
        verify(folder, commit, args.key, args.fingerprint, args.trusted_root)
        folder.rename(args.bundle)
        print("Verified release saved in", args.bundle)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--version", action="version", version=VERSION)
    sub = cli.add_subparsers(dest="command", required=True)
    options(sub.add_parser("verify"))
    options(sub.add_parser("fetch", help="Download and verify an immutable release from GitHub"))
    writer = sub.add_parser("install")
    options(writer)
    writer.add_argument("component", choices=["manager", "mcp", "playbook", "skill"])
    writer.add_argument("--into", type=Path, required=True)
    writer.add_argument("--apply")
    args = cli.parse_args()
    if args.command == "fetch":
        return fetch(args)
    if args.rehearsal:
        print("REHEARSAL ONLY. No GitHub provenance or publisher identity established.")
    raw = verify(args.bundle, args.commit, args.key, args.fingerprint, args.trusted_root, args.rehearsal)
    print("Signature and inventories matched.", "Rehearsal." if args.rehearsal else "GitHub evidence matched.")
    if args.command == "install":
        install(raw, args.component, args.into, args.apply)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, tarfile.TarError, zipfile.BadZipFile) as error:
        sys.exit(f"Verification stopped: {error}")
