# Архитектура инфраструктуры

[English](architecture.md) · **Русский**

> Русский перевод исходного документа; технические идентификаторы, команды, исторические даты и границы доказательств сохранены.

## Первая production-like цель

Один Selectel VPS с Docker Compose — намеренная первая цель. Достаточен для демонстрации deployment, networking, observability и recovery, при этом понятен и управляем одним разработчиком.

```mermaid
flowchart TB
    Internet --> C[Selected HTTP edge :80/:443]
    C --> O[order-service]
    C --> A[auth-service]
    C --> N[notification-service API]
    C --> S[url-shortener]
    C --> SR[url-shortener redirect]

    O --> OP[(Order DB)]
    O --> K[(Kafka)]
    A --> AP[(Auth DB)]
    A --> AR[(Auth Redis)]
    K --> N
    N --> NP[(Notification DB)]
    S --> SP[(Shortener DB)]
    S --> RR[(Shortener Redis)]

    P[Prometheus] --> O
    P --> A
    P --> N
    P --> S
    G[Grafana] --> P
```

Компоненты показывают целевые ответственности. Добавляются только после реализации соответствующего сервиса.

## Сетевые зоны

### Public edge

Только выбранный Caddy/Nginx открывает host ports 80/443. Public DNS связывает service hostnames с VPS при готовности сервиса.

### Application network

Контейнеры общаются по Docker DNS/service name. Internal app ports не публикуются на хост без временной документированной диагностики.

### Data network

PostgreSQL/Redis/Kafka доступны только авторизованным application/ops containers. Kafka UI/Mailpit — local/integration conveniences, не internet-facing production.

## Edge host mapping

Первичная схема следует runtime config frontend:

- order-api.zolotoy.dev → Order HTTP API;
- auth-api.zolotoy.dev → HTTP API сервиса Auth;
- notification-api.zolotoy.dev → API чтения и администрирования Notification;
- shortener-api.zolotoy.dev → API управления Shortener;
- s.zolotoy.dev → публичный путь перенаправления коротких ссылок.

Выбранный edge завершает HTTPS и обновляет сертификаты по проверенной config. Не публиковать DNS до readiness upstream.

## Владение storage

Сервис владеет schema и migrations. Infra migration не создаёт cross-service FK/joins. Один физический PostgreSQL можно рассмотреть ради VPS efficiency только при logical DB/user isolation и backup/restore boundaries; нужен ADR по измерениям.

Redis также service-owned. Kafka — shared transport; topic names/schema/versioning принадлежат producer/consumer, а не скрыты только в Compose.
