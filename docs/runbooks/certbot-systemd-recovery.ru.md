# Восстановление Certbot и systemd — offline-доказательства и этапы согласования

[English](certbot-systemd-recovery.md) · **Русский**

> Перевод исходного документа; команды и блоки конфигурации сохранены без изменений.

Статус (2026-10-31): **синтетические CI-тесты и подтверждённая оператором статическая проверка реального backup прошли** для ограниченных Certbot/systemd checks. Владелец запускал read-only inspector на live VPS с protected local Recovery Set; production configs не устанавливались/не менялись. Independent clean-host recovery НЕ репетировался.

Selectel site host использует **Nginx + Certbot**, не Caddy + lego. Archive может содержать root-only TLS secrets. Не копировать весь archive в / и не печатать private keys, credentials/raw units.

## Статическая проверка — без установки

Из trusted checkout после independently validated offsite Recovery Set в protected local dir:

    python3 scripts/review_certbot_systemd.py /secure/recovery/20261030T211925.555690Z

Подставить actual protected path. Tool проверяет SHA-256 и **read-only metadata safety** (absolute/external symlinks допускаются как archived data, не extraction instructions), читает только небольшие allowlisted fragments в memory, bounded JSON. recovery_archive_hash_and_structure=pass-metadata-only не proof safe extraction. Не выводит raw renewal/ExecStart/cert material; не устанавливает/enables services и не contacts Let's Encrypt.

Проверки:
- Historical mode: пять named renewal profiles обоих сайтов, включая www/origin. Для post-retirement --production-only: четыре active names и отсутствие retired origin.zolotoy.dev lineage. Missing active или remaining retired → known-scope failure. Historical default для старых snapshots; archived webroot authenticator и expected /var/lib/letsencrypt. Certbot поддерживает webroot_path (иногда comma-terminated ConfigObj list) или per-domain [[webroot_map]] под [renewalparams]. Для domain map precedence. Inspector принимает один однозначный matching root, выдаёт source category/Boolean, не raw path.
- Presence live certificate/fullchain/private-key paths без чтения keys.
- Deploy hook presence, archived owner/mode, executable bit, POSIX syntax и expected guarded nginx check/reload lines.
- Две backup service/timer pairs и schedules. Owner read-only подтвердил maxzolotoy-restic-check direct executable /usr/local/sbin/maxzolotoy-restic-check. Archived/live unit byte-for-byte; wrapper в архиве root-owned executable. Updated inspector проверяет exact path (не substring), regular type/owner/non-writable/executable. Extra ExecStart args separate manual review; contents/runtime dependencies не validated.
- Presence, не full crypto verification, package/systemd-state inventories.

**Static review не доказывает renewal/restore.** known_scope_checks_pass отличается от static_review_complete. Restic-check executable установлен archived unit matching live. static_review_complete=true при allowlisted PASS и без unreviewed args. Не проверены внутренние commands/env/credentials/packages/network. safe_to_apply_without_further_review всегда false. Hook требует **всю** шестистрочную shell программу включая set -eu, не отдельные matches. Unit names/script paths по ранним owner observations нужно сверять с actual recovered units. Missing member — gap, не permission fabricate.

## Read-only acceptance реального Recovery Set

Owner **успешно запустил** на protected archive source VPS. Repository maintainer/CI не имеют independent access, evidence terminal owner. Upload реального backup в CI рискует TLS private keys. **Не** attach/commit tarball.

Authorized root operator в **trusted checkout reviewed full SHA**, без config changes/unarchive keys:

```bash
# From a trusted copy of Officialsayp/zolotoy-dev-infra on the original VPS.
# The operator must verify the checkout's full SHA against the reviewed PR.
git rev-parse HEAD
sudo python3 -B scripts/recovery_archive.py \
  /var/backups/site-recovery/20261030T211925.555690Z \
  --metadata-only
sudo python3 -B scripts/review_certbot_systemd.py \
  /var/backups/site-recovery/20261030T211925.555690Z
```

Два python3 -B читают archive/manifest/selected metadata. Нет --stage-dir/--apply/--rollback-journal/network/reload/Restic write. -B отключает bytecode cache. sudo всё равно может создать normal auth/audit records; не zero OS side effects.

Expected fields recovery_archive_hash_and_structure: pass-metadata-only, known_scope_checks_pass, static_review_complete, safe_to_apply_without_further_review: false, per-domain/unit Booleans. Direct executable Restic-check установлен owner. Unexpected ExecStart args или failed/unknown fields классифицировать, **не auto-correct** production. Только redacted report/summary JSON после проверки sensitive content.

Это local copy source host, **не** замена доказанному isolated remote Restic restore и не clean-host portability/automatic ACME renewal.

## Компактный read-only report ошибок

Если full JSON велик, verified checkout; только false known checks/unresolved dependencies, без archive contents/private key/ExecStart values:

```bash
python3 -B scripts/review_certbot_systemd.py \
  /var/backups/site-recovery/20261030T211925.555690Z \
  --failures-only
```

Exit success означает report generated, **не all checks pass**. При false known_scope_checks_pass смотреть failed_known_checks. webroot_evidence_sources — counts поддерживаемых representations, не raw paths. unresolved_manual_reviews — unknown facts (например Restic-check ExecStart), не автоматически failure.

## Реальный Recovery Set — совместимость webroot (2026-10-31)

Operator запустил inspector protected live-host set. Пять profiles expected_webroot=false при остальных PASS. Старый inspector сравнивал только scalar webroot_path=/var/lib/letsencrypt; **не доказательство неправильного Certbot**. Serialization trailing comma/nested per-domain [[webroot_map]]. Updated parser поддерживает оба, map precedence, conflicts rejected.

**Confirmed:** rerun на real archive, все пять recognized webroot_map, no failed known checks. Static comparison не unattended renewal, DNS reachability, correct challenge delivery.

## Идентификация systemd executable (2026-10-31)

Owner осмотрел **реальный SHA-256-matched archive**, без raw unit output/systemd invocation. Archived maxzolotoy-restic-check.service byte-for-byte match active, один ExecStart, basename maxzolotoy-restic-check, absolute archived /usr/local/sbin program. Root-owned executable. Закрывает неизвестную **entry-point identity**, не contents/behavior.

Inspector recognizes оба wrappers, не открывает/exec Restic wrappers, не evaluate env/credential recoverability/clean Ubuntu runtime. static_review_complete=true только listed static predicates, не разрешение install/enable/merge operational changes.

## Финальный ограниченный статический аудит — PASS (owner, 2026-10-31)

Owner run review_certbot_systemd.py --failures-only, CI-reviewed commit `2a72545095111ea8a256c54da546ed26edc9d965`, protected set `20261030T211925.555690Z`:

- failed_known_checks: []
- known_scope_checks_pass: true
- static_review_complete: true
- unresolved_manual_reviews: []
- webroot_evidence_sources: 5 webroot_map, 0 webroot_path, 0 missing
- recovery_archive_hash_and_structure: pass-metadata-only
- safe_to_apply_without_further_review: false
- exit0, SSH active.

Закрыты direct executable identity maxzolotoy-restic-check и renewal parser compatibility. Selected metadata/identities/owner/mode predicates **этого inspector** PASS. Не валидирует internal commands/env/off-host creds/effective systemd sandbox/automatic renewal/clean-host restore.

**Remaining gates на том checkpoint:** independent S3/Restic credential recovery, wrapper behavior/dependencies review, complete replacement rehearsal (Nginx, releases, TLS, staging rebuild, CI, rollback), actual unattended renewal. Strict extraction blocked absolute/external links; не выводить safe_to_stage=true из metadata-only PASS. Позднейшее retirement исключает публичный staging из target.

## Controlled Certbot restore — отдельное разрешение

1. Независимо восстановить Restic password, S3/DNS control вне source VPS; подтвердить new host/security boundary.
2. Review actual Nginx HTTP-01 routing/packages. Valid HTTPS/trusted SAN обязательны до .dev cutover.
3. Выбрать authorized secure key recovery или fresh issuance. При compromise не переносить keys. HTTP-01 может fail пока DNS старый; reviewed DNS-01 возможен при supported.
4. При restore keys проверить entire chain, pairing, account/renewal permissions, symlink destinations/paths. Private staging helper ставит restrictive temporary modes, не original install perms. Не commit PEM/secrets.
5. Только после separately reviewed Nginx/TLS install проверить nginx -t, local hostname HTTPS, timer, deploy hook/renewal supervised. Actual automatic renewal — further gate.

Legacy zolotoy-dev-certificate.timer (lego) **disabled**. Не enable, не применять obsolete Caddy automatic HTTPS и не trigger production reissue в preparation. Known-good cert/config protected outside public repos for rollback.

## Controlled systemd restore — отдельное разрешение

Observed services maxzolotoy-offsite-backup.service/maxzolotoy-restic-check.service и timers. Old maxzolotoy-config-backup.timer disabled. Archive presence scripts не dependencies/security/enabled state/correct OS files.

Только disposable new VPS:
- review exact unit/wrapper, ExecStart, EnvironmentFile, User, locks, perms, runtime hardening/dependencies;
- compare packaged Certbot units с installed package, не blindly restore obsolete;
- retain protected previous units/scripts/enabled-state inventory;
- отдельное authorization install, daemon-reload, timer start/enable after syntax;
- verify remote Restic isolation/retention до write, prove new backup + isolated restore.

Rollback disable only newly introduced timers, restore reviewed prior units/enabled states. Never delete/prune original snapshots or modify current VPS in rehearsal.

[Restic wrapper inspector](restic-wrapper-dependency-review.ru.md) классифицирует dependencies без executing/secrets; не runtime proof.

## Offline CI

    python3 -m unittest discover -s tests -p 'test_*.py' -v
    python3 -m py_compile scripts/review_certbot_systemd.py

Synthetic tests не доказывают production renewal/DR. Stage order/STOP: [portable DR](portable-vps-migration.md), [private staging](recovery-archive-staging.md), [Nginx recovery](nginx-reviewed-restore.ru.md).
