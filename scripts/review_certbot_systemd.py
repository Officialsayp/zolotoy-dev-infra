#!/usr/bin/env python3
"""Read-only TLS/systemd recovery inventory from an already verified Recovery Set.

Does not print file contents, private keys, renewal parameters or ExecStart values.
Does not extract, install, enable, reload, contact ACME or change any services.
"""
from __future__ import annotations

import argparse
import json
import re
import shlex
import subprocess
import sys
import tarfile
from pathlib import Path
from typing import Any

from recovery_archive import RecoveryError, verify_set

CERT_NAMES = (
    "maxzolotoy.com",
    "www.maxzolotoy.com",
    "origin.maxzolotoy.com",
    "zolotoy.dev",
    "origin.zolotoy.dev",
)
RETIRED_CERT_NAME = "origin.zolotoy.dev"
PRODUCTION_CERT_NAMES = tuple(name for name in CERT_NAMES if name != RETIRED_CERT_NAME)
HOOK = "etc/letsencrypt/renewal-hooks/deploy/20-nginx-reload"
# Observed by the operator from a SHA-256-verified recovery archive:
# - Restic-check service has exactly one ExecStart
# - it directly names an archived executable under /usr/local/sbin
# - its basename is maxzolotoy-restic-check
# - its archived copy is root-owned and executable
# - live and archived service files match byte-for-byte
# This only establishes binary identity, not wrapper behavior or runtime success.
BACKUP_SERVICES = {
    "maxzolotoy-offsite-backup": "usr/local/sbin/maxzolotoy-offsite-backup",
    "maxzolotoy-restic-check": "usr/local/sbin/maxzolotoy-restic-check",
}
CONFIG_LIMIT = 128 * 1024


def limited_text(archive: tarfile.TarFile, item: tarfile.TarInfo) -> str | None:
    """Read selected config files only; never echo bytes or exception details."""
    if not item.isfile() or item.size < 0 or item.size > CONFIG_LIMIT:
        return None
    source = archive.extractfile(item)
    if source is None:
        return None
    with source:
        data = source.read(CONFIG_LIMIT + 1)
    if len(data) > CONFIG_LIMIT or b"\x00" in data:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def section_values(text: str, section: str, allowed_keys: tuple[str, ...]) -> dict[str, str]:
    """Parse only allowlisted INI scalars and ignore all other (possibly secret) keys."""
    current = ""
    result: dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("#") or line.startswith(";"):
            continue
        match = re.fullmatch(r"\[([^\]]+)\]", line)
        if match:
            current = match.group(1).strip()
            continue
        if current != section or "=" not in line:
            continue
        key, value = (v.strip() for v in line.split("=", 1))
        if key in allowed_keys:
            if key in result and result[key] != value:
                return {}
            result[key] = value
    return result


def inspect_webroot(text: str | None, domain: str) -> tuple[str, bool]:
    """Inspect Certbot's stored webroot without exposing its raw paths.

    Certbot uses either webroot_path (sometimes a comma-terminated
    ConfigObj list) or a domain-specific [[webroot_map]] under [renewalparams].
    A domain-specific map entry takes precedence over the generic path.
    Conflicting duplicate values never pass.
    """
    if text is None:
        return "missing", False
    top_section = ""
    nested_section = None
    plain_paths: list[str] = []
    mapped_paths: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith(("#", ";")):
            continue
        top = re.fullmatch(r"\[([^\[\]]+)\]", line)
        if top:
            top_section = top.group(1).strip()
            nested_section = None
            continue
        nested = re.fullmatch(r"\[\[([^\[\]]+)\]\]", line)
        if nested:
            nested_section = nested.group(1).strip()
            continue
        if top_section != "renewalparams" or "=" not in line:
            continue
        key, value = (part.strip() for part in line.split("=", 1))
        if nested_section == "webroot_map" and key == domain:
            mapped_paths.append(value)
        elif nested_section is None and key == "webroot_path":
            plain_paths.append(value)

    def exact(values: list[str]) -> bool:
        if len(values) != 1:
            return False
        # Certbot/ConfigObj often serializes one webroot path as
        # '/var/lib/letsencrypt,'; do not accept a list with two paths.
        return values[0].rstrip(",").strip() == "/var/lib/letsencrypt"

    if mapped_paths:
        return "webroot_map", exact(mapped_paths)
    if plain_paths:
        return "webroot_path", exact(plain_paths)
    return "missing", False


def owner_and_mode(member: tarfile.TarInfo) -> bool:
    return member.uid == 0 and member.gid == 0 and (member.mode & 0o022) == 0


def execstart_binary_matches(value: str | None, script_path: str) -> tuple[bool, bool]:
    """Match a literal absolute executable (not a command substring).

    The second flag indicates whether additional argv tokens require a separate
    human review. Never print or execute arguments.
    """
    if not value:
        return False, False
    try:
        args = shlex.split(value)
    except ValueError:
        return False, False
    if not args:
        return False, False
    executable = args[0].lstrip("-+!@:")
    return executable == "/" + script_path, len(args) > 1


def static_hook_checks(text: str | None) -> dict[str, bool]:
    if text is None:
        return {
            "posix_syntax_pass": False,
            "nginx_active_guard": False,
            "nginx_config_check": False,
            "nginx_reload_command": False,
            "strict_failure_handling": False,
            "only_expected_hook_commands": False,
        }
    try:
        check = subprocess.run(
            ["/bin/sh", "-n"],
            input=text.encode("utf-8"),
            capture_output=True,
            timeout=5,
            check=False,
        )
        syntactically_valid = check.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        syntactically_valid = False
    expected_commands = (
        "#!/bin/sh",
        "set -eu",
        "if systemctl is-active --quiet nginx; then",
        "/usr/sbin/nginx -t",
        "/usr/bin/systemctl reload nginx",
        "fi",
    )
    actual_commands = tuple(line.strip() for line in text.splitlines() if line.strip())
    return {
        "posix_syntax_pass": syntactically_valid and text.startswith("#!/bin/sh\n"),
        "strict_failure_handling": "set -eu" in actual_commands,
        # Prevent a syntactically valid but modified hook from falsely passing.
        "only_expected_hook_commands": actual_commands == expected_commands,
        "nginx_active_guard": bool(
            re.search(r"(?m)^\s*if\s+systemctl\s+is-active\s+--quiet\s+nginx\s*;\s*then\s*$", text)
        ),
        "nginx_config_check": bool(
            re.search(r"(?m)^\s*/usr/sbin/nginx\s+-t\s*$", text)
        ),
        "nginx_reload_command": bool(
            re.search(r"(?m)^\s*/usr/bin/systemctl\s+reload\s+nginx\s*$", text)
        ),
    }


def review(recovery_set: Path, *, production_only: bool = False) -> dict[str, Any]:
    # This independently checks archive SHA256 and rejects unsafe archive members
    # before reading any selected metadata or config.
    # Read-only: absolute/dangling links are audited as metadata only.
    # Do not use these records for extraction. The strict staging guard remains.
    records, _ = verify_set(recovery_set, metadata_only=True)
    members = {name: member for member, name in records}
    retired_prefixes = (f"etc/letsencrypt/live/{RETIRED_CERT_NAME}", f"etc/letsencrypt/archive/{RETIRED_CERT_NAME}")
    retired_present = any(
        name == f"etc/letsencrypt/renewal/{RETIRED_CERT_NAME}.conf"
        or any(name == prefix or name.startswith(prefix + "/") for prefix in retired_prefixes)
        for name in members
    )
    result: dict[str, Any] = {
        "schema": 1,
        "mode": "offline-read-only",
        "certificate_scope": "production-only" if production_only else "historical-five-host",
        "retired_staging_lineage_present": retired_present,
        "recovery_archive_hash_and_structure": "pass-metadata-only",
        "symlink_targets_extraction_safe": False,
        "certbot": {"renewal_profiles": [], "deploy_hook": {}, "certificate_paths": []},
        "systemd": {"backup_units": [], "package_units": "reinstall-and-verify-on-new-host"},
        "unverified": [
            "absolute-and-external-archived-symlink-targets",
            "original-vps-loss-independent-restic-credentials",
            "actual-unattended-acme-renewal",
            "restored-private-key-trust-and-permissions",
            "systemd-unit-install-enable-and-runtime",
            "live-dns-https-and-deployment",
        ],
    }
    with tarfile.open(recovery_set / "recovery.tar.gz", "r:gz") as archive:
        profiles: list[dict[str, Any]] = []
        cert_paths: list[dict[str, Any]] = []
        for name in PRODUCTION_CERT_NAMES if production_only else CERT_NAMES:
            conf = members.get(f"etc/letsencrypt/renewal/{name}.conf")
            config_text = (
                limited_text(archive, conf) if conf and conf.isfile() else None
            )
            options = (
                section_values(config_text, "renewalparams", ("authenticator",))
                if config_text is not None else {}
            )
            webroot_source, expected_webroot = inspect_webroot(config_text, name)
            profiles.append({
                "name": name,
                "present": bool(conf and conf.isfile()),
                "webroot_authenticator": options.get("authenticator") == "webroot",
                "webroot_source": webroot_source,
                "expected_webroot": expected_webroot,
            })
            fullchain = members.get(f"etc/letsencrypt/live/{name}/fullchain.pem")
            privkey = members.get(f"etc/letsencrypt/live/{name}/privkey.pem")
            cert_paths.append({
                "name": name,
                "live_fullchain_present": bool(fullchain and (fullchain.isfile() or fullchain.issym())),
                "live_privkey_present": bool(privkey and (privkey.isfile() or privkey.issym())),
            })
        result["certbot"]["renewal_profiles"] = profiles
        result["certbot"]["certificate_paths"] = cert_paths

        hook = members.get(HOOK)
        script = limited_text(archive, hook) if hook and hook.isfile() else None
        result["certbot"]["deploy_hook"] = {
            "present": bool(hook and hook.isfile()),
            "root_owned_and_not_group_world_writable": bool(hook and hook.isfile() and owner_and_mode(hook)),
            "archived_executable_bit": bool(hook and hook.isfile() and hook.mode & 0o111),
            **static_hook_checks(script),
        }

        units = []
        for unit, script_path in BACKUP_SERVICES.items():
            service_name = f"etc/systemd/system/{unit}.service"
            timer_name = f"etc/systemd/system/{unit}.timer"
            service = members.get(service_name)
            timer = members.get(timer_name)
            executable = members.get(script_path) if script_path else None
            service_text = limited_text(archive, service) if service and service.isfile() else None
            timer_text = limited_text(archive, timer) if timer and timer.isfile() else None
            svc_settings = section_values(service_text, "Service", ("ExecStart",)) if service_text is not None else {}
            timer_settings = section_values(
                timer_text, "Timer", ("OnCalendar", "OnBootSec", "OnUnitActiveSec")
            ) if timer_text is not None else {}
            expected_binary, extra_args = (
                execstart_binary_matches(svc_settings.get("ExecStart"), script_path)
                if script_path else (False, False)
            )
            units.append({
                "unit": unit,
                "service_regular_file": bool(service and service.isfile()),
                "timer_regular_file": bool(timer and timer.isfile()),
                "service_safe_owner_mode": bool(service and service.isfile() and owner_and_mode(service)),
                "timer_safe_owner_mode": bool(timer and timer.isfile() and owner_and_mode(timer)),
                "execstart_present": bool(svc_settings.get("ExecStart")),
                "service_references_expected_script": expected_binary,
                "script_regular_file": bool(executable and executable.isfile()),
                "script_root_owned_safe_mode": bool(
                    executable and executable.isfile() and owner_and_mode(executable)
                ),
                "script_executable": bool(
                    executable and executable.isfile() and executable.mode & 0o111
                ),
                "execstart_additional_arguments_present": extra_args,
                "execstart_requires_manual_review": script_path is None or extra_args,
                "has_timer_schedule": bool(timer_settings),
            })
        result["systemd"]["backup_units"] = units
        result["systemd"]["unit_state_inventory_present"] = (
            (recovery_set / "systemd-unit-states.txt").is_file()
            and not (recovery_set / "systemd-unit-states.txt").is_symlink()
        )
        result["systemd"]["package_inventory_present"] = (
            (recovery_set / "packages.tsv").is_file()
            and not (recovery_set / "packages.tsv").is_symlink()
        )

    profiles_ok = all(
        p["present"] and p["webroot_authenticator"] and p["expected_webroot"]
        for p in profiles
    )
    certificate_paths_ok = all(
        p["live_fullchain_present"] and p["live_privkey_present"]
        for p in cert_paths
    )
    hook_ok = all(result["certbot"]["deploy_hook"].values())
    units_basic_ok = all(
        u["service_regular_file"] and u["timer_regular_file"]
        and u["service_safe_owner_mode"] and u["timer_safe_owner_mode"]
        and u["execstart_present"] and u["has_timer_schedule"]
        for u in units
    )
    known_script_checks_ok = all(
        u["service_references_expected_script"] and u["script_regular_file"]
        and u["script_root_owned_safe_mode"] and u["script_executable"]
        for u in units if not u["execstart_requires_manual_review"]
    )
    unresolved_exec = [
        u["unit"] for u in units if u["execstart_requires_manual_review"]
    ]
    result["systemd"]["execstart_manual_review_needed_for"] = unresolved_exec
    result["known_scope_checks_pass"] = bool(
        profiles_ok and certificate_paths_ok and hook_ok
        and (not production_only or not retired_present)
        and units_basic_ok and known_script_checks_ok
        and result["systemd"]["unit_state_inventory_present"]
        and result["systemd"]["package_inventory_present"]
    )
    # The real check service's command remains unknown until owner evidence
    # or separate authorized inspection resolves it.
    result["static_review_complete"] = (
        result["known_scope_checks_pass"] and not unresolved_exec
    )
    result["safe_to_apply_without_further_review"] = False
    return result


def summarize(result: dict[str, Any]) -> dict[str, Any]:
    """Return only allowlisted false checks; never include unit command values."""
    failed: list[str] = []
    if result["certificate_scope"] == "production-only" and result["retired_staging_lineage_present"]:
        failed.append("certbot.retired_staging_lineage_present")
    for profile in result["certbot"]["renewal_profiles"]:
        name = profile["name"]
        for key in ("present", "webroot_authenticator", "expected_webroot"):
            if profile.get(key) is not True:
                failed.append(f"certbot.renewal_profiles.{name}.{key}")
    for path in result["certbot"]["certificate_paths"]:
        name = path["name"]
        for key in ("live_fullchain_present", "live_privkey_present"):
            if path.get(key) is not True:
                failed.append(f"certbot.certificate_paths.{name}.{key}")
    for key, value in result["certbot"]["deploy_hook"].items():
        if value is not True:
            failed.append(f"certbot.deploy_hook.{key}")
    basic_unit_keys = (
        "service_regular_file", "timer_regular_file", "service_safe_owner_mode",
        "timer_safe_owner_mode", "execstart_present", "has_timer_schedule",
    )
    for unit in result["systemd"]["backup_units"]:
        name = unit["unit"]
        for key in basic_unit_keys:
            if unit.get(key) is not True:
                failed.append(f"systemd.backup_units.{name}.{key}")
        # Explicitly null=unreviewed for unknown ExecStart; never call it failed.
        if not unit["execstart_requires_manual_review"]:
            for key in (
                "service_references_expected_script", "script_regular_file",
                "script_root_owned_safe_mode", "script_executable",
            ):
                if unit.get(key) is not True:
                    failed.append(f"systemd.backup_units.{name}.{key}")
    for key in ("unit_state_inventory_present", "package_inventory_present"):
        if result["systemd"].get(key) is not True:
            failed.append(f"systemd.{key}")
    return {
        "schema": 1,
        "mode": "failures-only-read-only",
        "certificate_scope": result["certificate_scope"],
        "retired_staging_lineage_present": result["retired_staging_lineage_present"],
        "recovery_archive_hash_and_structure": result["recovery_archive_hash_and_structure"],
        "known_scope_checks_pass": result["known_scope_checks_pass"],
        "static_review_complete": result["static_review_complete"],
        "safe_to_apply_without_further_review": False,
        "failed_known_checks": failed,
        "webroot_evidence_sources": {
            source: sum(
                p.get("webroot_source") == source
                for p in result["certbot"]["renewal_profiles"]
            )
            for source in ("webroot_map", "webroot_path", "missing")
        },
        "unresolved_manual_reviews": [
            f"systemd.execstart.{name}"
            for name in result["systemd"]["execstart_manual_review_needed_for"]
        ],
        "note": "Checks archived executable identity and mode only; not script content or runtime success",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recovery_set", type=Path)
    parser.add_argument(
        "--failures-only", action="store_true",
        help="Emit only failed known checks and unresolved review items; never raw configs",
    )
    parser.add_argument("--production-only", action="store_true",
                        help="Require four active host certificates and absence of the retired staging lineage")
    args = parser.parse_args()
    try:
        result = review(args.recovery_set, production_only=args.production_only)
        print(json.dumps(summarize(result) if args.failures_only else result,
                         indent=2, sort_keys=True))
        return 0
    except (RecoveryError, OSError, ValueError, KeyError, tarfile.TarError) as exc:
        # In particular, never print potentially secret source lines or paths
        # from a malformed archive/renewal file.
        print(f"Recovery review refused ({type(exc).__name__})", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
