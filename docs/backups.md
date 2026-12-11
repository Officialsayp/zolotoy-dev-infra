# Backup and restore plan

Status (2026-10-31): operator-confirmed **independent Mac-to-Selectel S3
snapshot access and four-file Recovery Set restore**, with SHA-256, byte
length and GZIP integrity checks PASS. This test required no connection to the
source VPS. **This is not a clean-host or cross-provider website rebuild.**
The owner has deferred replacement-VPS testing until a second host exists.

**2026-12-11 update:** Independent Mac retrieval of the exact Dec 10 post-gzip
Recovery Set and selected-file recovery in isolated local ARM64 and x86_64
Ubuntu VMs passed. The owner accepted the local scope and excluded a further
replacement VPS rehearsal. The snapshot predates the final accessibility
releases. See [local recovery evidence](runbooks/independent-recovery-rehearsal.md).
Effective S3 IAM, deletion resistance and independent provider copy remain
unproven; no changes to the working repository are authorized by this result.

## Confirmed website recovery baseline (owner-supplied evidence)

- The existing `/usr/local/sbin/site-recovery.py` creates a manifest-protected local recovery
  set and uploads the recovery-set root plus `/var/backups/maxzolotoy` and
  `/var/backups/zolotoy-dev-production` to encrypted Restic storage in Selectel S3
  (region `ru-1`), tagged `site-recovery-v1`. The job records a confirmed snapshot ID and
  retains up to 14 locally verified recovery sets.
- A 2026-10-30 21:19 UTC recovery set contains an archive, JSON manifest, package inventory
  and systemd unit state inventory. The archive includes files in Nginx, Let's Encrypt,
  systemd, system-script, firewall, SSH and both **production** site paths.
  It does **not** include the `/var/www/zolotoy-dev/` staging tree.
- Local backups are root-owned (directory `0700`; individual recovery files `0600`);
  treat local unencrypted tarballs as sensitive, even when remote Restic storage is encrypted.
- On 2026-10-31 the owner ran an **isolated recovery from named Restic snapshot**
  `cb709afa632b3cc78616c28f91dfadfc0b385235a503f9db73ed780e7b6fc03e`
  into a temporary directory: all four required files were recovered, the archive
  SHA-256 matched both local and restored manifests, the compressed-stream integrity
  check passed, and the temporary test directory was removed.
- The underlying `restic check --read-data` reported success on 2026-10-30.
  This validates much more than backup-job exit status, but **does not prove**
  recoverability when the original VPS and its credential file no longer exist.
- Public frontend staging was retired on 2026-12-09. Historical backups and
  deployment evidence remain valid for their dates. Do not recreate the legacy
  staging account, certificate, DNS record or Nginx vhost from an older archive.
  The final staging tree is quarantined separately; its offsite coverage is
  not assumed. See [retirement runbook](runbooks/retire-selectel-staging.md).
- **Post-retirement backup evidence (2026-12-09):** offsite backup and Restic
  check completed successfully at 10:55:10 and 10:55:13 UTC. The local Recovery
  Set passed size/SHA-256, exact comparison of the three active Nginx
  configuration files, four certificate renewal-lineage checks and presence
  of both production roots. The retired web tree, TLS lineage live/archive
  paths and temporary sudo rule were absent. The matching remote Restic
  snapshot at 10:55:06 UTC contained all four expected files, and the retrieved
  manifest matched the local manifest byte-for-byte. The operator retains
  exact snapshot/archive identifiers privately. The 2026-10-31 independent
  retrieval remains historical evidence; retrieval of the complete new
  tarball from another host and an end-to-end clean-host restore remain
  unverified.

For exact restore scope, evidence qualifications and migration order, see
[portable VPS recovery runbook](runbooks/portable-vps-migration.md).

## Critical dependency: secrets must survive loss of the VPS

The current script sources `/root/.config/restic/maxzolotoy.env`. Do not assume that
this file can be retrieved after the VPS is destroyed. Verify **independently and out
of band** that an authorized operator can access, without relying on the old VPS:

1. Restic repository location, repository decryption password and required S3
   access credentials (plus the documented recovery process if keys are rotated);
2. provider console access, verified SSH host-key enrollment process, and the
   GitHub Environment deployment credential rotation/rebinding procedure;
3. DNS/CDN administrator access, current DNS zone export, domain registration
   access, and a way to issue/restore trusted TLS before a `.dev` cutover;
4. the required account/SSH/sudo configuration and any other **non-reconstructable**
   application secrets.

Store these in an appropriate encrypted password manager or vault with an
off-host recovery route and independent access control. **Never copy passwords,
private keys, certificates containing private keys, token values or raw secret
environment files into GitHub, CI artifacts, chat or ordinary documentation.**
Document existence, owner and recovery path, not secret values. Do not claim this
requirement is satisfied merely because secrets exist on the VPS.

## Future backend data (not yet deployed)

No verified production PostgreSQL/Kafka/Redis state or backend image deployment
exists at the observed baseline. When real backend state is deployed, require:

- service-owned PostgreSQL consistent database backups and documented restore order;
- infrastructure configuration and secrets available via independent secure recovery;
- selected durable state not reconstructable from source systems;
- explicit Kafka consumer/outbox consistency checks when event processing is introduced.

Redis cache is generally reconstructable and cannot be treated as the sole durable
copy. Kafka retention cannot replace consistent database backups. Do not turn
hypothetical backend components into invented running services.

## Evidence and next-stage priorities without a second VPS

**Passed (operator evidence, 2026-10-31):** independent Mac access to
encrypted Restic metadata, exact snapshot discovery and isolated retrieval of
all four protected Recovery Set files. The restored tarball SHA-256 and byte
count matched its manifest; streaming GZIP check passed. The Mac's temporary
restore folder was removed. The actual archive contents were not extracted
into a live filesystem. See
[independent macOS Restic restore](runbooks/independent-macos-restic-restore.md).

**Current-vps priorities:** inspect the real backup-check and offsite-backup
timer states/last results, local Recovery Set freshness, disk headroom, public
TLS renewal schedule and evidence, and whether there is a supported offsite
retention policy. Do these as bounded, read-only status checks; do not activate
timers, run backup/check jobs, prune or delete snapshots without separate
review. See [operational check](runbooks/current-vps-operational-check.md).

**Deferred — no second VPS available or authorized:** clean Ubuntu rebuild,
full tar symlink classification for staging, Nginx/Certbot/systemd restore,
both production websites' end-to-end smoke tests, GitHub deployment to
replacement host, controlled DNS cutover and rollback. These remain
**unverified**, not passed or waived. They can resume when a disposable host
is available, without modifying production.

**Still open on the existing VPS:** observed unattended Certbot renewal,
non-disruptive deploy/release retention and locking alignment with existing
GitHub Actions, backup cadence monitoring and S3 retention monitoring.
No automatic deletion should be implemented as part of a read-only audit.

## Expanded configuration recovery scope — 2026-12-10 (D2.1)

The current backup script at /usr/local/sbin/site-recovery.py was reviewed
against its observed SHA-256. Added exactly three configuration paths to
both BASE_PATHS and the local required-path list:
`etc/apparmor`, `etc/apparmor.d`, and `etc/sysctl.d`. The existing
recovery schema, credential handling, deployment/recovery locks, local
rotation and offsite operations are unchanged. The new directories
contained only root-owned directories and regular files, no symlinks,
hardlinks or group/other-writable entries at review. Ran the actual
candidate local() function with isolated ROOT and STATE under the existing
locks, no real backup directory or remote upload/rotation. Verified
archive size/hash, all 345 new regular files byte-for-byte, owner/mode,
C2 config and both production roots. Installed the tested script by atomic
replacement with exact previous source retained root-only.

Script SHA-256 before:
`07ad254983c86fa8595add65de6154499924894453c67165e2bb45a9983f9af4`.
After:
`b8f3297e76d31f859a5562c26fc5f09ff551fb2132e0a6b07426eef4674472ec`.

After C2 and C3 live acceptance, removed temporary Gateway sudo rule and
expiry units before starting the existing offsite service. Both offsite
and full Restic check returned success with fresh exit timestamps
06:35:56 and 06:36:01 UTC respectively. Verified the new 1,546,746-byte
archive against manifest SHA-256/size, exact live SSH config, four Nginx
files, updated recovery script, all 345 new config files with owner/mode,
four active certificate renewal lineages, both production roots and
AppArmor/tar package versions. Temporary privilege/rollback units and
retired staging tree absent. Queried the exact new remote snapshot and
verified all four Recovery Set files in it; full Restic read-data check
passed. The repository archive inspector independently accepted
1,047 entries (782 regular files, 156 directories, 109 symlinks) in
metadata-only mode. This is **not** extraction or clean-host restore
approval; symlink targets remain unvalidated for extraction.

The pre-backup metadata inventory showed 48 tagged recovery snapshots
over 42 UTC dates and 70 total Restic snapshots. Raw-data stats estimated
69,028,293 unique referenced compressed bytes and 498 blobs across that
repository. This is not the S3 billable size or verified provider retention
policy. Local rotation retained 14 validated sets after the new upload.
No remote forget/prune, deletion, bucket policy or credentials changed.
The original backup scope is otherwise preserved, including the deliberate
exclusion of password hashes and Restic credentials. Temporary privilege
rules/units must continue to be removed before maintenance backups;
do not restore transient administrative units from historical state.

Remaining D2 work at that earlier checkpoint included external backup freshness,
provider IAM/retention/versioning and deletion-resistance assessment, owner-side
independent recovery access recheck, and periodic restore rehearsal.
No automatic remote deletion or paid infrastructure is authorized by this
scope change.

## Pre-deploy rule

Any migration that can make rollback unsafe requires a backup/restore assessment
before production deployment. Never use `docker compose down -v` or delete
stateful data as part of routine rollback. Do not promise automatic rollback
across incompatible schema migrations.

## Recovery health monitoring — 2026-12-10

The existing daily/weekly jobs are now monitored by a separate local freshness
assessment and external private heartbeat. First provider acceptance and a
subsequent automatic scheduled heartbeat were observed; delivered notifications
still need owner verification. After temporary privilege revocation, the final
15:18 UTC offsite backup and full Restic check succeeded. The exact remote
archive matched the local SHA-256 and contained all six reviewed monitoring
files plus the active SSH configuration, with expected modes and owners.
Temporary privileges and the heartbeat credential were absent. S3 versioning
was confirmed enabled; Object Lock/lifecycle were not configured in the
inspected bucket. The ACL had no public group grant and the observed policy
had no wildcard-principal Allow statement; effective IAM deletion permissions
remain unverified. A read-only retention dry run against 51 tagged recovery
snapshots proposed keeping 20 and removing 31 (14 daily/8 weekly/6 monthly).
No actual snapshot deletion, retention, access key or bucket policy was
changed. The operator retains exact snapshot identifiers privately.
See [recovery health runbook](runbooks/recovery-health.md) for the non-secret
reference implementation, restore dependency and remaining gates.

## D2 — deletion-resistance design and current recovery recheck

The post-E2 18:36 UTC Recovery Set was uploaded, fully checked and retrieved
with matching SHA-256 after temporary sudo revocation. The older independent
Mac evidence remains historical. Owner has confirmed both Email and Telegram
notification channels in the assigned contact list; a deliberate end-to-end
outage/recovery notification test has not been performed. Separate S3 routine,
recovery and maintenance identities are proposed, not installed. No live
policy, credentials, lifecycle, Object Lock or snapshot deletion changed.
See [account and backup access review](runbooks/account-and-backup-access.md)
for the disposable-repository acceptance plan and independent current restore gate.

## D2 — post-gzip Recovery Set acceptance (2026-12-10 20:02 UTC)

After the accepted F4 live routing change and ordinary frontend #47 deployment,
the temporary maintenance sudo rule and expiry timer were removed and the audit
password locked. The existing offsite backup and full Restic check returned
success at 20:03:13 and 20:03:31 UTC. All four exact remote Recovery Set files
(recovery.tar.gz, manifest.json, packages.tsv, systemd-unit-states.txt) were
retrieved and matched the local SHA-256. Ten reviewed live Nginx/SSH/monitoring
files matched bytes, owner and mode. The protected archive had 1,055 entries,
including 110 symlinks. The website-only inspector identified and compared all
141 active website regular files (21 Saypix and 120 frontend) against the
retained release directories, byte-for-byte. The operator retains the exact
snapshot identifier privately. No credential, provider IAM, retention or
remote deletion changed. Recovery Health remained healthy. This is actual
archive verification on the original VPS, not independent off-host recovery or
full replacement-host installation. Later ordinary releases are covered by
the existing scheduled backup mechanism; this evidence applies to the specific
observed snapshot only.

## D2 — current scope and post-TLS/HSTS backup gate (2026-12-12 MSK)

The owner deferred the additional S3 IAM redesign: the private versioned bucket has Object Lock off and both service identities have `s3:DeleteObjectVersion`. Preserve the working schedules, credentials and retention; the [candidate permission plan](runbooks/d2-restic-s3-permission-plan.md) is not an active work order. Independent local ARM64/x86_64 recovery of the earlier accepted snapshot passed; no further replacement VPS rehearsal is authorized.

Controlled production TLS renewal and HSTS stage 1 changed the live certificate state and two Nginx files on Dec 11 UTC. Temporary sudo and expiry units were removed before the next routine backup. At the 22:47:46 UTC observation the last successful offsite backup was Dec 11 01:34:12 UTC and full Restic check Dec 10 20:03:31 UTC, both predating the change. Verify the next scheduled upload and full check, Recovery Health, and the protected manifest/configuration evidence for the updated Recovery Set before final acceptance; a successful timer or service exit alone is not proof of the exact archived contents. Do not publish private archive identifiers, keys or contents. See [renewal and HSTS evidence](runbooks/e2-security-drift.md) and [current acceptance gates](runbooks/operational-acceptance.md). No new backup has been claimed by this documentation update.
