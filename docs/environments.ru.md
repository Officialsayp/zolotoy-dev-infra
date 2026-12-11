# Окружения

[English](environments.md) · **Русский**

> Русский перевод исходного документа; технические идентификаторы, команды, исторические даты и границы доказательств сохранены.

## Локальная разработка сервиса

Владение сервисного репозитория. Его Compose должен запускать непосредственные PostgreSQL/Redis/Kafka dependencies для сфокусированной разработки.

## Межсервисная интеграция

Владение здесь, когда два или более реальных service images/contracts нужно проверить вместе. Может включать Kafka, shared observability и routing, но потребляет образы вместо пересборки sibling source.

## Production-like Selectel

Запланировано, не активно на этапе bootstrap.

Принципы:

- immutable image versions;
- один контролируемый deployment одновременно;
- только подтверждённый active HTTP(S) edge публичен по умолчанию;
- secrets вне Git;
- backup persistent volumes до рискованных schema/deploy;
- readiness и external smoke после deployment;
- документированный previous image/config set для rollback.

## Frontend

Независимо развёртываем, есть Cloudflare/Selectel tooling. Проверять live DNS, active host и certificate management до выводов о production. Backend service DNS вводится постепенно при mock mode.

Решение владельца 2026-12-09 выводит standalone public origin.zolotoy.dev mock staging. Использовать isolated CI/local fixtures для pre-release. Будущий backend integration/staging — отдельное архитектурное решение; не создавать legacy account/host/directories. [Retirement runbook](runbooks/retire-selectel-staging.md).
