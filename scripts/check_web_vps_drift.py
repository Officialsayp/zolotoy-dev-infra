#!/usr/bin/env python3
"""Read-only integrity check for a reviewed, fixed set of non-secret VPS files."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat

ALLOWED = frozenset([
  "/etc/nginx/nginx.conf",
  "/etc/nginx/zolotoy-routes.conf",
  "/etc/nginx/zolotoy-routes.js",
  "/etc/nginx/default-reject.conf",
  "/etc/ssh/sshd_config.d/00-maxzolotoy-hardening.conf",
  "/usr/local/sbin/maxzolotoy-recovery-health",
  "/usr/local/sbin/maxzolotoy-recovery-heartbeat-check",
  "/etc/systemd/system/maxzolotoy-recovery-health.service",
  "/etc/systemd/system/maxzolotoy-recovery-health.timer",
  "/etc/systemd/system/maxzolotoy-recovery-health.service.d/10-hetrixtools-heartbeat.conf",
  "/etc/systemd/system/maxzolotoy-recovery-heartbeat.service"
])
MAX_BYTES = 1024 * 1024


def validate(manifest):
    if not isinstance(manifest, dict) or manifest.get("schema") != 1:
        raise ValueError("invalid manifest schema")
    rows = manifest.get("files")
    if not isinstance(rows, list) or len(rows) != len(ALLOWED):
        raise ValueError("incomplete manifest")
    paths = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"path", "sha256", "uid", "gid", "mode"}:
            raise ValueError("invalid manifest row")
        path = row["path"]
        if not isinstance(path, str) or path not in ALLOWED or path in paths:
            raise ValueError("unexpected or repeated path")
        paths.add(path)
        if not isinstance(row["sha256"], str) or not re.fullmatch(r"[a-f0-9]{64}", row["sha256"]):
            raise ValueError("invalid SHA-256")
        if type(row["uid"]) is not int or type(row["gid"]) is not int or row["uid"] != 0 or row["gid"] != 0:
            raise ValueError("invalid owner")
        if row["mode"] not in ("0644", "0755"):
            raise ValueError("invalid mode")
    return rows


def inspect(root, row):
    """Use directory-relative, no-follow opens; never output contents."""
    parts = Path(row["path"]).parts[1:]
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    directory = os.open(root, flags)
    try:
        for part in parts[:-1]:
            child = os.open(part, flags, dir_fd=directory)
            os.close(directory)
            directory = child
        fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        try:
            before = os.fstat(fd)
            if not stat.S_ISREG(before.st_mode) or before.st_size > MAX_BYTES:
                return ["not_small_regular_file"]
            digest = hashlib.sha256()
            remaining = MAX_BYTES + 1
            while remaining:
                chunk = os.read(fd, min(65536, remaining))
                if not chunk:
                    break
                remaining -= len(chunk)
                digest.update(chunk)
            after = os.fstat(fd)
            if not remaining or (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
                    after.st_size, after.st_mtime_ns, after.st_ctime_ns):
                return ["changed_during_read"]
            reasons = []
            if digest.hexdigest() != row["sha256"]:
                reasons.append("content")
            if (before.st_uid, before.st_gid) != (row["uid"], row["gid"]):
                reasons.append("owner")
            if f"{stat.S_IMODE(before.st_mode):04o}" != row["mode"]:
                reasons.append("mode")
            return reasons
        finally:
            os.close(fd)
    finally:
        os.close(directory)


def evaluate(manifest, root):
    rows = validate(manifest)
    results = []
    for row in rows:
        try:
            reasons = inspect(root, row)
        except OSError:
            reasons = ["missing_unreadable_or_unsafe_path"]
        results.append({"path": row["path"], "match": not reasons, "reasons": reasons})
    return {"schema": 1, "healthy": all(x["match"] for x in results), "files": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path(__file__).resolve().parents[1] / "inventory/web-vps-drift.json")
    parser.add_argument("--root", type=Path, default=Path("/"), help="Use a privately staged root for offline comparison")
    args = parser.parse_args()
    try:
        report = evaluate(json.loads(args.manifest.read_text()), args.root)
    except (OSError, ValueError, TypeError):
        print(json.dumps({"schema": 1, "healthy": False, "error": "invalid_manifest"}))
        return 2
    print(json.dumps(report, indent=2))
    return 0 if report["healthy"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
