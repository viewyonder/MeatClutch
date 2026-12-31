"""Run with python3 tools/test_package.py from the reviewed checkout."""
import json
from pathlib import Path
import shutil
import stat
import tempfile
import unittest
from unittest.mock import patch
import uuid
import zipfile

import package


class Downloads(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.root = Path(sandbox.name)
        self.out = self.root / "first"
        package.build(self.out, "UNPUBLISHED")

    def test_licence_in_every_download(self):
        licence = (package.ROOT / "playbook/LICENSES/MeatClutch-1.1.txt").read_bytes()
        terms = [{"license": {"name": "MeatClutch Source Available Licence 1.1"}}]
        for kind, filename in package.FILES.items():
            files = package.members(kind, (self.out / filename).read_bytes())
            path = package.LICENCE if kind == "playbook" else package.PREFIX[kind] + "/LICENSE.txt"
            self.assertEqual(files[path], licence)
            if kind == "installer":
                self.assertEqual(json.loads(files["package/package.json"])["license"],
                                 "SEE LICENSE IN LICENSE.txt")
            bom = json.loads((self.out / package.BOMS[kind]).read_bytes())
            self.assertEqual(bom["metadata"]["component"]["licenses"], terms)
            for entry in bom["components"]:
                if entry["name"] != path:
                    self.assertEqual(entry["licenses"], terms)

    def test_repeatable(self):
        second = self.root / "second"
        package.build(second, "UNPUBLISHED")
        for path in self.out.iterdir():
            self.assertEqual(path.read_bytes(), (second / path.name).read_bytes())
        with self.assertRaises(FileExistsError):
            package.build(self.out, "UNPUBLISHED")

    def test_github_cyclonedx_detection(self):
        # GitHub's attest action requires all three fields, including serialNumber.
        serials = set()
        for filename in package.BOMS.values():
            bom = json.loads((self.out / filename).read_bytes())
            self.assertEqual(bom["bomFormat"], "CycloneDX")
            self.assertEqual(bom["specVersion"], "1.6")
            serial = bom["serialNumber"]
            self.assertEqual(uuid.UUID(serial).urn, serial)
            self.assertNotIn(serial, serials)
            serials.add(serial)
        self.assertEqual(len(serials), 5)

    def test_inventory_and_contents(self):
        checks = (self.out / "SHA256SUMS").read_text().splitlines()
        self.assertEqual(len(checks), 12)
        for line in checks:
            digest, filename = line.split("  ")
            self.assertEqual(package.digest((self.out / filename).read_bytes()), digest)
        for kind, names in package.PACKAGES.items():
            archive, = self.out.glob(f"*-{kind}-*.zip")
            bom = json.loads(archive.with_suffix(".cdx.json").read_text())
            self.assertEqual(bom["metadata"]["component"]["hashes"][0]["content"],
                             package.digest(archive.read_bytes()))
            inventory = {f["name"]: f["hashes"][0]["content"] for f in bom["components"]}
            prefix = {"skill": "meatclutch/", "manager": "meatclutch-manager/", "mcp": "meatclutch-mcp/", "playbook": ""}[kind]
            with zipfile.ZipFile(archive) as z:
                self.assertEqual(z.namelist(), sorted(prefix + n for n in names))
                self.assertEqual(set(inventory), set(z.namelist()))
                for item in z.infolist():
                    self.assertEqual(item.external_attr >> 16, stat.S_IFREG | 0o644)
                    self.assertEqual(package.digest(z.read(item)), inventory[item.filename])
                z.extractall(self.root / kind)
        playbook = self.root / "playbook/playbook"
        skill = self.root / "skill/meatclutch"
        self.assertEqual(sorted(str(p.relative_to(skill)) for p in skill.rglob("*") if p.is_file()),
                         ["GUIDE.md", "LICENSE.txt", "SKILL.md", "agents/openai.yaml",
                          "scripts/agreement.py", "scripts/editions.py", "scripts/meatclutch.py"])
        catalogue = json.loads((playbook / "catalogue.json").read_text())
        self.assertEqual(len(catalogue["rules"]), 26)
        for row in catalogue["rules"]:
            data = (playbook / row["path"]).read_bytes()
            self.assertEqual(package.digest(data), row["sha256"])
            self.assertEqual(data, (package.ROOT / "playbook" / row["path"]).read_bytes())
            for level in ("Tell me", "Show me", "Convince me"):
                self.assertIn(f"## {level}\n", data.decode())
        self.assertIn("rules/SIMP-01.md", (playbook / "QUESTIONS.md").read_text())

    def test_reject_extra_and_unsafe_inputs(self):
        for name in package.INPUTS:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(package.ROOT / name, path)
        with patch.object(package, "ROOT", self.root):
            extra = self.root / "playbook/notes"
            extra.write_text("unexpected")
            with self.assertRaises(ValueError):
                package.read_sources()
            extra.unlink()
            rule = self.root / "playbook/rules/SIMP-01.md"
            rule.chmod(0o755)
            with self.assertRaises(ValueError):
                package.read_sources()
            rule.unlink()
            rule.symlink_to(self.root / "SKILL.md")
            with self.assertRaises(ValueError):
                package.read_sources()


if __name__ == "__main__":
    unittest.main()
