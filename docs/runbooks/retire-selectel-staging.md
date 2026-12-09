# Retire public Selectel staging

Decision: 2026-12-09, approved by the owner. Status: **repository preparation;
live retirement pending separate verified transaction**. This is not a DNS or
VPS change receipt.

## Verified baseline

- `origin.zolotoy.dev` has its own DNS-only A record to the shared Selectel VPS.
  No Cloudflare Worker routes were present in the zone at inspection.
- Last successful manual staging workflow: 2026-10-18, run 39130464671.
- Staging has its own `/var/www/zolotoy-dev/releases/current` pointer and
  `zolotoydeploy` SSH identity. Production uses `zolotoyprod`,
  `/var/www/zolotoy-dev-production/current` and separate locking/rollback.
- Nginx currently has separate staging HTTP/HTTPS virtual hosts and a separate
  certificate lineage. Verify the actual certificate SANs/renewal scope before
  removal.
- Existing site Recovery Sets omit the staging site tree. Archive it explicitly
  before changing the host. A backup job result is not proof of a full restore.

## Ordered transaction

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
