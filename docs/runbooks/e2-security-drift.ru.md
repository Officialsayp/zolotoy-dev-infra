# E2 — CSP/HSTS в production и read-only drift baseline

[English](e2-security-drift.md) · **Русский**

> Русский перевод исходного документа; технические идентификаторы, команды, исторические даты и границы доказательств сохранены.

Наблюдение 2026-12-10. Обе release pipeline успешно развернулись после SSH Hardening (Saypix #60/#59, frontend #45). CSP enforced на двух content sites и Saypix technical origin; HTTPS www redirect несёт HSTS. Четыре HTTPS hosts HSTS max-age=300. Без includeSubDomains/preload и HTTP/ACME header.

## Контролируемое production-продление и этап HSTS 1 — 2026-12-11 UTC / 2026-12-12 МСК

Владелец разрешил разовое production-продление вместо ожидания автономной выдачи в качестве текущего критерия D3. На хосте уже был успешный выход certbot.service в 22:26:14 UTC, активный/включённый certbot.timer, четыре действующих прежних сертификата и успешный nginx -t. Ежедневный backup и последняя полная проверка Restic завершились успешно. Точный шестистрочный deploy hook совпал с проверенной версией.

Первое неинтерактивное принудительное продление остановлено по тайм-ауту команды: журнал Certbot показал случайную задержку 443.085 секунды, превышавшую 180-секундный лимит задания; выдача не наблюдалась. После подтверждения отсутствия процесса Certbot, неизменных серийных номеров и доступности ACME directory контролируемый повтор использовал поддерживаемую установленным Certbot 4.0.0 опцию `--no-random-sleep-on-renew` только для этого вызова. Каждая точная действующая lineage продлевалась отдельно с `certbot renew --cert-name`, `--force-renewal` и `--non-interactive`. При неожиданном результате процесс останавливался. Все четыре успешны:

| HTTPS-имя | Новый серийный номер (публичный сертификат) | Истечение UTC, 2027-03-11 | Reload Nginx UTC, 2026-12-11 |
| --- | --- | --- | --- |
| zolotoy.dev | 06CFE70887D3093369031F1BB2B544E7561C | 21:33:55 | 22:32:28 |
| maxzolotoy.com | 06E36041DD26BEFD72A96D0E14C6DB141DD7 | 21:34:06 | 22:32:39 |
| www.maxzolotoy.com | 05F0F8E6426AF9D4F2F862CA74B6B6FC2AA2 | 21:34:15 | 22:32:49 |
| origin.maxzolotoy.com | 050CFF38F5640B3E5E4CA0D9C4D3B45A13A1 | 21:34:25 | 22:32:58 |

Выдаваемый серийный номер совпал с локальной lineage с проверкой доверенного TLS и имени хоста после каждой выдачи. Все четыре имени сохранили ожидаемые статусы 200/302/308/302 после каждого продления. Certbot сообщил stderr hook, поскольку Nginx пишет туда успешные сообщения проверки синтаксиса; записи Reloaded в журнале и новые выдаваемые серийные номера подтвердили успех, а не сбой hook. Без ручной замены симлинков, постоянных изменений конфигурации продления, изменения таймера или повторной выдачи. Прежние архивные сертификаты, цепочки и соответствующие закрытые ключи проверены на месте. Временная root-only копия TLS для отката удалена после успеха; реальные ключи и содержимое защищённого архива не публиковались. Следующий штатный запуск таймера назначен на 04:50:35 UTC 12 декабря. D3 принят только в согласованном контролируемом объёме; будущая естественная выдача по расписанию не наблюдалась.

Около 22:35:40 UTC 11 декабря удерживались оба действующих deployment locks, исходные хеши совпали, сохранены root-only исходные и кандидатные копии, установлен независимый четырёхминутный таймер отката. Ровно три вхождения в /etc/nginx/nginx.conf и одно в /etc/nginx/zolotoy-routes.conf изменены с max-age=300 на max-age=604800. Оба файла прошли nginx -t и graceful reload. 32 GET-проверки до/после (24 с проверенным HTTPS, восемь HTTP включая отсутствующие ACME challenge paths) совпали по статусам, SHA-256 содержимого и выбранным заголовкам кроме HSTS. Каждый HTTPS-запрос имел ровно один max-age=604800, каждый HTTP — ни одного. Таймер отката отменён только после приёмки. Защищённая исходная конфигурация Nginx сохранена для отката. HSTS в кеше браузера нельзя сразу отозвать для клиентов, которые не могут переподключиться.

Временное правило sudo и постоянные unit-файлы его истечения удалены около 22:37 UTC; новая непривилегированная сессия Gateway подтвердила отказ sudo. Все 11 путей drift manifest повторно хешированы, владелец/режим сверены в 22:38:26 UTC. Изменились только две разрешённые контрольные суммы Nginx. Все девять мониторов HetrixTools после этого UP. Синхронизация исходников: [Saypix #66](https://github.com/Officialsayp/maxzolotoy-com/pull/66) и [frontend #53](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/53); reference frontend-кандидата точно совпал с Git blob действующего routing-файла. Слияние только при успешном обязательном CI. Без изменений DNS, S3, расписания backup, пакетов, приложения или CSP. Следующая штатная копия ещё не является свидетельством этих обновлённых файлов.

Этап 1 под наблюдением не ранее 22:35:40 UTC 18 декабря / 01:35:40 МСК 19 декабря. Проверить инциденты мониторинга, TLS, backup/check, drift и приёмку синхронизации исходников до отдельно согласованного перехода на max-age=2592000, затем наблюдать 30 дней до max-age=31536000. Без includeSubDomains/preload. Не форсировать последующие выдачи. См. [индекс приёмки](operational-acceptance.ru.md).

## Историческая приёмка и safeguards — 2026-12-10

- Saypix Chrome/WebKit positive/negative CSP passed; точный production release подтверждён active symlink и smoke.
- Frontend: 317 unit, 202 Worker E2E, 208 CSP-enabled Caddy E2E executions. Четыре точных HTTPS API origins разрешены для MSW fetch; same-origin worker и точный theme bootstrap hash разрешены.
- Loopback TLS Nginx: 29 Saypix, 20 frontend responses; live после применения 29 и 22. Full public browser acceptance отдельно.
- Каждая правка: root-only original copy, exact prior/candidate hashes, оба deployment locks, nginx -t, graceful reload, timed rollback, readiness и independent acceptance. Первый Saypix probe попал до readiness нового worker; rollback прошёл, повтор после readiness успешен. Rollback timers отменены только после приёмки.
- Обычный deploy не устанавливает Nginx config. Source sync: [saypix #61](https://github.com/Officialsayp/maxzolotoy-com/pull/61), [frontend #46](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/46); оба прошли CI и merged. Frontend #47 gzip обновил routing digests в drift manifest (infra #21); последующие deploy и финальный public audit прошли.
- Temporary maintenance sudo отозван до 18:36 UTC Recovery Set. Offsite upload, full Restic check и получение точного remote archive с SHA-256 прошли. Архив содержит текущие Nginx/SSH и monitoring files, не temporary sudo и heartbeat credentials. Snapshot identifier хранится privately.

## Read-only drift check

[Manifest](../../inventory/web-vps-drift.json) фиксирует точные 11 non-secret live regular files и reviewed SHA-256/owner/mode. [Checker](../../scripts/check_web_vps_drift.py) использует fixed allowlist, no-follow directory-relative opens, bounded reads, без вывода содержимого. Не ремонтирует, не меняет services, не повышает privileges. Запускать на trusted VPS текущим unprivileged audit account (либо private staged root через --root). Exit 0 — совпадают, 1 — drift/inaccessible, 2 — invalid manifest. PASS не доказательство полного runtime/config coverage.

Fixture tests: python3 -m unittest discover -s tests. Для разрешённой правки сначала проверить baseline/candidate, затем обновлять manifest только по принятому live evidence. Не перегенерировать ради подавления unexpected drift. Manifest не содержит full host wrapper, private key, credentials или recovery archive.

## Исторические оставшиеся gates — 2026-12-10 (уточнены актуальным индексом)

HSTS 300s намеренно наблюдательный. Перед longer max-age/directives проверить monitoring, browser, TLS renewal и subdomains. Не подавать preload request. DNSSEC отдельно зависит от actual parent DS chain. Actual ordinary TLS renewal и clean-host DR открыты.

Caddy и legacy zolotoy-dev-certificate timer inactive/disabled. Небольшие исторические configs сохранены для reviewed recovery; legacy packages/archives не удалены без dependency evidence. Retired staging не восстанавливать.

HetrixTools показал по минуте downtime Saypix LLMs и WWW 2026-12-10, разные recovery timestamps (13:50:29 и 18:24:42 UTC). Origin access-log windows содержали успешные 200/308, без 5xx; Nginx error log пуст. Это не устанавливает provider failure reason, VPS outage или общий incident. Получить incident-level error monitor до атрибуции; не снижать sensitivity ради скрытия сбоев.
