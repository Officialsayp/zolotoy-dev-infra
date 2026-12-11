# Проверенное восстановление конфигурации Nginx — только чистый хост

[English](nginx-reviewed-restore.md) · **Русский**

> Перевод исходного документа; команды и блоки конфигурации сохранены без изменений.

Статус: **синтетические Python-тесты в CI; реальный заменяющий VPS ещё не проверен**.
Защищённая вторая фаза после [Ubuntu baseline](web-vps-bootstrap.md) и [private archive staging](recovery-archive-staging.md).

## Почему установка отделена

Проверенный 2026-10-31 Selectel VPS использует Nginx, njs, headers-more, Certbot и Restic. Recovery archive включает оба production сайта, TLS directories и systemd units, но **восстанавливать весь архив непосредственно в "/" небезопасно**. Имена, permissions, versions, secrets, symlinks, service dependencies, firewall и существующие файлы проверяются на replacement host.

[Инструмент Nginx config](../../scripts/restore_nginx.py) поддерживает только **regular non-key files внутри `etc/nginx/`** из уже validated privately staged архива. **Остальная конфигурация отдельно:**

- Let's Encrypt/Certbot certs, private keys, renewal configs/webroot: [offline Certbot/systemd recovery review](certbot-systemd-recovery.md) до ручного разрешённого восстановления secrets и version-aware install; PEM keys не экспортировать в GitHub/CI artifacts.
- systemd units/timers и firewall: review actual dependencies, permissions, command paths до separate approved installation. Tool не устанавливает/включает services/timers.
- Site release trees: существующие verified deploy/restore workflows; не копировать production symlinks вслепую.
- /etc/nginx/sites-enabled/* может содержать symlinks. Tool исключает их; оператор проверяет и воссоздаёт нужные links. Не удаляет stale default sites и не восстанавливает includes вне etc/nginx.
- Private /root/.config/restic/maxzolotoy.env восстанавливается out of band, не из GitHub/logs/untrusted channel.

## Шаг 1: read-only inventory и план утверждения

Доверенный terminal на **новом изолированном VPS**, после validation Recovery Set и staging в operator-controlled 0700 temporary dir. Пример (подставить actual private path):

```bash
python3 scripts/restore_nginx.py \
  --stage /var/tmp/recovery-reviewed-20261030
```

Выводит JSON **candidate** regular files Nginx и SHA-256. **Не означает, что все candidates надо установить.** Независимо изучить actual contents только в secure trusted session; сравнить с active repository Nginx/njs profile и new OS packages. Исключить Caddy-era references, unknown include, credentials, unexpected proxy targets, duplicate vhosts.

Сохранить selected reviewed JSON локально **вне Git**, пример:

```json
{
  "schema": 1,
  "files": [
    {
      "path": "etc/nginx/nginx.conf",
      "sha256": "<the actual reviewed 64-hex-digit SHA-256>"
    }
  ]
}
```

Это **пример формата**, не реальный verified digest. Записывать только actual hashes inventory после проверки точных bytes. Plan в protected directory; не коммитить production-specific configs или secrets.

Проверить selection **без изменения Nginx**:

```bash
python3 scripts/restore_nginx.py \
  --stage /var/tmp/recovery-reviewed-20261030 \
  --plan /secure/recovery/nginx-reviewed.json
```

Inspector требует exact SHA-256; отклоняет duplicate, oversized, unexpected, symlinked, traversal, hidden, private-key, out-of-scope files.

## Шаг 2: явно разрешённая установка до cutover

Apply ниже — **операционная запись, НЕ запускать на существующем Selectel VPS**. Только уполномоченный оператор после review new/empty host, inventory, backup и rollback.

Предпосылки:

1. Original production/staging current pointers **не существуют** на new host. Любой, включая dangling symlink, abort. Это защитный барьер, не универсальный live-host detector.
2. Selected config проверен относительно installed module versions, expected DNS и recovered TLS paths.
3. Parent каждого destination существует, не symlink. Non-file source/target отклоняются. Missing directories — отдельный утверждённый шаг.
4. New host имеет valid nonsecret baseline и /usr/sbin/nginx. Missing TLS может вызвать nginx -t failure; sensitive materials отдельно. Installer откатывает при failure.
5. /var/backups/site-recovery существует, root-only, хватает места для current config versions.
6. SSH, host identity и provider console проверены отдельно.

```bash
sudo python3 scripts/restore_nginx.py \
  --stage /var/tmp/recovery-reviewed-20261030 \
  --plan /secure/recovery/nginx-reviewed.json \
  --apply \
  --confirm-host "$(hostname)"
```

Script берёт exclusive local lock, проверяет все файлы до изменений, сохраняет root-only copies и JSON rollback journal в /var/backups/site-recovery/nginx-review-*, атомарно устанавливает только explicitly listed files mode0644, выполняет nginx -t.

При failure пытается вернуть изменённые и удалить новые файлы. При успехе печатает protected journal path. **Не reload Nginx, не активирует sites/DNS.** Crash/power loss требует manual inspection; rollback не неразрывная DB transaction.

## Шаг 3: опциональный rollback до cutover

До activation releases (нет current pointers) оператор может явно восстановить prior Nginx files. Использовать фактически напечатанный apply journal, не угаданный:

```bash
sudo python3 scripts/restore_nginx.py \
  --rollback-journal /var/backups/site-recovery/nginx-review-REVIEWED-ID \
  --confirm-host "$(hostname)"
```

Rollback сверяет installed files с exact hashes original reviewed plan, проверяет restored syntax. Отклоняет intervening edits или наличие site pointers. Если validation rollback fails, пытается вернуть candidate и abort. **Не reload/restart**. Root-only journal сохранять до полного restore/smoke/rollback replacement host.

## Оставшиеся этапы clean-host restore

Tool намеренно не заявляет полного восстановления VPS. Отдельно согласованные фазы:

1. Независимо восстановить/install Let's Encrypt private material и ACME account/renewal, проверить Certbot paths и executable reload hook.
2. Review/restore systemd units/scripts; timers только после dependency/secret validation.
3. Install/verify Nginx include symlinks, nginx -t, activate в approved rollback-ready операции.
4. Rebuild оба production release; исключить retired origin.zolotoy.dev vhosts/cert refs даже из старых backups. [Retirement](retire-selectel-staging.ru.md).
5. Реальные external TLS, CI/CD, offsite backups, restore и rollback на replacement до DNS cutover.

Synthetic checks без VPS:

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 -m py_compile scripts/restore_nginx.py
```

Источник evidence: [portable VPS recovery](portable-vps-migration.md).
