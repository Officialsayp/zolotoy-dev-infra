# Проверенный recovery archive — offline-проверка и private staging

[English](recovery-archive-staging.md) · **Русский**

> Перевод исходного документа; команды и блоки конфигурации сохранены без изменений.

Статус (2026-10-31): **synthetic offline CI** и independent successful Mac download реального four-file Recovery Set с SHA-256/GZIP. Inner archive unsafe to stage из-за unresolved symlinks. Owner **отложил все replacement-VPS deployment steps** до второго host, не waived gate. Staging script не запускался на actual protected tarball. Не автоматически публикует сайт.

## Зачем отдельный этап

Restic восстанавливает four-file site-recovery из Selectel S3; local GZIP/SHA-256 подтверждает transfer integrity. [Recovery inspector](../../scripts/recovery_archive.py) добавляет **defensive metadata checks до extraction**. Manifest verification и optional private staging-only extraction.

Намеренно не может:

- fetch S3 creds/restore Restic snapshot;
- write live Nginx/Certbot/SSH/systemd/site config;
- enable timer, start/reload service, DNS;
- copy TLS/private/GitHub SSH keys в repo;
- guarantee compatibility new OS/packages.

Live set 2026-10-30 включал оба production sites/current symlinks, **без public staging files**. Public staging excluded target (2026-12-09); private archive staging unchanged. [Retirement](retire-selectel-staging.ru.md).

## Сначала: metadata verify без записи

После отдельного restore four-file set verified offsite snapshot в **private temp dir**:

```bash
python3 scripts/recovery_archive.py \
  /secure/staging/20261030T211925.555690Z
```

Path example заменить actual. Только manifest SHA-256, metadata scan/counts/integrity; **без contents/key material/detailed member names**.

Manifest schema=1, SHA-256 hex, matching compressed bytes. Reject duplicates, absolute/parent traversal, hardlinks, special files, unsafe symlinks (outside extraction), nested entries under file/link, size/count excess. Let's Encrypt relative ../../archive links разрешены **только внутри archive**.

## Strict validation failure на absolute symlink

**Real archive 2026-10-31** прошёл schema/size/SHA-256 на source VPS, strict validator Unsafe absolute or malformed symlink. **Не evidence corruption**: source links legitimately absolute, escape extraction root.

Не ослаблять extraction и не stage. Trusted checkout reviewed PR:

```bash
python3 -B scripts/recovery_archive.py \
  /var/backups/site-recovery/20261030T211925.555690Z \
  --diagnose-symlinks
```

Diagnostic rechecks SHA-256 до headers, **aggregate counts only** по area (Nginx, Let's Encrypt, systemd, website, other). Target classes: absolute represented in archive, external absolute, relative, malformed, traversal. No filenames/targets/content. Never enables extraction; archive_safe_for_staging=false unconditional.

Absolute link с target in archive потенциально **separately reviewed relative rewrite**, not implemented. External absolute links manual analysis, not replicate blindly. Strict verify_set/--stage-dir rejects all absolute.

## Real archive symlink inventory (owner, 2026-10-31)

Aggregate diagnostic exact protected set: **681 entries, 112 symlinks**, SHA-256/size match; **0 malformed member names**.

- 22 relative targets represented.
- 6 absolute represented.
- 83 absolute **not represented**.
- 1 relative not represented.

**79 из 83 external absolute** из systemd, 3 Nginx, 1 other. Может быть normal enablement links to package units, **не proof** replacement availability/correctness. Не считать все damaged или safe.

### Metadata verification отдельно от extraction

Strict verify_set отклоняет absolute/unresolved, unchanged extract escape. New command допускает только archival metadata:

```bash
python3 -B scripts/recovery_archive.py \
  /var/backups/site-recovery/20261030T211925.555690Z \
  --metadata-only
```

Verify manifest SHA-256/size/member paths/duplicates/types/count/expanded size/file/symlink parents. Не certify targets, approve restore или extract. Output safe_to_stage: false. Tests: metadata-only records не bypass strict staging.

review_certbot_systemd.py вызывает metadata-only для selected evidence, `safe_to_apply_without_further_review: false`. Оба на real archive — read-only acceptance, не clean-host DR.

## Затем: optional private staging на НОВОМ isolated host

Только concrete recovery need/protected local storage:

```bash
python3 scripts/recovery_archive.py \
  /secure/staging/20261030T211925.555690Z \
  --stage-dir /var/tmp/recovery-reviewed-20261030 \
  --acknowledge-sensitive-data
```

Destination **nonexistent absolute** под /tmp или /var/tmp. Failed stage удаляет только new temp stage, archive unchanged. Regular files0600, dirs0700; original owner/mode **не установлены**, отдельный reviewed restore. Symlinks last after validate. Stage может содержать **plaintext private keys/secrets**; encryption/root-only где applicable, secure removal. Folder deletion не guaranteed forensic erasure.

Не stage current VPS ради demo; сначала review/synthetic CI. Никогда /, /etc, /var/www/live release. tar -xf -C / или recursive cp не approved.

## Local/CI checks

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 -m py_compile scripts/recovery_archive.py
```

Synthetic archives: checksum, valid site/Let's Encrypt relative links, private staging, malicious tar entries; без S3/secrets/VPS.

## Не закрытые clean-host gates

1. Независимые Restic S3 creds/password off-host.
2. Recreate package/module/deploy-user baseline на disposable Ubuntu guarded Ansible.
3. Restore selected snapshot isolated, review configs, ownership, targets, secret policies. Active install отдельно authorized.
4. Оба sites, Nginx/Certbot TLS, CI deployments/rollback до DNS.

[Ansible](web-vps-bootstrap.ru.md), [portable migration](portable-vps-migration.md).

## Отдельный active website payload path (F2, 2026-12-10)

[Website-only helper](../../scripts/recover_web_releases.py) — узкая альтернатива при strict whole archive failure. Проверяет compressed hash/full structure metadata-only, интерпретирует ровно две current pointer strings как data. Requires observed Saypix commit-ID layout, frontend commit/run/attempt/site, critical files/matching release-id.txt. No archived symlink follow/rewrite/create; non-regular payload rejected.

Inventory-only private restored set:

```bash
python3 -B scripts/recover_web_releases.py /secure/path/RECOVERY_SET
```

Только independently approved isolated host/private encrypted storage, separate opt-in copies regular files в **new private** /tmp или /var/tmp:

```bash
python3 -B scripts/recover_web_releases.py /secure/path/RECOVERY_SET \
  --stage-dir /var/tmp/reviewed-web-payload \
  --acknowledge-sensitive-data
```

Две child dirs saypix/zolotoy только active static payload. TLS/SSH/systemd/old releases/retired staging не копируются. Всё равно sensitive; files0600 dirs0700, original installation owner/mode/pointers не recreated. Source manifest/dir/archive executing operator owned, no group/other access. Opened archive inode/hash rechecked after read. Failed stage removes only its new dir.

Не делает complete archive safe; strict verifier/general staging unchanged. Output whole_archive_safe_to_stage=false, safe_to_install=false. Services/pointer/DNS/source host unchanged. Synthetic tests actual layouts/TLS & historical isolation/hostile inputs. Real inventory/optional staging требуют отдельно approved isolated restore independent credentials. Не permission install или full DR.

### Real-archive acceptance 2026-12-10

Protected set metadata-only PASS (1,055 entries, 788 regular, 157 dirs, 110 symlinks), website-only inventory source VPS. Stage/symlink не создан. Later 20:02 UTC post-gzip snapshot independently passed same checks, все 21 Saypix/120 frontend payload byte-for-byte retained releases. Четыре exact remote files retrieved matching SHA-256. Закрывает real archive inventory, не private staging/independent restore/strict whole-tree extraction/replacement acceptance. External links не certified; strict guard сохраняется.
