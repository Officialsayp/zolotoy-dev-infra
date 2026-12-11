# Production operational acceptance — provider and host recheck

Observed 2026-12-11 UTC / MSK through the authorized Selectel and Cloudflare
sessions, Gateway SSH, HetrixTools API, and public DNS/HTTPS probes. See the
[acceptance index](operational-acceptance.md) for historical evidence.

## Privileged read-only evidence — 2026-12-11 MSK

The owner ran the read-only collector in the existing administrative shell
on `maxzolotoy-origin` and supplied its output. This update resolves the
firewall read-access gap and verifies the current recovery script's Caddy
path dependency.

### C1 — effective firewall rules

UFW was active with low logging. Its explicit user rules were inbound
TCP 22 (OpenSSH), 80 and 443 from anywhere for both IPv4 and IPv6. UFW
reported incoming deny, outgoing allow and routed filtering disabled.
Both iptables frontends reported `nf_tables`. The live IPv4 and IPv6
`filter` base chains had INPUT drop, OUTPUT accept and FORWARD drop
policies, each with six jumps into UFW chains. The collector reported no
additional base-chain hooks and did not expand every UFW built-in rule.

The three port numbers match the observed listeners and duties: SSH for
administration and CI/CD, HTTP for redirects and ACME HTTP-01, and HTTPS
for the sites. No additional inbound user port or duplicate rule within
an address family was found. The SSH rule is open to any source and the
default egress policy is allow. Narrowing those permissions still
requires evidence of the full owner/CI SSH source set and outbound
dependencies, plus the previously recorded rollback safeguards. The
earlier interface observation showed link-local IPv6 only. UFW's IPv6
rules are independent of Internet IPv6 reachability. No firewall rules
were changed.

### F3 — live recovery and legacy scripts

- The live `/usr/local/sbin/site-recovery.py` hash matches the
  [December 10 reviewed version](../backups.md#expanded-configuration-recovery-scope--2026-12-10-d21).
  Both `etc/caddy` and `var/lib/caddy` appear in `BASE_PATHS` at line 22
  and in the required inputs at line 67. Removing either directory can
  break Recovery Set generation with this version.
- The protected config-backup, offsite-backup and Restic-check wrappers
  each reference `site-recovery.py` at line 2. Earlier systemd evidence
  shows offsite backup and Restic check remain scheduled. The wrapper
  matches are static references. The owner did not execute any wrapper
  during collection.
- Both legacy certificate helpers retain Caddy references and the old
  renewal helper refers to `lego` and `install-certificate`. Neither
  release-cleanup script matched the selected legacy references. This
  bounded search does not establish that either script is safe to remove.
  The live migration rollback script still references Caddy. Retain the
  required Caddy paths and preserve the rollback package and state until
  the recovery and rollback contracts are separately reviewed.

## Owner confirmation and read-only host review — 2026-12-11 MSK

- **D1 accepted.** The owner confirmed receipt of the Telegram test.
  HetrixTools acknowledged both test sends. The Email test was observed in
  Proton Mail and Telegram receipt was confirmed separately by the owner.
- **C1.** The UFW `before`, `after` and `user` files for both IPv4 and
  IPv6 under `/etc/ufw` were present and owned by `root:root` with mode
  `0640`. Both `sudo -n ufw status verbose` and
  `sudo -n nft list ruleset` required interactive authentication. Effective
  rules and any redundancy remain unverified. No rules were changed.
- **F3.** `zolotoy-dev-certificate.service` points to
  `/usr/local/libexec/zolotoy-dev/renew-certificate`. Its source references
  both `/usr/local/libexec/zolotoy-dev/lego` and `install-certificate`.
  The `lego` file exists as a root-owned, statically linked x86-64 executable
  outside the usual executable paths, with no package ownership returned
  by `dpkg-query -S`. Both scripts contain Caddy references. The legacy
  certificate, config-backup and release-cleanup timers were inactive and
  disabled. The current Certbot and release-prune timers remained scheduled.
  In a bounded inspection of readable systemd, cron, Nginx, renewal-hook and
  libexec files, references to the legacy certificate chain were confined
  to its unit and helpers.
- **F3 recovery boundary.** The retained October 30 migration rollback
  script enables and starts Caddy using the retained configuration and state.
  The local October 30 recovery script also lists `etc/caddy` and
  `var/lib/caddy` as required inputs. The December 10
  [backup change record](../backups.md#expanded-configuration-recovery-scope--2026-12-10-d21)
  documents three additions to that list. Live source at
  `/usr/local/sbin/site-recovery.py` is root-owned mode `0750` and could
  not be checked for those current requirements. Keep both paths protected.
  The root-owned backup, Restic
  check and retention wrappers still require privileged inspection before
  declaring the legacy files safe to remove. The wrappers were inspected
  for metadata only. No scripts or binaries were run, and the VPS
  configuration was untouched.

## Follow-up — 2026-12-11 MSK

- **C1.** The owner SSH login could read the persistent UFW defaults.
  `ufw.service` was active/enabled, `nftables.service` inactive/disabled,
  `ENABLED=yes` and `IPV6=yes`. Configured policies were input DROP, output
  ACCEPT and forward DROP. The live rule set and `/etc/ufw/user.rules` and
  `/etc/ufw/user6.rules` still require privileged read access.
- **D1.** HetrixTools returned `Notification Sent.` once for Email and once
  for Telegram using `Default Contact`. Proton Mail showed the received
  `Test Email Notification` at 16:45 MSK. Telegram receipt was still pending
  at that point.
  The contact editor was closed without saving. The test did not interrupt
  any monitor or heartbeat.
- **E1.** Both queried `.dev` parent servers returned DS for `zolotoy.dev`
  (key tag 2371, algorithm 13, digest type 2). The computed SHA-256 digest of
  the KSK matched the DS. `1.1.1.1` and `8.8.8.8` returned DS, DNSKEY, A
  and MX with AD. Cloudflare displayed the DNSSEC protection confirmation.
  The second domain still offered **Enable DNSSEC**, so it was enabled once
  in the existing Safari session and initially showed **Pending**.
- **E1 after activation.** At 18:50 MSK both `a.gtld-servers.net` and
  `b.gtld-servers.net` returned DS for `maxzolotoy.com` (key tag 2371,
  algorithm 13, digest type 2). Both Cloudflare authorities returned DNSKEY
  and RRSIG(DNSKEY). `1.1.1.1` and `8.8.8.8` returned A and Proton MX
  with RRSIG and AD. All four public HTTPS hostnames returned HTTP 200 after
  redirects with TLS verification. The public DNSSEC validation gate passed
  for both domains. No parallel automation was added.
- **D3 / E2 and F3.** The owner SSH login did not provide non-interactive
  sudo, observable Certbot journal history, or access to the protected
  backup/check and retention wrappers. The actual unattended renewal and
  legacy dependency review remain open.

The observations below describe the earlier baseline.

## Repository

[PR #33](https://github.com/Officialsayp/zolotoy-dev-infra/pull/33) and
[PR #34](https://github.com/Officialsayp/zolotoy-dev-infra/pull/34) are merged.
Both post-merge push workflows for
`3622dfeb6086e60e2c8b7ce36b8ca9466e7cc1c8` completed successfully:
[Verify](https://github.com/Officialsayp/zolotoy-dev-infra/actions/runs/48787639957)
and [CodeQL](https://github.com/Officialsayp/zolotoy-dev-infra/actions/runs/48787640134).

## C1 — Selectel and host firewall

- The console identified the active origin as a Selectel **VDS server** in
  `ru-7b` with a direct public IPv4, local disk, 1 vCPU and 1 GB RAM. The VDS
  product exposes no configurable security group for this server. Selectel
  documents that VDS has a single public address and does not support private
  networks or security groups. [VDS product documentation](https://docs.selectel.ru/vds-servers/about/about-vds-server/)
- Gateway observed public IPv4 and link-local IPv6 on `eth0`, an IPv4
  default route and no IPv6 default route. TCP 22, 80 and 443 listen on the
  IPv4 and IPv6 wildcard addresses. The DNS and Chrony sockets observed
  were loopback-only. A Mac-side TCP connect succeeded for 22, 80 and 443.
  SSH serves administration and deployment, HTTP serves the web edge and
  ACME HTTP-01, and HTTPS serves the sites.
- The audit login could not read the active rules with `nft`, `ufw`,
  `iptables` or `ip6tables`. Gateway's unprivileged empty nftables result
  is inconclusive given the direct permission errors. Effective ingress and
  egress defaults, existing IPv4/IPv6 rules and any redundancy remain open.
- Before a host firewall change, export the active rules and persistent
  configuration privately from the trusted owner session. Identify the
  actual backend, both address families, and the flows for owner and CI SSH,
  HTTP(S), ACME, S3, DNS, NTP and heartbeat. Keep the provider console and a
  separate verified SSH session open. Prepare a timed rollback that restores
  the original rules and persistence. Validate the candidate before applying
  it and confirm new SSH, public sites, CI access and backup/heartbeat
  connectivity before cancelling rollback. No firewall edits were applied.

## D1 — HetrixTools notifications

The API reported nine active monitors UP, including VPS Recovery Health.
All nine were assigned a contact list. The only configured list had Email
and Telegram. Safari reached the HetrixTools sign-in page and the connected
API has no test-send operation. No test submission or delivery was observed.
From an authorized dashboard session, use the contact-list test control
once per channel and record dashboard acknowledgement and actual receipt
independently. [HetrixTools test notification](https://docs.hetrixtools.com/create-a-contact-list/)

## D2 — Selectel S3 deletion resistance

The production bucket in `ru-1` is private, Standard and vHosted.
Versioning is enabled, Object Lock is off, and the visible storage-volume
limit is disabled. The configuration panel did not expose a lifetime
setting, and the Selectel S3 compatibility table marks Bucket Lifecycle
unsupported. Existing per-object expiration metadata was not inspected.
[S3 API compatibility](https://docs.selectel.ru/en/api/object-storage-s3/)
and [Selectel bucket limits](https://docs.selectel.ru/en/s3/buckets/limits/)

IAM showed a project-scoped `s3.bucket.user` for the backup identity and
`s3.user` for the Mac/iPhone identity. The single observed Allow statement
names both service users and a console user, covers the bucket and all its
objects, and selects all 24 actions shown by the editor. The checked
operations included `GetObject`, `GetObjectVersion`, `PutObject`,
`DeleteObject`, `DeleteObjectVersion` and `BypassGovernanceRetention`.
Selectel evaluates IAM before applying the bucket policy. Both service
roles permit operations granted by this policy on the bucket, and
`s3.user` additionally permits listing project buckets. These are
configuration-derived permissions. No credential mapping by key value or
destructive permission probe was performed. The observed Governance
bypass grant is unnecessary today because Object Lock is off.
[Selectel IAM](https://docs.selectel.ru/s3/about/manage-access/) and
[bucket policy actions](https://docs.selectel.ru/en/s3/buckets/bucket-policy/about-bucket-policy/)

A delete without a version ID or an overwrite may be recoverable from a retained
version. Either broadly scoped service identity can permanently delete
object versions under the observed policy. The recovery identity therefore
does not provide independent read-only access. Keep the existing Restic
workflow until a separately authorized policy test can prove three scopes:
routine backup with necessary lock creation/cleanup and no deletion of
data/snapshot versions, independent list/read/version access with supported
`--no-lock` operations, and offline administration with separately approved
retention or maintenance. Verify the weekly check under the candidate
policy as well as a synthetic backup/restore. Do not layer blanket Object
Lock or per-object expiration over the active repository without testing
lock cleanup and pack/index integrity.
[D2 test plan](account-and-backup-access.md) and
[Restic retention security](https://restic.readthedocs.io/en/stable/060_forget.html)

The latest observed backup and full-check exits were successful at
01:34:12 UTC on Dec 11 and 20:03:31 UTC on Dec 10 respectively. Recovery
health exited successfully at 13:15:13 UTC on Dec 11. No additional snapshot
was restored and no S3 objects, keys, retention or policies were changed.

## E1 — Cloudflare DNSSEC and public DNS

- Safari showed **Pending** for `zolotoy.dev`, with automatic DS publication
  in progress. Both queried `.dev` parent authorities answered NOERROR
  without DS. `yew.ns.cloudflare.com` and `celeste.ns.cloudflare.com`
  returned DNSKEY and RRSIG(DNSKEY), algorithm 13, key tag 2371. Both Google
  and Cloudflare validating DoH resolvers returned A and MX with RRSIG and
  AD=false. AD on the DS negative answer authenticates the absence of DS.
- Cloudflare showed DNSSEC disabled for `maxzolotoy.com`; neither resolver
  returned a DS or DNSKEY. Activation remains gated on a matching DS and
  positive AD on the first domain's A and MX, followed by HTTPS and mail DNS
  checks. The prior handoff records an existing follow-up. Its schedule
  was not independently verified in this session and no parallel schedule
  was created. [Cloudflare Registrar DNSSEC](https://developers.cloudflare.com/registrar/get-started/enable-dnssec/)
- Both domains resolved the intended Proton MX pair, a single Proton SPF
  record, DMARC `p=quarantine` and the three Proton DKIM CNAMEs. The
  primary selector resolved to a published DKIM key for both domains.
  Both resolvers returned no TXT key at the targets of either alternate
  selector. Preserve all three CNAMEs for Proton's key rotation. This is
  public DNS evidence. Proton-side verification and mail delivery were
  outside the check. [Proton DKIM rotation](https://proton.me/support/anti-spoofing-custom-domain)

## D3 / E2 — Certbot and HSTS

`certbot.timer` was active/enabled, with a successful `certbot.service`
exit at 01:29:36 UTC on Dec 11 and the next run scheduled for 22:25:42 UTC.
The audit login could not establish renewal from journal output. The public
certificate dates still show Oct 30, 2026 issuance and Jan 28, 2027 expiry
on all four serving names. Observe a scheduled issuance, the Nginx reload
hook and the changed public certificate before increasing HSTS.

TLS and host verification succeeded for `zolotoy.dev`, `maxzolotoy.com`,
`www.maxzolotoy.com` and `origin.maxzolotoy.com`. Initial HTTP statuses
were 200, 302, 308 and 302 respectively. All four resolved to HTTP 200
after redirects. Each initial HTTPS response advertised HSTS
`max-age=300`, without `includeSubDomains` or `preload`.

## F3 — Legacy components

Nginx was active/enabled. Caddy 2.11.7 was installed, with both
`caddy.service` and `caddy-api.service` inactive/disabled. No installed
`lego` package or executable on the audit user's PATH was found. The
`zolotoy-dev-certificate.timer`, `maxzolotoy-config-backup.timer` and
`maxzolotoy-release-cleanup.timer` were disabled; their services were
inactive. `certbot.timer`, offsite backup, Restic check, recovery health and
`site-releases-prune.timer` are the current jobs. The old backup service has
a historical `site-recovery.conf` drop-in. The audit login could list the
backup/check and retention wrappers but could not read them. Inactivity in
systemd is established; removal eligibility still depends on privileged
inspection of those wrappers, hooks, cron, active configuration and the
emergency rollback instructions.

For a separately approved cleanup, first inventory and hash the candidate
package versions, units, drop-ins and scripts in a private manifest.
Preserve the Caddy configuration and verified package/reinstallation path,
plus the complete recovery material. Check references from every active
wrapper, hook and schedule, and review the package removal simulation.
Quarantine only individually approved, unreferenced legacy files on the
same host with original paths and permissions recorded. Verify systemd,
external HTTPS, the next backup/check/heartbeat and scheduled maintenance.
Restore the recorded files and unit state if any verification fails.
Package removal and disposal remain separate decisions.
