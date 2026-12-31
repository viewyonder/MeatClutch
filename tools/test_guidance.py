"""Exercise actual packaged commands with no installed skill or real project."""
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import package

sys.path.insert(0, str(package.ROOT / "scripts"))
import agreement
import editions


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot(root):
    return {str(p.relative_to(root)): checksum(p) for p in root.rglob("*") if p.is_file()}


def variant(archive, destination):
    with zipfile.ZipFile(archive) as z:
        files = {n: z.read(n) for n in z.namelist()}
    path = "playbook/catalogue.json"
    doc = json.loads(files[path])
    doc["version"] = "0.2.0"
    for row in doc["rules"]:
        name = "playbook/" + row["path"]
        if row["id"] in ("SIMP-01", "TEST-02"):
            files[name] += b"\nNew upstream guidance\n"
        if row["id"] == "DOC-01":
            files[name] = files.pop(name).replace(b"DOC-01", b"DOC-04")
            row.update(id="DOC-04", path="rules/DOC-04.md")
            files["playbook/" + row["path"]] = files.pop(name)
        row["sha256"] = hashlib.sha256(files["playbook/" + row["path"]]).hexdigest()
    files[path] = json.dumps(doc).encode()
    with zipfile.ZipFile(destination, "x") as z:
        for name, data in files.items():
            info = zipfile.ZipInfo(name)
            info.external_attr = 0o100644 << 16
            z.writestr(info, data)


class Guidance(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.root = Path(sandbox.name)
        self.project = self.root / "example project"
        self.project.mkdir()
        self.instructions = self.project / "AGENTS.md"
        self.instructions.write_text("Ask before changing the project")
        self.home = self.root / "library"
        self.packages = self.root / "packages"
        package.build(self.packages, "UNPUBLISHED")
        self.archive, = self.packages.glob("*playbook*.zip")
        self.skill = self.root / "codex/skills/meatclutch"
        self.manager = self.root / "meatclutch-manager"
        for name, folder in [("skill", self.skill), ("manager", self.manager)]:
            with zipfile.ZipFile(next(self.packages.glob(f"*-{name}-*.zip"))) as z:
                z.extractall(folder.parent)
        self.book = self.project / "playbook"
        self.active = self.book / "rules/SIMP-01.md"

    def cli(self, *args, bad=False, skill=False):
        helper = (self.skill if skill else self.manager) / "scripts/meatclutch.py"
        result = subprocess.run([sys.executable, "-B", helper, "--project", self.project, *args],
                                cwd=self.project, env={**os.environ, "MEATCLUTCH_HOME": str(self.home)},
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, int(bad), (args, result.stdout[-300:], result.stderr))
        self.assertNotIn("Traceback", result.stderr)
        return result.stderr if bad else result.stdout

    def apply(self, *args):
        before = snapshot(self.project)
        preview = self.cli(*args)
        self.assertEqual(before, snapshot(self.project))
        self.cli(*args, "--apply", preview.split()[-1])

    def setup_book(self):
        self.cli("import", self.archive, "--sha256", checksum(self.archive))
        self.cli("prefer", "0.1.0")
        self.apply("adopt", "SIMP-01", "TEST-02", "DOC-01")

    def test_offline_project_survives_skill_and_library_removal(self):
        self.setup_book()
        self.assertEqual((self.book / "LICENSES/MeatClutch-1.1.txt").read_bytes(),
                         (package.ROOT / package.LICENCE).read_bytes())
        original = self.active.read_bytes()
        edited = self.root / "edit.md"
        edited.write_bytes(original + b"\nKeep the pricing policy named.\n")
        self.apply("customise", "SIMP-01", edited)
        self.assertIn("pricing policy", self.cli("diff", "SIMP-01"))
        self.assertIn("pricing policy", self.cli("read", "SIMP-01", skill=True))
        self.apply("disable", "SIMP-01")
        self.assertFalse(self.active.exists())
        self.assertIn("not active", self.cli("read", "SIMP-01", bad=True, skill=True))
        unchanged = snapshot(self.project)
        self.assertNotIn("pricing policy", self.cli("reference", "SIMP-01", skill=True))
        self.assertEqual(unchanged, snapshot(self.project))
        shutil.rmtree(self.home)
        self.apply("enable", "SIMP-01", "--saved")
        self.assertEqual(self.active.read_bytes(), edited.read_bytes())
        unchanged = snapshot(self.project)
        shutil.rmtree(self.skill)
        self.assertEqual(unchanged, snapshot(self.project))
        self.active.unlink()
        self.cli("status", bad=True)
        self.apply("restore", "SIMP-01", "--saved", checksum(edited))
        self.assertEqual(self.active.read_bytes(), edited.read_bytes())
        self.apply("restore", "SIMP-01", "--original")
        self.assertEqual(self.active.read_bytes(), original)
        self.assertEqual(self.instructions.read_text(), "Ask before changing the project")

    def test_update_resolutions_and_retirement(self):
        self.setup_book()
        self.active.write_bytes(self.active.read_bytes()+b"\nLocal edit")
        self.apply("save", "SIMP-01")
        self.apply("disable", "TEST-02")
        v2 = self.root / "second.zip"
        variant(self.archive, v2)
        self.cli("import", v2, "--sha256", checksum(v2))
        self.assertIn("* 0.1.0", self.cli("list"))
        self.assertIn("New upstream", self.cli("compare", "0.1.0", "0.2.0", "SIMP-01"))
        before = snapshot(self.project)
        self.cli("update", "0.2.0", bad=True)
        self.cli("update", "0.2.0", "--keep", "SIMP-01", bad=True)
        self.assertEqual(snapshot(self.project), before)
        self.apply("update", "0.2.0", "--keep", "SIMP-01", "--retire", "DOC-01")
        report = json.loads(self.cli("status", skill=True))
        self.assertEqual(report["edition"], "0.2.0")
        self.assertIn("DOC-04", report["unselected"])
        self.assertEqual(report["rules"]["DOC-01"]["state"], "retired")
        self.assertEqual(report["rules"]["TEST-02"]["state"], "disabled")
        self.assertIn("Local edit", self.cli("read", "SIMP-01"))
        self.apply("enable", "TEST-02", "--saved")
        self.assertIn("New upstream", self.cli("read", "TEST-02"))
        self.assertIn("0.1.0", self.cli("reference", "SIMP-01").splitlines()[0])

    def test_changed_preview_and_interruption(self):
        self.setup_book()
        token = self.cli("disable", "SIMP-01").split()[-1]
        self.active.write_bytes(self.active.read_bytes() + b"\nRecent edit")
        self.cli("disable", "SIMP-01", "--apply", token, bad=True)
        before = snapshot(self.project)
        self.book.rename(agreement.rollback(self.project))
        self.cli("status", bad=True)
        self.apply("recover")
        self.assertEqual(before, snapshot(self.project))
        self.apply("disable", "SIMP-01")
        saved, = (self.book / "saved").glob("*.md")
        saved.unlink()
        self.cli("enable", "SIMP-01", "--saved", bad=True)
        self.assertFalse(self.active.exists())

    def test_take_update_recover_old_edit_and_remove_reference(self):
        self.setup_book()
        self.active.write_bytes(self.active.read_bytes() + b"\nCustom")
        custom = checksum(self.active)
        v2 = self.root / "second.zip"
        variant(self.archive, v2)
        self.cli("import", v2, "--sha256", checksum(v2))
        self.apply("update", "0.2.0", "--take", "SIMP-01", "--retire", "DOC-01")
        self.assertIn("New upstream", self.cli("read", "SIMP-01"))
        self.apply("restore", "SIMP-01", "--saved", custom)
        self.assertEqual(checksum(self.active), custom)
        self.cli("remove", "0.1.0", self.root / "backup", bad=True)
        self.cli("prefer", "0.2.0")
        self.cli("remove", "0.1.0", self.root / "backup")
        self.assertEqual(checksum(self.root / "backup/playbook.zip"), checksum(self.archive))
        self.assertEqual(checksum(self.active), custom)

    def test_ambiguous_sources(self):
        self.setup_book()
        self.apply("disable", "TEST-02")
        disabled = self.active.with_name("TEST-02.md")
        disabled.write_bytes((self.book / "originals/TEST-02.md").read_bytes())
        self.cli("status", bad=True)
        disabled.unlink()
        extra = self.active.with_name("SIMP-02.md")
        extra.write_bytes(self.active.read_bytes())
        self.cli("status", bad=True)
        extra.unlink()
        self.active.unlink()
        self.active.symlink_to(self.instructions)
        self.cli("read", "SIMP-01", bad=True)
        self.active.unlink()
        self.active.write_text("**TEST-02 · wrong ID**")
        self.cli("status", bad=True)
        self.assertIn("wrong ID", self.active.read_text())

    def test_supplied_and_requested_reference(self):
        with zipfile.ZipFile(self.archive) as z:
            z.extractall(self.root)
        supplied = self.root / "playbook"
        key = "SIMP-01"
        files = [(supplied / p).read_bytes() for p in ("catalogue.json", "rules/SIMP-01.md")]
        with patch.object(editions.urllib.request, "build_opener") as opener:
            opener.return_value.open.side_effect = [io.BytesIO(data) for data in files]
            source, text = editions.reference(None, key, online="0.1.0")
            self.assertIn("unverified", source)
            self.assertEqual(text.encode(), files[1])
            self.assertEqual([c.args[0] for c in opener.return_value.open.call_args_list],
                             ["https://meatclutch.com/api/v1/0.1.0/"+p for p in
                              ("catalogue.json", "rules/SIMP-01.md")])
        (supplied / "rules/SIMP-01.md").write_bytes(files[1]+b"\nLocal")
        self.assertIn("modified", self.cli("reference", key, "--directory", supplied))
        self.assertFalse(self.home.exists())
        self.assertFalse(self.book.exists())

    def test_unsafe_or_changed_archive(self):
        self.cli("import", self.archive, "--sha256", "0"*64, bad=True)
        with zipfile.ZipFile(self.archive, "a") as z:
            z.writestr("../outside", b"unexpected")
        self.cli("import", self.archive, "--sha256", checksum(self.archive), bad=True)
        self.assertFalse(self.home.exists())

    def test_disposable_signature(self):
        key = self.root / "temporary.pem"
        pub = self.root / "public.pem"
        sig = self.root / "signature"
        def openssl(*args):
            subprocess.run(["openssl", *args], check=True, capture_output=True)
        openssl("genpkey", "-algorithm", "ED25519", "-out", key)
        openssl("pkey", "-in", key, "-pubout", "-out", pub)
        openssl("pkeyutl", "-sign", "-rawin", "-inkey", key, "-in", self.archive, "-out", sig)
        key.unlink()
        args = ["import", self.archive, "--sha256", checksum(self.archive), "--key", pub, "--signature", sig]
        valid = sig.read_bytes()
        sig.write_bytes(b"bad")
        self.cli(*args, bad=True)
        self.assertFalse(self.home.exists())
        sig.write_bytes(valid)
        self.assertIn("Signature matched", self.cli(*args))
        (self.home / "0.1.0/playbook.zip").write_bytes(b"tampered")
        self.cli("reference", "SIMP-01", "--edition", "0.1.0", bad=True)


if __name__ == "__main__":
    unittest.main()
