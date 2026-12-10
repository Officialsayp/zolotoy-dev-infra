import hashlib
import io
import json
from pathlib import Path
import stat
import sys
import tarfile
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import recovery_archive as recovery
import recover_web_releases as web

SAY = "a" * 40
ZD = "b" * 40 + "-123456-1"
SAY_ROOT = "var/www/maxzolotoy/releases/" + SAY + "/"
ZD_ROOT = "var/www/zolotoy-dev-production/releases/" + ZD + "/site/"
POINTER = "var/www/maxzolotoy/current"
FRONTEND = "var/www/zolotoy-dev-production/current"


class WebPayloadTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "set"
        self.source.mkdir(mode=0o700)
        self.dest = self.root / "stage"
        self.files = {
            **{SAY_ROOT + p: b"saypix fixture" for p in web.SITES["saypix"][3]},
            **{ZD_ROOT + p: b"frontend fixture" for p in web.SITES["zolotoy"][3]},
            ZD_ROOT + "release-id.txt": (ZD + "\n").encode(),
            ZD_ROOT + "assets/bundle.js": b"public js",
            "etc/letsencrypt/archive/example/private.pem": b"not a real key",
            "var/www/maxzolotoy/releases/" + "c" * 40 + "/en/index.html": b"old",
        }
        self.links = {
            POINTER: "/" + SAY_ROOT.rstrip("/"),
            FRONTEND: "releases/" + ZD + "/site",
            "etc/systemd/system/example.service": "/usr/lib/systemd/system/example.service",
        }

    def build(self):
        archive = self.source / "recovery.tar.gz"
        with tarfile.open(archive, "w:gz") as target:
            for name, body in self.files.items():
                member = tarfile.TarInfo(name)
                member.size = len(body)
                target.addfile(member, io.BytesIO(body))
            for name, link in self.links.items():
                member = tarfile.TarInfo(name)
                member.type = tarfile.SYMTYPE
                member.linkname = link
                target.addfile(member)
        manifest = self.source / "manifest.json"
        manifest.write_text(json.dumps({
            "schema": 1, "bytes": archive.stat().st_size,
            "sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
        }))
        manifest.chmod(0o600)
        archive.chmod(0o600)

    def test_inventory_leaves_full_strict_guard_intact(self):
        self.build()
        with self.assertRaises(recovery.RecoveryError):
            recovery.verify_set(self.source)
        result = web.inspect_or_stage(self.source)
        self.assertTrue(result["site_payload_verified"])
        self.assertFalse(result["whole_archive_safe_to_stage"])
        self.assertFalse(result["safe_to_install"])
        self.assertEqual(result["sites"]["saypix"]["release_id"], SAY)
        self.assertEqual(result["sites"]["zolotoy"]["release_id"], ZD)
        self.assertFalse(self.dest.exists())

    def test_stage_only_selected_public_payloads(self):
        self.build()
        result = web.inspect_or_stage(self.source, self.dest)
        self.assertTrue(result["private_stage_created"])
        self.assertEqual(result["symlinks_created"], 0)
        expected = {
            "saypix/" + k.removeprefix(SAY_ROOT): v
            for k, v in self.files.items() if k.startswith(SAY_ROOT)
        }
        expected.update({
            "zolotoy/" + k.removeprefix(ZD_ROOT): v
            for k, v in self.files.items() if k.startswith(ZD_ROOT)
        })
        actual = {}
        for p in self.dest.rglob("*"):
            self.assertFalse(p.is_symlink())
            self.assertEqual(stat.S_IMODE(p.stat().st_mode), 0o700 if p.is_dir() else 0o600)
            if p.is_file():
                actual[str(p.relative_to(self.dest))] = p.read_bytes()
        self.assertEqual(actual, expected)
        self.assertEqual(stat.S_IMODE(self.dest.stat().st_mode), 0o700)

    def test_malformed_pointer_refused(self):
        for target in ("../../etc", "/var/www/other/releases/" + SAY,
                       "/var/www/maxzolotoy/releases/" + SAY + "/../other"):
            with self.subTest(target=target):
                self.links[POINTER] = target
                self.build()
                with self.assertRaises(recovery.RecoveryError):
                    web.inspect_or_stage(self.source, self.dest)
                self.assertFalse(self.dest.exists())

    def test_nested_payload_link_refused(self):
        self.links[SAY_ROOT + "asset.js"] = "/etc/passwd"
        self.build()
        with self.assertRaises(recovery.RecoveryError):
            web.inspect_or_stage(self.source, self.dest)

    def test_incomplete_release_refused(self):
        del self.files[ZD_ROOT + "demo/mockServiceWorker.js"]
        self.build()
        with self.assertRaises(recovery.RecoveryError):
            web.inspect_or_stage(self.source, self.dest)

    def test_mismatched_release_identity_refused(self):
        self.files[ZD_ROOT + "release-id.txt"] = b"wrong release"
        self.build()
        with self.assertRaises(recovery.RecoveryError):
            web.inspect_or_stage(self.source, self.dest)
        self.assertFalse(self.dest.exists())

    def test_unsafe_member_outside_selection_still_refused(self):
        self.files["../escape"] = b"not safe"
        self.build()
        with self.assertRaises(recovery.RecoveryError):
            web.inspect_or_stage(self.source)

    def test_wrong_digest_refused(self):
        self.build()
        with (self.source / "recovery.tar.gz").open("ab") as f:
            f.write(b"alteration")
        with self.assertRaises(recovery.RecoveryError):
            web.inspect_or_stage(self.source)

    def test_nonprivate_input_refused(self):
        self.build()
        (self.source / "recovery.tar.gz").chmod(0o644)
        with self.assertRaises(recovery.RecoveryError):
            web.inspect_or_stage(self.source)

    def test_existing_stage_never_deleted(self):
        self.build()
        self.dest.mkdir()
        (self.dest / "keep").write_text("existing")
        with self.assertRaises(recovery.RecoveryError):
            web.inspect_or_stage(self.source, self.dest)
        self.assertEqual((self.dest / "keep").read_text(), "existing")


if __name__ == "__main__":
    unittest.main()
