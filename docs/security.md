# Infrastructure security baseline

## Secrets

Never commit:

- production `.env` files;
- database/Redis passwords;
- JWT signing private keys;
- SSH private keys;
- Selectel registry tokens;
- S3/restic credentials;
- TLS private keys;
- provider/API tokens.

Docker Compose supports service-scoped secrets. When the Go service configuration supports file-based
secret loading, prefer mounted secret files over broad environment-variable exposure. Host-side secret
files remain sensitive and should be stored outside the repository with restrictive permissions.

## Network exposure

Default-deny by design:

- public: selected HTTP(S) edge (Caddy or Nginx) on 80/443;
- private/internal: Go service ports, PostgreSQL, Redis, Kafka, Prometheus scrape endpoints;
- local/admin only: Grafana unless authenticated/restricted, Kafka UI, Mailpit, Portainer if ever used.

Do not use `0.0.0.0` host publishing for a data/admin service by convenience.

## TLS

Use the HTTP edge and renewal mechanism validated against the actual VPS (Caddy automatic HTTPS or
Nginx with a separately managed certificate lifecycle). Never disable TLS verification for HTTPS
upstreams. Plain HTTP inside a restricted Docker application network is preferable to pretend HTTPS
with verification disabled, where it matches the threat model.

## CI/CD

GitHub recommends least-privilege workflow permissions and immutable full commit SHAs for actions.
Production secrets belong to a protected GitHub Environment, not the repository or workflow file.

### Default-branch protection (verified 2026-12-10)

The four public repositories have active repository branch rulesets named
`Protect main`, targeting the default branch (`main`). The ruleset details
were verified through the GitHub API after creation by the owner.

| Repository | Ruleset | Required check contexts (GitHub Actions) |
| --- | --- | --- |
| [maxzolotoy-com](https://github.com/Officialsayp/maxzolotoy-com) | [29104623](https://github.com/Officialsayp/maxzolotoy-com/rules/29104623) | `test`, `verify`, `Detect UI changes for WebKit`, `Verify copy and curtain lifecycle in WebKit (Safari engine)`, `dependency-review` |
| [zolotoy-dev-frontend](https://github.com/Officialsayp/zolotoy-dev-frontend) | [29104882](https://github.com/Officialsayp/zolotoy-dev-frontend/rules/29104882) | `verify`, `nginx-profile / nginx`, `dependency-review` |
| [personal-infra](https://github.com/Officialsayp/personal-infra) | [29103945](https://github.com/Officialsayp/personal-infra/rules/29103945) | `verify`, `dependency-review` |
| [zolotoy-dev-backend](https://github.com/Officialsayp/zolotoy-dev-backend) | [29105661](https://github.com/Officialsayp/zolotoy-dev-backend/rules/29105661) | `build`, `lint`, `test`, `security`, `dependency-review` |

Common policy:

- Changes to the default branch require a pull request, resolved review
  conversations, and successful required status checks on an up-to-date branch.
- Required checks are bound to GitHub Actions as their source; bypass lists are empty.
- Default-branch deletion and non-fast-forward updates are blocked.
- Required human approvals are zero for the current single-owner workflow.
  Merge, squash and rebase are permitted; squash is the routine merge method.
- CodeQL results are required: security alerts at High or higher, standard alerts
  at Errors. Dependency Review is required on every PR, with fail-on-severity high.
- Production deployment, code quality, coverage and signature gates are not required.

Do not require a conditional workflow that may never report a check for an
otherwise valid PR. The frontend's path-filtered routing workflow and post-merge
production deployment are intentionally not required pre-merge checks. The
saypix WebKit job is conditional within an always-triggered PR workflow.
The backend `security` job now includes a blocking High-severity gosec gate
alongside advisory reporting. A synthetic High finding was detected and rejected;
see [backend PR #25](https://github.com/Officialsayp/zolotoy-dev-backend/pull/25).
Medium findings remain subject to review.

The private coordination repository remains outside this verified policy:
the current GitHub plan does not expose the necessary private-repository
rulesets. Use PR-based changes and manual review there; these are procedural
controls, not enforced protection. Do not make a private repository public
or upgrade the plan solely to claim full coverage without owner approval.

This records the observed settings, not a destructive enforcement test.
Validate an ordinary PR merge and its resulting main-branch CI before claiming
end-to-end compatibility. Confirm production deployment on the next appropriate
website release, not by manufacturing an unnecessary live deployment.
Do not attempt force-push or branch-deletion tests against production branches.
When changing CI job names or triggers, coordinate the required checks before
merging so that branch protection remains usable. In an emergency, the owner
can review and modify the rules through repository settings; no standing bypass
is configured.

### Supply-chain hardening acceptance (2026-12-10)

- Four public repositories use full upstream commit SHA pins for external Actions
  and Dependabot Actions updates. Native Node.js 24 upgrades were reviewed and
  accepted via CI; see [infra #10](https://github.com/Officialsayp/personal-infra/pull/10),
  [saypix #57](https://github.com/Officialsayp/maxzolotoy-com/pull/57),
  [frontend #38](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/38)
  and [backend #25](https://github.com/Officialsayp/zolotoy-dev-backend/pull/25).
- CodeQL and Dependency Review workflows were verified by successful PR runs
  and main CodeQL scans: [backend #26](https://github.com/Officialsayp/zolotoy-dev-backend/pull/26),
  [saypix #58](https://github.com/Officialsayp/maxzolotoy-com/pull/58),
  [frontend #39](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/39),
  [infra #9](https://github.com/Officialsayp/personal-infra/pull/9).
  CodeQL coverage includes Go for backend; JavaScript/TypeScript, Python and
  Actions for both sites; Python and Actions for infra. Generated saypix dist
  is excluded from CodeQL source analysis, with existing build verification retained.
  No claim of exhaustive vulnerability coverage is made.
- The owner confirmed production Environments restricted to main with no tag
  allowance and administrative bypass disabled. The frontend replaced broad
  secret inheritance with four named deployment secrets in
  [#40](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/40); its
  real production deploy succeeded. The environment settings after changes
  are owner-confirmed, not independently retrieved through the API.
- Secret Protection and Push Protection were observed enabled in the supplied
  backend and infra settings screenshots. The owner reported no open CodeQL
  or Dependabot alerts elsewhere at the time of review, except seven frontend
  Dependabot alerts; after frontend
  [#41](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/41) and
  [#42](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/42), the
  owner confirmed zero open frontend Dependabot alerts. Alert-list API access
  was unavailable; these are point-in-time owner observations, not proof of
  absence of vulnerabilities or an independent settings audit of every repo.
- An independent npm audit found a ws advisory with propagated miniflare and
  wrangler entries. Official Wrangler 4.172.1, Miniflare 5.20261207.1 and
  ws 8.23.1 were tested in
  [isolated CI run 48409316861](https://github.com/Officialsayp/zolotoy-dev-frontend/actions/runs/48409316861):
  zero npm audit findings, 317 passing unit tests, successful lint and build.
  The exact tested lockfile was promoted in
  [#43](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/43),
  with all four PR workflows successful. Only dev dependency entries changed.
  The earlier glob/minimatch overrides remain a compatibility debt: remove
  when upstream supports patched versions, with npm resolution and full CI.
- Actual frontend [production run 48411263104](https://github.com/Officialsayp/zolotoy-dev-frontend/actions/runs/48411263104)
  deployed commit `3137412e9c8def1104638dd387337b146e4bb4aa` after exact artifact
  lookup, digest verification and smoke checks including 12 Markdown documents
  and llms.txt. Main [CodeQL run 48411262817](https://github.com/Officialsayp/zolotoy-dev-frontend/actions/runs/48411262817)
  passed all three language jobs. Saypix verified the REST artifact handoff and
  production smoke in [run 48362766813](https://github.com/Officialsayp/maxzolotoy-com/actions/runs/48362766813).
  Artifact visibility waits are bounded; mismatched identity or digest must
  block deployment. SHA-256 integrity checks are not independent signatures.
- The final ruleset GET audit on 2026-12-10 verified all four active rulesets,
  original checks preserved, new dependency-review checks bound to GitHub
  Actions, and CodeQL thresholds as above. This is configuration evidence:
  ordinary infra PR #11 subsequently merged with all required checks. Infra
  PR #12 was actually blocked by the required CodeQL results check after a
  High finding in its TLS test client despite successful analysis jobs;
  explicit TLS 1.2 minimum corrected the test, and the gate then reported
  no new alerts before merge. No suppression, threshold relaxation or
  deliberately introduced vulnerability was used.

Residual scope: private repository rulesets remain unavailable on the current
plan. Account MFA and credential scope audit are separate roadmap items.
No paid security features were required. Revisit alert triage and scan coverage
when dependencies, modules, workflows or repository visibility change.

## VPS security

See the [C1 VPS security hardening evidence](runbooks/vps-security-hardening.md)
and the [C2 explicit default-reject runbook](runbooks/nginx-default-reject.md).
C2 is installed and accepted on the existing VPS as of 2026-12-10.

### C3 — production HTTPS security response headers (2026-12-10)

The exact reviewed Nginx profile from
[frontend PR #44](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/44),
head `66188a862f43a19e0a8f058dd96121be2e621b13`, was installed on the VPS
**after all PR workflows and the required CodeQL results gate passed**,
before owner merge as required by the frontend deployment runbook.
The ordinary content deployment does not install these files.

- X-Content-Type-Options: nosniff
- X-Frame-Options: DENY
- Referrer-Policy: strict-origin-when-cross-origin
- Permissions-Policy: camera=(), microphone=(), geolocation=()

The existing headers-more module sets singleton values at server scope;
the redundant njs 416-only nosniff assignment was removed. Scope is the
zolotoy.dev HTTPS routing profile, including demo/MSW, operational endpoints,
errors and redirects. No CSP, HSTS, CORS or HTTP wrapper change. The retired
staging host remains retired; Worker/Caddy are reference routing fixtures.

The exact candidate passed isolated Nginx tests (including 200, 206, 304,
307, 308, 400, 404, 405, 416 and synthetic 503), full Worker/Caddy E2E,
Dependency Review, Nginx CI and CodeQL. The live wrapper candidate passed
nginx -t before the two-file atomic replacements and one graceful reload.
The root-only backup and independent five-minute rollback were retained
until acceptance. Live response comparison: 165/165 matched except intended
header changes; 80 responses had exact singleton security header policy
(statuses 200, 206, 304, 307, 308, 404, 405, 416). All 14 C2 negative tests
passed again. A new SSH connection verified nine public zolotoy.dev HTTPS
header checks, three other known-host public HTTPS checks and six raw TLS
HEAD no-body checks. TLS validation remained enabled, HTTP/2 preserved,
both production release pointers unchanged, no failed units; rollback timer
cancelled after acceptance. No VPS or Nginx restart.

Installed SHA-256:

- `/etc/nginx/zolotoy-routes.conf`:
  `f05034ad6930000a9cfbd0d7371100e85f8bdcb36d9f153c89536933d494c896`
- `/etc/nginx/zolotoy-routes.js`:
  `7f5bb8a5ff368bb36791bf382c46323151e5cc81263f148721ed52c0864bd80f`

Frontend #44 was subsequently merged and ordinary production deployment
verified. Later #46 and #47 superseded the historical C3-only routing
hashes with accepted CSP/HSTS and gzip changes; see the current drift
manifest and operational acceptance index. C1 residual owner gates remain in the
[C1 evidence](runbooks/vps-security-hardening.md). The maintenance sudo
rule/timer were removed and a fresh unprivileged connection confirmed sudo
denied. The updated profile and C2 wrapper are protected by the new
[verified offsite Recovery Set](backups.md).

## Application security boundary

Infrastructure does not replace application controls:

- Auth owns cookie/JWT/CSRF/session security;
- services own authorization and input validation;
- the HTTP reverse proxy is not the authority for business RBAC;
- frontend route guards are not backend authorization.

## E2 — CSP/HSTS acceptance (2026-12-10)

The earlier C3-only header configuration is superseded by the deployed E2
policy. Both sites passed ordinary production deployments after SSH Hardening.
See [live E2 and drift runbook](runbooks/e2-security-drift.md) for the
rollback-ready rollout, exact observed baseline and remaining gates.

## E4 — account and credential scope audit (2026-12-10)

Cloudflare 2FA, both exact production Environment branch policies and
non-bypass settings, restricted HetrixTools API operations and the Gateway
managed SSH identity/no-sudo state were verified. Account recovery factors,
full token/session inventories and Selectel effective IAM still need owner
verification. See [account and backup access review](runbooks/account-and-backup-access.md).

## Current operational disposition — 2026-12-12 MSK

Both DNSSEC chains are validated; C1 is accepted under the existing key-only SSH and host firewall design, not an external provider firewall guarantee. D3 controlled production renewal passed on all four names; ordinary autonomous issuance remains a future observation. E2 stage 1 is max-age=604800 without includeSubDomains/preload. Temporary maintenance sudo and its expiry units were removed and denial verified in a fresh session. The owner deferred additional S3 IAM hardening (permanent version-deletion risk remains) and excluded the account-password/MFA/recovery portion of E4. These exclusions are not security passes. See the [current acceptance index](runbooks/operational-acceptance.md) and [dated TLS/HSTS evidence](runbooks/e2-security-drift.md); earlier sections remain historical.
