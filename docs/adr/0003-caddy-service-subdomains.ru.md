# ADR 0003 — Caddy edge с сервисными поддоменами

[English](0003-caddy-service-subdomains.md) · **Русский**

> Русский перевод исходного документа; технические идентификаторы, команды, исторические даты и границы доказательств сохранены.

- Статус: Accepted for the first backend deployment
- Дата: 2026-09-06

> **Примечание повторной проверки (2026-10-31):** исходный предпочтительный backend edge, не подтверждённое описание нынешнего VPS. В site repos есть Caddy и Nginx. Сохраняйте принятое историческое решение; другой active backend edge требует live-state audit и нового superseding ADR, не незаметного переписывания записи.

## Контекст

Frontend env template уже задаёт отдельные public base URLs Order/Auth/Notification/Shortener и s.zolotoy.dev. Тогдашний saypix VPS workflow подтвердил Caddy как знакомый владельцу HTTPS edge.

## Решение

Использовать Caddy как первый Selectel edge и сохранять service-specific hostnames. Не вводить api.zolotoy.dev gateway до конкретного требования.

## Последствия

- Frontend config согласуется с service registry.
- TLS/routing failures изолированы hostname сервиса.
- Browser CORS/credentials должны быть корректны для cross-origin API.
- Caddy — инфраструктура, не business authorization.
- Будущий same-origin/API-gateway требует ADR и frontend config update.
