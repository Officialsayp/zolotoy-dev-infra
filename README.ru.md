# personal-infra

[English](README.md) · **Русский**

> Русский перевод исходного документа; технические идентификаторы, команды, исторические даты и границы доказательств сохранены.

Общая инфраструктура VPS для [maxzolotoy.com](https://github.com/Officialsayp/maxzolotoy-com) и [zolotoy.dev](https://github.com/Officialsayp/zolotoy-dev-frontend), а также планы развёртывания [бэкенда на Go](https://github.com/Officialsayp/zolotoy-dev-backend).

Репозиторий остаётся **ориентированным на документацию backend-развёртывания**. Go Order Service уже находится в `Officialsayp/zolotoy-dev-backend`, но production backend image, проверенный Compose stack и GitOps deploy ещё не созданы. Статические сайты имеют собственные Selectel CI/CD; не дублируйте работающие workflows.

> 23.12.2026 репозиторий переименован из `zolotoy-dev-infra`. Область ответственности, VPS, идентификаторы развёртывания и исторические свидетельства сохранены.

## Ответственность

Репозиторий будет владеть:

- production/integration Docker Compose, использующим опубликованные образы сервисов;
- edge TLS и reverse proxy;
- межсервисными Docker-сетями;
- общими Kafka и observability;
- инвентарём окружений и публичных хостов;
- процедурами deployment/rollback;
- межсервисными backup/restore;
- инфраструктурными smoke checks.

Отдельные сервисы владеют собственными Dockerfile, миграциями, локальным compose.yaml, health endpoint и схемой конфигурации.

## Текущее состояние (наблюдение 2026-12-11 UTC / 2026-12-12 МСК)

Два публичных статических сайта обслуживает Nginx на одном Selectel VPS.
Cloudflare предоставляет авторитетный DNS; DNSSEC обоих доменов валидирован.
Публичный staging origin.zolotoy.dev выведен из эксплуатации; действующий технический origin maxzolotoy.com необходим для production smoke. Обе pipeline публикуют проверенные immutable artifacts с transactional smoke/rollback.

Все четыре production-сертификата Certbot успешно продлены в согласованном владельцем контролируемом тесте 11 декабря UTC; deploy hook выполнил reload Nginx, публичные серийные номера совпали. Истечение — 11 марта 2027 UTC. Штатный certbot.timer включён; естественная автономная выдача остаётся будущим наблюдением, а не результатом ручного теста. Этап 1 HSTS — max-age=604800 на всех четырёх HTTPS-именах, без includeSubDomains/preload. CSP сохранён. Семидневное наблюдение заканчивается не ранее 19 декабря 01:35:40 МСК; действующие условия перехода определяют [индекс эксплуатационной приёмки](docs/runbooks/operational-acceptance.ru.md) и [свидетельства TLS/HSTS](docs/runbooks/e2-security-drift.ru.md). Итоговые HSTS и приёмку не считать завершёнными.

Ежедневные зашифрованные Restic backups и еженедельные полные проверки внешне мониторятся; доставка тестов Email и Telegram подтверждена. Независимое локальное восстановление на ARM64 и x86_64 принято в согласованном объёме. Следующая копия обновлённой TLS/HSTS-конфигурации ещё требует подтверждения. Дополнительное усиление IAM S3 отложено владельцем с сохранением риска удаления версий; проверка паролей/MFA/восстановления аккаунтов и ещё одна репетиция на заменяющем VPS исключены, а не пройдены. См. [резервирование](docs/backups.ru.md) и [независимую репетицию](docs/runbooks/independent-recovery-rehearsal.ru.md).

Go Order остаётся в разработке. Нет подтверждённых production backend Compose, image или deployment на этом VPS. Auth, Notification и Shortener запланированы; frontend demo используют MSW. Защищённый двухсайтовый Ansible baseline и локальная репетиция не доказывают полное production-восстановление на заменяющем хосте.

## Планируемая edge topology

Frontend уже задаёт раздельные service base URLs; первый backend deployment сохраняет их границы:

```text
order-api.zolotoy.dev         -> order-service
 auth-api.zolotoy.dev         -> auth-service
notification-api.zolotoy.dev  -> notification-service
shortener-api.zolotoy.dev     -> url-shortener management API
s.zolotoy.dev                 -> url-shortener public redirect path
```

Выбор reverse proxy для backend зависит от live VPS audit: в site repos есть Caddy и Nginx profiles. Используйте подтверждённый edge и TLS/deploy contract; не форсируйте миграцию только ради backend.

Только выбранный HTTP(S) edge (Caddy или Nginx) должен открывать public 80/443 в single-VPS baseline. PostgreSQL, Redis, Kafka, Prometheus metrics и порты контейнеров остаются внутренними без явного эксплуатационного требования.

## Стратегия развёртывания

Целевая последовательность:

```text
service repository
  -> verify/test
  -> build immutable image
  -> push to container registry
  -> select/promote image tag in personal-infra
  -> production environment gate
  -> docker compose pull
  -> docker compose up -d
  -> readiness/smoke checks
  -> rollback by previous immutable image set if needed
```

Selectel Container Registry (cr.selcloud.ru/<registry>/...) — предпочтительный кандидат при начале backend deployment. Зафиксируйте окончательный выбор registry перед первым production workflow.

## Документация

- [Индекс приёмки и оставшиеся этапы](docs/runbooks/operational-acceptance.ru.md)
- [Независимая репетиция восстановления](docs/runbooks/independent-recovery-rehearsal.ru.md)
- [Recovery health monitoring](docs/runbooks/recovery-health.ru.md)
- [Account security и backup deletion resistance](docs/runbooks/account-and-backup-access.ru.md)
- [CSP/HSTS и drift](docs/runbooks/e2-security-drift.ru.md)
- [Performance/accessibility audit](docs/runbooks/public-web-performance.ru.md)
- [Архитектура](docs/architecture.ru.md)
- [Модель окружений](docs/environments.ru.md)
- [План развёртывания](docs/deployment-plan.ru.md)
- [Security baseline](docs/security.ru.md)
- [VPS security hardening](docs/runbooks/vps-security-hardening.ru.md)
- [Nginx default-reject](docs/runbooks/nginx-default-reject.ru.md)
- [Observability](docs/observability.ru.md)
- [Backup/restore](docs/backups.ru.md)
- [Bootstrap Selectel](docs/runbooks/bootstrap-selectel.ru.md)
- [Ansible bootstrap](docs/runbooks/web-vps-bootstrap.ru.md)
- [Offline archive validation](docs/runbooks/recovery-archive-staging.ru.md)
- [Reviewed Nginx restore](docs/runbooks/nginx-reviewed-restore.ru.md)
- [Certbot/systemd recovery](docs/runbooks/certbot-systemd-recovery.ru.md)
- [Restic wrapper dependency review](docs/runbooks/restic-wrapper-dependency-review.ru.md)
- [Independent macOS restore](docs/runbooks/independent-macos-restic-restore.ru.md)
- [Read-only VPS audit](docs/runbooks/current-vps-operational-check.ru.md)
- [Release retention review](docs/runbooks/release-retention-audit.ru.md)
- [Версии пакетов VPS](inventory/web-vps-observed-packages.yaml)
- [Deployment runbook](docs/runbooks/deploy.ru.md)
- [Rollback runbook](docs/runbooks/rollback.ru.md)
- [Portable VPS migration](docs/runbooks/portable-vps-migration.ru.md)
- [ADR](docs/adr/README.ru.md)
- [Источники](docs/references.ru.md)
- [Инвентарь сервисов](inventory/services.yaml)
- [Шаблон PR](.github/pull_request_template.ru.md)

- [Вывод публичного staging](docs/runbooks/retire-selectel-staging.ru.md)
- [Инструкции агентам](AGENTS.ru.md)

Все 36 исходных Markdown-документов имеют русскую и английскую версии. Исторические даты и границы доказательств сохраняются; оригинальные операционные документы остаются источниками истины.

## Проверка

Документация проверяется Python; синтаксис web VPS baseline — закреплённым Ansible Core на CI runner:

```bash
python scripts/check_docs.py
python3 -m venv .venv
.venv/bin/python -m pip install -r iac/requirements.txt
.venv/bin/ansible-playbook --syntax-check iac/web-baseline.yml
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 -m py_compile scripts/recovery_archive.py
python3 -m py_compile scripts/restore_nginx.py
python3 -m py_compile scripts/review_certbot_systemd.py
python3 -m py_compile scripts/review_backup_wrappers.py
git diff --check
```

При появлении активных Compose/edge/IaC файлов расширяйте verification в той же правке (docker compose config, caddy validate, terraform validate) и фиксируйте точную команду.

## Секреты не хранятся в Git

Не коммитьте production .env, SSH private keys, JWT signing keys, DB passwords, registry tokens, backup credentials или TLS private keys. См. [политика безопасности](docs/security.ru.md).

## Просмотр и использование

Можно изучать реализацию для оценки кандидата без согласования. [Для повторного использования нужно разрешение](COPYRIGHT.txt), если иное не предусмотрено законом или действующими условиями.
