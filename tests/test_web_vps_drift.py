import hashlib
import json
import os
from pathlib import Path
import runpy
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
MODULE = runpy.run_path(str(ROOT / "scripts/check_web_vps_drift.py"))
MANIFEST = json.loads((ROOT / "inventory/web-vps-drift.json").read_text())


class DriftTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.row = dict(MANIFEST["files"][0])
        self.path = self.root / self.row["path"].lstrip("/")
        self.path.parent.mkdir(parents=True)
        self.path.write_bytes(b"fixture")
        self.path.chmod(0o644)
        self.row.update(sha256=hashlib.sha256(b"fixture").hexdigest(),
                        uid=os.getuid(), gid=os.getgid(), mode="0644")

    def test_exact_match(self):
        self.assertEqual(MODULE["inspect"](self.root, self.row), [])

    def test_content_and_mode(self):
        self.path.write_bytes(b"other")
        self.path.chmod(0o600)
        self.assertEqual(MODULE["inspect"](self.root, self.row), ["content", "mode"])

    def test_owner(self):
        self.row["uid"] += 1
        self.assertEqual(MODULE["inspect"](self.root, self.row), ["owner"])

    def test_symlink_refused(self):
        self.path.unlink()
        self.path.symlink_to("/etc/passwd")
        with self.assertRaises(OSError):
            MODULE["inspect"](self.root, self.row)

    def test_directory_symlink_refused(self):
        self.path.unlink()
        self.path.parent.rmdir()
        self.path.parent.symlink_to("/etc")
        with self.assertRaises(OSError):
            MODULE["inspect"](self.root, self.row)

    def test_manifest_validation(self):
        self.assertEqual(len(MODULE["validate"](MANIFEST)), 11)
        bad = json.loads(json.dumps(MANIFEST))
        bad["files"][0]["path"] = "/etc/shadow"
        with self.assertRaises(ValueError):
            MODULE["validate"](bad)

    def test_missing_fail_closed(self):
        report = MODULE["evaluate"](MANIFEST, self.root)
        self.assertFalse(report["healthy"])
        self.assertEqual(len(report["files"]), 11)
        self.assertNotIn("fixture", json.dumps(report))


if __name__ == "__main__":
    unittest.main()
