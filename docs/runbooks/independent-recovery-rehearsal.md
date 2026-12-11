# Independent recovery rehearsal and replacement-host acceptance

**2026-12-11 status:** local recovery accepted; see the dated results at
 the end of this runbook. Additional replacement VPS testing excluded by
 owner decision. The procedures below remain reference for future incidents.

## Gate A — independently retrieve and stage

On the owner's local Mac, with FileVault enabled and independently saved
S3 HTTPS repository URL, S3 credentials and Restic password, use a trusted
checkout at the reviewed full commit. Do not copy secrets from the original
VPS during the test. Prefer a separate recovery-only key.

    git rev-parse HEAD
    restic version
    python3 -B scripts/rehearse_independent_recovery.py \
      --snapshot FULL_VERIFIED_SNAPSHOT_ID \
      --recovery-set EXACT_RECOVERY_SET_NAME \
      --acknowledge-sensitive-data

Replace the placeholders with independently recorded exact snapshot and set
identities (not latest). Use a snapshot from after the reviewed gzip changes.
The CLI checks FileVault and the scratch filesystem, then uses four exact
Restic dump operations with no lock/cache, bounded output and timeout.
Credential prompts are hidden; never send values to chat, GitHub or CI.
Raw Restic errors are withheld. It verifies archive SHA-256, size and GZIP
integrity, stages both regular website payloads, and copies exactly 11
allowlisted regular configuration/script files matching the approved
[drift manifest](../../inventory/web-vps-drift.json) by bytes, archived owner
and mode. The existing Nginx tool validates the four-file review plan.
No TLS private keys, SSH authorized keys, archive symlinks or rest of the
system tree are extracted. Temporary data is removed after rehearsal.
SSD deletion is not secure erasure; encrypted storage is required.

Success means exact data retrieval and selected-file staging, not validated
Nginx includes, installed site pointers, runtime services or full host
recovery. A baseline mismatch is a STOP requiring review, not regeneration
of the manifest to suppress the mismatch. The test is not independent if
credentials are obtained from the source VPS during it.

The synthetic suite runs an actual disposable local Restic round trip if
the binary is present. CI runs it inside Ubuntu 26.04 after clean bootstrap.
No real backup or secrets may enter CI.

## Gate B — disposable replacement host (separate host/cost approval)

1. Define loss-only versus suspected compromise. If compromise, do not trust
   copied keys, host identity or unreviewed archive executables.
2. Start a clock at declaration; record the chosen recovery point and age.
   Prepare isolated Ubuntu with adequate disk and no live DNS. Verify
   console access and fresh SSH host fingerprint.
3. Run guarded [Ansible baseline](web-vps-bootstrap.md); verify both deploy
   identities, packages/modules, owner SSH and firewall. Never copy numeric
   UID/GID blindly.
4. Stage reviewed configuration and site payloads using the archive tools.
   Review remaining wrapper/includes against installed packages; reconstruct
   only necessary symlinks. Follow [Nginx restore](nginx-reviewed-restore.md)
   with rollback BEFORE activating release pointers.
5. Restore or reissue TLS based on threat scenario. Check SAN, key pairing,
   chain, expiry, challenge webroot and deploy hook. Do not resurrect retired
   staging or legacy Caddy/lego. No insecure TLS exceptions.
6. Install both payloads with reviewed deploy identity and mode; reconstruct
   fresh relative current links rather than following archived pointers.
   Test hostname/SNI against isolated new IP (curl --resolve with trusted TLS):
   locales, redirects, origin noindex, demo/MSW, Markdown, release identity,
   CSP/HSTS and gzip.
7. Reconcile GitHub deployment keys, host pinning, IP/Environment settings.
   Prove an ordinary release and rollback on the replacement host; do not
   modify real production settings until separately authorized.
8. Review systemd, wrappers and secret custody. Test backup write/restore
   using a separate disposable repository; do not run a second host's backup
   against the working repository inadvertently. Check monitor notification,
   backup/check timers and Certbot lifecycle.
9. Record time at each gate. Simulate DNS mapping locally in rehearsal.
   Actual DNS cutover needs separate authority, matching TLS and external
   acceptance. If original host is lost, rollback means known-good release
   or configuration on replacement, not a nonexistent IP.

## Gate C — evidence and residual risks

Record timestamps and pass/fail, never secrets/private repository URLs,
keys or archive contents. Daily backups aim for approximately 24 hours RPO
if jobs succeed; actual RPO is age of the last usable recovery point and may
be longer after jitter/failure. Set an RTO target with the owner before the
replacement-host rehearsal; measure actual RTO. An isolated serving test is
not proof of a real public cutover. S3 deletion resistance, independent
account recovery, provider-wide failure and account takeover are separate
gates. A recoverable single VPS is not high availability.

## Retain a selected stage on an isolated replacement host

After independently restoring the four exact files into a protected,
operator-owned directory on trusted encrypted storage, a separate offline
mode can retain the two payload trees and approved config subset. Create an
empty private 0700 parent under /var/tmp first; use a new child name:

    python3 -B scripts/rehearse_independent_recovery.py \
      --from-recovery-set /secure/path/RECOVERY_SET \
      --stage-dir /var/tmp/PRIVATE_PARENT/selected \
      --acknowledge-sensitive-data

This mode does not contact S3 or run services. It leaves web-payload,
reviewed-config, nginx-plan.json and review.json (release IDs, counts,
explicit safe_to_install=false) only in the newly created protected stage.
The parent must be an existing canonical private operator-owned directory;
Linux encrypted storage must be independently verified by the operator.
Failed staging cleans only its newly created destination; an existing
destination is never removed or overwritten. The four-file Nginx plan is
input for separate reviewed installation, not authority to apply. Copying
staged bytes to live site paths and creating current pointers remain an
explicitly authorized replacement-host operation.

## Observed isolated serving rehearsal (2026-12-10 UTC / 2026-12-11 MSK)

On the original VPS, without sudo, a disposable fixture archive was built
from the actual 21 Saypix and 120 frontend public release files, the 11
non-secret reviewed drift files and a synthetic external link. It did not
read the protected real Recovery Set or any real TLS/S3/SSH credentials.
The accepted selective staging tool recovered all 141 payload files and
11 reviewed files. SHA-256 inventories matched the two active public
release trees; fresh relative current links were built only in the fixture.

An independent unprivileged Nginx instance used the restored four-file
configuration subset, rewritten solely for loopback high ports, temporary
paths and a generated test certificate with four SANs. The client trusted
that certificate explicitly and verified hostname/SNI. The initial
nginx -t failed because distribution module includes use relative modules/
paths with the altered prefix; linking only the fixture's modules directory
to the installed package module directory resolved it. No production config
or service reload occurred.

The final rehearsal passed nginx -t, 24 HTTP/TLS responses (both languages,
WWW redirects, origin noindex, demo/MSW, Markdown, gzip, CSP/HSTS, four
HTTP ACME challenge responses and redirects, retired staging HTTP 410)
and two rejected TLS handshakes for unknown/retired names. The local process
and temporary data were removed. This is a serving test from a synthetic
archive assembled from live public files, not a clean-host restore or a
test of actual production key recovery, owner access, CI redeployment,
S3 authorization or provider-level DNS cutover.

### Observed package and DNS dependencies

The four reviewed Nginx files include the package-provided mime.types
(nginx-common) and three modules-enabled links to package configuration
for libnginx-mod-http-headers-more-filter, libnginx-mod-http-js and
libnginx-mod-stream. Rebuild the package-managed links via the package
installation rather than transplanting archive symlinks. Four certificate
lineages are required for maxzolotoy.com, www.maxzolotoy.com,
origin.maxzolotoy.com and zolotoy.dev. The existing webroot is
/var/lib/letsencrypt. The private key files remain a separately reviewed
TLS gate.

The same four names had A records pointing to the existing public IPv4
135.106.186.27 with observed TTL 300 seconds; no AAAA answers were observed
in these queries. Verify current authoritative records and DNSSEC immediately
before any separately approved cutover. Do not modify mail, DKIM, SPF,
DMARC or unrelated records or recreate retired staging. An isolated
rehearsal must not change any public records. DNS TTL is not a guaranteed
maximum outage or propagation time.

## Accepted local recovery rehearsal (2026-12-11)

**Scope accepted by the owner from the private handoff and recorded lab
results.** No new execution is performed by this documentation. The owner
explicitly decided not to perform a full rehearsal on another VPS. This
supersedes the historical open local-recovery gates above, not the technical
prerequisites for a future real migration.

- Gate A: from a FileVault-enabled Mac, independently retrieved the four
  exact Recovery Set files from the Dec 10 20:02 UTC post-gzip snapshot
  without using the source VPS. SHA-256, byte length and GZIP passed;
  1,055 archive entries, including 110 symlinks. Selected 21 Saypix files,
  120 frontend files and 11 reviewed configuration/script files; the
  four-file Nginx plan passed. No archived symlink was installed. Exact
  snapshot/set identifiers and raw private reports remain with the owner.
  This snapshot precedes the final accessibility releases; it is not
  evidence for an arbitrary latest snapshot.
- Local ARM64 Ubuntu 26.04.1 in UTM with LUKS: real recovered payload,
  native Nginx modules, separately trusted lab certificate, nginx -t and
  28/28 HTTP/TLS checks passed. Verified locales, redirects, origin noindex,
  Markdown, demo/service worker, gzip, ACME and rejection of unknown TLS.
- Local x86_64 Ubuntu 26.04.1 in UTM emulation, no forwarded ports:
  verified image checksum; unchanged Ansible baseline first run
  ok=10 changed=4 failed=0, repeat ok=10 changed=0 failed=0. Transferred
  selected files without S3 credentials; loopback Nginx and lab TLS.
  28 serving checks and 46 cumulative HTTP/TLS checks including release tests
  passed. The two counts overlap; do not sum them.
- Both deployment scripts passed local activation and intentional
  post-switch failure with automatic rollback, with lab path/HTTP
  adaptations. Frontend also passed explicit rollback to archived release.
  No replacement-host production GitHub Actions deployment was executed.
- Separate local Restic backup, full data check and restore matched all
  152 files byte-for-byte (141 website files + 11 reviewed files). Local
  name mapping simulated cutover to the replacement test endpoint with
  trusted lab TLS; the source test endpoint was stopped. No public DNS
  record or real S3 data was changed.
- Both stopped UTM VMs and remaining test images were removed on 2026-12-11.
  Temporary data/access removed; no additional VPS was provisioned.

The local scope is **closed**, not a full provider replacement or HA
certification. Gate A's explicit safe_to_install=false and
full_host_recovery_verified=false remain correct. Strict whole-tree
extraction, public CA issuance/production TLS, new provider console and
owner access, real DNS cutover, GitHub Environment rebind and remote CI
deployment, production systemd/backup integration on a new host, real S3
write/restore from that host, external notifications and timed end-to-end
RTO were not exercised. Daily backups are not a guaranteed RPO. Do not
recreate the lab or order another VPS without a new owner decision. No
production, DNS, S3, credentials or costs changed during the local tests.
