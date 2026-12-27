"""Derive the catalogue and offline navigation from the authored rule files."""
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.0"
DEPTHS = ["Tell me", "Show me", "Convince me"]


def catalogue(root=ROOT):
    playbook = root / "playbook"
    principles = json.loads((playbook / "principles.json").read_text())
    rules = []
    for path in sorted((playbook / "rules").glob("*.md")):
        data = path.read_bytes()
        text = data.decode()
        key = path.stem
        header = re.match(r"# (.+\?)\n\nPrinciples · (P\d\d(?:, P\d\d)*)\n", text)
        title = re.findall(rf"^\*\*{re.escape(key)} · (.+?)\*\*$", text, re.M)
        sections = re.split(r"^## (.+)$", text, flags=re.M)
        if (not re.fullmatch("[A-Z]+-[0-9]{2}", key) or not header or len(title) != 1
                or sections[1::2] != DEPTHS or not all(s.strip() for s in sections[2::2])):
            raise ValueError(f"Invalid rule {key}")
        links = header[2].split(", ")
        if len(set(links)) != len(links) or not set(links) <= principles.keys():
            raise ValueError(f"Invalid principles for {key}")
        rules.append(dict(id=key, title=title[0], question=header[1], principles=links,
                          path=f"rules/{key}.md", sha256=hashlib.sha256(data).hexdigest()))
    if len(rules) != 26 or len(principles) != 9 or sum(len(r["principles"]) for r in rules) != 32:
        raise ValueError("Incomplete edition")
    return dict(version=VERSION, status="draft", principles=principles, rules=rules)


def generated(root=ROOT):
    data = catalogue(root)
    lines = ["# Find a question", "", "[Start here](README.md) · [Nine principles](PRINCIPLES.md)", ""]
    for key, name in data["principles"].items():
        lines.extend([f"## {key} · {name}", ""])
        for rule in data["rules"]:
            if key in rule["principles"]:
                lines.append(f"- [{rule['question']}]({rule['path']}) · {rule['id']}")
        lines.append("")
    return {"playbook/QUESTIONS.md": "\n".join(lines).encode(),
            "playbook/catalogue.json": (json.dumps(data, ensure_ascii=False, indent=2)+"\n").encode()}
