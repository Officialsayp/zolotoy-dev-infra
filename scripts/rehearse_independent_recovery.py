#!/usr/bin/env python3
"""Independent, read-only Mac recovery drill. No live installation or S3 writes."""
from __future__ import annotations

import argparse
import getpass
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import warnings

import check_web_vps_drift as drift
import recover_web_releases as web
import recovery_archive as recovery
import restore_nginx

FILES = {"manifest.json": 1024 * 1024, "recovery.tar.gz": recovery.MAX_ARCHIVE_BYTES,
         "packages.tsv": 4 * 1024 * 1024, "systemd-unit-states.txt": 4 * 1024 * 1024}
NGINX = {"etc/nginx/nginx.conf", "etc/nginx/zolotoy-routes.conf",
         "etc/nginx/zolotoy-routes.js", "etc/nginx/default-reject.conf"}
BASELINE = Path(__file__).resolve().parents[1] / "inventory/web-vps-drift.json"


def validate_identity(snapshot, set_name):
    if not re.fullmatch(r"[a-f0-9]{64}", snapshot):
        raise recovery.RecoveryError("Full snapshot ID required")
    if not re.fullmatch(r"[0-9]{8}T[0-9]{6}[.][0-9]{6}Z", set_name):
        raise recovery.RecoveryError("Invalid Recovery Set identity")


def retrieve_four(restic, env, snapshot, set_name, destination,
                  *, prefix="/var/backups/site-recovery", s3=True):
    """Fixed read-only operations; prefix/s3 override is for local fixtures."""
    validate_identity(snapshot, set_name)
    destination.mkdir(mode=0o700)
    for name, limit in FILES.items():
        path = destination / name
        command = [restic, "--no-lock", "--no-cache"]
        if s3:
            command += ["-o", "s3.bucket-lookup=dns", "-o", "s3.region=ru-1"]
        command += ["dump", snapshot, f"{prefix}/{set_name}/{name}"]

        def limit_output():
            resource.setrlimit(resource.RLIMIT_FSIZE, (limit, limit))

        with path.open("xb") as out:
            path.chmod(0o600)
            result = subprocess.run(command, env=env, stdin=subprocess.DEVNULL,
                                    stdout=out, stderr=subprocess.DEVNULL,
                                    timeout=120, preexec_fn=limit_output)
        if result.returncode or not 0 < path.stat().st_size <= limit:
            raise recovery.RecoveryError("Restic retrieval failed")


def verify_four(directory):
    web.private_source(directory)
    for name, limit in FILES.items():
        info = (directory / name).lstat()
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
                or stat.S_IMODE(info.st_mode) & 0o077
                or not 0 < info.st_size <= limit):
            raise recovery.RecoveryError("Unsafe Recovery Set file metadata")
    manifest = recovery.read_manifest(directory)
    records, counts = recovery.verify_set(directory, metadata_only=True)
    expanded = 0
    with gzip.open(directory / "recovery.tar.gz", "rb") as stream:
        while block := stream.read(recovery.CHUNK):
            expanded += len(block)
            if expanded > recovery.MAX_EXPANDED_BYTES + 64 * 1024 * 1024:
                raise recovery.RecoveryError("Gzip expansion exceeds limit")
    return manifest, records, counts


def stage_reviewed_configs(directory, stage, manifest, records, baseline):
    rows = drift.validate(baseline)
    by_name = {name: member for member, name in records}
    selected = []
    for row in rows:
        rel = row["path"].lstrip("/")
        member = by_name.get(rel)
        if (member is None or not member.isfile() or member.size > 1024 * 1024
                or (member.uid, member.gid) != (row["uid"], row["gid"])
                or f"{member.mode & 0o7777:04o}" != row["mode"]):
            raise recovery.RecoveryError("Reviewed file missing or metadata differs")
        selected.append((row, rel, member))
    stage.mkdir(mode=0o700)
    fd = os.open(directory / "recovery.tar.gz", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as handle:
        before = web.verify_open_file(handle, manifest)
        with tarfile.open(fileobj=handle, mode="r:gz") as source:
            for row, rel, member in selected:
                with source.extractfile(member) as stream:
                    data = stream.read(1024 * 1024 + 1)
                if len(data) != member.size or hashlib.sha256(data).hexdigest() != row["sha256"]:
                    raise recovery.RecoveryError("Archived file differs from reviewed baseline")
                path = stage / rel
                parent = stage
                for part in Path(rel).parts[:-1]:
                    parent /= part
                    parent.mkdir(mode=0o700, exist_ok=True)
                    info = parent.lstat()
                    if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid()
                            or stat.S_IMODE(info.st_mode) != 0o700):
                        raise recovery.RecoveryError("Unsafe configuration stage directory")
                with path.open("xb") as out:
                    out.write(data)
                path.chmod(0o600)
        if web.verify_open_file(handle, manifest) != before:
            raise recovery.RecoveryError("Archive changed during staging")
    plan = {"schema": 1, "files": [
        {"path": rel, "sha256": row["sha256"]} for row, rel, _ in selected if rel in NGINX
    ]}
    if {r["path"] for r in plan["files"]} != NGINX:
        raise recovery.RecoveryError("Incomplete reviewed Nginx selection")
    path = stage.parent / "nginx-plan.json"
    with path.open("x", encoding="utf-8") as out:
        json.dump(plan, out)
    path.chmod(0o600)
    restore_nginx.load_plan(stage, path)
    return len(selected)


def rehearse(directory, work, baseline):
    manifest, records, counts = verify_four(directory)
    report = web.inspect_or_stage(directory, work / "web-payload")
    matched = stage_reviewed_configs(directory, work / "reviewed-config",
                                     manifest, records, baseline)
    for root in (work / "web-payload", work / "reviewed-config"):
        for p in root.rglob("*"):
            if p.is_symlink() or stat.S_IMODE(p.stat().st_mode) != (0o700 if p.is_dir() else 0o600):
                raise recovery.RecoveryError("Unsafe staged file metadata")
    return {"schema": 1, "four_recovery_files": True, "archive_sha256_size_gzip": "pass",
            "archive_entries": counts["entries"], "archived_symlinks": counts["symlinks"],
            "website_payloads": {name: row["regular_files"] for name, row in report["sites"].items()},
            "release_ids": {name: row["release_id"] for name, row in report["sites"].items()},
            "reviewed_config_files_matched": matched, "nginx_plan_validated": True,
            "symlinks_created": 0, "safe_to_install": False,
            "full_host_recovery_verified": False}


def prepare_stage(directory, destination, baseline):
    """Retain a reviewed private stage; never apply to a live path."""
    target = recovery.validate_stage_target(destination)
    parent = target.parent
    info = parent.lstat()
    if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid()
            or stat.S_IMODE(info.st_mode) != 0o700
            or parent.resolve() != parent):
        raise recovery.RecoveryError("Use an existing private canonical staging parent")
    if target == directory or directory in target.parents or target in directory.parents:
        raise recovery.RecoveryError("Source and destination must be separate")
    created = False
    old_umask = os.umask(0o077)
    try:
        target.mkdir(mode=0o700)
        created = True
        report = rehearse(directory, target, baseline)
        report["private_stage_retained"] = True
        with (target / "review.json").open("x", encoding="utf-8") as out:
            json.dump(report, out, indent=2)
        (target / "review.json").chmod(0o600)
        return report
    except BaseException:
        if created and target.is_dir() and not target.is_symlink():
            shutil.rmtree(target)
        raise
    finally:
        os.umask(old_umask)


def mac_preflight():
    if sys.platform != "darwin" or os.geteuid() == 0 or not sys.stdin.isatty():
        raise recovery.RecoveryError("Use the owner's unprivileged local Mac Terminal")
    if os.environ.get("SSH_CONNECTION") or os.environ.get("SSH_TTY"):
        raise recovery.RecoveryError("Remote terminal refused")
    p = subprocess.run(["/usr/bin/fdesetup", "status"], capture_output=True,
                       text=True, timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
    if p.returncode or "FileVault is On." not in p.stdout.splitlines():
        raise recovery.RecoveryError("FileVault must be enabled")
    if Path("/var/tmp").stat().st_dev != Path.home().stat().st_dev:
        raise recovery.RecoveryError("Temporary location is not on the home filesystem")
    restic = shutil.which("restic")
    if not restic:
        raise recovery.RecoveryError("Restic is not installed")
    return str(Path(restic).resolve(strict=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot")
    parser.add_argument("--recovery-set")
    parser.add_argument("--from-recovery-set", type=Path)
    parser.add_argument("--stage-dir", type=Path)
    parser.add_argument("--acknowledge-sensitive-data", action="store_true", required=True)
    args = parser.parse_args()
    old_umask = os.umask(0o077)
    try:
        baseline = json.loads(BASELINE.read_text())
        drift.validate(baseline)
        if args.from_recovery_set is not None:
            if args.snapshot or args.recovery_set or args.stage_dir is None:
                raise recovery.RecoveryError("Choose only the offline staging mode")
            # Do not claim encrypted storage from Linux filesystem metadata.
            # The operator explicitly acknowledges the sensitive-data boundary.
            print(json.dumps(prepare_stage(args.from_recovery_set.resolve(strict=True),
                                           args.stage_dir, baseline), indent=2))
            return 0
        if args.stage_dir is not None or not args.snapshot or not args.recovery_set:
            raise recovery.RecoveryError("Choose an exact Mac snapshot/set or offline staging")
        validate_identity(args.snapshot, args.recovery_set)
        restic = mac_preflight()
        with tempfile.TemporaryDirectory(prefix="independent-recovery-", dir="/var/tmp") as tmp:
            work = Path(tmp)
            env = {"PATH": "/usr/bin:/bin", "HOME": str(work), "AWS_DEFAULT_REGION": "ru-1"}
            try:
                for key, prompt in (
                    ("RESTIC_REPOSITORY", "Exact saved S3 repository URL (hidden): "),
                    ("AWS_ACCESS_KEY_ID", "S3 access key ID (hidden): "),
                    ("AWS_SECRET_ACCESS_KEY", "S3 secret access key (hidden): "),
                    ("RESTIC_PASSWORD", "Saved Restic password (hidden): "),
                ):
                    with warnings.catch_warnings():
                        warnings.simplefilter("error", getpass.GetPassWarning)
                        env[key] = getpass.getpass(prompt)
                    if not env[key]:
                        raise recovery.RecoveryError("Missing recovery credential")
                if not env["RESTIC_REPOSITORY"].startswith("s3:https://"):
                    raise recovery.RecoveryError("Expected HTTPS S3 repository")
                directory = work / "recovery"
                retrieve_four(restic, env, args.snapshot, args.recovery_set, directory)
            finally:
                env.clear()
            result = rehearse(directory, work, baseline)
        result["temporary_files_removed"] = not work.exists()
        result["operator_local_mac_retrieval"] = True
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, ValueError, recovery.RecoveryError, restore_nginx.RestoreError,
            subprocess.SubprocessError, tarfile.TarError, EOFError, getpass.GetPassWarning):
        print("Independent recovery rehearsal FAILED; details withheld to protect private data",
              file=sys.stderr)
        return 1
    finally:
        os.umask(old_umask)


if __name__ == "__main__":
    raise SystemExit(main())
