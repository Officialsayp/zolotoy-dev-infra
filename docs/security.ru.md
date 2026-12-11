# Базовая политика безопасности инфраструктуры

[English](security.md) · **Русский**

> Перевод исходного документа; даты, технические значения и ограничения сохранены.

## Секреты

Никогда не коммитить production .env, пароли DB/Redis, JWT signing private keys, SSH private keys, Selectel registry tokens, S3/Restic credentials, TLS private keys и provider/API tokens.

Docker Compose поддерживает service-scoped secrets. При file-based secret loading в Go предпочтительны mounted secret files, а не широкая экспозиция environment variables. Host-side secret files остаются чувствительными, вне repo с restrictive permissions.

## Сетевая экспозиция

Default-deny:

- public: selected HTTP(S) edge Caddy/Nginx 80/443;
- private/internal: Go ports, PostgreSQL, Redis, Kafka, Prometheus scrape endpoints;
- local/admin only: Grafana если нет authenticated/restricted access, Kafka UI, Mailpit, Portainer при появлении.

Не публиковать data/admin service на 0.0.0.0 просто ради удобства.

## TLS

Использовать HTTP edge и renewal mechanism, проверенные на actual VPS (Caddy automatic HTTPS или Nginx с отдельным lifecycle). Не отключать TLS verify HTTPS upstream. Plain HTTP внутри restricted Docker application network предпочтительнее фиктивного HTTPS с disabled verification, если соответствует threat model.

## CI/CD

GitHub рекомендует least-privilege workflow permissions и immutable full commit SHA actions. Production secrets в protected GitHub Environment, не repo/workflow.

### Защита default branch (проверено 2026-12-10)

Четыре public repos имеют active rulesets Protect main для default main, проверены GitHub API после создания владельцем.

| Репозиторий | Ruleset | Required check contexts (GitHub Actions) |
| --- | --- | --- |
| [saypix](https://github.com/Officialsayp/saypix) | [29104623](https://github.com/Officialsayp/saypix/rules/29104623) | `test`, `verify`, `Detect UI changes for WebKit`, `Verify copy and curtain lifecycle in WebKit (Safari engine)`, `dependency-review` |
| [zolotoy-dev-frontend](https://github.com/Officialsayp/zolotoy-dev-frontend) | [29104882](https://github.com/Officialsayp/zolotoy-dev-frontend/rules/29104882) | `verify`, `nginx-profile / nginx`, `dependency-review` |
| [zolotoy-dev-infra](https://github.com/Officialsayp/zolotoy-dev-infra) | [29103945](https://github.com/Officialsayp/zolotoy-dev-infra/rules/29103945) | `verify`, `dependency-review` |
| [zolotoy-dev-backend](https://github.com/Officialsayp/zolotoy-dev-backend) | [29105661](https://github.com/Officialsayp/zolotoy-dev-backend/rules/29105661) | `build`, `lint`, `test`, `security`, `dependency-review` |

Общая policy:

- Изменения default требуют PR, resolved review conversations, successful required checks на актуальной branch.
- Required checks привязаны к GitHub Actions source, bypass lists пусты.
- Default deletion/non-fast-forward блокируются.
- Human approvals 0 для single-owner workflow. Merge/squash/rebase разрешены, обычно squash.
- CodeQL results required: security High+ и standard Errors. Dependency Review каждый PR fail-on-severity high.
- Production deployment, code quality, coverage/signature gates не обязательны.

Не требовать conditional workflow, который может не сообщить check для допустимого PR. Frontend path-filtered routing и post-merge deployment намеренно не required pre-merge; saypix WebKit conditional job внутри always-triggered workflow. Backend security job включает blocking High gosec и advisory reporting. Synthetic High detected/rejected: [backend #25](https://github.com/Officialsayp/zolotoy-dev-backend/pull/25). Medium review остаётся.

Private coordination repo вне проверенной policy: current plan не предоставляет нужные private rulesets. PR/manual review — procedural controls, не enforced protection. Не делать private public и не upgrade plan ради coverage без approval.

Это наблюдение settings, не destructive enforcement test. Проверить ordinary PR merge/main CI до end-to-end compatibility. Production deployment на следующем уместном release, не искусственно. Не тестировать force-push/delete production branches. При изменении job names/triggers согласовать required checks до merge. Emergency owner settings review/change; standing bypass отсутствует.

### Приёмка защиты цепочки поставки (2026-12-10)

- Четыре public repos используют full upstream SHA pins и Dependabot Actions updates. Native Node.js 24 upgrades приняты CI: [infra #10](https://github.com/Officialsayp/zolotoy-dev-infra/pull/10), [saypix #57](https://github.com/Officialsayp/saypix/pull/57), [frontend #38](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/38), [backend #25](https://github.com/Officialsayp/zolotoy-dev-backend/pull/25).
- CodeQL/Dependency Review подтверждены PR runs/main CodeQL: [backend #26](https://github.com/Officialsayp/zolotoy-dev-backend/pull/26), [saypix #58](https://github.com/Officialsayp/saypix/pull/58), [frontend #39](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/39), [infra #9](https://github.com/Officialsayp/zolotoy-dev-infra/pull/9). Coverage Go backend, JS/TS/Python/Actions обоих сайтов, Python/Actions infra. Generated Saypix dist исключён из source scan, build verification retained. Не заявляется exhaustive coverage.
- Owner подтвердил production Environment main-only, no tags, admin bypass disabled. Frontend заменил broad secrets inheritance четырьмя named secrets в [#40](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/40); real deploy successful. Settings после changes на тот момент owner-confirmed, не independently API retrieved.
- Secret Protection/Push Protection enabled на backend/infra screenshots. Owner reported zero open CodeQL/Dependabot elsewhere, кроме 7 frontend Dependabot; после [#41](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/41), [#42](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/42) zero frontend alerts. Alert-list API unavailable: point-in-time owner observations, не proof of no vulnerabilities/full audit.
- Independent npm audit выявил ws advisory с propagated miniflare/wrangler. Official Wrangler 4.172.1, Miniflare 5.20261207.1, ws 8.23.1 проверены в [isolated CI 48409316861](https://github.com/Officialsayp/zolotoy-dev-frontend/actions/runs/48409316861): zero npm audit findings, 317 unit, lint/build successful. Exact lockfile promoted [#43](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/43), 4 PR workflows pass. Только dev dependencies. Glob/minimatch overrides — compatibility debt; удалить при patched upstream, npm resolution/full CI.
- Actual [production run 48411263104](https://github.com/Officialsayp/zolotoy-dev-frontend/actions/runs/48411263104) deploy `3137412e9c8def1104638dd387337b146e4bb4aa`: exact artifact lookup/digest/smoke 12 Markdown/llms.txt. Main [CodeQL 48411262817](https://github.com/Officialsayp/zolotoy-dev-frontend/actions/runs/48411262817) 3 language jobs PASS. Saypix REST artifact handoff/production smoke [48362766813](https://github.com/Officialsayp/saypix/actions/runs/48362766813). Bounded visibility wait, wrong identity/digest blocks deploy. SHA-256 integrity не independent signature.
- Final ruleset GET 2026-12-10: 4 active, original checks preserved, new dependency-review bound Actions, CodeQL thresholds. Config evidence: infra #11 merged with required checks. Infra #12 фактически blocked CodeQL results after High finding TLS test client несмотря на success analysis jobs; explicit TLS1.2 minimum corrected, gate no new alerts before merge. Без suppression, threshold relaxation или deliberately introduced vulnerability.

Residual: private rulesets unavailable; account MFA/credential scope отдельно. Paid security features не потребовались. Revisit alerts/coverage при dependencies/modules/workflows/visibility change.

## Безопасность VPS

[C1 evidence](runbooks/vps-security-hardening.ru.md), [C2 default reject](runbooks/nginx-default-reject.ru.md). C2 installed/accepted 2026-12-10.

### C3 — production HTTPS security response headers (2026-12-10)

Exact Nginx profile [frontend #44](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/44), head `66188a862f43a19e0a8f058dd96121be2e621b13`, установлен **после всех PR workflows и required CodeQL results**, до owner merge согласно deployment runbook. Обычный content deploy не устанавливает эти files.

- X-Content-Type-Options: nosniff
- X-Frame-Options: DENY
- Referrer-Policy: strict-origin-when-cross-origin
- Permissions-Policy: camera=(), microphone=(), geolocation=()

Existing headers-more singleton values server scope; redundant 416-only njs nosniff удалён. Scope zolotoy.dev HTTPS routing, demo/MSW, operational endpoints, errors, redirects. На C3 CSP/HSTS/CORS/HTTP wrapper не изменены. Retired staging остаётся retired; Worker/Caddy reference fixtures.

Exact candidate passed isolated Nginx (200, 206, 304, 307, 308, 400, 404, 405, 416, synthetic503), full Worker/Caddy E2E, Dependency Review, Nginx CI, CodeQL. Live wrapper candidate nginx -t до двух atomic replacements и graceful reload. Root-only backup/independent five-minute rollback до acceptance. Live comparison 165/165 match кроме intended headers; 80 exact singleton (200,206,304,307,308,404,405,416). 14 C2 negative повторно PASS. New SSH: 9 public zolotoy.dev HTTPS header checks, 3 other hosts HTTPS, 6 raw TLS HEAD no-body. TLS verify/HTTP2 preserved, both pointers unchanged, zero failed units; rollback timer cancelled. VPS/Nginx restart отсутствует.

Installed SHA-256:

- /etc/nginx/zolotoy-routes.conf: `f05034ad6930000a9cfbd0d7371100e85f8bdcb36d9f153c89536933d494c896`
- /etc/nginx/zolotoy-routes.js: `7f5bb8a5ff368bb36791bf382c46323151e5cc81263f148721ed52c0864bd80f`

Frontend #44 merged/ordinary deploy verified. Later #46/#47 superseded C3 hashes CSP/HSTS/gzip; current drift/operational acceptance. C1 owner gates [C1 evidence](runbooks/vps-security-hardening.ru.md). Maintenance sudo/timer removed, fresh unprivileged denied. Profile/C2 wrapper protected by new [verified offsite Recovery Set](backups.ru.md).

## Граница application security

Infra не заменяет application controls:

- Auth владеет cookie/JWT/CSRF/session security.
- Сервисы — authorization/input validation.
- Reverse proxy не authority business RBAC.
- Frontend route guards не backend authorization.

## E2 — CSP/HSTS acceptance (2026-12-10)

C3-only header configuration superseded E2. Оба ordinary production deploy after SSH hardening PASS. [Live E2/drift](runbooks/e2-security-drift.ru.md): rollback-ready rollout, exact observed baseline, remaining gates.

## E4 — account/credential scope audit (2026-12-10)

Cloudflare 2FA, обе exact production Environment branch policies/non-bypass, restricted HetrixTools operations, Gateway managed SSH identity/no-sudo verified. Account recovery factors, full token/session inventories, Selectel effective IAM требуют owner verification. [Account and backup access](runbooks/account-and-backup-access.ru.md).
