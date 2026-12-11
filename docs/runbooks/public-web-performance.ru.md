# F4 — воспроизводимый аудит производительности публичных сайтов

[English](public-web-performance.md) · **Русский**

> Перевод исходного документа; даты, технические значения и ограничения сохранены.

[Public-web workflow](../../.github/workflows/public-web-performance.yml) измеряет две фиксированные public pages с GitHub-hosted runner, не с малого production VPS. Запуск только PR, меняющим audit files, или manual dispatch main. Без SSH, deploy, secret inputs или production modifications. Три последовательных чередующихся mobile Lighthouse 13.5.0 runs на сайт; все samples, medians/ranges. Direct version намеренно фиксирована для исторического сравнения; реальные Chrome/Node versions и resolved npm lock hash логируются. Transitive resolution/hardware могут различаться: сравнения с оговоркой, не идентичная лаборатория.

До/после samples проверяет SHA-256 документов, CSP/HSTS identity, чтобы отклонить смену сайта во время замера. Runtime error, unexpected target URL, missing metrics — failure, не score. Raw reports не загружаются/не сохраняются; sanitized JSON summary в job log. Public page без authentication.

Это не PSI, real-user CrUX или обещание эквивалентности historical PSI score. Не оптимизировать только ради 100. После разрешённого candidate deploy сравнивать с baseline на той же audit version/mobile simulation и comparable runner conditions, variance/payload отдельно. Не повторять failed PSI лишь ради score.

Failed numeric accessibility audits суммируются по audit IDs, item counts и bounded public DOM selectors. Raw HTML/node text/full reports/screenshots не сохраняются. Initial six-run: Saypix performance 92/100/100, остальные 100; frontend 97/97/96, accessibility 96 во всех, остальные 100. Median LCP 0.900 s и 2.174 s соответственно. Это pre-gzip evidence; variance сохранена, failed accessibility audit — диагностика, не разрешение redesign.

## F4 production gzip — 2026-12-10 19:54 UTC

Exact [frontend PR #47](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/47) прошёл четыре required checks, 66 paired loopback responses, 57 live HTTP/TLS после применения обоих routing files под deployment locks с old/new SHA-256, private rollback copies, nginx -t, graceful reload, readiness, ten-minute rollback timer. Independent unprivileged checks passed; девять внешних monitors UP. Rollback timer остановлен, PR squash-merged. Изменены только два разрешённых Nginx routing files. Drift manifest проверен без sudo: 11 files match content/owner/mode. HTML, unversioned assets, MSW, TTL/security неизменны.

Восемь initial fingerprinted JS/CSS: 326231 identity bytes и 118675 wire gzip bytes (207556 / 63.62% меньше). Это payload reduction, не измеренное улучшение real-user CWV. Current public baseline — три samples на сайт; один score не точное before/after.

Pre-gzip diagnostics: numeric label-content-name-mismatch для двух language links Saypix несмотря на accessibility 100; color-contrast для семи public frontend elements во всех трёх (accessibility 96). Отдельные source-side defects, не Nginx changes или повод redesign.

## Внешнее подтверждение передачи

Public audit измеряет fingerprinted JS/CSS, initially referenced fixed frontend homepage/demo HTML. Запрос identity/gzip, сравнение decompressed bytes, Vary и unchanged cache/security headers, actual wire sizes/SHA-256 external runner. Изменение set/representation во время six-run audit отклоняется. Compressed counts не доказывают field CWV.

### Внешний post-gzip результат (2026-12-10)

[External audit 48635864383](https://github.com/Officialsayp/zolotoy-dev-infra/actions/runs/48635864383) независимо подтвердил восемь assets и 326231 identity / 118675 wire (63.62%). Decompressed content и response contract совпали. В сравнении с [pre-gzip 48628259064](https://github.com/Officialsayp/zolotoy-dev-infra/actions/runs/48628259064) два HTML digests и CSP/HSTS identity неизменны. Frontend mobile Performance medians 97→100; все три post-gzip 100. Median FCP 2161.389→1351.134 ms, LCP 2174.889→1365.464 ms, Speed Index 2284.598→1982.412 ms. TBT/CLS ноль в обоих observations. Comparable lab result, не field CWV или controlled estimate без runner/network variance. Второй сайт неизменён, median Performance 100 оба раза. Accessibility findings оставались; отдельно reviewed frontend #48 прошёл 317 unit, 210 Worker, 216 Caddy E2E, оба языка/темы и Chromium projects. Public acceptance отдельно.

### Финальная публичная accessibility acceptance (2026-12-10 UTC / 2026-12-11 MSK)

[Manual main audit 48649427367](https://github.com/Officialsayp/zolotoy-dev-infra/actions/runs/48649427367) успешен после Saypix #62/frontend #48. Оба release pointers независимо наблюдались: Saypix a5d9d523be5eb17fda060309ebe03120b7a783bd, frontend e8d50ebfa88894fe91eeffad05d495e53584d8e0. Public document identity/security headers неизменны за шесть samples. Нет failed numeric accessibility audits; Accessibility, Best Practices, SEO по 100 в каждом. Language-label mismatch и семь contrast findings не воспроизвелись. Это scoped automated homepage acceptance, не полная WCAG conformance всех pages или manual assistive tech test.

Saypix mobile Performance 76/100/100 (median100), frontend 99/99/99. Median FCP/LCP/TBT/CLS/Speed Index: Saypix 753.062/900.353/0/0/1880.602, frontend 1351.194/1402.537/0/0/2726.858 (ms). Изолированный low Saypix включал TBT 1110.5 ms; причина неизвестна. Не относить к runner/application без reproducible evidence. Frontend Speed Index вырос относительно предыдущего post-gzip, FCP/LCP близки. Дополнительная оптимизация по одним scores не обоснована.

Восемь текущих frontend JS/CSS: 326318 identity, 118697 wire, снижение 63.63%, identical decompressed content, unchanged negotiated security/cache. Независимо подтверждено на VPS и external runner. Обе public pages CSP/HSTS max-age=300. Read-only drift match 11 approved files. Новых изменений server/app для acceptance не было. Manual dispatch при materially changed release или reproducible regression; не повторять ради выбора предпочтительного score.
