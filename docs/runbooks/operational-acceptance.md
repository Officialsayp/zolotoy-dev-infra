# Operational acceptance index — static production sites

Observed 2026-12-10 UTC / 2026-12-11 MSK. This index points to the
domain-specific source of truth; historical runbooks remain evidence, not
commands to replay. It is not a continuous health claim or security audit
certificate. Check the actual state before any new operational change.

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
- **E4:** partial account/scope verification only; owner MFA/recovery,
  historical key identification, effective Selectel IAM still open.
- **F1:** reviewed 11-file read-only drift baseline matches; not exhaustive
  IaC. See [manifest](../../inventory/web-vps-drift.json).
- **F2:** dual-site Ansible bootstrap and idempotence in disposable Ubuntu
  CI, protected real archive inventory, selective payload tools, real
  local Restic fixture round trip, nine new tests and isolated Nginx
  serving (24 HTTP/TLS responses, two rejected TLS names) accepted.
  The latter used synthetic archive and test cert on the source host.
  Independent current snapshot, actual replacement host, production TLS,
  systemd/backup/CI rebind and timed RTO remain open.
  See [independent rehearsal](independent-recovery-rehearsal.md).
- **F3:** legacy cleanup deferred; no arbitrary deletion of inactive
  service configs or rollback material.
- **F4:** targeted gzip reduces eight initial JS/CSS assets by 63.63%
  after accessibility updates. Final six Lighthouse reports have no failed
  numeric accessibility audits. Saypix Performance 76/100/100, frontend
  99/99/99; other three categories 100 in all runs. Unknown isolated TBT
  outlier is not grounds for more changes. See [public audit](public-web-performance.md).

## Next gates

1. Independent exact current Recovery Set retrieval on trusted encrypted Mac
   without source-host credentials. Use the reviewed new rehearsal tool.
2. Validate independent backup custody and IAM in a disposable repository;
   separate routine/recovery/admin roles and prove recovery from deletion
   without risking production backups.
3. Rehearse on isolated clean Ubuntu with separately approved host/budget:
   real trusted TLS, owner access, package/module/service dependencies,
   release activation, deployment/rollback, backup and monitoring, RPO/RTO.
4. Complete owner account security, provider firewall and external DNSSEC/TLS
   lifecycle gates; increase HSTS only after separate acceptance.
5. Periodic evidence-based operations. Do not equate recoverable single host
   with HA or promise uninterrupted service during provider failure.

No new paid resource, backend deployment, production configuration or
credential change is introduced by this documentation.
