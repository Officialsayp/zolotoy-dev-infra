# План развёртывания

[English](deployment-plan.md) · **Русский**

> Русский перевод исходного документа; технические идентификаторы, команды, исторические даты и границы доказательств сохранены.

## Почему ещё нет deploy workflow

Backend repo существует (Officialsayp/zolotoy-dev-backend), Order разрабатывается, но нет проверенного production image/ready-to-deploy Compose contract. Live workflow сегодня потребовал бы выдумать image digests, readiness или credentials. Сохранять docs/review gates до первого real service image и contract.

## Жизненный цикл образов

Рекомендуемая модель при service CI:

1. CI сервиса: formatting/lint/tests/build/security.
2. Собрать container image.
3. Push в выбранный registry с immutable Git-SHA-derived tag.
4. Опциональный читаемый release tag, не deploy mutable latest.
5. Записать/promote desired immutable image set здесь.
6. Deploy через GitHub production Environment или явно разрешённый manual run.
7. Readiness и external smoke.
8. Сохранить previous immutable image set для rollback.

Selectel Container Registry — естественный кандидат: Docker CLI login/push/pull cr.selcloud.ru/<registry>/... . Зафиксировать выбор перед production workflow secrets/variables.

## Compose model

Docker рекомендует environment-specific Compose overrides. Предпочтительны base integration definition и production override, не bind-mount исходников в production containers.

Будущие active files **позднее**, не placeholders сейчас (Nginx вместо Caddy при соответствующем live edge audit):

```text
compose.yaml
compose.production.yaml
deploy/<selected-edge>/validated-config
observability/prometheus/prometheus.yml
observability/grafana/provisioning/...
```

Добавлять только файлы, валидируемые с реальными images/config.

## GitHub Actions baseline

При появлении deploy automation (два website pipelines отдельны, не дублировать):

- permissions: contents: read без реальной необходимости большего;
- GitHub Environment production для secrets/gates;
- concurrency — один production deploy;
- pin third-party Actions на проверенные full commit SHAs;
- не echo credentials;
- short-lived/scoped registry credentials где доступны;
- verify/build отдельно от deploy;
- push to main deployment behavior явно описать README/AGENTS перед включением.
