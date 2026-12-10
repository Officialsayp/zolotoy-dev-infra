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
| [saypix](https://github.com/Officialsayp/saypix) | [29104623](https://github.com/Officialsayp/saypix/rules/29104623) | `test`, `verify`, `Detect UI changes for WebKit`, `Verify copy and curtain lifecycle in WebKit (Safari engine)`, `dependency-review` |
| [zolotoy-dev-frontend](https://github.com/Officialsayp/zolotoy-dev-frontend) | [29104882](https://github.com/Officialsayp/zolotoy-dev-frontend/rules/29104882) | `verify`, `nginx-profile / nginx`, `dependency-review` |
| [zolotoy-dev-infra](https://github.com/Officialsayp/zolotoy-dev-infra) | [29103945](https://github.com/Officialsayp/zolotoy-dev-infra/rules/29103945) | `verify`, `dependency-review` |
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
  accepted via CI; see [infra #10](https://github.com/Officialsayp/zolotoy-dev-infra/pull/10),
  [saypix #57](https://github.com/Officialsayp/saypix/pull/57),
  [frontend #38](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/38)
  and [backend #25](https://github.com/Officialsayp/zolotoy-dev-backend/pull/25).
- CodeQL and Dependency Review workflows were verified by successful PR runs
  and main CodeQL scans: [backend #26](https://github.com/Officialsayp/zolotoy-dev-backend/pull/26),
  [saypix #58](https://github.com/Officialsayp/saypix/pull/58),
  [frontend #39](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/39),
  [infra #9](https://github.com/Officialsayp/zolotoy-dev-infra/pull/9).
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
  production smoke in [run 48362766813](https://github.com/Officialsayp/saypix/actions/runs/48362766813).
  Artifact visibility waits are bounded; mismatched identity or digest must
  block deployment. SHA-256 integrity checks are not independent signatures.
- The final ruleset GET audit on 2026-12-10 verified all four active rulesets,
  original checks preserved, new dependency-review checks bound to GitHub
  Actions, and CodeQL thresholds as above. This is configuration evidence:
  the first ordinary merge after the final ruleset update is still required
  to demonstrate operational compatibility. Do not manufacture a failed
  production merge or intentionally introduce vulnerabilities for testing.

Residual scope: private repository rulesets remain unavailable on the current
plan. Account MFA and credential scope audit are separate roadmap items.
No paid security features were required. Revisit alert triage and scan coverage
when dependencies, modules, workflows or repository visibility change.

## VPS security

See the [C1 VPS security hardening evidence](runbooks/vps-security-hardening.md)
and the [C2 explicit default-reject candidate](runbooks/nginx-default-reject.md).
The candidate is not yet installed on the live Nginx instance.

## Application security boundary

Infrastructure does not replace application controls:

- Auth owns cookie/JWT/CSRF/session security;
- services own authorization and input validation;
- the HTTP reverse proxy is not the authority for business RBAC;
- frontend route guards are not backend authorization.
