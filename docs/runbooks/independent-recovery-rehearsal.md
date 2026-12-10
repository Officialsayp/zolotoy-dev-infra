# Independent recovery rehearsal and replacement-host acceptance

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
