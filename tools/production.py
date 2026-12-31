"""Prepare a new static tree. No deployment, credentials or editing live assets."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from editions import decode, encode, match, regular, require, digest, VERSION as SEMVER, ID
from release import FILES, REPO, VERSION, members, options, run, verify


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encode(data))


def history(site, versions):
    pages = []
    listings = {}
    for version in versions:
        catalogue = decode(regular(site / "api/v1" / version / "catalogue.json"))
        require(catalogue["version"] == version, "Archive version mismatch")
        listings[version] = {match(ID, row["id"]): row for row in catalogue["rules"]}
    for key in sorted(set().union(*(r.keys() for r in listings.values()))):
        rows = []
        previous = None
        items = []
        for version, listing in listings.items():
            value = listing.get(key, {}).get("sha256")
            if not value and not previous:
                continue
            state = "retired" if not value else ("introduced" if not previous else
                                                 "unchanged" if previous == value else "changed")
            path = f"/editions/{version}/{key.lower()}.html" if value else None
            rows.append(dict(version=version, state=state, sha256=value, page=path, reason=None))
            title = f"v{version} · {state}"
            items.append(f'<a href="{path}">{title}</a>' if path else title)
            previous = value
        write_json(site / "api/v1/rules" / key / "history.json", dict(id=key, entries=rows))
        pages.append(f'<h3 id="{key}">{key}</h3><p>' + " · ".join(items) + "</p>")
    links = " · ".join(f'<a href="/editions/{v}/index.html">v{v}</a>' for v in versions)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>History · MeatClutch</title>
<link rel="stylesheet" href="style.css"></head><body><main class="wrap block rule">
<a href="index.html">All questions</a><a href="license.html">Licence and notices</a><h1>Edition history</h1><p>{links}</p>
<p>Changes compare the exact Markdown. A difference alone cannot tell us the author's reason.</p>
{''.join(pages)}</main></body></html>"""


def prepare(args):
    raw = verify(args.bundle, args.commit, args.key, args.fingerprint, args.trusted_root, args.rehearsal)
    if not args.rehearsal:
        latest = decode(run(["gh", "api", f"repos/{REPO}/releases/latest"]))
        require(latest.get("immutable") and latest["tag_name"] == "v" + VERSION, "Latest mismatch")
        require(decode(run(["gh", "api", f"repos/{REPO}/commits/v{VERSION}"]))["sha"] == args.commit,
                "Wrong tag target")
        require(run(["git", "-C", ROOT, "rev-parse", "HEAD"]).decode().strip() == args.commit
                and not run(["git", "-C", ROOT, "status", "--porcelain"]), "Use the clean public commit")
        run(["gh", "release", "verify", "v"+VERSION, "--repo", REPO])
        for name in raw:
            run(["gh", "release", "verify-asset", "v"+VERSION, args.bundle / name, "--repo", REPO])
    checked = datetime.now(timezone.utc).isoformat()
    require(not args.out.exists() and not args.out.is_symlink(), "Choose a fresh output path")
    with tempfile.TemporaryDirectory(dir=args.out.parent) as tmp:
        book, site = Path(tmp)/"playbook", Path(tmp)/"site"
        for name, data in members("playbook", raw[FILES["playbook"]]).items():
            dest = Path(tmp)/name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        mode = "simulation" if args.rehearsal else "published"
        subprocess.run(["bun", ROOT/"site/build.mjs", book, site, mode], check=True)
        api = site / "api/v1"
        require((api/VERSION/"catalogue.json").read_bytes() == raw["catalogue.json"], "Wrong catalogue")
        previous = []
        if args.previous:
            require(not args.previous.is_symlink() and not any(p.is_symlink() for p in args.previous.rglob("*")), "Linked site archive")
            receipt = {p.relative_to(args.previous).as_posix(): digest(regular(p))
                       for p in sorted(args.previous.rglob("*")) if p.is_file()}
            require(receipt and digest(encode(receipt)) == args.previous_sha256,
                    "Previous site does not match the approved inventory")
            for old in sorted((args.previous/"editions").iterdir()):
                version = match(SEMVER, old.name)
                require(tuple(map(int, version.split("."))) < tuple(map(int, VERSION.split("."))),
                        "Refusing an edition collision or downgrade")
                previous.append(version)
                shutil.copytree(old, site/"editions"/version)
                shutil.copytree(args.previous/"api/v1"/version, api/version)
        versions = sorted(previous, key=lambda v: tuple(map(int, v.split(".")))) + [VERSION]
        (site/"history.html").write_text(history(site, versions).replace('href="/editions/', 'href="editions/'))
        # Freeze this edition's pages before adding the mutable pointers.
        archived = site/"editions"/VERSION
        archived.mkdir(parents=True)
        for item in list(site.iterdir()):
            if item.name == "editions":
                continue
            if item == api.parent:
                shutil.copytree(api/VERSION, archived/"api/v1"/VERSION)
            elif item.name == "LICENSES":
                shutil.copytree(item, archived/item.name)
            elif item.is_file():
                shutil.copyfile(item, archived/item.name)
        (archived/"history.html").write_text(history(site, versions).replace('href="/editions/', 'href="../../editions/'))
        (site/"_headers").write_text("""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: no-referrer
  Content-Security-Policy: default-src 'self'; base-uri 'none'; frame-ancestors 'none'; object-src 'none'
/api/v1/latest.json
  Cache-Control: no-cache
/api/v1/rules/*
  Cache-Control: no-cache
/editions/*
  Cache-Control: public, max-age=31536000, immutable
""")
        (site/"404.html").write_text('<!doctype html><title>Missing edition or rule</title><a href="/">Return to MeatClutch</a>')
        write_json(api/"editions.json", versions)
        pointer = dict(version=VERSION, source=args.commit, checked=checked, catalogue=f"/api/v1/{VERSION}/catalogue.json",
                       status="rehearsal" if args.rehearsal else "verified")
        write_json(api/("rehearsal.json" if args.rehearsal else "latest.json"), pointer)
        receipt = {p.relative_to(site).as_posix(): digest(regular(p))
                   for p in sorted(site.rglob("*")) if p.is_file()}
        site.rename(args.out)
        print("Site inventory SHA-256", digest(encode(receipt)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    options(cli)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--previous", type=Path, help="Previously approved archived site")
    cli.add_argument("--previous-sha256", help="Fingerprint of the previous approved site inventory")
    prepare(cli.parse_args())
