# Operational acceptance index — static production sites

Observed 2026-12-10 UTC / 2026-12-11 MSK; local recovery and documentation acceptance updated 2026-12-11. This index points to the
domain-specific source of truth; historical runbooks remain evidence, not
commands to replay. It is not a continuous health claim or security audit
certificate. Check the actual state before any new operational change.

**Latest provider and host evidence (2026-12-11).** See
[production operational recheck](operational-provider-recheck-2026-12-11.md)
for the post-merge CI result, VDS firewall scope, S3 IAM and version-deletion
findings, notification delivery gate, DNSSEC and TLS observations, and
legacy cleanup prerequisites. The dated entries below preserve the earlier
observations.

## Scope and accepted work

- **SEO and maintenance:** bilingual HTML/Markdown, llms.txt, canonical
  response headers, unified Person identity and verified deployments;
  Ubuntu maintenance and reboot accepted on Dec 9. See site repositories
  and [retirement evidence](retire-selectel-staging.md).
- **A / P0:** public staging retired, account quarantined, DNS A and
  dedicated certificate removed, HTTP 410/TLS reject retained, post-retirement
  backup verified. Owner confirmed staging Environment removal; independent
  admin API verification unavailable. Preserve the active Saypix origin.
- **B1–B4:** four public main rulesets and required checks verified;
  private repo plan limitation remains. Immutable verified artifact and
  transactional rollback for Saypix, expanded frontend production smoke,
  pinned Actions, dependency review, CodeQL, Go security gate and scoped
  deployment credentials accepted. See [security](../security.md) and
  [deployment](deploy.md). GitHub Environment branch case typo and
  eventual artifact visibility race resolved; subsequent ordinary deploys
  passed. See [Saypix #60](https://github.com/Officialsayp/saypix/pull/60).
- **C1–C3:** server SSH hardening, no permanent audit sudo, owner console
  recovery verified, Chrony/Rsyslog stock AppArmor enforcing, default
  reject and response headers accepted. Provider firewall and owner key
  identity review remain open; no custom Nginx/SSH AppArmor profile.
  See [C1](vps-security-hardening.md), [C2](nginx-default-reject.md),
  [security](../security.md).
- **D1:** nine HetrixTools monitors, email/Telegram assigned, scheduled
  heartbeat observed. All nine up at last check; deliberate delivery test
  still unperformed. Two one-minute monitor incidents have unknown cause,
  not proof of VPS outage. See [observability](../observability.md) and
  [E2 incident note](e2-security-drift.md).
- **D2:** encrypted daily backups, weekly full checks, 14 local Recovery
  Sets, expanded host-config coverage, external freshness heartbeat.
  Exact Dec 10 20:02 UTC remote set retrieved, all four file hashes and
  141 public payload files matched; scope is snapshot-specific and precedes
  the two final accessibility releases. Versioning enabled; deletion
  resistance, IAM and independent provider copy not proven. No remote
  forget/prune or policy change. See [backups](../backups.md),
  [recovery health](recovery-health.md), [access review](account-and-backup-access.md).
- **D3:** four active lineages and successful Certbot dry-run, existing
  renewal timer and reload hook; actual unattended issuance still pending.
  Legacy lego timer disabled. See [Certbot recovery](certbot-systemd-recovery.md).
- **E1:** zolotoy.dev DNSSEC signing initiated; parent DS pending at last
  authoritative check. maxzolotoy.com remains disabled pending sequential
  validation. Recheck parent DS, DNSKEY, validating resolver AD and site/mail
  before the next domain; do not confuse signed zone with validated chain.
- **E2:** CSP enforced, four HTTPS hosts HSTS max-age=300. Browser and
  live checks passed; no includeSubDomains/preload. Long max-age deferred.
  See [E2 drift](e2-security-drift.md).
- **E3:** resource observation showed no evidence requiring swap, tariff
  increase or extra services. Review if OOM, storage or pressure changes.
- **E4:** partial account/scope verification only. On 2026-12-11 the owner
  excluded the account-password, MFA and account-recovery review from the
  remaining work; not verified or passed. Historical SSH key identification
  remains a C1 owner decision; effective Selectel S3 IAM remains D2.
- **F1:** reviewed 11-file read-only drift baseline matches; not exhaustive
  IaC. See [manifest](../../inventory/web-vps-drift.json).
- **F2:** dual-site Ansible bootstrap and idempotence in disposable Ubuntu
  CI, protected real archive inventory, selective payload tools, real
  local Restic fixture round trip, nine new tests and isolated Nginx
  serving (24 HTTP/TLS responses, two rejected TLS names) accepted.
  The latter used synthetic archive and test cert on the source host.
  On 2026-12-11 independent Mac retrieval of the exact post-gzip Dec 10
  Recovery Set passed. Local isolated Ubuntu ARM64 and x86_64 recovery,
  28/28 ARM64 and 46 cumulative x86_64 HTTP/TLS checks, x86_64 Ansible
  idempotence, local deploy/rollback and 152-file byte comparison passed.
  **Accepted in the owner's agreed local scope; no further replacement VPS
  rehearsal authorized.** Real production TLS, provider console, new-host
  GitHub Actions/systemd/S3 integration, external cutover and timed RTO
  remain unverified, not passed. Both lab VMs removed. See
  [independent rehearsal](independent-recovery-rehearsal.md).
- **F3:** legacy cleanup deferred; no arbitrary deletion of inactive
  service configs or rollback material.
- **F4:** targeted gzip reduces eight initial JS/CSS assets by 63.63%
  after accessibility updates. Final six Lighthouse reports have no failed
  numeric accessibility audits. Saypix Performance 76/100/100, frontend
  99/99/99; other three categories 100 in all runs. Unknown isolated TBT
  outlier is not grounds for more changes. See [public audit](public-web-performance.md).

- **Documentation:** EN/RU acceptance completed for 92/92 document positions
  across the five repositories (including bilingual README files counted once).
  Frontend #52, Saypix #65, infra #30/#31/#32, umbrella #3 and the earlier
  backend documentation changes are merged. Applicable CI passed. This is
  structural/technical and targeted semantic acceptance, not independent
  exhaustive linguistic certification.

## Next gates

1. Read-only provider firewall and listening-port audit (C1); historical
   owner SSH keys require identification, not automatic rotation/removal.
2. Validate S3 IAM and deletion resistance (D2); any disposable repository,
   test writes or policy changes require separate authorization. Do not
   risk production backups or assume versioning provides immutability.
3. Check monitor notification delivery (D1) without interrupting production.
4. Complete sequential DNSSEC validation (E1) and observe actual unattended
   TLS renewal (D3); increase HSTS only after separate acceptance (E2).
5. Review legacy cleanup (F3) before any deletion; preserve recovery material.
6. Periodic evidence-based operations and final operational acceptance. The
   additional replacement-VPS rehearsal and account-security review are
   excluded by owner decision, not passed. Do not equate a recoverable
   single host with HA or promise uninterrupted service during provider failure.

No new paid resource, backend deployment, production configuration or
credential change is introduced by this documentation.

## Read-only operational recheck (2026-12-11 UTC)

The accepted local DR documentation is in main (PR #33). The following
observations are a dated recheck, not authorization to change production:

- **C1:** unprivileged network inspection found only TCP 22, 80 and 443
  bound to wildcard addresses; DNS and Chrony sockets were loopback-only.
  The public interface had global IPv4 and link-local IPv6, not global IPv6.
  These are listening-socket facts, not an external port scan or provider
  firewall proof. Reading the host firewall policy was denied without root.
  No privilege expansion or firewall change was attempted. The Selectel
  server port and security-group/filtering configuration still need
  authorized provider-console inspection. A router firewall does not
  filter direct public IP traffic; see [Selectel security groups](https://docs.selectel.ru/en/cloud-servers/security-groups/about/about-security-groups/).
- **D1:** all nine HetrixTools monitors were active and UP; every monitor
  used the same contact list with email and Telegram configured. The
  recovery heartbeat was UP. This is not evidence that a specific alert
  reached either channel. Use the provider's [test notification](https://docs.hetrixtools.com/create-a-contact-list/)
  control for each channel without disturbing production monitoring.
  A full incident/recovery notification exercise remains unperformed.
- **D2:** systemd reported successful offsite backup at 01:34:12 UTC
  on Dec 11, latest full Restic check at 20:03:31 UTC on Dec 10, and
  recovery health at 12:45:13 UTC on Dec 11. The backup, check and health
  timers were active/enabled, and no failed units were listed. This is
  service-status evidence, not inspection of a new exact snapshot.
  No current Selectel IAM/bucket-policy access was available for independent
  verification. Versioning is not immutability; the earlier deletion
  resistance plan still requires separate provider/test-scope approval.
- **D3:** certbot.timer active/enabled; certbot.service last exited
  successfully at 01:29:36 UTC on Dec 11. All four public HTTPS hostnames
  had valid certificates and expected HTTP status/redirect responses.
  All certificates were issued on Oct 30, 2026 and expire on Jan 28, 2027;
  no subsequent issuance was observed. The legacy lego-based timer
  remains inactive/disabled. A successful scheduled service run is not
  necessarily a renewal. Observe certbot.service and the actual certificate
  dates/reload evidence; no forced issuance or legacy timer enablement.
- **E1:** both Cloudflare zones active, but DNSSEC zolotoy.dev pending
  (key tag 2371, algorithm 13, digest type 2); maxzolotoy.com disabled.
  Two authoritative parent .dev servers returned NOERROR with no DS.
  Both child authoritative servers returned DNSKEY and RRSIG.
  Two validating resolvers returned NOERROR A/MX answers without AD
  for zolotoy.dev; both domains' Proton MX records resolved. Public RDAP
  identified Cloudflare Registrar for both domains and delegationSigned
  false. Four current HTTPS hostnames responded with TLS verification.
  This is a signed child without a validated parent chain. Cloudflare
  Registrar [documents automatic CDS/CDNSKEY submission taking one to two days](https://developers.cloudflare.com/registrar/get-started/enable-dnssec/).
  Continue the existing sequential monitoring; do not activate the second
  domain, disable/re-enable the first, or change records while this gate
  is pending.
- **F3:** Nginx active/enabled; Caddy 2.11.7 installed but inactive/disabled,
  and its historical config paths present. No lego package was listed;
  two standard executable paths were absent or not accessible. The legacy
  certificate, config-backup and Saypix release-cleanup timers were loaded
  but inactive/disabled. The replacement site-releases-prune timer was
  active/enabled. Bounded reverse unit-dependency inspection showed no
  dependents for the reviewed legacy units; active Nginx/Certbot/backup/
  check/health/retention units had no matching direct dependency properties.
  The non-privileged APT removal simulation proposed only removing Caddy
  (one package, no install/upgrade). This does not prove absence of
  references inside scripts, archived recovery material, or owner rollback
  requirements. Review those before separate removal approval. No actual
  packages, units, files, release directories or quarantined data removed.

E4 remains excluded; E2 HSTS increase remains deferred until the TLS
lifecycle gate is accepted. No new resource, credentials, DNS, production
configuration, S3 object or retention rule was changed during this recheck.
