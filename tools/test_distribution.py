"""Offline release, installer and MCP checks. No GitHub or registry writes."""
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import package
import release
from mcp import Server
from test_guidance import variant

FAKE = "1" * 40


class Distribution(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.bundle = self.root / "downloads"
        self.pub = self.root / "rehearsal.pub"
        temporary_key_path = self.root / "temporary.pem"
        package.build(self.bundle, FAKE)
        self.archive = self.bundle / release.FILES["playbook"]
        def openssl(*args):
            subprocess.run(["openssl", *args], check=True, capture_output=True)
        openssl("genpkey", "-algorithm", "ED25519", "-out", temporary_key_path)
        openssl("pkey", "-in", temporary_key_path, "-pubout", "-out", self.pub)
        openssl("pkeyutl", "-sign", "-rawin", "-inkey", temporary_key_path, "-in", self.bundle / release.CHECKS,
                "-out", self.bundle / release.SIGNATURE)
        temporary_key_path.unlink()
        self.pin = package.digest(self.pub.read_bytes())

    def verify(self):
        return release.verify(self.bundle, FAKE, self.pub, self.pin, rehearsal=True)

    def test_round_trip_and_preview(self):
        raw = self.verify()
        destination = self.root / "apps"
        destination.mkdir()
        for kind in ("skill", "playbook", "manager", "mcp"):
            with patch("sys.stdout", new_callable=io.StringIO) as stdout:
                release.install(raw, kind, destination, None)
                receipt = stdout.getvalue().split()[-1]
                self.assertFalse((destination / release.PREFIX[kind]).exists())
                with self.assertRaises(ValueError):
                    release.install(raw, kind, destination, "wrong")
                release.install(raw, kind, destination, receipt)
                with self.assertRaises(ValueError):
                    release.install(raw, kind, destination, receipt)
        self.assertFalse((destination / "meatclutch/playbook").exists())

    def test_fail_closed(self):
        for name in (release.SIGNATURE, release.CHECKS, "catalogue.json", release.FILES["skill"],
                     release.FILES["installer"], release.BOMS["manager"]):
            path = self.bundle / name
            good = path.read_bytes()
            path.write_bytes(b"bad")
            with self.assertRaises(ValueError, msg=name):
                self.verify()
            path.write_bytes(good)
        with self.assertRaises(ValueError):
            release.verify(self.bundle, FAKE, self.pub, "0"*64, rehearsal=True)
        with self.assertRaises(ValueError):
            release.verify(self.bundle, "2"*40, self.pub, self.pin, rehearsal=True)
        with self.assertRaisesRegex(ValueError, "missing release files"):
            release.verify(self.bundle, "2"*40, self.pub, self.pin, self.pub)
        (self.bundle / "extra").touch()
        with self.assertRaises(ValueError):
            self.verify()

    def test_reject_unexpected_members(self):
        data = io.BytesIO((self.bundle / release.FILES["skill"]).read_bytes())
        with zipfile.ZipFile(data, "a") as z:
            z.writestr("../../override", "unused")
        with self.assertRaises(ValueError):
            release.members("skill", data.getvalue())

    def test_attestation_arguments_and_subject(self):
        result = [{"verificationResult":{"statement":{"subject":[
            {"name": self.archive.name, "digest":{"sha256": package.digest(self.archive.read_bytes())}}
        ], "predicate": {"example": True}}}}]
        with patch.object(release, "run", return_value=json.dumps(result).encode()) as run:
            release.attest(self.archive, "evidence", "trusted", FAKE, {"example": True})
            args = run.call_args.args[0]
            for value in (release.REPO, release.WORKFLOW, "refs/heads/main", FAKE, "trusted",
                          "--deny-self-hosted-runners", "https://cyclonedx.org/bom"):
                self.assertIn(value, args)
            with self.assertRaises(ValueError):
                release.attest(self.archive, "evidence", "trusted", FAKE, {"example": False})
            with self.assertRaises(ValueError):
                release.attest(self.bundle / "RELEASE", "evidence", "trusted", FAKE)

    def test_mcp_read_only(self):
        new = self.root / "new.zip"
        variant(self.archive, new)
        server = Server([(p, package.digest(p.read_bytes())) for p in (self.archive, new)])
        server.request("initialize", {"protocolVersion": "2025-11-25"})
        server.request("notifications/initialized", {})
        self.assertEqual(server.history("DOC-01")[-1]["state"], "removed")
        self.assertEqual(server.history("DOC-04")[-1]["state"], "added")
        self.assertIn("New upstream", server.call("compare", {
            "from": "0.1.0", "to": "0.2.0", "id": "SIMP-01"})["diff"])
        self.assertEqual(server.history("ARCH-01")[-1]["state"], "unchanged")
        for method, params in [
            ("tools/call", {"name": "consult", "arguments":{"version":"0.1.0","id":"../other"}}),
            ("tools/call", {"name":"write"}),
            ("resources/read", {"uri":"file:///etc/hosts"}),
            ("resources/read", {"uri":"meatclutch://8.0.0/rules/IO-01"}),
            ("tools/call", {"name":"list_rules","arguments":{"version":"0.1.0","project":"private"}})]:
            reply = server.message(json.dumps(dict(id=1, jsonrpc="2.0", method=method, params=params)).encode())
            self.assertIn("error", reply)
            self.assertNotIn("private", str(reply))
        with self.assertRaises(ValueError):
            Server([(new, "0"*64)])


if __name__ == "__main__":
    unittest.main()
