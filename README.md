# zolotoy-dev-infra

**English** · [Русский](README.ru.md)

Cross-service integration and deployment infrastructure for the `zolotoy.dev` backend portfolio.

This repository remains **documentation-first for backend deployment**. The Go Order service now exists
inside `Officialsayp/zolotoy-dev-backend`, but no production backend image, validated Compose stack or
GitOps deploy has been established. The static sites already have independent Selectel-related CI/CD;
do not duplicate their working deployment workflows.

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

## Current state (observed 2026-12-10 UTC)

The two public static sites are served by Nginx on a single Selectel VPS.
Cloudflare is authoritative DNS; the public staging origin.zolotoy.dev is
retired and must not be recreated. The maxzolotoy.com technical origin is
still required for production smoke. Both site release pipelines publish
verified immutable artifacts and perform transactional smoke/rollback.
Four production TLS lineages use Certbot; actual unattended renewal remains
a future observation. Daily encrypted Restic backups and weekly checks
are externally monitored. See the [operational acceptance index](docs/runbooks/operational-acceptance.md)
for dated evidence, scope, remaining recovery/security gates and source links.

The Go Order service remains in development. There is no verified backend
production Compose, image or deployment on this VPS. Auth, Notification and
Shortener are planned services; the frontend demos use MSW. The guarded
dual-site Ansible baseline passed disposable Ubuntu 26.04 CI, not a complete
replacement-host recovery. See the [independent recovery rehearsal](docs/runbooks/independent-recovery-rehearsal.md).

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
  -> select/promote image tag in zolotoy-dev-infra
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

## License

No license is included yet because reuse terms have not been chosen explicitly.

## Documentation languages / Языки документации

All 36 original Markdown documents have Russian counterparts. Russian navigation: [README.ru.md](README.ru.md). English originals remain authoritative; update both versions together. The documentation checker verifies that every documentation pair is present. / Все 36 исходных Markdown-документов доступны на обоих языках.
