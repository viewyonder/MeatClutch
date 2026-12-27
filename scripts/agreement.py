"""Project-owned Markdown, exact baselines and recoverable edits."""
from contextlib import contextmanager
import difflib
import fcntl
import os
from pathlib import Path
import re
import shutil
import tempfile

from editions import ID, VERSION, HASH, decode, digest, directory, encode, markdown, match, regular, require

INDEX = "index.json"
NOTICES = {"README.md", "LICENSE.md", "LICENSES/MIT.txt", "LICENSES/CC-BY-4.0.txt"}


def diff(before, after, a, b):
    print("".join(difflib.unified_diff(before.decode().splitlines(True),
          after.decode().splitlines(True), fromfile=a, tofile=b)), end="")


def tree(root):
    if not root.exists() and not root.is_symlink():
        return None
    files = {}
    for p in directory(root).rglob("*"):
        name = p.relative_to(root).as_posix()
        if not p.is_symlink() and p.is_dir():
            require(name in {"rules", "originals", "saved", "LICENSES"}, f"Unexpected folder {name}")
            continue
        require(name in NOTICES | {INDEX} or re.fullmatch(
            r"(?:rules|originals)/[A-Z]+-\d{2}\.md|saved/[a-f0-9]{64}\.md", name),
            f"Unmanaged file in playbook: {name}")
        require(p.lstat().st_nlink == 1 and not p.lstat().st_mode & 0o111, f"Unsafe file: {name}")
        files[name] = regular(p)
    return files


def rule(key):
    return "rules/" + match(ID, key) + ".md"


def original(key):
    return "originals/" + match(ID, key) + ".md"


def saved(value):
    return "saved/" + match(HASH, value) + ".md"


def stash(files, entry, data):
    fingerprint = digest(data)
    files[saved(fingerprint)] = data
    if entry["history"][-1:] != [fingerprint]:
        entry["history"].append(fingerprint)
    return fingerprint


def current(files, key, entry):
    if entry["state"] == "active":
        return files[rule(key)]
    return files[saved(entry["history"][-1])]


def overview(index):
    lines = ["# Project agreement", "",
             "Pinned edition " + index["source"]["version"] + ". Only active rules apply.",
             "References to omitted rules are for optional exploration. A link never activates a rule.",
             "", "## Active rules", ""]
    for key, choice in sorted(index["choices"].items()):
        if choice["state"] == "active":
            lines.append(f"- [{key}]({rule(key)})")
    lines += ["", "## Outside this agreement", ""]
    for key in sorted(index["source"]["available"].keys() | index["choices"].keys()):
        state = index["choices"].get(key, {}).get("state", "unselected")
        if state != "active":
            lines.append(f"- {key} · {state}")
    lines += ["", "Edit active Markdown directly. This index page is generated.",
              "Keep originals, saved history and [licence notices](LICENSE.md) with the project.", ""]
    return "\n".join(lines).encode()


def validate(files, missing=None):
    require(files is not None and INDEX in files, "No managed playbook. No reference substituted.")
    index = decode(files[INDEX])
    require(index["format"] == 1 and isinstance(index["choices"], dict)
            and isinstance(index["source"], dict) and isinstance(index["source"]["available"], dict),
            "Unsupported or malformed index")
    source = index["source"]
    match(VERSION, source["version"])
    for field in ("archive", "catalogue"):
        match(HASH, source[field])
    for key, fingerprint in source["available"].items():
        match(ID, key)
        match(HASH, fingerprint)
    expected = NOTICES | {INDEX}
    for key, entry in index["choices"].items():
        require(entry["state"] in ("active", "disabled", "retired"), "Unknown rule state")
        history = entry["history"]
        require(isinstance(history, list), "Invalid history")
        for fingerprint in history:
            name = saved(fingerprint)
            expected.add(name)
            require(name in files and digest(files[name]) == fingerprint, f"Damaged saved copy for {key}")
            markdown(files[name], key)
        if entry["state"] == "retired":
            require(key not in source["available"] and history, f"Ambiguous retirement: {key}")
            continue
        name = original(key)
        expected.add(name)
        require(name in files and digest(files[name]) == source["available"][key],
                f"Original missing or changed: {key}")
        markdown(files[name], key)
        if entry["state"] == "active":
            name = rule(key)
            if name not in files and key == missing:
                continue
            require(name in files, f"Missing active rule {key}. Review saved versions before restoring.")
            expected.add(name)
            markdown(files[name], key)
        else:
            require(history, f"Missing disabled copy: {key}")
    require(expected == files.keys(), f"Unexpected or missing files: {sorted(expected ^ files.keys())}")
    require(files["README.md"] == overview(index), "Project overview changed. Preserve edits before restoring it.")
    return index


@contextmanager
def exclusive(root):
    descriptor = os.open(directory(root), os.O_RDONLY)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(descriptor)


def rollback(root):
    return root / ".meatclutch-rollback"


def read_project(root):
    require(not os.path.lexists(rollback(root)), "Interrupted change. Run recover before continuing.")
    return tree(root / "playbook")


def approve(before, after, token):
    def fingerprints(files):
        return None if files is None else {p: digest(data) for p, data in files.items()}
    receipt = digest(encode([fingerprints(before), fingerprints(after)]))
    if token is None:
        print("Preview only. Review playbook/index.json, rules, originals, saved copies and licences before Git.")
        for path in sorted((before or {}).keys() | after.keys()):
            if (before or {}).get(path) != after.get(path):
                print("write" if path in after else "remove", "playbook/" + path)
        print("Repeat with --apply", receipt)
        return False
    require(token == receipt, "Files or choices changed. Preview again.")
    return True


def commit(root, before, after, token):
    validate(after)
    if not approve(before, after, token):
        return
    live = root / "playbook"
    old = rollback(root)
    with exclusive(root), tempfile.TemporaryDirectory(prefix=".meatclutch-stage-", dir=root) as tmp:
        stage = Path(tmp) / "playbook"
        for name, data in after.items():
            target = stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        require(tree(stage) == after, "Staging verification failed")
        require(read_project(root) == before, "Project changed during review")
        if before is not None:
            live.rename(old)
            require(tree(old) == before, "Concurrent edit. Run recover.")
        stage.rename(live)
        require(tree(live) == after, "Write interrupted. Review before continuing.")
        if before is not None:
            require(tree(old) == before, "Concurrent edit retained in rollback folder")
            shutil.rmtree(old)
    print("Updated project agreement. Review the Git diff.")


def recover(root, token):
    with exclusive(root):
        old = rollback(root)
        backup = tree(old)
        require(backup is not None, "No interrupted change to restore")
        before = tree(root / "playbook")
        require(INDEX in backup, "Unrecognised backup. Preserve it for manual review.")
        if not approve(before, backup, token):
            return
        if before is not None:
            dest = Path(tempfile.mkdtemp(prefix=".meatclutch-preserved-", dir=root))
            (root / "playbook").rename(dest / "playbook")
            print("Preserved newer files in", dest)
        old.rename(root / "playbook")
        print("Restored pre-change directory. Check status.")


def report(files, index):
    choices = index["choices"]
    source = index["source"]
    result = {"edition": source["version"], "archive": source["archive"],
              "origin": "Local project snapshot. Publisher unverified.", "rules": {},
              "unselected": sorted(source["available"].keys() - choices.keys())}
    for key, entry in choices.items():
        data = current(files, key, entry)
        result["rules"][key] = dict(state=entry["state"], sha256=digest(data),
              path="playbook/" + rule(key) if entry["state"] == "active" else None,
              modified=digest(data) != source["available"].get(key), saved=entry["history"])
    return result


def reconcile(index, files, new, keep, take, retire):
    source, rules, notices = new
    choices = index["choices"]
    conflicts = set()
    retirements = set()
    require(not keep & take, "Choose one resolution per rule")
    for key in sorted(choices):
        entry = choices[key]
        if entry["state"] == "retired":
            require(key not in rules, f"Retired identifier reused: {key}")
            continue
        local = current(files, key, entry)
        base = files[original(key)]
        if key not in rules:
            retirements.add(key)
            print("Retirement requires --retire", key)
            stash(files, entry, base)
            stash(files, entry, local)
            entry["state"] = "retired"
            del files[original(key)]
            files.pop(rule(key), None)
            continue
        incoming = rules[key]
        if incoming == base:
            continue
        diff(base, incoming, key + " original", key + " incoming")
        if local not in (base, incoming):
            conflicts.add(key)
            diff(base, local, key + " original", key + " local")
            print("Conflict. Choose --keep or --take", key)
        stash(files, entry, base)
        stash(files, entry, local)
        chosen = local if key in keep else incoming
        files[original(key)] = incoming
        if entry["state"] == "active":
            files[rule(key)] = chosen
        else:
            stash(files, entry, chosen)
    print("New, unselected:", sorted(rules.keys() - index["source"]["available"].keys()))
    require(keep | take == conflicts and retire == retirements,
            "Unresolved or unnecessary choices. Existing edition retained.")
    files.update(notices)
    index["source"] = source


def change(root, library, args):
    before = read_project(root)
    files = dict(before or {})
    action = args.action
    if action == "adopt" and before is None:
        source, rules, notices = library.load(args.edition)
        index = dict(format=1, source=source, choices={})
        files.update(notices)
    else:
        index = validate(files, args.key if action == "restore" else None)
    choices = index["choices"]
    if action == "adopt":
        if before is not None:
            source, rules, _ = library.load(args.edition or index["source"]["version"])
            require(source["archive"] == index["source"]["archive"], "Use update to change editions")
        for key in args.keys:
            require(key in rules and key not in choices, f"Unavailable or already selected: {key}")
            files[rule(key)] = files[original(key)] = rules[key]
            choices[key] = dict(state="active", history=[])
    elif action == "update":
        reconcile(index, files, library.load(args.edition), set(args.keep), set(args.take), set(args.retire))
    else:
        key = args.key
        require(key in choices, f"Unselected rule: {key}")
        entry = choices[key]
        path = rule(key)
        if action == "enable":
            require(entry["state"] == "disabled", "Only disabled rules can be enabled")
            files[path] = files[original(key)] if args.original else current(files, key, entry)
            entry["state"] = "active"
        else:
            require(entry["state"] == "active", "Expected an active rule")
            if action == "disable":
                for other, item in choices.items():
                    if other != key and item["state"] == "active" and key.encode() in files[rule(other)]:
                        print("Still referenced by", other)
                stash(files, entry, files.pop(path))
                entry["state"] = "disabled"
            elif action == "save":
                stash(files, entry, files[path])
            elif action in ("restore", "customise"):
                if action == "customise":
                    replacement = regular(args.file)
                    markdown(replacement, key)
                elif args.original:
                    replacement = files[original(key)]
                else:
                    require(args.saved in entry["history"], "Unknown saved copy")
                    replacement = files[saved(args.saved)]
                if path in files:
                    diff(files[path], replacement, key + " local", key + " replacement")
                    stash(files, entry, files[path])
                files[path] = replacement
                stash(files, entry, replacement)
    files[INDEX] = encode(index)
    files["README.md"] = overview(index)
    for key, choice in sorted(choices.items()):
        print(key, choice["state"])
    print("Edition", index["source"]["version"], "·", index["source"]["archive"])
    commit(root, before, files, args.apply)
