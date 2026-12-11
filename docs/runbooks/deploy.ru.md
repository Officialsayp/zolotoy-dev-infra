# Runbook — развёртывание backend stack

[English](deploy.md) · **Русский**

> Русский перевод исходного документа; технические идентификаторы, команды, исторические даты и границы доказательств сохранены.

Статус: каркас процедуры до активных Compose/workflows.

## До deployment

- подтвердить явное разрешение;
- определить нужные immutable image tags/digests;
- зафиксировать deployed image/config set;
- проверить repo/config checks;
- оценить совместимость DB migrations и необходимость backup;
- подтвердить production environment secrets без вывода.

## Deployment

Ожидаемая будущая single-host схема:

```bash
docker compose -f compose.yaml -f compose.production.yaml pull
docker compose -f compose.yaml -f compose.production.yaml up -d
```

Точные filenames/services должны соответствовать реальной committed config, прежде чем это станет действующей инструкцией.

## Проверка

Не ограничиваться состоянием контейнеров. Проверить Compose health, readiness каждого сервиса, подтверждённый active HTTP(S) edge и TLS публичного hostname, representative API request, Kafka/DB/Redis health при наличии, Prometheus target health после появления observability.

Фиксировать partial failure и использовать rollback runbook вместо накопления непроверенных правок.
