#!/usr/bin/env python3
"""Verify and optionally stage only the two active static website payloads.

No symlinks are created, no system/TLS/SSH files are extracted, no live
installation is authorized. The complete-archive strict verifier is unchanged.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import tarfile

from recovery_archive import (
    CHUNK, MAX_ARCHIVE_BYTES, RecoveryError, read_manifest, verify_set,
    validate_stage_target,
)

SITES = {
    "saypix": (
        "var/www/maxzolotoy",
        r"[0-9a-f]{40}",
        "",
        ("en/index.html", "ru/index.html", "llms.txt"),
    ),
    "zolotoy": (
        "var/www/zolotoy-dev-production",
        r"[0-9a-f]{40}-[1-9][0-9]{0,19}-[1-9][0-9]{0,5}",
        "/site",
        ("index.html", "ru/index.html", "demo/index.html",
         "demo/mockServiceWorker.js", "release-id.txt", "llms.txt", "index.md"),
    ),
}


def private_source(directory: Path) -> None:
    for path, predicate in (
        (directory, stat.S_ISDIR),
        (directory / "manifest.json", stat.S_ISREG),
        (directory / "recovery.tar.gz", stat.S_ISREG),
    ):
        info = path.lstat()
        if (not predicate(info.st_mode) or info.st_uid != os.geteuid()
                or stat.S_IMODE(info.st_mode) & 0o077):
            raise RecoveryError("Recovery input must be private and operator-owned")


def select(records):
    """Treat the exact two pointer strings only as data, never follow a link."""
    by_name = {name: member for member, name in records}
    result = {}
    for site, (parent, pattern, suffix, required) in SITES.items():
        pointer = by_name.get(parent + "/current")
        if pointer is None or not pointer.issym():
            raise RecoveryError("Missing or non-symlink active release pointer")
        target = pointer.linkname
        relative = re.fullmatch(r"releases/(" + pattern + ")" + suffix, target)
        absolute = re.fullmatch(r"/" + re.escape(parent) + r"/releases/(" + pattern + ")" + suffix, target)
        match = relative or absolute
        if not match:
            raise RecoveryError("Unexpected active release pointer format")
        release = match.group(1)
        prefix = parent + "/releases/" + release + suffix + "/"
        selected = {}
        for member, name in records:
            if name == prefix[:-1] and not member.isdir():
                raise RecoveryError("Selected release root is not a directory")
            if not name.startswith(prefix):
                continue
            if member.isdir():
                continue
            if not member.isfile():
                raise RecoveryError("Selected release contains a non-regular payload entry")
            selected[name[len(prefix):]] = member
        if not all(name in selected for name in required):
            raise RecoveryError("Selected release is incomplete")
        result[site] = (release, selected)
    return result


def same_file(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def verify_open_file(handle, manifest):
    info = os.fstat(handle.fileno())
    if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
            or stat.S_IMODE(info.st_mode) & 0o077
            or info.st_size != manifest["bytes"] or info.st_size > MAX_ARCHIVE_BYTES):
        raise RecoveryError("Unexpected recovery archive metadata")
    handle.seek(0)
    digest = hashlib.sha256()
    remaining = info.st_size
    while remaining:
        block = handle.read(min(CHUNK, remaining))
        if not block:
            raise RecoveryError("Archive truncated while reading")
        digest.update(block)
        remaining -= len(block)
    if (handle.read(1) or digest.hexdigest() != manifest["sha256"]
            or same_file(info) != same_file(os.fstat(handle.fileno()))):
        raise RecoveryError("Archive changed or hash mismatch")
    handle.seek(0)
    return same_file(info)


def inspect_or_stage(directory: Path, destination: Path | None = None):
    private_source(directory)
    manifest = read_manifest(directory)
    records, _ = verify_set(directory, metadata_only=True)
    if read_manifest(directory)["sha256"] != manifest["sha256"]:
        raise RecoveryError("Manifest changed during inspection")
    selected = select(records)
    target = validate_stage_target(destination) if destination is not None else None
    created = False
    old_umask = os.umask(0o077)
    try:
        # The same open inode is verified before and after the content reads.
        # Metadata-only evidence cannot enable the existing full-tree stager.
        fd = os.open(directory / "recovery.tar.gz", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as handle:
            before = verify_open_file(handle, manifest)
            with tarfile.open(fileobj=handle, mode="r:gz") as source:
                release, frontend = selected["zolotoy"]
                member = frontend["release-id.txt"]
                if member.size > 128:
                    raise RecoveryError("Invalid frontend release identity length")
                with source.extractfile(member) as original:
                    if original.read(129).decode("ascii").strip() != release:
                        raise RecoveryError("Frontend release identity mismatch")
                if target is not None:
                    target.mkdir(mode=0o700)
                    created = True
                    for site, (_, members) in selected.items():
                        root = target / site
                        root.mkdir(mode=0o700)
                        for relative, member in sorted(members.items()):
                            out = root.joinpath(*PurePosixPath(relative).parts)
                            out.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                            with source.extractfile(member) as original, out.open("xb") as saved:
                                shutil.copyfileobj(original, saved, CHUNK)
                            out.chmod(0o600)
                            if out.stat().st_size != member.size:
                                raise RecoveryError("Staged payload length mismatch")
            after = verify_open_file(handle, manifest)
            if before != after:
                raise RecoveryError("Recovery archive changed while reading")
        return {
            "schema": 1,
            "mode": "website-payload-only",
            "manifest_sha256_and_size": "pass",
            "site_payload_verified": True,
            "private_stage_created": created,
            "whole_archive_safe_to_stage": False,
            "safe_to_install": False,
            "symlinks_created": 0,
            "sites": {
                site: {
                    "release_id": release,
                    "regular_files": len(members),
                    "bytes": sum(member.size for member in members.values()),
                }
                for site, (release, members) in selected.items()
            },
        }
    except BaseException:
        if created and target.is_dir() and not target.is_symlink():
            shutil.rmtree(target)
        raise
    finally:
        os.umask(old_umask)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recovery_set", type=Path)
    parser.add_argument("--stage-dir", type=Path)
    parser.add_argument("--acknowledge-sensitive-data", action="store_true")
    args = parser.parse_args()
    try:
        if bool(args.stage_dir) != args.acknowledge_sensitive_data:
            raise RecoveryError("Private staging requires explicit acknowledgement")
        print(json.dumps(inspect_or_stage(args.recovery_set, args.stage_dir), indent=2))
        return 0
    except (RecoveryError, OSError, ValueError, tarfile.TarError, EOFError) as error:
        print(f"Website payload recovery FAILED ({type(error).__name__})", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
