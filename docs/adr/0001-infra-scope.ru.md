# ADR 0001 — Область инфраструктурного репозитория

[English](0001-infra-scope.md) · **Русский**

> Русский перевод исходного документа; технические идентификаторы, команды, исторические даты и границы доказательств сохранены.

- Статус: Accepted
- Дата: 2026-09-06

## Контекст

Каждая backend-спецификация уже требует Dockerfile, локального Compose, миграций и health checks. Отдельный infra repo полезен для межсервисных production/integration задач.

## Решение

zolotoy-dev-infra владеет cross-service deployment topology, edge routing, shared Kafka/observability, backups и operational runbooks. Service-local development infrastructure остаётся у сервисов.

## Последствия

- Один сервис независимо запускаем.
- Production Compose использует published images, не sibling source trees.
- Миграции рядом с кодом сервиса.
- Межсервисные ops changes имеют единую поверхность review.
- Некоторые config concepts намеренно существуют на local и production уровнях, но canonical ownership явное.
