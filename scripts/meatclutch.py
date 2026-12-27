"""Manage a personal library or an explicit project agreement. Local by default."""
import argparse
import os
from pathlib import Path
import sys
import zipfile

from agreement import change, diff, original, read_project, recover, report, rule, validate
from editions import Library, encode, markdown, reference, require


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--home", type=Path, default=Path(os.getenv("MEATCLUTCH_HOME", "~/.meatclutch")))
    cli.add_argument("--project", type=Path, default=Path.cwd())
    commands = cli.add_subparsers(dest="action", required=True)
    add = commands.add_parser("import", help="Import a checksum-pinned playbook ZIP without activating it")
    add.add_argument("archive", type=Path)
    add.add_argument("--sha256", required=True)
    add.add_argument("--signature", type=Path)
    add.add_argument("--key", type=Path)
    remove = commands.add_parser("remove", help="Move an unpreferred library edition to a new backup directory")
    remove.add_argument("edition")
    remove.add_argument("destination", type=Path)
    commands.add_parser("list", help="Check local library editions")
    commands.add_parser("prefer", help="Select an offline reference").add_argument("edition")
    compare = commands.add_parser("compare", help="Compare two installed editions")
    compare.add_argument("first")
    compare.add_argument("second")
    compare.add_argument("key", nargs="?")
    ref = commands.add_parser("reference", help="Consult a reference without adoption")
    ref.add_argument("key")
    source = ref.add_mutually_exclusive_group()
    source.add_argument("--edition")
    source.add_argument("--directory", type=Path)
    source.add_argument("--online", metavar="VERSION")
    commands.add_parser("status", help="Validate the agreement and show active, disabled and omitted rules")
    commands.add_parser("read", help="Read only an active project rule").add_argument("key")
    commands.add_parser("diff", help="Compare a project copy to its original").add_argument("key")
    for name, help_text in [
        ("adopt", "Select new project rules from the pinned library edition"),
        ("customise", "Replace an active rule with an edited Markdown file and save both copies"),
        ("save", "Checkpoint a direct Markdown edit for recovery"),
        ("disable", "Save and remove an active rule"),
        ("enable", "Restore the disabled copy or explicitly choose the original"),
        ("restore", "Restore an active or missing rule from a chosen checkpoint"),
        ("update", "Preview or resolve an entire edition change"),
        ("recover", "Roll back an interrupted directory swap")]:
        sub = commands.add_parser(name, help=help_text, description=help_text)
        sub.add_argument("--apply", metavar="RECEIPT", help="Use the fingerprint from an unchanged preview")
        if name == "adopt":
            sub.add_argument("keys", nargs="+")
            sub.add_argument("--edition")
        elif name == "update":
            sub.add_argument("edition")
            for flag in ("keep", "take", "retire"):
                sub.add_argument("--" + flag, action="append", default=[], metavar="ID")
        elif name != "recover":
            sub.add_argument("key")
        if name == "customise":
            sub.add_argument("file", type=Path)
        if name in ("enable", "restore"):
            group = sub.add_mutually_exclusive_group(required=True)
            group.add_argument("--original", action="store_true")
            if name == "enable":
                group.add_argument("--saved", action="store_true")
            else:
                group.add_argument("--saved", metavar="SHA256")
    return cli


def main(args):
    root = args.project.expanduser().resolve(strict=True)
    home = args.home.expanduser().absolute()
    active = root / "playbook"
    require(not home.resolve().is_relative_to(active) and not active.is_relative_to(home.resolve()),
            "Keep the library and project agreement separate")
    action = args.action
    if action in ("status", "read", "diff"):
        files = read_project(root)
        index = validate(files)
        result = report(files, index)
        if action == "status":
            print(encode(result).decode(), end="")
            return
        key = args.key
        item = result["rules"].get(key)
        require(item and item["state"] == "active", f"{key} is not active. No reference substituted.")
        print("Project", result["edition"], item["path"], "modified" if item["modified"] else "original",
              item["sha256"])
        if action == "read":
            print(markdown(files[rule(key)], key))
        else:
            diff(files[original(key)], files[rule(key)], key + " original", key + " local")
    elif action == "recover":
        recover(root, args.apply)
    elif action in ("save", "customise", "enable", "disable", "restore"):
        change(root, None, args)
    elif action == "reference" and (args.directory or args.online):
        print(*reference(None, args.key, supplied=args.directory, online=args.online), sep="\n")
    else:
        library = Library(home)
        if action == "import":
            library.add(args.archive, args.sha256, args.signature, args.key)
        elif action == "remove":
            require(not args.destination.resolve().is_relative_to(active), "Choose a backup outside the agreement")
            library.remove(args.edition, args.destination)
        elif action == "list":
            preferred = library.preferred() if (home / "preferred").exists() else None
            versions = library.editions()
            require(preferred is None or preferred in versions, "Preferred edition is missing")
            for version in versions:
                meta, _, _ = library.load(version)
                print("*" if preferred == version else "-", version, meta["archive"], meta["evidence"])
            if not versions:
                print("No local editions.")
        elif action == "prefer":
            library.prefer(args.edition)
            print("Preferred reference:", args.edition)
        elif action == "reference":
            print(*reference(library, args.key, version=args.edition), sep="\n")
        elif action == "compare":
            left, right = [library.load(v)[1] for v in (args.first, args.second)]
            keys = left.keys() | right.keys()
            require(not args.key or args.key in keys, "Unknown rule")
            for key in [args.key] if args.key else sorted(keys):
                label = ("added" if key not in left else "retired" if key not in right
                         else "unchanged" if left[key] == right[key] else "changed")
                print(key, label)
                if args.key:
                    diff(left.get(key, b""), right.get(key, b""), args.first, args.second)
        else:
            change(root, library, args)


if __name__ == "__main__":
    try:
        main(parser().parse_args())
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError, zipfile.BadZipFile) as error:
        sys.exit(f"MeatClutch stopped: {error}")
