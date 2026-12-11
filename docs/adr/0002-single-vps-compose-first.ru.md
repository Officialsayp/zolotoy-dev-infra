# ADR 0002 — Сначала single-VPS Docker Compose

[English](0002-single-vps-compose-first.md) · **Русский**

> Русский перевод исходного документа; технические идентификаторы, команды, исторические даты и границы доказательств сохранены.

- Статус: Accepted
- Дата: 2026-09-06

## Контекст

Цель — портфолио для интервью, не production marketplace с кластером. Планируемый stack: Go services, PostgreSQL/Redis/Kafka и observability.

## Решение

Начать production-like deployment на одном Selectel VPS с Docker Compose. Размер VPS выбирать только по измерениям реальных сервисов. Kubernetes/Helm — stretch goal.

## Последствия

- Deployment/recovery остаётся объяснимым.
- Resource contention видим и измерим.
- Отказ хоста — single point of failure, приемлемый для baseline портфолио.
- Scaling/HA — архитектурные темы, а не искусственная сложность.
- Границы сервисов логически сохраняются на одном хосте.
