# Observability plan

The backend specs consistently call for structured logs and Prometheus/OpenTelemetry-oriented
instrumentation. Keep the initial shared stack small.

## Service-owned

Each service owns:

- structured `slog` fields and redaction;
- `/health/live` and `/health/ready` semantics where specified;
- `/metrics` instrumentation;
- trace propagation/instrumentation when OpenTelemetry is introduced;
- service-specific dashboards/alerts definitions when they become stable.

## Infra-owned

This repository owns:

- Prometheus scrape topology;
- shared Grafana provisioning;
- optional OTel Collector routing after services emit telemetry;
- retention/resource configuration based on measured VPS capacity;
- access restrictions for observability UIs.

## Do not overbuild

Do not add ELK/Loki/Tempo/ClickHouse merely to increase stack size. Notification and Shortener specs
already provide enough operational depth. Add a telemetry backend only when there is a concrete query,
retention or debugging requirement.

Prometheus configuration should be validated before reload/deploy. A syntactically valid configuration
is not proof that targets are reachable; target health must be checked after deployment.

## Existing static production sites — D1 (2026-12-10)

The current Selectel host is a small static-site VPS, not the future
backend stack. Do not deploy Prometheus/Grafana or a second VPS just
to monitor it.

### Inventory and active provider

Gateway account inspection found zero uptime monitors, zero heartbeat
monitors and zero included/purchased slots. Selectel account alerts and
any other existing monitoring subscriptions still require owner
verification. Do not duplicate an existing equivalent monitor.

Activated external provider: [HetrixTools free uptime monitoring](https://hetrixtools.com/pricing/uptime-monitor/),
with up to 15 monitors, one-minute checks and up to four locations,
including HTTPS validity/expiry and keyword checks. The free account has eight active HTTPS monitors plus one private
recovery-health heartbeat (nine of fifteen available slots). Free accounts require
a dashboard login at least every 90 days; owner must maintain access.
No paid plan, SMS credits, external server agent or DNS modification is
authorized by this proposal.

### Active HTTPS monitor definitions

The following eight public URLs and exact case-sensitive body substrings
were checked from the existing VPS on 2026-12-10. Each returned 200 after
the stated redirects, verified TLS and contained its marker. This is
endpoint compatibility evidence. The eight equivalent HetrixTools monitors
were subsequently created and independently observed up on 2026-12-10.
This is not a long-term availability guarantee.

| Name | HTTPS URL | Required body substring | Maximum redirects |
| --- | --- | --- | --- |
| Saypix apex | https://maxzolotoy.com/ | `rel="canonical" href="https://maxzolotoy.com/` | 2 |
| Saypix www | https://www.maxzolotoy.com/en/ | `rel="canonical" href="https://maxzolotoy.com/en/"` | 1 |
| Saypix origin | https://origin.maxzolotoy.com/en/ | `rel="canonical" href="https://maxzolotoy.com/en/"` | 0 |
| Zolotoy apex | https://zolotoy.dev/ | `rel="canonical" href="https://zolotoy.dev/"` | 0 |
| Saypix discovery | https://maxzolotoy.com/llms.txt | `# Maxim Zolotoy — maxzolotoy.com` | 0 |
| Zolotoy discovery | https://zolotoy.dev/llms.txt | `# zolotoy.dev — Go backend engineering portfolio` | 0 |
| Zolotoy demo worker | https://zolotoy.dev/demo/mockServiceWorker.js | `Mock Service Worker.` | 0 |
| Zolotoy Markdown | https://zolotoy.dev/index.md | `Canonical HTML: [https://zolotoy.dev/](https://zolotoy.dev/)` | 0 |

Use HTML plus discovery and a stable worker resource rather than a health
endpoint alone or a fingerprinted asset name that changes every release.
The exact www redirect status and destination (308 to the apex), headers,
asset MIME and complete machine-content body contract remain separate
deployment smoke checks: following a redirect with keyword matching does
not prove each redirect status or Location. Do not monitor retired
origin.zolotoy.dev as an expected-up host.

Configured policy: one-minute frequency; Frankfurt, Amsterdam, London and
New York; three failed locations and two failed tries; 10-second timeout,
HTTP 200 after allowed redirects. Provider retries are not necessarily
consecutive minute samples. Alert on outage and recovery, enable certificate
hostname/authenticity verification, and certificate expiry alerts at 30 days (four distinct hostnames), with
operational escalation at 7 days. Domain expiry alerts at 30 days and
nameserver-change alerts are configured on the two apex monitors. Avoid duplicate
expiry reminders for multiple paths on the same hostname; four unique
active certificate hostnames must remain covered. Public certificate
expiry as observed on 2026-12-10: all four on 2027-01-28 UTC. HTTPS
checks exercise DNS resolution; enable provider nameserver-change detection
where available, without treating it as complete DNSSEC or DNS record audit.
Keep monitors and reports private where possible. No public status page,
custom domain, agent installation or paid escalation is required.

### Notification acceptance and maintenance

All nine active monitors use the Default Contact list with the owner's email.
A separate Telegram contact list exists; the owner must consolidate and verify
both channels in the assigned list if both are desired. Test each configured channel via
[Send test notification](https://docs.hetrixtools.com/create-a-contact-list/);
record actual owner receipt, not just successful dispatch. Then create a
temporary test monitor targeting an existing known-good public page with
a deliberately absent synthetic keyword, wait for the provider to report
failure and owner receipt, change only its keyword to the observed correct
marker, verify recovery and remove the temporary monitor. Never modify
production or DNS to manufacture an outage. Preserve existing monitors.
Allowlist nothing until an actual monitoring reachability problem is
confirmed. Use provider maintenance windows only for planned disruptive
work; do not suppress genuine alerts.

D2 uses one private recovery-health heartbeat, covering both daily offsite
backup and weekly integrity check. A local timer evaluates the latest result,
last successful result, freshness and active timers every 15 minutes. A heartbeat
is sent only after successful validation of both checks. The provider timeout
is 30 minutes plus 15 minutes grace. Initial receipt and a subsequent automatic
scheduled receipt were independently confirmed on 2026-12-10. Do not configure
a heartbeat URL in Git. Actual delivery of outage/recovery alerts is not yet
verified by the owner.

### Resource and acceptance scope

Latest non-root VPS observation: 956 MiB RAM total, 622 MiB available,
no swap, root filesystem 47% used; SSH/Nginx/AppArmor active and zero
failed units. These are point-in-time observations, not monitoring history.
Proposed resource thresholds from roadmap: disk 75% warning / 85% critical;
available RAM below 150 / 80 MiB; CPU above 80% for 15 minutes / 95% for
10 minutes; TLS 21 / 7 days; daily backup freshness 26 / 48 hours after
accounting for jitter. Review existing Selectel metric/alert capabilities
before adding an agent. The public probes do not measure host resource
saturation, all regional/IPv6 paths or actual certificate renewal.

D1 monitor activation and provider-side checks are complete. All eight HTTPS
monitors and the D2 heartbeat were up at the last observation on 2026-12-10.
One brief Saypix discovery monitor incident recovered; do not treat an observed
up state as perfect historical uptime. Remaining owner acceptance: verify
actual email/Telegram receipt of test, outage and recovery alerts; check existing
Selectel account alerts and free-account activity requirements. Do not add a
second monitoring stack or manufacture a production outage.
