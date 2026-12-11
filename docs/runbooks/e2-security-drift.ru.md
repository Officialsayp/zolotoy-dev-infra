# E2 — CSP/HSTS в production и read-only drift baseline

[English](e2-security-drift.md) · **Русский**

> Русский перевод исходного документа; технические идентификаторы, команды, исторические даты и границы доказательств сохранены.

Наблюдение 2026-12-10. Обе release pipeline успешно развернулись после SSH Hardening (Saypix #60/#59, frontend #45). CSP enforced на двух content sites и Saypix technical origin; HTTPS www redirect несёт HSTS. Четыре HTTPS hosts HSTS max-age=300. Без includeSubDomains/preload и HTTP/ACME header.

## Приёмка и safeguards

- Saypix Chrome/WebKit positive/negative CSP passed; точный production release подтверждён active symlink и smoke.
- Frontend: 317 unit, 202 Worker E2E, 208 CSP-enabled Caddy E2E executions. Четыре точных HTTPS API origins разрешены для MSW fetch; same-origin worker и точный theme bootstrap hash разрешены.
- Loopback TLS Nginx: 29 Saypix, 20 frontend responses; live после применения 29 и 22. Full public browser acceptance отдельно.
- Каждая правка: root-only original copy, exact prior/candidate hashes, оба deployment locks, nginx -t, graceful reload, timed rollback, readiness и independent acceptance. Первый Saypix probe попал до readiness нового worker; rollback прошёл, повтор после readiness успешен. Rollback timers отменены только после приёмки.
- Обычный deploy не устанавливает Nginx config. Source sync: [saypix #61](https://github.com/Officialsayp/saypix/pull/61), [frontend #46](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/46); оба прошли CI и merged. Frontend #47 gzip обновил routing digests в drift manifest (infra #21); последующие deploy и финальный public audit прошли.
- Temporary maintenance sudo отозван до 18:36 UTC Recovery Set. Offsite upload, full Restic check и получение точного remote archive с SHA-256 прошли. Архив содержит текущие Nginx/SSH и monitoring files, не temporary sudo и heartbeat credentials. Snapshot identifier хранится privately.

## Read-only drift check

[Manifest](../../inventory/web-vps-drift.json) фиксирует точные 11 non-secret live regular files и reviewed SHA-256/owner/mode. [Checker](../../scripts/check_web_vps_drift.py) использует fixed allowlist, no-follow directory-relative opens, bounded reads, без вывода содержимого. Не ремонтирует, не меняет services, не повышает privileges. Запускать на trusted VPS текущим unprivileged audit account (либо private staged root через --root). Exit 0 — совпадают, 1 — drift/inaccessible, 2 — invalid manifest. PASS не доказательство полного runtime/config coverage.

Fixture tests: python3 -m unittest discover -s tests. Для разрешённой правки сначала проверить baseline/candidate, затем обновлять manifest только по принятому live evidence. Не перегенерировать ради подавления unexpected drift. Manifest не содержит full host wrapper, private key, credentials или recovery archive.

## Оставшиеся gates

HSTS 300s намеренно наблюдательный. Перед longer max-age/directives проверить monitoring, browser, TLS renewal и subdomains. Не подавать preload request. DNSSEC отдельно зависит от actual parent DS chain. Actual ordinary TLS renewal и clean-host DR открыты.

Caddy и legacy zolotoy-dev-certificate timer inactive/disabled. Небольшие исторические configs сохранены для reviewed recovery; legacy packages/archives не удалены без dependency evidence. Retired staging не восстанавливать.

HetrixTools показал по минуте downtime Saypix LLMs и WWW 2026-12-10, разные recovery timestamps (13:50:29 и 18:24:42 UTC). Origin access-log windows содержали успешные 200/308, без 5xx; Nginx error log пуст. Это не устанавливает provider failure reason, VPS outage или общий incident. Получить incident-level error monitor до атрибуции; не снижать sensitivity ради скрытия сбоев.
