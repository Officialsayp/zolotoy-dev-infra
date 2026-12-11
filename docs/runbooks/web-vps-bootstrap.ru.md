# Базовая настройка web VPS — только новый хост

[English](web-vps-bootstrap.md) · **Русский**

> Перевод исходного документа; команды и блоки конфигурации сохранены без изменений.

Статус: **воспроизводимый baseline пакетов/пользователей/каталогов первой фазы**, НЕ полная реконструкция рабочих сайтов, проверенное VPS provisioning или provider-specific Terraform. Создан 2026-10-31 после предоставленного владельцем осмотра Selectel host.

## Доказательства и топология

Существующий VPS Ubuntu **26.04.1 LTS**, **x86_64**, active **Nginx**, Certbot renewal, Restic offsite. Нужны **njs**, **headers-more**, **stream**. Точные наблюдавшиеся версии в [inventory](../../inventory/web-vps-observed-packages.yaml).

Caddy **неактивен**, намеренно не устанавливается bootstrap. Current VPS **без Docker**. Go backend Compose, DB, Kafka здесь **не развёрнуты**, playbook их не вводит.

## Область Ansible phase-one

Reviewed [web baseline playbook](../../iac/web-baseline.yml) только:

1. Проверяет Ubuntu 26.04 x86_64, требует explicit approval вне check mode.
2. Отклоняет hosts с любыми существующими current pointers (production/staging).
3. Устанавливает базовый набор пакетов из репозиториев Ubuntu: Nginx с модулями njs/headers-more/stream, Certbot, Restic и зависимости эксплуатационных инструментов CLI.
4. Создаёт отдельные locked-password unprivileged deploy (Saypix) и zolotoyprod (frontend), primary groups, без supplementary groups. Retired zolotoydeploy не provision. **Не** authorizes SSH keys и не grants sudo.
5. Создаёт reviewed production release parents и root-only recovery-dir placeholder.

Это **идемпотентный частичный bootstrap**, не полный immutable image rebuild. Package versions используют state: present, не exact historical patch pins: версии 2026-10-31 — evidence, clean Ubuntu mirror может иметь более новые security updates. Проверять Nginx module compatibility на новом хосте.

Package task policy_rc_d: 101 подавляет package-triggered starts, не устанавливает firewall и не доказывает отсутствие listeners. Новый VPS изолировать от production DNS/public traffic restrictive provider security group. Package task останавливается, не удаляет автоматически existing packages; конфликт Chrony с preinstalled time-sync проверить на disposable host до separate approved transition. Не включает UFW, не выдаёт/переиспользует TLS, не пишет Nginx config, не устанавливает recovery jobs, не reload services, не копирует credentials и не меняет old host.

Оба site parents и releases dirs — empty placeholders mode0755 с соответствующей deploy identity. Read-only 2026-12-10 подтвердило matching owner/group/mode обеих пар, separate deploy locks0600, active Chrony/Rsyslog/AppArmor packages. Names включены в baseline; historical numeric UID/GID не принуждаются, lock/current не копируются. Согласовать ownership по identity до deployment workflows. Placeholders не production releases. Legacy staging pointer остаётся safety guard против apply на old live host.

## Controller requirements и безопасный CI

Доверенная operator machine Python >=3.12 и pinned ansible-core==2.21.5 из [requirements](../../iac/requirements.txt). Рекомендуется venv. Не запускать на current Selectel.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r iac/requirements.txt
.venv/bin/ansible-playbook --syntax-check iac/web-baseline.yml
```

Создать **private uncommitted inventory**, например /secure/path/recovery.ini (заменить NEW_HOST_IP и user):

```ini
[web_recovery]
recovery-node ansible_host=NEW_HOST_IP ansible_user=ubuntu
```

Пример **read-only** check isolated replacement:

```bash
.venv/bin/ansible-playbook -i /secure/path/recovery.ini \
  --check iac/web-baseline.yml
```

Check mode **не** real install/restore test. apt module может требовать python3-apt на minimal image; устранить prerequisites до approved apply. Controller: verified SSH host key, trusted sudo on new host, без StrictHostKeyChecking=no.

Только **новый disposable host**, после успешного check и подтверждения secure provider console/rollback, explicit approval:

```bash
.venv/bin/ansible-playbook -i /secure/path/recovery.ini \
  iac/web-baseline.yml -e web_bootstrap_approved=true
```

Site-pointer guard отклоняет existing production host. Изменением code его можно обойти; это не универсальная production protection.

## Не выполненные manual/future IaC этапы

1. Out-of-band independent access Restic password, S3 credentials, DNS/provider control, trusted SSH/deploy keys. Без secrets в Git.
2. Restore reviewed Recovery Set в isolated path, validate manifest/hash/names/permissions/symlink destinations до selective install.
3. Reinstall/verify actual Nginx wrapper/njs, active configs, Certbot renewal/reload hook; nginx -t, hostname HTTPS smoke. .dev TLS готов до DNS cutover.
4. Restore/rebuild оба production releases с atomic current. Не recreate retired public staging; [retirement](retire-selectel-staging.ru.md) для older archive.
5. Restore systemd jobs/timers, offsite credentials/monitoring. Recheck snapshot access **с нового хоста**.
6. Real CI/CD, rollback, authorized DNS cutover. До rehearsal **zero downtime/full IaC не доказаны**.

Для отдельного pre-cutover Nginx install/rollback [reviewed restore](nginx-reviewed-restore.ru.md), не восстанавливает keys/systemd. [Offline Certbot/systemd](certbot-systemd-recovery.md) до separate activation.

Ссылки: [portable DR](portable-vps-migration.md), [backup evidence](../backups.md).

## Disposable package/bootstrap test — F2 preparation

Ubuntu 26.04 CI container дополнительно запускает playbook на local ephemeral inventory без production credentials/network target/live-site mount. Fixture проверяет authorization rejection, обе locked identities, directory owners/modes, второй idempotent check-mode, rejection dangling current. Package install только внутри disposable container. Частичный test packages/users/dirs, не restored VM, systemd/AppArmor runtime, actual archive recovery, HTTPS/DNS cutover. Не apply на original VPS и не ослаблять guards ради CI.
