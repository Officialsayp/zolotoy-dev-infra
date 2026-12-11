# Действующий Selectel VPS — read-only аудит эксплуатационной устойчивости

[English](current-vps-operational-check.md) · **Русский**

> Перевод исходного документа; даты, технические значения и ограничения сохранены.

**Область (2026-10-31):** владелец **отложил все replacement-VPS rehearsal** до появления независимого test host. Независимый Mac-side S3/Restic access, protected four-file Recovery Set retrieval, archive SHA-256/size/GZIP validation уже прошли. Эта проверка — **регулярное расписание и recoverability production host**, не второй DR-тест.

## Эксплуатационные ограничения

- Не restart/reload Nginx, Certbot, Restic, systemd.
- Не вызывать `restic backup/check/forget/prune/unlock`, не менять S3.
- Не включать/отключать timers, не корректировать retention/deploy scripts.
- Не выводить `Environment`, `ExecStart`, full journals, URLs или секреты.
- `inactive` нормально для завершившейся oneshot. Проверять `Result`, `ExecMainStatus` и **timestamp** вместе; старый `Result=success` не доказывает свежий успех.
- Script не заявляет S3 snapshot freshness; local backup age, systemd timer last/next trigger и remote object retention различны.

## Диагностика только статуса исходного VPS

Запустить в существующей доверенной SSH session: shell остаётся открытой, services не меняются, backup jobs не запускаются.

~~~bash
(
  set -euo pipefail
  python3 -B - <<'PY'
import json
import shutil
import stat
import subprocess
from datetime import datetime, timezone
from pathlib import Path

units = (
    "maxzolotoy-offsite-backup.timer",
    "maxzolotoy-offsite-backup.service",
    "maxzolotoy-restic-check.timer",
    "maxzolotoy-restic-check.service",
    "certbot.timer",
    "certbot.service",
)
fields = (
    "LoadState", "ActiveState", "UnitFileState", "Result",
    "ExecMainStatus", "ExecMainExitTimestamp",
    "LastTriggerUSec", "NextElapseUSecRealtime",
)
result = {}
for unit in units:
    try:
        proc = subprocess.run(
            ["systemctl", "show", "--no-pager",
             "--property=" + ",".join(fields), unit],
            capture_output=True, text=True, timeout=8,
        )
    except (OSError, subprocess.TimeoutExpired):
        result[unit] = {"readable": False}
        continue
    raw = dict(
        line.split("=", 1) for line in proc.stdout.splitlines()
        if "=" in line and line.split("=", 1)[0] in fields
    )
    result[unit] = {
        "readable": proc.returncode == 0,
        **{key: raw.get(key, "unknown") for key in fields},
    }

base = Path("/var/backups/site-recovery")
ages = []
try:
    for child in base.iterdir():
        if not stat.S_ISDIR(child.lstat().st_mode):
            continue
        manifest = child / "manifest.json"
        if manifest.is_symlink():
            continue
        try:
            meta = manifest.stat()
            if stat.S_ISREG(meta.st_mode):
                ages.append(meta.st_mtime)
        except OSError:
            continue
except (OSError, PermissionError):
    pass

now = datetime.now(timezone.utc).timestamp()
usage = shutil.disk_usage("/")

print("=== VPS OPERATIONS — READ-ONLY ===")
print(json.dumps({
    "systemd": result,
    "local_recovery_sets_with_manifest": len(ages),
    "newest_local_manifest_age_hours": (
        round(max(0, now - max(ages)) / 3600, 2)
        if ages else None
    ),
    "root_disk_free_gib": round(usage.free / 2**30, 2),
    "root_disk_used_percent": round(usage.used / usage.total * 100, 1),
    "offsite_snapshot_freshness_verified": False,
    "automatic_tls_renewal_verified": False,
    "s3_retention_policy_verified": False,
    "production_changes_performed": False,
}, sort_keys=True, indent=2))
print("=== READ-ONLY AUDIT COMPLETE ===")
PY
)
echo "Audit exit code: $?"
echo "=== SSH SESSION STILL ACTIVE ==="
~~~

Отчёт намеренно ограничен: без private file contents, journal entries, unit command lines, S3 repository URLs/credentials. Mtime `manifest.json` — только **признак локальной свежести**, не доказательство валидности manifest/offsite snapshot. Запрос metadata, не backup creation.

## Результат оператора на действующем Selectel VPS (2026-10-31)

Владелец запустил read-only diagnostic шести service/timer units. `Diagnostic exit code: 0`, SSH осталась открыта, `production_changes: false`.

- Root FS: **5.62 GiB free**, **38.1% used** на момент наблюдения.
- Четыре local directories с regular manifest.json, newest mtime около **3.03 часа** до проверки. Mtime сам не доказывает S3 freshness/backup health.
- Все три timers loaded, enabled, active.
- maxzolotoy-offsite-backup.timer: last trigger **2026-10-30 01:30:15 UTC**, next **2026-10-31 01:42:42 UTC**. Oneshot завершился успешно **2026-10-30 21:19:28 UTC**, ExecMainStatus=0. Время отличается, не доказательство timer-triggered run.
- maxzolotoy-restic-check.timer: last **2026-10-25 03:04:05 UTC**, next **2026-11-01 03:26:51 UTC**. Service exit success **2026-10-30 21:19:38 UTC**, может быть отдельно от weekly trigger.
- certbot.timer enabled/active, next **2026-10-31 04:32:14 UTC**, last trigger не указан. certbot.service Result=success/ExecMainStatus=0, но нет ExecMainExitTimestamp: не подтверждено automatic renewal или даже completed timer invocation.

**Оценка на тот момент:** ограниченный вывод не показывает low disk/service failure. Successful exits двух backup services — положительно, но не scheduled runs или fresh remote snapshot. Наблюдать следующие scheduled offsite/Certbot/integrity timers без ручного trigger, restart, unit edits, renewal. Timer run не гарантирует certificate issuance; оценить renewal status/expiry отдельно. S3 retention и latest remote snapshot age не проверены.

## Интерпретация и следующие gates оператора

1. Подтвердить enabled/active обоих backup timers, сравнить last/next trigger. При отсутствии timer не auto-enable: сначала intent/actual schedule.
2. Разделять exit evidence maxzolotoy-offsite-backup.service и maxzolotoy-restic-check.service. Ни один сам не доказывает remote snapshot integrity.
3. Проверить disk headroom и local Recovery Set age относительно agreed cadence. Previous evidence — до 14 local verified sets; **утверждённой S3 retention policy ещё нет**.
4. Active certbot.timer не actual unattended renewal. Пять известных на тот момент сертификатов expiry 2027-01-28; сохранить TLS monitoring до наблюдения renewal.
5. Перед auto-deletion release review actual saypix/zolotoy.dev GitHub Actions concurrency locks, current links, rollback requirements, cleanup scripts. Первичный source review описал три lock schemes, rollback layouts и safe inventory в [release retention audit](release-retention-audit.md). Source host оставить нетронутым.
6. При появлении отдельного test VPS возобновить isolated symlink/host restore, deploy, TLS, DNS, rollback. Этап **deferred**, не passed.

См. [backup evidence](../backups.md), [portable recovery](portable-vps-migration.md), [independent Mac recovery](independent-macos-restic-restore.md).
