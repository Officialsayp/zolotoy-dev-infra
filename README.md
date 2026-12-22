# personal-infra

**English** · [Русский](README.ru.md)

Shared VPS infrastructure for [maxzolotoy.com](https://github.com/Officialsayp/maxzolotoy-com) and [zolotoy.dev](https://github.com/Officialsayp/zolotoy-dev-frontend), plus deployment plans for the [Go backend](https://github.com/Officialsayp/zolotoy-dev-backend).

This repository remains **documentation-first for backend deployment**. The Go Order service now exists
inside `Officialsayp/zolotoy-dev-backend`, but no production backend image, validated Compose stack or
GitOps deploy has been established. The static sites already have independent Selectel-related CI/CD;
do not duplicate their working deployment workflows.

> Repository renamed from `zolotoy-dev-infra` on 2026-12-23. The scope, VPS, deployment identities and historical evidence are unchanged.

## Ownership

This repository will own:

- production/integration Docker Compose that consumes published service images;
- edge TLS and reverse-proxy configuration;
- cross-service Docker networks;
- shared Kafka and shared observability topology;
- environment inventory and public host mapping;
- production deployment/rollback procedures;
- cross-service backup/restore procedures;
- infrastructure-level smoke checks.

Individual service repositories continue to own their own `Dockerfile`, migrations, service-local
`compose.yaml`, health endpoint implementation and application configuration schema.

## Current state (observed 2026-12-11 UTC / 2026-12-12 MSK)

Two public static sites are served by Nginx on one Selectel VPS.
Cloudflare provides authoritative DNS; DNSSEC was validated for both domains.
Public staging origin.zolotoy.dev is retired; the active maxzolotoy.com
technical origin remains required for production smoke. Both site pipelines
publish verified immutable artifacts with transactional smoke/rollback.

All four production Certbot certificates were successfully renewed in the
owner-approved controlled test on Dec 11 UTC; the deploy hook reloaded Nginx
and the public serials matched. They expire Mar 11, 2027 UTC. The normal
certbot.timer remains enabled; natural unattended issuance is a future
observation, not a result of this manual test. HSTS stage 1 is max-age=604800
on all four HTTPS names, without includeSubDomains/preload. CSP is preserved.
The seven-day observation ends no earlier than Dec 19 01:35:40 MSK;
the [operational acceptance index](docs/runbooks/operational-acceptance.md)
and [TLS/HSTS evidence](docs/runbooks/e2-security-drift.md) own the actual
transition gates. Do not treat final HSTS or final acceptance as completed.

Daily encrypted Restic backups and weekly full checks are externally monitored;
Email and Telegram test delivery was confirmed. Independent local recovery
on ARM64 and x86_64 was accepted in the agreed scope. The next backup of
the updated TLS/HSTS configuration still requires evidence. Additional S3
IAM hardening is owner-deferred, with the version-deletion risk retained;
account-password/MFA/recovery review and another replacement-VPS rehearsal
are excluded, not passed. See the [backup runbook](docs/backups.md) and
[independent recovery rehearsal](docs/runbooks/independent-recovery-rehearsal.md).

The Go Order service remains in development. No verified backend production
Compose, image or deployment on this VPS. Auth, Notification and Shortener
are planned; frontend demos use MSW. The guarded dual-site Ansible baseline
and local rehearsal do not establish full replacement-host production recovery.

## Planned edge topology

The frontend already defines separate service base URLs, so the initial backend deployment preserves
those public boundaries:

```text
order-api.zolotoy.dev         -> order-service
 auth-api.zolotoy.dev         -> auth-service
notification-api.zolotoy.dev  -> notification-service
shortener-api.zolotoy.dev     -> url-shortener management API
s.zolotoy.dev                 -> url-shortener public redirect path
```

The backend reverse proxy decision remains conditional on a live VPS audit: both Caddy and Nginx
profiles exist in the website repos. Reuse the currently validated edge and its TLS/deploy contract;
do not force a migration solely to introduce backend services.

Only the selected HTTP(S) edge (Caddy or Nginx) should expose public `80/443` on the single-VPS baseline. PostgreSQL, Redis, Kafka,
Prometheus metrics endpoints and service container ports remain internal unless an explicit
operational requirement says otherwise.

## Deployment strategy

Target progression:

```text
service repository
  -> verify/test
  -> build immutable image
  -> push to container registry
  -> select/promote image tag in personal-infra
  -> production environment gate
  -> docker compose pull
  -> docker compose up -d
  -> readiness/smoke checks
  -> rollback by previous immutable image set if needed
```

For Selectel, its managed Container Registry (`cr.selcloud.ru/<registry>/...`) is the preferred
candidate when backend deployment starts. The final registry choice should be recorded before the
first production workflow is added.

## Documentation

- [Operational acceptance index and remaining gates](docs/runbooks/operational-acceptance.md)
- [Independent recovery rehearsal and replacement-host gates](docs/runbooks/independent-recovery-rehearsal.md)
- [Recovery health monitoring](docs/runbooks/recovery-health.md)
- [Account security and backup deletion-resistance review](docs/runbooks/account-and-backup-access.md)
- [CSP/HSTS and drift baseline](docs/runbooks/e2-security-drift.md)
- [Public performance and accessibility audit](docs/runbooks/public-web-performance.md)

- [Architecture](docs/architecture.md)
- [Environment model](docs/environments.md)
- [Deployment plan](docs/deployment-plan.md)
- [Security baseline](docs/security.md)
- [VPS security hardening evidence](docs/runbooks/vps-security-hardening.md)
- [Nginx default-reject runbook and live acceptance](docs/runbooks/nginx-default-reject.md)
- [Observability](docs/observability.md)
- [Backup and restore plan](docs/backups.md)
- [Bootstrap Selectel runbook](docs/runbooks/bootstrap-selectel.md)
- [Gated web VPS Ansible bootstrap](docs/runbooks/web-vps-bootstrap.md)
- [Offline recovery archive validation and private staging](docs/runbooks/recovery-archive-staging.md)
- [Guarded reviewed Nginx configuration restore](docs/runbooks/nginx-reviewed-restore.md)
- [Offline Certbot/systemd recovery evidence](docs/runbooks/certbot-systemd-recovery.md)
- [Offline Restic backup wrapper and credential dependency review](docs/runbooks/restic-wrapper-dependency-review.md)
- [Independent macOS Restic access and Recovery Set validation](docs/runbooks/independent-macos-restic-restore.md)
- [Read-only current VPS backup/timer/disk operational audit](docs/runbooks/current-vps-operational-check.md)
- [Read-only release inventory and rollback-safe retention review](docs/runbooks/release-retention-audit.md)
- [Observed web VPS package versions](inventory/web-vps-observed-packages.yaml)
- [Deployment runbook](docs/runbooks/deploy.md)
- [Rollback runbook](docs/runbooks/rollback.md)
- [Portable VPS migration and recovery](docs/runbooks/portable-vps-migration.md)
- [ADRs](docs/adr/README.md)
- [Research references](docs/references.md)
- [Service inventory](inventory/services.yaml)
- [Retired public staging](docs/runbooks/retire-selectel-staging.md)
- [Agent instructions](AGENTS.md)
- [PR template](.github/pull_request_template.md)

## Verification

Repository documentation validation uses Python; the **web VPS baseline syntax check** additionally uses pinned Ansible Core on the CI runner. Check with:

```bash
python scripts/check_docs.py
python3 -m venv .venv
.venv/bin/python -m pip install -r iac/requirements.txt
.venv/bin/ansible-playbook --syntax-check iac/web-baseline.yml
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 -m py_compile scripts/recovery_archive.py
python3 -m py_compile scripts/restore_nginx.py
python3 -m py_compile scripts/review_certbot_systemd.py
python3 -m py_compile scripts/review_backup_wrappers.py
git diff --check
```

When active Compose/edge/IaC files are introduced, extend verification in the same change
(e.g. `docker compose config`, `caddy validate`, `terraform validate`) and document the exact command.

## No secrets in Git

Never commit production `.env`, SSH private keys, JWT signing keys, database passwords, registry
tokens, backup credentials or TLS private keys. See [docs/security.md](docs/security.md).

## Review and reuse

You may review the implementation for hiring or technical assessment without asking. [Reuse requires permission](COPYRIGHT.txt) unless otherwise authorized.

## Documentation languages / Языки документации

All 36 original Markdown documents have Russian counterparts. Russian navigation: [README.ru.md](README.ru.md). English originals remain authoritative; update both versions together. The documentation checker verifies that every documentation pair is present. / Все 36 исходных Markdown-документов доступны на обоих языках.
