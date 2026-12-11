# Проверка зависимостей Restic backup wrapper — защищённые offline-доказательства

[English](restic-wrapper-dependency-review.md) · **Русский**

> Перевод исходного документа; даты, технические значения и ограничения сохранены.

Статус (2026-10-31): **read-only static inspector, synthetic CI и owner-confirmed audit реального защищённого Selectel archive**. Узкая проверка metadata PASS. Tool не запускал wrapper scripts, Restic commands, production services. Не replacement-VPS rehearsal.

## Подтверждённый контекст

Original Selectel VPS обслуживает сайты Nginx и имеет protected four-file Recovery Set. Owner подтвердил SHA-256/size, isolated restore encrypted Restic и narrow static Certbot/systemd inspection.

Три candidate script paths известны; inspector всё ещё проверяет archived owner/mode:

- /usr/local/sbin/maxzolotoy-offsite-backup
- /usr/local/sbin/maxzolotoy-restic-check
- /usr/local/sbin/site-recovery.py

Archived restic-check unit byte-for-byte match live, прямо invokes /usr/local/sbin/maxzolotoy-restic-check. Определяет executable, **не contents/runtime effects**. Restic env path /root/.config/restic/maxzolotoy.env. Independent off-host access к secrets на этом checkpoint не доказан.

## Read-only command

Из checkout exact operator-reviewed full commit на protected host с legitimate read access:

    python3 -B scripts/review_backup_wrappers.py \
      /var/backups/site-recovery/20261030T211925.555690Z

Tool проверяет archive SHA-256/safe paths/types metadata-only, читает только три exact allowlisted script members, максимум 256 KiB каждый, в memory. Fixed-key JSON: presence, root ownership, group/world-write restrictions, executable bit, interpreter category, **lexical Boolean indicators** возможных references Restic/recovery wrapper/credential variable names/backup/check/locking/destructive operations.

Не выводит script contents, arbitrary source paths, args, private values, credentials, S3 locations. Не читает Restic env contents. Не запускает Restic/systemctl/scripts/shells/ACME/network; не выполняет staging/install/migration/secret recovery/backup writes.

Indicators **не parser, call graph или behavioral proof**. Match может быть в unreachable code/string; indirect/dynamic dependencies могут быть пропущены. true wrapper_file_metadata_checks_pass — только три archived identities/permissions/bounded readability. НЕ доказательство restore.

Каждый report явно:
- wrapper_behavior_or_runtime_verified = false
- separate_off_host_s3_and_restic_credentials_verified = false
- safe_to_run_or_restore_without_manual_review = false

## Real protected archive — owner result (2026-10-31)

Owner run review_backup_wrappers.py Recovery Set `20261030T211925.555690Z`, CI-passing commit `adff16c4640708df3d6681082c9a7c4462193a4d`. Read-only:

- archive_sha256_and_structure: pass-metadata-only
- wrapper_file_metadata_checks_pass: true
- Все **три** regular/readable/executable/root-owned, no group/world write; interpreters offsite_backup=posix-shell, restic_check=posix-shell, site_recovery=python3.
- Оба shell wrappers лексически mention site-recovery.py; check wrapper — check. Python script — Restic, env filename, locking, snapshot/check, deletion/rotation tokens. **Текстовые индикаторы**, не verified commands/call graph.
- restic_credential_env_file_in_archive: false. Known env не packaged as regular file. Возможно намеренное secret exclusion; не интерпретировать как missing/failed backup без separate custody evidence.
- wrapper_behavior_or_runtime_verified: false, separate_off_host_s3_and_restic_credentials_verified: false, safe_to_run_or_restore_without_manual_review: false; exit0.

**Критический independent-recovery gap на данном этапе:** snapshot retrievable **с original server existing credentials**, не независимая среда. Полная потеря сервера убирает доступ к password/key только в /root. До clean-host доказать независимое безопасное recovery обоих наборов credentials без commit/print.

**Следующее безопасное evidence — operator test complete:** live files проверены без secrets/digests output. /root/.config/restic/maxzolotoy.env regular/root/no group/other permissions, restic resolves. Три live wrapper regular, SHA-256 **match archived copies**. Read-only exit0, SSH stayed open. Byte correspondence, **не logic safety, independent custody или clean-host recovery**.

**Следующий gate — independent credential custody:** отдельно проверить repository location, matching password, endpoint/bucket и valid S3 keys на user-controlled device/secure password manager даже при permanent VPS loss. Только custody/access, без env print, chat, GitHub или private upload. Recovery Set не заменяет secret custody.

## Off-host credential recovery отдельно

Surviving source VPS loss: matching Restic password, S3 credentials, bucket/endpoint/region, recovery-scoped least-privilege IAM, protected provision нового root-only credential file. 0600 на original VPS доказывает local controls only.

НИКОГДА commit/upload/print/paste plaintext credentials/private keys в GitHub, Actions artifacts, public logs/report. Compromised source VPS может требовать rotation credentials/certs.

## Источник пароля установлен — read-only evidence (2026-10-31)

Owner **names-only** inspection protected /root/.config/restic/maxzolotoy.env:

- regular, root-owned, no group/other bits.
- non-empty RESTIC_PASSWORD assignment exists.
- RESTIC_PASSWORD_FILE/RESTIC_PASSWORD_COMMAND не обнаружены limited inspector.
- Value не printed/recorded.
- Owner separately retains S3 keys, independent custody/usability not tested.

Это configured local password source, **не** хранение outside lost-VPS failure domain. Restic encrypts independently от S3 auth: keys не decrypt сами. Сохранять existing password; не generate/rotate ради review.

Next gate: owner-controlled end-to-end encrypted transfer **только Restic password** в independent protected vault/escrow, подтвердить доступ со второго device. Plaintext/full env/secret terminal output не в PR/chat/scripts/CI. Не echo/tracing/CLI args. Не отмечать independent recovery verified раньше.

[Independent macOS S3 access](independent-macos-restic-restore.ru.md) даёт no-lock/no-cache read-only test с independent credentials. Owner reported saved password на Mac; cross-host test ещё не прошёл на данном историческом checkpoint.

## Оставшиеся отдельно согласуемые этапы

1. Owner запускает read-only inspector на genuine set, предоставляет только redacted JSON.
2. Actual contents трёх wrappers/helpers/env loading/runtime binaries/locks/network/errors/retention/delete-prune review privately.
3. Independent credentials, **read-only** discovery и protected isolated restore без source VPS.
4. После separate approval: new-host backup writes, TLS restore/renewal, timers, sites/deploy, DNS cutover/rollback. Не prune/forget и не менять original VPS в offline review.

[Certbot/systemd](certbot-systemd-recovery.md), [staging](recovery-archive-staging.md), [portable DR](portable-vps-migration.md).
