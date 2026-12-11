# План наблюдаемости

[English](observability.md) · **Русский**

> Перевод исходного документа; даты, технические значения и ограничения сохранены.

Backend-спецификации последовательно требуют структурированных логов и инструментирования на базе Prometheus/OpenTelemetry. Начальный общий стек должен оставаться компактным.

## Ответственность сервиса

Каждый сервис владеет:

- структурированными полями `slog` и маскированием чувствительных данных;
- семантикой `/health/live` и `/health/ready`, если предусмотрено спецификацией;
- инструментированием `/metrics`;
- распространением контекста трассировки и инструментированием при внедрении OpenTelemetry;
- определениями собственных дашбордов и оповещений после их стабилизации.

## Ответственность инфраструктуры

Репозиторий владеет:

- топологией сбора метрик Prometheus;
- общим provisioning Grafana;
- опциональной маршрутизацией OTel Collector после появления телеметрии сервисов;
- настройками хранения и ресурсов по измеренной ёмкости VPS;
- ограничениями доступа к интерфейсам наблюдаемости.

## Не усложнять без необходимости

Не добавлять ELK/Loki/Tempo/ClickHouse только для увеличения стека. Спецификации Notification и Shortener уже дают достаточную эксплуатационную глубину. Добавлять хранилище телеметрии только под конкретную потребность в запросах, хранении или отладке.

Проверять конфигурацию Prometheus перед reload/deploy. Корректный синтаксис не доказывает доступность целей; после развёртывания проверять target health.

## Действующие статические production-сайты — D1 (2026-12-10)

Текущий Selectel — небольшой VPS статических сайтов, не будущий backend stack. Не разворачивать Prometheus/Grafana или второй VPS лишь для мониторинга.

### Инвентарь и действующий провайдер

Проверка Gateway обнаружила ноль uptime monitors, ноль heartbeat monitors и ноль включённых/приобретённых слотов. Оповещения Selectel и другие действующие подписки ещё требуют проверки владельцем. Не дублировать эквивалентный монитор.

Подключён внешний провайдер [HetrixTools free uptime monitoring](https://hetrixtools.com/pricing/uptime-monitor/): до 15 мониторов, проверки каждую минуту, до четырёх локаций, HTTPS validity/expiry и keyword checks. В бесплатном аккаунте восемь активных HTTPS-мониторов и один частный recovery-health heartbeat (9/15). Бесплатный аккаунт требует входа в dashboard минимум раз в 90 дней; владелец обеспечивает доступ. Платный план, SMS credits, внешний server agent или DNS modifications этой инициативой не разрешены.

### Определения активных HTTPS-мониторов

Восемь публичных URL и точные регистрозависимые подстроки тела были проверены с действующего VPS 2026-12-10: HTTP 200 после указанных редиректов, TLS проверен, marker присутствует. Это подтверждает совместимость endpoint. Впоследствии созданы восемь эквивалентных HetrixTools monitors; независимое наблюдение UP 2026-12-10. Долгосрочная доступность этим не гарантируется.

| Name | HTTPS URL | Required body substring | Maximum redirects |
| --- | --- | --- | --- |
| Saypix apex | https://maxzolotoy.com/ | `rel="canonical" href="https://maxzolotoy.com/` | 2 |
| Saypix www | https://www.maxzolotoy.com/en/ | `rel="canonical" href="https://maxzolotoy.com/en/"` | 1 |
| Saypix origin | https://origin.maxzolotoy.com/en/ | `rel="canonical" href="https://maxzolotoy.com/en/"` | 0 |
| Zolotoy apex | https://zolotoy.dev/ | `rel="canonical" href="https://zolotoy.dev/"` | 0 |
| Saypix discovery | https://maxzolotoy.com/llms.txt | `# Maxim Zolotoy — maxzolotoy.com` | 0 |
| Zolotoy discovery | https://zolotoy.dev/llms.txt | `# zolotoy.dev — Go backend engineering portfolio` | 0 |
| Zolotoy demo worker | https://zolotoy.dev/demo/mockServiceWorker.js | `Mock Service Worker.` | 0 |
| Zolotoy Markdown | https://zolotoy.dev/index.md | `Canonical HTML: [https://zolotoy.dev/](https://zolotoy.dev/)` | 0 |

Использовать HTML, discovery и стабильный worker resource вместо одного health endpoint или fingerprinted asset name, меняющегося с релизом. Точный www redirect status и destination (308 на apex), headers, MIME ресурсов и полный machine-content body contract проверяются отдельно при deployment smoke: переход по redirect с keyword match не доказывает каждый status/Location. Retired origin.zolotoy.dev не мониторить как ожидаемо работающий host.

Настройки: каждую минуту; Frankfurt, Amsterdam, London, New York; три failed locations, две failed tries; timeout 10 секунд, HTTP 200 после разрешённых redirects. Повторы provider не обязательно равны последовательным минутным samples. Оповещения о сбое/восстановлении, проверка hostname/authenticity сертификата, expiry alerts за 30 дней (четыре разных hostname), эксплуатационная эскалация за 7 дней. Domain expiry за 30 дней и nameserver-change alerts — на двух apex monitors. Не дублировать expiry для разных путей одного hostname; сохранить покрытие всех четырёх certificate hostnames. Public certificate expiry по наблюдению 2026-12-10: все четыре 2027-01-28 UTC. HTTPS checks включают DNS resolution; включать nameserver-change detection где доступно, не считать полным DNSSEC/DNS audit. Мониторы и отчёты private по возможности. Public status page, custom domain, агент и платная эскалация не нужны.

### Приёмка оповещений и обслуживание

Все девять активных мониторов используют Default Contact с email владельца. На момент исходного наблюдения отдельный Telegram contact list существовал; при необходимости обоих каналов владелец объединяет их в назначенном списке и проверяет. Проверить каждый канал через [Send test notification](https://docs.hetrixtools.com/create-a-contact-list/), фиксировать фактическое получение владельцем, не только отправку. Затем создать временный test monitor на существующей рабочей публичной странице с намеренно отсутствующим synthetic keyword, подтвердить failure и получение, заменить только keyword на правильный marker, подтвердить recovery, удалить временный monitor. Не изменять production/DNS для создания сбоя. Сохранить существующие monitors.

Ничего не добавлять в allowlist без подтверждённой проблемы reachability мониторинга. Maintenance windows только при запланированных disruptive работах; реальные оповещения не подавлять.

D2 использует один private recovery-health heartbeat для daily offsite backup и weekly integrity check. Local timer каждые 15 минут проверяет последний результат, последнее успешное выполнение, свежесть и активность timers. Heartbeat только после успешной проверки обоих. Provider timeout 30 минут + 15 минут grace. Первый и последующий автоматический scheduled heartbeat независимо подтверждены 2026-12-10. Не хранить heartbeat URL в Git. Фактическое получение outage/recovery alerts ещё не подтверждено владельцем.

### Ресурсы и границы приёмки

Последнее non-root наблюдение: RAM 956 MiB всего, 622 MiB доступно, без swap, root filesystem 47% used; SSH/Nginx/AppArmor active, ноль failed units. Это моментальный срез, не monitoring history. Предложенные пороги roadmap: disk 75% warning / 85% critical; available RAM ниже 150 / 80 MiB; CPU выше 80% на 15 минут / 95% на 10 минут; TLS 21 / 7 дней; daily backup freshness 26 / 48 часов с учётом jitter. До установки агента проверить возможности метрик/alerts Selectel. Public probes не измеряют host saturation, все regional/IPv6 paths или реальное certificate renewal.

D1 activation/provider checks завершены. Восемь HTTPS и D2 heartbeat UP при последнем наблюдении 2026-12-10. Краткий Saypix discovery incident восстановился; UP не означает безупречный исторический uptime. Остаётся owner acceptance: фактическое получение test, outage и recovery email/Telegram, Selectel account alerts и требования активности free account. Не добавлять второй monitoring stack и не создавать production outage.
