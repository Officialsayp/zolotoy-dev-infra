# E2 live CSP/HSTS and read-only drift baseline

Observed on 2026-12-10. Both site release pipelines deployed successfully after
SSH Hardening (Saypix PRs #60/#59, frontend #45). Production CSP is enforced
on the two content sites and the Saypix technical origin; the HTTPS www
redirect carries HSTS. Four HTTPS hosts send HSTS max-age=300. No
includeSubDomains/preload change or HTTP/ACME header was introduced.

## Acceptance and safeguards

- Saypix Chrome/WebKit positive and negative CSP checks passed; its exact
  production release was confirmed through the active symlink and smoke run.
- Frontend: 317 unit, 202 Worker E2E and 208 CSP-enabled Caddy E2E test
  executions passed. The four exact HTTPS API origins are allowed for MSW
  fetches; same-origin worker and exact theme bootstrap hash are permitted.
- Loopback TLS Nginx tests: 29 Saypix and 20 frontend responses.
  Live checks after applying: 29 Saypix and 22 frontend responses.
  Full public-site browser acceptance is separate from the fixture tests.
- Each change used a root-only original copy, exact prior and candidate
  hashes, both existing deployment locks, nginx -t, graceful reload,
  timed rollback, readiness and independent acceptance.
  The first Saypix probe arrived before new worker readiness; rollback
  succeeded and the readiness-gated retry passed. All rollback timers
  were cancelled only after acceptance.
- The ordinary site deploy does not install Nginx configuration. Source
  reference sync: [saypix #61](https://github.com/Officialsayp/saypix/pull/61)
  and [frontend #46](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/46).
  Both source-sync PRs subsequently passed CI and merged. The later frontend
  #47 gzip rollout updated the routing digests in the drift manifest (infra
  #21); the subsequent ordinary deployments and final public audit passed.
- Temporary maintenance sudo was revoked before the final 18:36 UTC
  Recovery Set. Offsite upload, full Restic check and retrieval of the
  exact remote archive with matching SHA-256 succeeded. The archive
  contained current Nginx/SSH and monitoring files, not temporary sudo
  or heartbeat credentials. Snapshot identifier retained privately.

## Read-only drift check

The [manifest](../../inventory/web-vps-drift.json) records the exact
11 non-secret live regular files and reviewed SHA-256, owner and mode.
The [checker](../../scripts/check_web_vps_drift.py) uses a fixed allowlist,
no-follow directory-relative opens, bounded reads and no content output.
No repair, service action or privilege elevation is performed. Run on a
trusted VPS with the existing unprivileged audit account (or compare a
privately staged root using --root). Exit 0 means these files match;
1 means drift or inaccessible files; 2 means invalid manifest.
A passing result is not proof of complete runtime/configuration coverage.

Run the fixture tests with python3 -m unittest discover -s tests.
For authorized changes first review the existing baseline and candidate,
then update the manifest only from actual accepted live evidence. Do not
regenerate it merely to suppress unexpected drift. The manifest contains
no complete host wrapper, private key, credentials or recovery archive.

## Remaining operational gates

HSTS 300 seconds is deliberate for initial observation. Review monitoring,
browser behavior, TLS renewal and all relevant subdomains before any longer
max-age or additional directives. Do not submit a preload request.
DNSSEC remains independently gated on the actual parent DS chain.
The next ordinary TLS renewal and separate clean-host disaster recovery
remain outstanding.

Caddy and the legacy zolotoy-dev-certificate timer are inactive/disabled.
Their existing small historical configuration is retained for reviewed
recovery; no legacy package or archive was deleted without dependency
evidence. The retired staging host remains retired.

HetrixTools reported one minute downtime each for Saypix LLMs and WWW
on 2026-12-10, with different last recovery timestamps (13:50:29 and
18:24:42 UTC). Origin access-log windows contained successful 200/308
responses and no 5xx; Nginx error log was empty. These observations do
not establish the provider failure reason, a VPS outage or a shared
incident. Obtain the monitor's incident-level error before attributing
the failures; do not lower monitoring sensitivity just to hide them.
