# Read-only аудит хранения релизов — три независимые схемы deployment

[English](release-retention-audit.md) · **Русский**

> Перевод исходного документа; исторические даты, технические значения, ограничения и команды сохранены.

Статус (2026-10-31): reviewed GitHub sources и read-only VPS output. Existing site-releases-prune.timer enabled; service last success 2026-10-25 --apply. Journal без DELETE:, evidence не демонстрирует deletion. Audit не разрешает дополнительные удаления или live timer changes.

## Current evidence — 2026-12-09 (B2)

Historical 2026-10-31 inventory до public staging retirement. [Retirement](retire-selectel-staging.ru.md). Не recreate retired account/tree/cert/DNS.

Operator verified retention script: KEEP=5, minimum age30 days, protected releases per-site keep files, те же persistent flock paths обоих production layouts. Saypix deploy access root/lock sufficient, Python3/curl available. Retention/permissions unchanged.

[Saypix #53](https://github.com/Officialsayp/saypix/pull/53) ввёл verified immutable CI artifact, strict archive/manifest, SHA-dir reuse only identical, atomic activation, in-lock HTTPS smoke/rollback. Layout/lock preserved. [Deployment runbook](https://github.com/Officialsayp/saypix/blob/9b0a984c02fede009992dcc8b18748cf76af03f3/docs/direct-origin-deployment.md).

Acceptance:
- PR CI successful, isolated release tests, Nginx, artifact upload/download byte comparison, Chrome/WebKit.
- [Production 48313678035](https://github.com/Officialsayp/saypix/actions/runs/48313678035) passed after owner merge, exact artifact ID16291132060 attempt1.
- Release `9b0a984c02fede009992dcc8b18748cf76af03f3`; previous `be84ee91d91d2f0902649acbf0353cebe5de01ff`. Archive SHA-256 `b53d8f4477d7da580998f8d1c24aa44c2d820638d050e1e9bf424030d431ca80`, activation13:34:27 UTC. Tar.gz digest, not ZIP digest.
- Independent unprivileged SSH confirmed current→new SHA, all21 files (323815 bytes) exact committed dist inventory/lengths/Git blobs. No rollback-pending. Local TLS/HTTP byte smoke and public smoke successful.
- Rollback, signals, stale rejection, lock contention isolated tests. No faulty prod release. SIGKILL/power loss/cross-release old immutable assets limitations, not guarantees.

No additional pruning/config/DNS/TLS/privilege changes. Existing retention remains.

## Current evidence — 2026-12-09 (B3)

[Frontend #34](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/34) expanded production smoke without changing activation/lock/rollback/SSH/Nginx. New archives require 12 Markdown + llms.txt. Exact bytes, MIME, canonical Link, GET/HEAD, public robots, HTML/llms discovery, release identity within120s. Historical without machine documents original contract, incomplete fail closed.

Acceptance:
- PR CI including18 transaction/6 TLS recovery regressions. Isolated missing content/wrong MIME/canonical/bytes/nonempty HEAD/noindex/missing discovery rejected, previous restored where applicable; legacy rollback passed.
- [Production 48321091323](https://github.com/Officialsayp/zolotoy-dev-frontend/actions/runs/48321091323) success after owner merge; verify/nginx-profile/deploy passed.
- Active `027975ed39cc02976193cf765eb15277f41252b8-48321091323-1`; previous `bd6e1ce64b2e8f0650afc7304b838505843433c1-48274616301-1`. All 12 Markdown + llms smoke, activation14:21:41 UTC.
- Independent read-only SSH verified stored manifest/120 files SHA-256/active identity/local HTTPS smoke1.263s. Public HTTPS from VPS with normal DNS/TLS: 26/26 GET/HEAD 13 machine docs + public identity. Not independent geographic monitoring.
- No intentional production failure/rollback, config/DNS/TLS/privilege/retention changes. Retired staging not contacted.

[Production runbook](https://github.com/Officialsayp/zolotoy-dev-frontend/blob/027975ed39cc02976193cf765eb15277f41252b8/docs/deployment/SELECTEL_PRODUCTION.md) updated smoke contract/separate host retention.

## Подтверждено из source repositories

**maxzolotoy.com — Officialsayp/saypix**: .github/workflows/deploy-direct-origin.yml uses /var/www/maxzolotoy/releases/<commit SHA>, current /var/www/maxzolotoy/current, atomic under /var/www/maxzolotoy/releases/.deploy-maxzolotoy.lock + flock. In-workflow no broad pruning. Historical October limitation below; December confirms paths. Owner systemctl/journalctl verified prune timer/execution; Deployment lock: ACQUIRED. Full script/unit before changes.

**zolotoy.dev production — Officialsayp/zolotoy-dev-frontend**: scripts/selectel/production-remote.py uses /var/www/zolotoy-dev-production/releases/<SHA>-<run>-<attempt>/site, /var/www/zolotoy-dev-production/current, /var/www/zolotoy-dev-production/releases/.deploy-production.lock. Manifest-verified rollback. SELECTEL_PRODUCTION.md historically says no prune before separate retention approval, stale relative active prune timer; reconcile before changes.

**zolotoy.dev staging — Officialsayp/zolotoy-dev-frontend (история)**: scripts/selectel/remote.sh, /var/www/zolotoy-dev/releases/current, /var/www/zolotoy-dev/releases/.deploy.lock, release dirs, paired .metadata-<release ID>, possibly .incoming-<release ID>. `docs/deployment/SELECTEL_STAGING.md` описывает rollback и сохранение старых/неуспешных кандидатов. Dot-prefix metadata not disposable.

**Важно:** три различных lock names/users/layout/current/rollback. Не generic find -mtime -delete/one global prune. Lockfile existence не отсутствие running deploy. Cleanup reported acquired for two production sites, exact compatibility not independently established by truncated October script (December verified above). No add/change/manual trigger on this audit alone.

## Owner-run inventory — без удаления/remote job

Existing trusted authorized SSH. Reads only top-level metadata three known roots, no recursive content/IDs, no writes current/locks/releases/timers.

~~~bash
(
  set -euo pipefail
  python3 -B - <<'PY'
import json
import os
import re
import stat
from pathlib import Path

layouts = {
    "maxzolotoy": (
        Path("/var/www/maxzolotoy"),
        "releases", "current", ".deploy-maxzolotoy.lock", "sha",
    ),
    "zolotoy_production": (
        Path("/var/www/zolotoy-dev-production"),
        "releases", "current", ".deploy-production.lock", "prod",
    ),
    "zolotoy_staging": (
        Path("/var/www/zolotoy-dev"),
        "releases", "releases/current", ".deploy.lock", "staging",
    ),
}
patterns = {
    "sha": re.compile(r"^[0-9a-f]{40}$"),
    "prod": re.compile(r"^(?:[0-9a-f]{40}-[0-9]+-[0-9]+|prod-[0-9]{8}T[0-9]{6}Z-[0-9a-f]+)$"),
    "staging": re.compile(r"^[0-9a-f]{40}-[0-9]+-[0-9]+$"),
}

def kind(path):
    try:
        mode = path.lstat().st_mode
    except (OSError, ValueError):
        return "missing-or-unreadable"
    if stat.S_ISLNK(mode):
        return "symlink"
    if stat.S_ISDIR(mode):
        return "directory"
    if stat.S_ISREG(mode):
        return "regular"
    return "other"

result = {}
for label, (base, release_name, current_name, lock_name, layout) in layouts.items():
    releases = base / release_name
    current = base / current_name
    lock = releases / lock_name
    inventory = {
        "release_root": kind(releases),
        "current": kind(current),
        "lock_file": kind(lock),
        "current_target_inside_release_root": False,
        "current_points_to_expected_layout": False,
        "top_level_release_directories": 0,
        "unrecognized_directories": 0,
        "metadata_directories": 0,
        "incoming_directories": 0,
        "other_entries": 0,
    }
    if inventory["release_root"] == "directory":
        if inventory["current"] == "symlink":
            try:
                resolved = current.resolve(strict=True)
                relative = resolved.relative_to(releases.resolve(strict=True))
                parts = relative.parts
                valid = (
                    len(parts) == 2 and parts[1] == "site"
                    if layout == "prod"
                    else len(parts) == 1
                )
                inventory["current_target_inside_release_root"] = True
                inventory["current_points_to_expected_layout"] = bool(
                    valid and patterns[layout].fullmatch(parts[0])
                    and kind(resolved) == "directory"
                )
            except (OSError, RuntimeError, ValueError):
                pass
        try:
            with os.scandir(releases) as entries:
                for item in entries:
                    name = item.name
                    if name in (lock_name, "current"):
                        continue
                    if item.is_dir(follow_symlinks=False):
                        if patterns[layout].fullmatch(name):
                            inventory["top_level_release_directories"] += 1
                        elif name.startswith(".metadata-") and layout == "staging":
                            inventory["metadata_directories"] += 1
                        elif name.startswith(".incoming-"):
                            inventory["incoming_directories"] += 1
                        else:
                            inventory["unrecognized_directories"] += 1
                    else:
                        inventory["other_entries"] += 1
        except OSError:
            inventory["listing_failed"] = True
    result[label] = inventory

print("=== RELEASE INVENTORY — NO DELETION ===")
print(json.dumps({
    "sites": result,
    "current_symlinks_changed": False,
    "lockfiles_modified": False,
    "releases_deleted": False,
    "automatic_cleanup_authorized": False,
}, indent=2, sort_keys=True))
PY
)
echo "Diagnostic exit code: $?"
echo "=== SSH SESSION STILL ACTIVE ==="
~~~

Count не size; no recursion to avoid slow scan. Read-only no locks, point-in-time potentially racing. Не удалять archived older/current release лишь из-за count > target.

## Наблюдавшееся retention и safety conditions

Owner 2026-10-31:
- Old maxzolotoy-release-cleanup.timer disabled, site-releases-prune.timer enabled, next2026-11-01~04:20UTC.
- 2026-10-25 --apply: both Deployment lock: ACQUIRED, one protected each, KEEP NEWEST: 5, MINIMUM AGE: 30 days, no DELETE:.
- Script checks protected IDs, symlinks, filesystem ctime age, rechecks current before removal.
- 2026-10-25 counts10 Saypix/6 frontend; later17/9 with valid current. Staging one release + one .incoming-* and one .metadata-* (2026-10-18); not covered two-site prune.
- Successful --apply with no deletion not proven safe deletion/rollback or permission.

Before modifying cleanup, extending historical staging or additional deletion:
1. Actual inventory, active symlinks, ownership.
2. Explicit chosen rollback set per site, not generic count; protect active/in-flight/approved rollback tag.
3. Exact lock compatibility **and acquisition**.
4. Corresponding staging metadata pairs, interrupted incoming policy, manifests, CI concurrency.
5. Recovery availability, rollback test each site, separately approved dry-run then distinct authorization auto deletion.

Do not confuse local release retention with Restic S3 snapshots. Forget/prune changes shared offsite storage, outside scope.

[Operational monitoring](current-vps-operational-check.ru.md), [portable restore](portable-vps-migration.md), [backup policy](../backups.ru.md).
