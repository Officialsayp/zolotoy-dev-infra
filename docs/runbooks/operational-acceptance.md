# Operational acceptance index — static production sites

**English** · [Русский](operational-acceptance.ru.md)

Observed 2026-12-10 UTC / 2026-12-11 MSK; local recovery and documentation acceptance updated 2026-12-11. This index points to the
domain-specific source of truth; historical runbooks remain evidence, not
commands to replay. It is not a continuous health claim or security audit
certificate. Check the actual state before any new operational change.

**Current disposition (2026-12-12 MSK, controlled TLS renewal and HSTS stage 1).** The
[provider and host recheck](operational-provider-recheck-2026-12-11.md)
contains dated evidence from the owner-authorized console and host review.
[SSH source assessment](vps-security-hardening.md#c1--ssh-source-restriction-assessment-2026-12-11-msk)
and [D2 permission plan](d2-restic-s3-permission-plan.md) specify the
remaining decision gates. The earlier observations below remain historical;
do not replay accepted checks as unfinished work.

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
  passed. See [Saypix #60](https://github.com/Officialsayp/maxzolotoy-com/pull/60).
- **C1–C3:** accepted under the current access architecture. SSH hardening,
  owner console recovery, AppArmor enforcement for Chrony/Rsyslog and Nginx
  default reject/response headers verified. Selectel VDS does not expose
  security groups; actual IPv4/IPv6 UFW policies and user rules inspected
  (INPUT/FORWARD DROP, OUTPUT ACCEPT, TCP 22/80/443). Retain broad
  key-only SSH allowance because owner, Gateway and GitHub-hosted CI
  stable egress is not established. No custom Nginx/SSH AppArmor profile.
  Historical owner SSH key identity remains an owner decision, not a
  reason for automatic rotation. See [C1](vps-security-hardening.md),
  [C2](nginx-default-reject.md), [security](../security.md) and
  [provider evidence](operational-provider-recheck-2026-12-11.md).
- **D1:** accepted. Nine active monitors and the recovery heartbeat UP;
  HetrixTools acknowledged the Email and Telegram test sends. Email receipt
  observed in Proton Mail and Telegram receipt confirmed by the owner.
  No deliberate production outage or full incident/recovery notification
  exercise. See [observability](../observability.md) and [provider evidence](operational-provider-recheck-2026-12-11.md).
- **D2:** routine encrypted scheduled backup/full checks and independent
  local restore accepted for the observed snapshot. **Additional S3 IAM
  hardening deferred by the owner on 2026-12-12**, not implemented or
  security-certified. For the two current static sites, preserve the
  functioning backup system and avoid disproportionate change. The
  residual risk is explicit: versioning is on, Object Lock is off, and
  both service identities have s3:DeleteObjectVersion; compromise could
  permanently destroy backup versions. GitHub retains site source and
  infrastructure documentation but is not a complete server-state backup.
  Preserve the [scoped permission plan](d2-restic-s3-permission-plan.md)
  from #40 for future separately approved testing, especially before
  production databases, valuable customer/business data, additional
  operators, or a materially increased recovery impact. No changes to
  the bucket, keys, retention or scheduled jobs. See [backups](../backups.md)
  and [access review](account-and-backup-access.md).
- **D3:** accepted in the owner-approved controlled scope. All four
  production Certbot lineages successfully force-renewed on Dec 11 UTC /
  Dec 12 MSK, public serials matched the new local certificates and the
  existing deploy hook reloaded Nginx after each issuance. All four
  certificates expire Mar 11, 2027 UTC. certbot.timer remains active and
  enabled; a scheduled run exited successfully before the manual test.
  This is not a witnessed autonomous issuance. Retain the normal timer
  and observe the next natural renewal; do not force another issuance.
  Legacy lego timer remains disabled. See [renewal evidence](e2-security-drift.md).
- **E1:** accepted for both domains. Both parent DS records match the KSK;
  authoritative DNSKEY/RRSIG and validating Cloudflare/Google AD for A/MX
  were verified. HTTPS with TLS verification passed on all four names.
  Cloudflare API recheck on 2026-12-12 MSK returned active for both zones'
  DNSSEC. Do not re-enable or recreate records. See [provider evidence](operational-provider-recheck-2026-12-11.md).
- **E2:** CSP preserved. Stage 1 HSTS max-age=604800 deployed on all four
  HTTPS hosts at approximately 22:35:40 UTC Dec 11 / 01:35:40 MSK Dec 12.
  Exactly four header substitutions in two Nginx files; 32 before/after
  HTTP(S) probes matched status, body digest and other selected headers.
  No includeSubDomains/preload or HTTP/ACME HSTS. Seven-day observation
  before any further increase. See [E2 evidence](e2-security-drift.md).
- **E3:** resource observation showed no evidence requiring swap, tariff
  increase or extra services. Review if OOM, storage or pressure changes.
- **E4:** partial account/scope verification only. On 2026-12-11 the owner
  excluded the account-password, MFA and account-recovery review from the
  remaining work; not verified or passed. Historical SSH key identification
  remains a C1 owner decision; additional Selectel S3 IAM hardening is deferred under D2.
- **F1:** all 11 allowlisted live digests and metadata rechecked after stage 1
  and temporary sudo revocation; two authorized HSTS digests updated.
  Not exhaustive IaC. See [manifest](../../inventory/web-vps-drift.json).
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
- **F3:** dependency review completed; retain the inactive Caddy package,
  state and etc/caddy / var/lib/caddy for the present scope. The live
  site-recovery.py requires both paths and the retained migration rollback
  references Caddy. Cleanup would require changes to the archive and
  rollback contracts without a demonstrated operational benefit. Retention
  is the chosen non-destructive disposition under the proportionality
  principle, not a claim that the files have been removed or are risk-free.
  Keep legacy services/timers disabled; reassess if a verified security,
  resource or recovery need arises. See
  [provider evidence](operational-provider-recheck-2026-12-11.md).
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

## Next gates — current decision order

1. **E2:** observe the seven-day HSTS stage 1 window until no earlier
   than Dec 18 22:35:40 UTC / Dec 19 01:35:40 MSK. Review monitor incidents,
   public TLS and exact HSTS headers, scheduled backup/check, baseline
   drift and the source-sync CI results. If healthy and approved, use
   the same guarded two-lock transaction for max-age=2592000 (30 days),
   observe 30 days, then consider max-age=31536000 (365 days).
   No includeSubDomains or preload. A configuration rollback cannot
   immediately clear HSTS cached by clients that cannot connect.
2. **D3 ongoing operation:** retain certbot.timer and the deploy hook;
   observe the next natural unattended issuance when due. The controlled
   production test satisfies the agreed D3 scope but not this future
   observation. Do not force additional issuance to manufacture evidence.
3. Final operational acceptance and periodic evidence-based maintenance.
   E1 and D1 are accepted; C1 is accepted in the current access design.
   D2 additional IAM hardening is owner-deferred, and F3 retention is the
   non-destructive disposition. E4 and an additional replacement VPS
   rehearsal are excluded by owner decision, not passed. A recoverable
   single host is not HA. Record the remaining risks.


No new paid resource, backend deployment, production configuration or
credential change is introduced by this documentation.

## Historical read-only operational recheck (2026-12-11 UTC)

These earlier findings predate the provider review and later acceptance above.
They are retained as history and must not reopen superseded gates.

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
