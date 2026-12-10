import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import rehearse_independent_recovery as drill
import recovery_archive as recovery
import recover_web_releases as web


class IndependentRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir="/var/tmp")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "source" / "20260101T000000.000000Z"
        self.source.mkdir(mode=0o700, parents=True)
        self.work = self.root / "work"
        self.work.mkdir(mode=0o700)
        self.baseline = json.loads(drill.BASELINE.read_text())
        self.contents = {}
        for row in self.baseline["files"]:
            data = ("synthetic " + row["path"]).encode()
            self.contents[row["path"].lstrip("/")] = (data, int(row["mode"], 8))
            row["sha256"] = hashlib.sha256(data).hexdigest()
        self.links = {"etc/systemd/system/external.service": "/usr/lib/systemd/system/example.service"}
        for site, (parent, _, suffix, required) in web.SITES.items():
            release = "a" * 40 if site == "saypix" else "b" * 40 + "-123456-1"
            target = "releases/" + release + suffix
            self.links[parent + "/current"] = target
            for name in required:
                data = (release + "\n").encode() if name == "release-id.txt" else b"public synthetic content"
                self.contents[parent + "/" + target + "/" + name] = (data, 0o644)
        self.contents["etc/letsencrypt/archive/example/privkey1.pem"] = (b"not a real key", 0o600)

    def build(self):
        archive = self.source / "recovery.tar.gz"
        with tarfile.open(archive, "w:gz") as tar:
            for name, (body, mode) in self.contents.items():
                member = tarfile.TarInfo(name)
                member.size, member.mode = len(body), mode
                tar.addfile(member, io.BytesIO(body))
            for name, target in self.links.items():
                member = tarfile.TarInfo(name)
                member.type, member.linkname = tarfile.SYMTYPE, target
                tar.addfile(member)
        manifest = {"schema": 1, "sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
                    "bytes": archive.stat().st_size}
        (self.source / "manifest.json").write_text(json.dumps(manifest))
        (self.source / "packages.tsv").write_text("synthetic package inventory\n")
        (self.source / "systemd-unit-states.txt").write_text("synthetic unit inventory\n")
        for path in self.source.iterdir():
            path.chmod(0o600)

    def test_selective_rehearsal(self):
        self.build()
        result = drill.rehearse(self.source, self.work, self.baseline)
        self.assertEqual(result["reviewed_config_files_matched"], 11)
        self.assertEqual(result["website_payloads"], {"saypix": 3, "zolotoy": 7})
        self.assertTrue(result["nginx_plan_validated"])
        self.assertFalse(result["safe_to_install"])
        self.assertFalse(result["full_host_recovery_verified"])
        self.assertFalse(any("privkey" in str(p) for p in self.work.rglob("*")))
        self.assertFalse(any(p.is_symlink() for p in self.work.rglob("*")))
        with self.assertRaises(recovery.RecoveryError):
            recovery.verify_set(self.source)

    def test_unreviewed_content_refused(self):
        self.contents["etc/nginx/nginx.conf"] = (b"changed", 0o644)
        self.build()
        with self.assertRaises(recovery.RecoveryError):
            drill.rehearse(self.source, self.work, self.baseline)

    def test_unreviewed_mode_refused(self):
        body, _ = self.contents["etc/nginx/nginx.conf"]
        self.contents["etc/nginx/nginx.conf"] = (body, 0o666)
        self.build()
        with self.assertRaises(recovery.RecoveryError):
            drill.rehearse(self.source, self.work, self.baseline)

    def test_missing_inventory_refused(self):
        self.build()
        (self.source / "packages.tsv").unlink()
        with self.assertRaises(OSError):
            drill.rehearse(self.source, self.work, self.baseline)

    def test_unsafe_inventory_refused(self):
        self.build()
        (self.source / "packages.tsv").chmod(0o644)
        with self.assertRaises(recovery.RecoveryError):
            drill.rehearse(self.source, self.work, self.baseline)

    def test_retained_private_stage(self):
        self.build()
        destination = self.work / "retained"
        result = drill.prepare_stage(self.source, destination, self.baseline)
        self.assertTrue(result["private_stage_retained"])
        self.assertFalse(result["safe_to_install"])
        self.assertEqual(json.loads((destination / "review.json").read_text()), result)
        self.assertEqual(len(json.loads((destination / "nginx-plan.json").read_text())["files"]), 4)
        self.assertTrue((destination / "web-payload/saypix/en/index.html").is_file())
        self.assertFalse(any(p.is_symlink() for p in destination.rglob("*")))

    def test_failed_stage_cleans_only_new_directory(self):
        self.contents["etc/nginx/nginx.conf"] = (b"changed", 0o644)
        self.build()
        destination = self.work / "retained"
        with self.assertRaises(recovery.RecoveryError):
            drill.prepare_stage(self.source, destination, self.baseline)
        self.assertFalse(destination.exists())
        marker = self.work / "existing"
        marker.mkdir()
        (marker / "keep").write_text("keep")
        with self.assertRaises(recovery.RecoveryError):
            drill.prepare_stage(self.source, marker, self.baseline)
        self.assertEqual((marker / "keep").read_text(), "keep")

    def test_invalid_identity_refused(self):
        for snapshot, name in (("latest", self.source.name), ("a" * 64, "../escape")):
            with self.assertRaises(recovery.RecoveryError):
                drill.validate_identity(snapshot, name)

    @unittest.skipUnless(shutil.which("restic"), "Restic binary unavailable")
    def test_actual_local_restic_round_trip(self):
        self.build()
        restic = shutil.which("restic")
        home = self.root / "home"
        home.mkdir()
        # Disposable local repository, never S3.
        env = {"PATH": "/usr/bin:/bin", "HOME": str(home),
               "RESTIC_REPOSITORY": str(self.root / "local-restic"),
               "RESTIC_PASSWORD": "synthetic-only-fixture"}
        def run(*args):
            return subprocess.run([restic, "--no-cache", *args], env=env,
                                  capture_output=True, check=True, timeout=60)
        run("init")
        run("backup", str(self.source))
        snapshots = json.loads(run("snapshots", "--json").stdout)
        self.assertEqual(len(snapshots), 1)
        destination = self.root / "retrieved"
        drill.retrieve_four(restic, env, snapshots[0]["id"], self.source.name,
                            destination, prefix=str(self.source.parent), s3=False)
        for name in drill.FILES:
            self.assertEqual((self.source / name).read_bytes(), (destination / name).read_bytes())
        result = drill.rehearse(destination, self.work, self.baseline)
        self.assertEqual(result["reviewed_config_files_matched"], 11)
        self.assertEqual(json.loads(run("snapshots", "--json").stdout), snapshots)


if __name__ == "__main__":
    unittest.main()
