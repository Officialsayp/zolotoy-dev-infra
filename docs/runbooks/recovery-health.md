# Recovery health and external heartbeat

Observed and deployed on the existing static-site VPS on 2026-12-10.
This is a non-secret reference to the reviewed live implementation, not
an automatic installer or proof of a clean-host restore.

## Contract

- Existing backup jobs remain unchanged: offsite daily, integrity check weekly.
- A separate systemd oneshot reads the atomic root-only status files produced
  by site-recovery.py. It checks current operation result, last-success
  timestamp and timer activity. Missing/malformed/stale state fails closed.
- The freshness budgets are 28 hours for offsite and eight days for integrity
  check; a recorded failure is unhealthy even with a recent prior success.
  The timer runs every 15 minutes. This provides a bounded detection delay;
  it is not a real-time backup failure alarm.
- Only sanitized health JSON is exported to
  /var/lib/site-recovery-health/health.json, root:gateway-audit 0640,
  parent 0750. The audit account has no sudo and cannot edit the report.
- On successful health service completion, an independent dynamic-user
  oneshot checks the report is healthy and no older than 120 seconds, then
  sends an HTTPS heartbeat. It does not expose a public endpoint, upload
  metrics, send snapshot IDs or require a resident agent.
- HetrixTools monitor: VPS Recovery Health, heartbeat timeout 1800 seconds
  plus 900 seconds grace, private report, existing email contact list.
  Provider accepted the first heartbeat and a subsequent automatic scheduled
  heartbeat; the monitor reported UP. Actual notification delivery remains
  an owner acceptance gate. Do not induce a production backup failure to test notification.

## Non-secret source and installation mapping

The reference files are the exact reviewed live scripts/units at capture:

- [health script](../../scripts/recovery_health.py) → /usr/local/sbin/maxzolotoy-recovery-health (root:root 0755)
- [heartbeat gate](../../scripts/recovery_heartbeat_check.py) → /usr/local/sbin/maxzolotoy-recovery-heartbeat-check (root:root 0755)
- [health service](../../config/systemd/recovery-health/maxzolotoy-recovery-health.service),
  [timer](../../config/systemd/recovery-health/maxzolotoy-recovery-health.timer),
  [heartbeat service](../../config/systemd/recovery-health/maxzolotoy-recovery-heartbeat.service) and
  [OnSuccess drop-in](../../config/systemd/recovery-health/maxzolotoy-recovery-health.service.d/10-hetrixtools-heartbeat.conf)
  → corresponding paths under /etc/systemd/system (root:root 0644).
- [fixture tests](../../tests/test_recovery_health.py) cover healthy, failed,
  stale, unavailable, disabled and future state and the heartbeat freshness gate.

Before installing on another host, verify the existing status schema, timer
names, audit group and sandbox compatibility. The existing Recovery Set
captures scripts and systemd configuration. It intentionally does not capture
the separately provisioned heartbeat credential; do not put that credential
in Git, CI, logs or chat. An authorized operator must re-provision or recreate
the private monitor from an independent credential recovery route.

The systemd LoadCredential source is
/root/.config/hetrixtools/recovery-heartbeat.curl (root:root 0600, parent 0700).
It contains only the provider-issued HTTPS heartbeat URL in curl config format.
Do not enable the OnSuccess drop-in until the credential is provisioned.
Review files and digests, validate units with systemd-analyze verify and
run the fixture tests before any authorized installation. No production
apply is implied by a repository merge.

## Operator verification

- Inspect the health and heartbeat service Result, ExecMainStatus,
  ExecMainExitTimestamp and the active health timer.
- Read the sanitized report via the existing unprivileged audit account.
  Confirm the report timestamp is fresh as well as healthy.
- Confirm the provider's last_check advances, monitor is UP and the
  configured contact list is correct. HTTP 200 from curl alone is not
  proof of provider acceptance.
- For a provider notification test use the provider's contact-test function;
  do not stop the actual production backup or alter real success files.
- If the service fails, inspect the sanitized reasons and systemd journal;
  do not blindly retry, bypass the freshness condition or send a manual
  heartbeat to conceal a real backup failure.

For an authorized rollback, first coordinate pause/removal of the external
heartbeat monitor to prevent false alerts. Stop/disable the health timer if
removing the component, stop the new services, remove only the reviewed new
unit files/drop-in/scripts, and daemon-reload. Preserve the existing
offsite/check units, root-only backup state and all snapshots. A heartbeat-only
rollback can remove the drop-in and sender while retaining local health
monitoring. Keep credential handling separate; never print its contents.

## Limits

Versioning is observed enabled on the existing S3 bucket; no Object Lock
configuration or lifecycle policy was returned. Local rotation retains 14
verified sets; no remote forget/prune is configured in the inspected wrapper.
Do not infer immutable backups, deletion resistance, billable size or
independent operator access from these facts. See [backup plan](../backups.md).
