# Runbook — откат backend deployment

[English](rollback.md) · **Русский**

> Русский перевод исходного документа; технические идентификаторы, команды, исторические даты и границы доказательств сохранены.

Статус: каркас процедуры до active production manifests.

## Единица rollback

Откат — к **предыдущему immutable image/config set**, не latest.

## Процедура

1. Остановить дальнейшие deploy attempts.
2. Определить application-only, edge config, dependency или data/schema failure.
3. При обратной совместимости схемы вернуть предыдущие image references и redeploy.
4. Проверить readiness и representative external requests.
5. При несовместимой миграции не откатывать image вслепую; следовать database recovery plan миграции.
6. Зафиксировать сбой и фактический recovery result.

## Безопасность данных

Не использовать `docker compose down -v`, удаление named volumes, очистку БД или prune production storage для routine rollback. Это destructive actions с отдельным явным разрешением.
