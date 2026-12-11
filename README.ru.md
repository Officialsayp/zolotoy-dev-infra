# zolotoy-dev-infra

[English](README.md) · **Русский**

> Русский перевод исходного документа; технические идентификаторы, команды, исторические даты и границы доказательств сохранены.

Инфраструктура межсервисной интеграции и развёртывания backend-портфолио `zolotoy.dev`.

Репозиторий остаётся **ориентированным на документацию backend-развёртывания**. Go Order Service уже находится в `Officialsayp/zolotoy-dev-backend`, но production backend image, проверенный Compose stack и GitOps deploy ещё не созданы. Статические сайты имеют собственные Selectel CI/CD; не дублируйте работающие workflows.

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

## Текущее состояние (наблюдение 2026-12-10 UTC)

Два публичных статических сайта обслуживает Nginx на одном Selectel VPS. Cloudflare — авторитетный DNS; публичный staging origin.zolotoy.dev выведен из эксплуатации и не должен восстанавливаться. Технический origin maxzolotoy.com нужен для production smoke. Обе release pipeline публикуют проверенные immutable artifacts и выполняют transactional smoke/rollback. Четыре production TLS lineages используют Certbot; реальное unattended renewal ещё предстоит наблюдать. Ежедневные зашифрованные Restic backups и еженедельные проверки внешне мониторятся. См. [индекс эксплуатационной приёмки](docs/runbooks/operational-acceptance.ru.md): доказательства, область, оставшиеся gates и источники.

Go Order остаётся в разработке. Нет подтверждённых production backend Compose, image или deployment на VPS. Auth, Notification и Shortener запланированы; frontend demo используют MSW. Защищённый двухсайтовый Ansible baseline прошёл disposable Ubuntu 26.04 CI, но не полный replacement-host recovery. См. [независимую репетицию восстановления](docs/runbooks/independent-recovery-rehearsal.ru.md).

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
  -> select/promote image tag in zolotoy-dev-infra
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
- [Recovery health monitoring — EN](docs/runbooks/recovery-health.md)
- [Account security и backup deletion resistance — EN](docs/runbooks/account-and-backup-access.md)
- [CSP/HSTS и drift](docs/runbooks/e2-security-drift.ru.md)
- [Performance/accessibility audit — EN](docs/runbooks/public-web-performance.md)
- [Архитектура](docs/architecture.ru.md)
- [Модель окружений](docs/environments.ru.md)
- [План развёртывания](docs/deployment-plan.ru.md)
- [Security baseline — EN](docs/security.md)
- [VPS security hardening — EN](docs/runbooks/vps-security-hardening.md)
- [Nginx default-reject — EN](docs/runbooks/nginx-default-reject.md)
- [Observability — EN](docs/observability.md)
- [Backup/restore — EN](docs/backups.md)
- [Bootstrap Selectel — EN](docs/runbooks/bootstrap-selectel.md)
- [Ansible bootstrap — EN](docs/runbooks/web-vps-bootstrap.md)
- [Offline archive validation — EN](docs/runbooks/recovery-archive-staging.md)
- [Reviewed Nginx restore — EN](docs/runbooks/nginx-reviewed-restore.md)
- [Certbot/systemd recovery — EN](docs/runbooks/certbot-systemd-recovery.md)
- [Restic wrapper dependency review — EN](docs/runbooks/restic-wrapper-dependency-review.md)
- [Independent macOS restore — EN](docs/runbooks/independent-macos-restic-restore.md)
- [Read-only VPS audit — EN](docs/runbooks/current-vps-operational-check.md)
- [Release retention review — EN](docs/runbooks/release-retention-audit.md)
- [Версии пакетов VPS](inventory/web-vps-observed-packages.yaml)
- [Deployment runbook](docs/runbooks/deploy.ru.md)
- [Rollback runbook](docs/runbooks/rollback.ru.md)
- [Portable VPS migration — EN](docs/runbooks/portable-vps-migration.md)
- [ADR](docs/adr/README.ru.md)
- [Источники](docs/references.ru.md)
- [Инвентарь сервисов](inventory/services.yaml)
- [Шаблон PR](.github/pull_request_template.ru.md)

Ссылки с отметкой EN ведут к пока непереведённым оригиналам; не являются готовыми русскими версиями. Правила AGENTS.md также пока на английском.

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

Не коммитьте production .env, SSH private keys, JWT signing keys, DB passwords, registry tokens, backup credentials или TLS private keys. См. [security](docs/security.md).

## Лицензия

Лицензия не добавлена: условия reuse ещё явно не выбраны.
