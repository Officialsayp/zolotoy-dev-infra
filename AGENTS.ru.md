# AGENTS.md — personal-infra

[English](AGENTS.md) · **Русский**

> Перевод исходного документа; технические значения, даты и ограничения сохранены.

Инструкции репозитория общей персональной инфраструктуры maxzolotoy.com и zolotoy.dev, включая будущие backend-сервисы.

## Область и приоритет инструкций

- Соблюдать системные инструкции, инструкции разработчика и инструментов, затем явные указания пользователя.
- Этот файл действует во всём репозитории; читать более узкие AGENTS.md / AGENTS.override.md при появлении.
- Начинать с git status --short, относящихся diff и runbook/ADR затронутого окружения.
- Сохранять работу пользователя и вносить минимальное связное операционное изменение.
- Инфраструктурные планы не доказывают production state. Перед операциями проверить live state.

## Владение источниками

| Область | Владелец/источник |
| --- | --- |
| Business/API behavior | Service repository / canonical OpenAPI |
| Dockerfile, миграции, local Compose | Service repository |
| Frontend runtime/base URLs | Officialsayp/zolotoy-dev-frontend |
| Системные границы | Officialsayp/zolotoy-dev |
| Production/integration topology, edge, shared ops | Этот репозиторий |
| Actual deployed state | Active config + runbook + live verification |

Не реализовывать business logic здесь и не превращать infra config в скрытый API contract.

## Правило bootstrap

До backend image репозиторий documentation-first. Не добавлять фиктивный production Compose несуществующих images/ports для внешней полноты. Runnable artifacts только при validation реальными contracts/health endpoints.

Исключение для существующих статических сайтов: iac/web-baseline.yml — guarded **частичный** clean-host package/user/directory bootstrap по реальному VPS inventory. Не заменяет running VPS, не deploy sites и не означает готовность backend. Ansible syntax в CI; никогда apply к host с live release pointers, требуется explicit operator consent.

scripts/recovery_archive.py проверяет **предоставленный пользователем уже восстановленный** Recovery Set и может stage archive только в новом private /tmp или /var/tmp с explicit acknowledgement. Не устанавливает live configs, не выдаёт certs, не получает S3 secrets. Не выдавать synthetic CI за complete clean-host restore, не раскрывать extracted private keys в artifacts.

restore_nginx.py — отдельный **только new-host** operator-approved tool для SHA-256-reviewed non-key Nginx configs. Default read-only. Apply требует root, exact hostname confirmation, отсутствия всех current pointers. nginx -t, root-only rollback journal, без reload. Certbot private keys, systemd activation и live cutover — отдельный review.

review_certbot_systemd.py проверяет selected metadata из verified locally protected Recovery Set без extraction keys, raw config values или service execution. Не расширять до auto TLS key installation, Certbot renewal, enable timers или live VPS modification без отдельного разрешения.

## Целевые принципы

- Один Selectel VPS + Docker Compose — первая production-like цель; Kubernetes/Helm stretch, не prerequisite.
- Edge выбирать после проверки VPS: репозитории содержат Caddy и Nginx. Использовать verified active edge, TLS renewal/rollback; не копировать чужие IP/domains/secrets, не мигрировать ради consistency.
- Только edge ports публичны; DB, Redis, Kafka, internal metrics/admin tooling private/internal без явного обоснования.
- Сервисы independently runnable. Repo использует built images, не единственная dev environment.
- Сохранять service data ownership; physical consolidation не допускает cross-service tables/migrations/direct SQL.
- Kafka — общая инфраструктура интеграции; семантика потребителей и обработка событий остаются в коде сервисов.
- Shared observability может включать Prometheus/Grafana, при instrumentation OTel Collector. Не добавлять ELK/Loki/Tempo/ClickHouse для архитектурной декорации.

## Секреты и безопасность

- Никогда не коммитить secrets: real .env, SSH keys, JWT signing keys, DB passwords, registry credentials, S3/Restic credentials, TLS private keys вне Git.
- Предпочитать Docker Compose secrets/file mounts вместо широких environment variables при поддержке service config. Host secret files с ограниченными правами.
- В GitHub Actions используйте минимальные `permissions`, GitHub Environments для проверок допуска и секретов production, неизменяемые полные SHA коммитов для сторонних Actions при добавлении workflow.
- Не expose Portainer, Kafka UI, Prometheus, Grafana/DB ports публично по умолчанию.
- Избегать tls_insecure_skip_verify, wildcard firewall и privileged containers без explicit threat/operational justification.

## Безопасность развёртывания

Операционные записи требуют explicit authorization. До production change:

1. Определить affected services/data.
2. Зафиксировать deployed image/config set.
3. Validate config local/CI.
4. Проверить backup/restore implications schema changes.
5. Один production concurrency lane.
6. Readiness/external smoke.
7. Исполнимый rollback path.

docker compose up -d success не readiness. Service readiness и user-visible/API smoke.

Никогда force-push, delete production resources, prune volumes, reset DB, rotate keys или modify DNS без разрешения конкретной destructive/external action.

## Дисциплина изменений

- Обновлять ADR при durable architecture choice (edge, registry, deploy model, data topology), не routine version bump.
- Runbook при изменении actual deployment/recovery.
- Production images immutable digest/Git-SHA tags, не latest для rollback-critical.
- Production override/compose вместо source bind mounts; код в images.
- Resource limits/healthchecks/restart по measured needs, не выдумывать.

## Проверка

Bootstrap/docs:

```bash
python scripts/check_docs.py
git diff --check
```

Когда соответствующие файлы существуют:

```bash
docker compose config
# Caddy edge only: caddy validate --config <Caddyfile> --adapter caddyfile
# Nginx edge only: nginx -t -c <nginx.conf>
```

Terraform validation только при введении Terraform. Честно сообщать unavailable checks, не выдавать static validation за deploy/restore test.

## Поддержка инструкций

Основаны на Officialsayp/maxzolotoy-com/AGENTS.md (runbooks, rollback, secrets, live verification) и Officialsayp/zolotoy-dev-frontend/AGENTS.md (source hierarchy, bounded reading, explicit TBD, focused verification). Здесь durable rules, подробности в docs/.

## Языки документации

Оригиналы English и соответствующие Russian *.ru.md. Сохранять commands, paths, code, identifiers, dated evidence, safety gates. Переводы не независимые операционные authority; сверять original runbooks и current evidence до apply. Обновлять оба языка вместе, сохранять успешную проверку наличия обеих языковых версий. Не переносить private handoff/secrets.
