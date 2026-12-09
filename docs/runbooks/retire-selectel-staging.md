# Retire public Selectel staging

Decision: 2026-12-09, approved by the owner. Status: **public staging retired;
post-retirement backup evidence passed; staging GitHub Environment removal
confirmed by the owner** (2026-12-09). Do not repeat this transaction.

## Completion evidence — 2026-12-09

- [Frontend PR #33](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/33)
  removed public staging deployment code and retained production deployment and
  local reference fixtures. The subsequent
  [production workflow](https://github.com/Officialsayp/zolotoy-dev-frontend/actions/runs/48274616301)
  passed. [Infrastructure PR #2](https://github.com/Officialsayp/zolotoy-dev-infra/pull/2)
  updated the clean-host recovery scope.
- The reviewed Nginx retirement transaction passed syntax validation and
  graceful reload. The operator recorded 68/68 production response comparisons.
  The retired hostname returns HTTP 410 and rejects TLS handshakes; the old
  web tree and account home were quarantined in a private, checksum-verified
  archive. The dedicated deployment account is locked, expired and has a
  non-login shell; it was not deleted.
- Only the retired staging DNS A record was removed. Both authoritative
  nameservers returned NXDOMAIN; production and other zone records were
  preserved. Certbot removed only the dedicated retired certificate lineage;
  four active lineages remain. CA revocation was not performed. Subsequent
  production checks included 28/28 public Markdown responses and four TLS
  hostnames. The production sites and origin for maxzolotoy.com remain active.
- Temporary privileged access for the audit account was revoked; an
  independent unprivileged sudo check rejected elevation.
- Offsite backup and Restic check completed successfully at 10:55:10 and
  10:55:13 UTC, respectively. A post-retirement Recovery Set passed local
  size/SHA-256 validation, exact Nginx file comparison, both production-root
  presence checks, four renewal-lineage checks, and exclusions for the retired
  web tree, TLS live/archive paths and temporary sudo rule. The matching
  encrypted remote snapshot (10:55:06 UTC, tag `site-recovery-v1`) contained
  all four expected files; its retrieved manifest matched the local bytes.
  Full identifiers and protected archive details remain in private operator
  records. The new remote tarball was not independently retrieved or
  restored; this is not a replacement-host recovery test.
- The owner confirmed removing GitHub Environment `selectel-staging`.
  Administration API verification was unavailable; `selectel-production`
  is outside removal scope and must be retained.

The public retirement and P0 backup checks are complete; the historical
staging recovery archive is retained privately. Its separate offsite
coverage and retention/destruction policy are not established by this check.
Do not restore the retired hostname or credentials from older backups.

## Historical pre-retirement baseline

- Before retirement, `origin.zolotoy.dev` had its own DNS-only A record to the shared Selectel VPS.
  No Cloudflare Worker routes were present in the zone at inspection.
- Last successful manual staging workflow: 2026-10-18, run 39130464671.
- Staging had its own `/var/www/zolotoy-dev/releases/current` pointer and
  `zolotoydeploy` SSH identity. Production uses `zolotoyprod`,
  `/var/www/zolotoy-dev-production/current` and separate locking/rollback.
- Nginx previously had separate staging HTTP/HTTPS virtual hosts and a separate
  certificate lineage. Verify the actual certificate SANs/renewal scope before
  removal.
- Existing site Recovery Sets omit the staging site tree. Archive it explicitly
  before changing the host. A backup job result is not proof of a full restore.

## Historical ordered transaction (reference only — completed)

Do not execute again on the current production host.

1. Merge the reviewed frontend retirement PR after CI; ensure no staging
   deployment is running. Disable the retired staging GitHub Environment and
   dedicated SSH access after verifying production credentials are distinct.
2. With temporary authorized root access, create a root-only recovery archive
   of the staging release tree and metadata, account authorization, exact Nginx
   config and dedicated certificate lineage. Verify archive digest and content
   without printing private keys. Keep production offsite backup intact.
3. Disable only the staging virtual hosts and deployment access; ensure an
   unmatched staging SNI/Host cannot serve a different production site.
   Validate Nginx and SSH configs before reload. Verify both production sites,
   `www.maxzolotoy.com` and `origin.maxzolotoy.com`, including actual release
   IDs, security/noindex policies, TLS and Markdown. Restore the original
   configuration if these checks fail.
4. Remove only the staging DNS A record after the host has stopped serving
   staging. Verify authoritative DNS and unchanged apex/mail/verification
   records. Remove the dedicated Certbot lineage through Certbot after no
   active Nginx config references it; never remove a shared certificate.
5. Quarantine staging files/account data outside the web root and prevent
   account login. Review backup/prune/renewal and recovery dependencies.
   Do not permanently destroy the recovery archive or historical snapshots.
6. Run post-retirement backup/check and confirm current production config
   recovery coverage. Verify public DNS, production endpoints, SSH and timers.
   Record actual changes, remaining limitations and rollback instructions.

## Recovery policy

The clean-host baseline no longer creates the legacy staging identity or
directories. Its old-pointer guard remains intentionally conservative.
Historical archives, documents and tests can mention five TLS names; new
recovery must restore only the current active production hostnames:
`maxzolotoy.com`, `www.maxzolotoy.com`, `origin.maxzolotoy.com`,
`zolotoy.dev`. Do not install historical staging Nginx/TLS entries or revive
its credentials. Keep local test fixtures; they are not public environments.

The offline Certbot metadata checker supports an explicit production-only
mode for new recovery sets; use historical mode to inspect five-name archives.
Independent replacement-host recovery remains unverified. No production DNS,
mail, release tree, deploy key, or automatic rollback is in retirement scope.
