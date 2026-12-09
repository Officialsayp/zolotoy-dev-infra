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

### Default-branch protection (observed 2026-12-09)

The four public repositories have active repository branch rulesets named
`Protect main`, targeting the default branch (`main`). The ruleset details
were verified through the GitHub API after creation by the owner.

| Repository | Ruleset | Required check contexts (GitHub Actions) |
| --- | --- | --- |
| [saypix](https://github.com/Officialsayp/saypix) | [29104623](https://github.com/Officialsayp/saypix/rules/29104623) | `test`, `verify`, `Detect UI changes for WebKit`, `Verify copy and curtain lifecycle in WebKit (Safari engine)` |
| [zolotoy-dev-frontend](https://github.com/Officialsayp/zolotoy-dev-frontend) | [29104882](https://github.com/Officialsayp/zolotoy-dev-frontend/rules/29104882) | `verify`, `nginx-profile / nginx` |
| [zolotoy-dev-infra](https://github.com/Officialsayp/zolotoy-dev-infra) | [29103945](https://github.com/Officialsayp/zolotoy-dev-infra/rules/29103945) | `verify` |
| [zolotoy-dev-backend](https://github.com/Officialsayp/zolotoy-dev-backend) | [29105661](https://github.com/Officialsayp/zolotoy-dev-backend/rules/29105661) | `build`, `lint`, `test`, `security` |

Common policy:

- Changes to the default branch require a pull request, resolved review
  conversations, and successful required status checks on an up-to-date branch.
- Required checks are bound to GitHub Actions as their source; bypass lists are empty.
- Default-branch deletion and non-fast-forward updates are blocked.
- Required human approvals are zero for the current single-owner workflow.
  Merge, squash and rebase are permitted; squash is the routine merge method.
- No mandatory deployment, code scanning, code quality, coverage or signature
  gate was added without prior validation of its compatibility.

Do not require a conditional workflow that may never report a check for an
otherwise valid PR. The frontend's path-filtered routing workflow and post-merge
production deployment are intentionally not required pre-merge checks. The
saypix WebKit job is conditional within an always-triggered PR workflow.
The backend `security` job uses `gosec -no-fail` and is not a blocking
vulnerability-findings gate; review its output separately.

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

## Application security boundary

Infrastructure does not replace application controls:

- Auth owns cookie/JWT/CSRF/session security;
- services own authorization and input validation;
- the HTTP reverse proxy is not the authority for business RBAC;
- frontend route guards are not backend authorization.
