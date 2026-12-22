# AGENTS.md — personal-infra

Repository instructions for shared personal infrastructure of `maxzolotoy.com` and `zolotoy.dev`, including future backend services.

## Instruction scope and precedence

- Follow system/developer/tool instructions, then explicit user instructions.
- This file applies repository-wide; read narrower `AGENTS.md` / `AGENTS.override.md` if added later.
- Start with `git status --short`, relevant diffs and the runbook/ADR for the affected environment.
- Preserve user work and make the smallest cohesive operational change.
- Infrastructure plans are not proof of production state. Verify live state before operational work.

## Source ownership

| Concern | Owner/source |
| --- | --- |
| Business/API behavior | Service repository / canonical OpenAPI |
| Service Dockerfile, migrations, local Compose | Service repository |
| Frontend runtime/base URL behavior | `Officialsayp/zolotoy-dev-frontend` |
| System-level repo boundaries | `Officialsayp/zolotoy-dev` |
| Production/integration topology, edge, shared ops | This repository |
| Actual deployed state | Active config + runbook + live verification |

Do not reimplement service business logic here or make infrastructure config a hidden API contract.

## Bootstrap rule

Until a backend image exists, keep this repository documentation-first. Do not add a fake production
Compose file full of non-existent images/ports merely to make the tree look complete. Add runnable
artifacts when they can be validated against real service contracts and health endpoints.

Exception for the observed existing static sites: `iac/web-baseline.yml` provides a guarded,
**partial** clean-host package/user/directory bootstrap based on real VPS inventory. It does not
replace the running VPS, deploy any sites or imply the backend is ready. Validate Ansible syntax in CI;
never apply to a host with existing live release pointers, and require explicit operator consent.

The `scripts/recovery_archive.py` utility validates a **user-provided already-restored**
Recovery Set and may stage its archive *only* under a fresh private `/tmp` or `/var/tmp`
path with explicit acknowledgement. It cannot install live configs, issue certs or
retrieve S3 secrets. Do not misrepresent synthetic CI tests as a completed clean-host
restore, or expose/archive extracted private key content in workflow artifacts.

`restore_nginx.py` is a separate **new-host only** operator-approved tool for
explicit SHA-256-reviewed, non-key Nginx config files. Its default mode is
read-only. Applying requires root, exact hostname confirmation and absence
of all existing site `current` pointers. It validates `nginx -t`, retains
a root-only rollback journal and never reloads Nginx. Certbot private keys,
systemd activation and live site cutover require separate review.

`review_certbot_systemd.py` audits selected metadata from an already verified,
locally protected Recovery Set without extracting key material, printing raw
configuration values or executing system services. It must never be extended
to automatically install TLS private keys, run Certbot renewal, enable timers,
or modify the live VPS without a separate explicit authorization.

## Target principles

- Single Selectel VPS + Docker Compose is the first production-like target; Kubernetes/Helm is a
  stretch goal, not a prerequisite.
- Select the edge after checking the currently installed VPS: source repositories contain both Caddy
  and Nginx profiles. Reuse the verified active edge, TLS renewal and rollback contract; do not copy
  unrelated IPs/domains/secrets or migrate the web server merely for consistency.
- Keep only edge ports public. Databases, Redis, Kafka, internal metrics and admin tooling stay on
  private/internal networks unless explicitly justified.
- Service repositories remain independently runnable. This repo consumes built images; it does not
  become the only development environment.
- Preserve service data ownership. Physical consolidation for a small VPS must not permit cross-service
  tables, migrations or direct SQL dependencies.
- Kafka is shared integration infrastructure; consumer semantics and event handling remain service code.
- Shared observability may include Prometheus/Grafana and, when instrumented, an OTel Collector. Do not
  add ELK/Loki/Tempo/ClickHouse just for architecture decoration.

## Secrets and security

- Never commit secrets. Real `.env`, SSH keys, JWT signing keys, DB passwords, registry credentials,
  S3/restic credentials and TLS private keys stay outside Git.
- Prefer Docker Compose secrets/file mounts for sensitive runtime values instead of broad environment
  variables where service configuration supports it. Host secret files must be permission-restricted.
- In GitHub Actions, use minimal `permissions`, GitHub Environments for production gates/secrets and
  immutable full commit SHAs for third-party actions when workflows are added.
- Do not expose Portainer, Kafka UI, Prometheus, Grafana or database ports publicly by default.
- Avoid `tls_insecure_skip_verify`, wildcard firewall openings and privileged containers without an
  explicit threat/operational justification.

## Deployment safety

Operational writes require explicit authorization. Before a production change:

1. identify affected services/data;
2. capture the current deployed image/config set;
3. validate configuration locally/CI;
4. confirm backup/restore implications for schema changes;
5. deploy with one production concurrency lane;
6. verify readiness and external smoke checks;
7. keep an executable rollback path.

Do not treat `docker compose up -d` success as application readiness. Use service readiness endpoints
and user-visible/API smoke checks.

Never force-push, delete production resources, prune volumes, reset databases, rotate keys or modify DNS
without explicit authorization for that destructive/external action.

## Change discipline

- Update an ADR when changing a durable architecture choice (edge, registry, deployment model, data
  topology), not for routine version bumps.
- Update the runbook whenever the actual deployment or recovery procedure changes.
- Pin production images to immutable digests or Git-SHA-derived tags; avoid relying on `latest` for
  rollback-critical deployment.
- Prefer production override/compose files to source-code bind mounts. Keep application code inside
  built images.
- Add resource limits/healthchecks/restart behavior based on measured service needs, not invented values.

## Verification

Bootstrap/docs changes:

```bash
python scripts/check_docs.py
git diff --check
```

Once corresponding files exist, expected checks include:

```bash
docker compose config
# Caddy edge only: caddy validate --config <Caddyfile> --adapter caddyfile
# Nginx edge only: nginx -t -c <nginx.conf>
```

Add Terraform validation only if Terraform is actually introduced. Report unavailable checks honestly;
do not claim a deploy or restore test from static validation.

## Maintaining these instructions

This file takes its workflow/safety foundation from `Officialsayp/maxzolotoy-com/AGENTS.md` (runbooks,
rollback, no secret leakage, live-state verification) and `Officialsayp/zolotoy-dev-frontend/AGENTS.md`
(source hierarchy, bounded context reading, explicit TBD contracts, focused verification). Keep durable
rules here and detailed procedures under `docs/`.

## Documentation languages

Maintain original English technical documentation and matching Russian `*.ru.md` companions. Preserve commands, paths, code, identifiers, dated evidence and safety gates. Translations are not independent operational authorities; review original runbooks and current evidence before applying changes. Update both languages together, and keep the paired-document coverage check passing. Do not copy private handoff material or secrets into translations.
