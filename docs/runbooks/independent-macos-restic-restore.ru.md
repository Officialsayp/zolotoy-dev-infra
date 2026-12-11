# Независимая проверка доступа Restic S3 с macOS

[English](independent-macos-restic-restore.md) · **Русский**

> Перевод исходного документа; команды и блоки конфигурации сохранены без изменений.

Статус (2026-10-31): **независимый Mac Restic access и isolated Recovery Set retrieval/integrity PASS** (screenshots terminal оператора). Владелец сохранил existing Restic password отдельно от Selectel VPS и ввёл paired S3 keys прямо в local Mac session. Credentials/repository URL не раскрывались. Четыре файла получены из named snapshot в FileVault-protected temp dir; manifest SHA-256/archive byte count совпали, GZIP streaming validation passed, temp folder удалён. **Архив НЕ извлекался и не устанавливался; clean-host whole-site recovery не проверен.**

Тест **в local Mac Terminal**, без VPN/SSH tunnel к source VPS и без зависимости от его credential files.

## Источник точного адреса repository

Не угадывать S3 bucket, endpoint, optional Restic prefix. Использовать existing RESTIC_REPOSITORY из исходной private config или независимых защищённых infra records. Не вставлять URL в public issue. Original wrapper использовал -o s3.bucket-lookup=dns и -o s3.region=ru-1. Selectel pool endpoint pool-specific, не определяет bucket/prefix пользователя.

## Установка

macOS Homebrew: brew install restic или restic version, если установлен. Restic docs и Homebrew документируют installation. Не обновлять Restic исходного сервера лишь потому, что Mac CLI новее.

## Gate 1: no-lock/no-cache snapshot discovery

**Никогда** не запускать init, backup, forget, prune, unlock, repair, key в access-only test. Только snapshots с --no-lock; repository lock/write не нужен. Предпочитать separate read-only S3 key. Existing write-capable keys риск при ошибочной destructive command, хотя script их не запускает.

Вставить в trusted local Mac terminal, не SSH. Script запрашивает secrets через /dev/tty без echo, в child Bash. Не логировать, не вставлять в чат, не записывать live credentials.

~~~bash
bash <<'BASH'
set -uo pipefail
set +x
umask 077

if ! command -v restic >/dev/null 2>&1; then
  printf 'STOP: install restic with brew install restic\n'
  exit 1
fi

printf 'Exact RESTIC_REPOSITORY (s3:...): ' > /dev/tty
IFS= read -r RESTIC_REPOSITORY </dev/tty
case "$RESTIC_REPOSITORY" in
  s3:*) ;;
  *) printf 'STOP: expected an S3 repository URL\n'; exit 1 ;;
esac

printf 'Selectel S3 Access Key ID (hidden): ' > /dev/tty
IFS= read -r -s AWS_ACCESS_KEY_ID </dev/tty
printf '\n' > /dev/tty
printf 'Selectel S3 Secret Key (hidden): ' > /dev/tty
IFS= read -r -s AWS_SECRET_ACCESS_KEY </dev/tty
printf '\n' > /dev/tty
printf 'Existing Restic password (hidden): ' > /dev/tty
IFS= read -r -s RESTIC_PASSWORD </dev/tty
printf '\n' > /dev/tty

if [[ -z "$RESTIC_REPOSITORY" || -z "$AWS_ACCESS_KEY_ID" ||
      -z "$AWS_SECRET_ACCESS_KEY" || -z "$RESTIC_PASSWORD" ]]; then
  printf 'STOP: one or more required inputs are empty\n'
  exit 1
fi

export RESTIC_REPOSITORY AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY RESTIC_PASSWORD
export AWS_DEFAULT_REGION='ru-1'
python3 - <<'PY'
import json
import os
import subprocess

target = "cb709afa632b3cc78616c28f91dfadfc0b385235a503f9db73ed780e7b6fc03e"
cmd = [
    "restic", "--no-cache", "--no-lock",
    "-o", "s3.bucket-lookup=dns",
    "-o", "s3.region=ru-1",
    "snapshots", "--json",
]
try:
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
except subprocess.TimeoutExpired:
    print("STATUS: connection timed out")
    raise SystemExit(2)

if proc.returncode != 0:
    error = proc.stderr.lower()
    if proc.returncode == 12 or "wrong password" in error:
        reason = "wrong Restic password or incompatible repository key"
    elif "accessdenied" in error or "access denied" in error or "403" in error:
        reason = "S3 access denied / permissions"
    elif proc.returncode == 10 or "does not exist" in error or "not found" in error:
        reason = "repository URL, bucket, prefix or endpoint not found"
    else:
        reason = "connection/configuration failed (details intentionally withheld)"
    print("STATUS: FAIL —", reason)
    raise SystemExit(2)

try:
    snapshots = json.loads(proc.stdout)
    assert isinstance(snapshots, list)
    found = any(
        isinstance(item, dict) and item.get("id") == target
        for item in snapshots
    )
except (ValueError, AssertionError, TypeError):
    print("STATUS: FAIL — unrecognized snapshot JSON")
    raise SystemExit(2)

print("STATUS: repository decrypted and snapshots read from Mac")
print("Target protected snapshot present:", found)
print("Ready for isolated restore step:", found)
raise SystemExit(0 if found else 3)
PY
status=$?
unset RESTIC_PASSWORD AWS_SECRET_ACCESS_KEY AWS_ACCESS_KEY_ID RESTIC_REPOSITORY AWS_DEFAULT_REGION
printf 'Independent access-test exit code: %s\n' "$status"
exit "$status"
BASH
~~~

Успех для **конкретного target snapshot** доказывает доступ к encrypted metadata с независимо введёнными credentials без source VPS. **Не** доказывает download/decrypt всех data packs или working site on replacement.

Script скрывает identifying errors/URLs, не raw stderr. При failure классифицировать до troubleshooting; не пересылать secret-bearing output. Secrets временно в child environment/Restic memory, не history. Trusted Mac без recording/debug tracing обязателен.

**Gate 1 (2026-10-31): PASS** на Mac пользователя по operator terminal output, не GitHub Actions к private S3. Metadata decrypt и exact snapshot discovery only; не content packs.

## Gate 2: защищённое изолированное восстановление после Gate 1

Не начинать до independent snapshot confirmation и approval destination. Четыре файла могут содержать root keys/private certificates **внутри** recovery.tar.gz. macOS encrypted disk/APFS exclusive user access, новый dir0700, restore только exact set --no-lock, verify manifest size/SHA-256, удалить безопасно или хранить protected согласно policy владельца. Не extract в / или live paths. Не commit/upload tarball в ChatGPT/GitHub.

## Gate 2: получение четырёх файлов — PASS (operator output)

2026-10-31 владелец выполнил bounded Python-controlled Restic restore на Mac из previously discovered snapshot `cb709afa632b3cc78616c28f91dfadfc0b385235a503f9db73ed780e7b6fc03e`, только `/var/backups/site-recovery/20261030T211925.555690Z`.

Результаты:

- `FILEVAULT: PASS`
- `FOUR_RECOVERY_FILES_PRESENT: True`
- `ARCHIVE_SHA256_AND_SIZE: PASS`
- `GZIP_INTEGRITY: PASS`
- `INDEPENDENT_RECOVERY_SET_RESTORE: PASS`
- `TEMPORARY_FILES_REMOVED: True`
- `DR_DATA_RETRIEVAL_CHECK: COMPLETE`

Файлы recovery.tar.gz, manifest.json, packages.tsv, systemd-unit-states.txt. Script извлёк digest/size из restored manifest, stream GZIP с expansion cap, удалил transient target через Python TemporaryDirectory. Screenshots только fixed-status lines, без credentials, URL, hashes, tar contents, private keys.

**Интерпретация:** независимость от source VPS доказана для *чтения/дешифрования snapshot и получения четырёх файлов с matching integrity metadata* на FileVault Mac. Удаление temp не гарантирует cryptographic SSD erasure. Не доказывает safe extraction tar, integrity/compatibility всех OS packages, working websites, auto TLS renewal, staging rebuild или DNS cutover/rollback на clean VPS.

**Следующий блокер на тот момент:** metadata-only tar inspection обнаружила absolute external symlinks (преимущественно systemd) и dangling relative symlink. Strict extractor намеренно отклоняет staging. До replacement server классифицировать и согласовать entries, реализовать/проверить constrained non-following policy; не ослаблять strict gate игнорированием targets.

## Доказательства и оставшиеся gates

В infra PR записывать **только** redacted pass/fail Booleans и exit code. После independent isolated restore отдельно review external symlink resolution, packages, Nginx, Certbot keys, systemd dependencies, deployment/rollback на disposable new server. Runbook не разрешает production DNS/services, Restic prune, credential rotation или PR merge.

## Текущая воспроизводимая репетиция (2026-12-11)

Использовать [independent rehearsal](independent-recovery-rehearsal.ru.md) для нового exact snapshot. Проверяет также selective web payload и approved config staging. Исторический 31 октября evidence snapshot-specific; новый Mac rehearsal не выполнен.
