# E2 live CSP/HSTS and read-only drift baseline

Observed on 2026-12-10. Both site release pipelines deployed successfully after
SSH Hardening (Saypix PRs #60/#59, frontend #45). Production CSP is enforced
on the two content sites and the Saypix technical origin; the HTTPS www
redirect carries HSTS. Four HTTPS hosts send HSTS max-age=300. No
includeSubDomains/preload change or HTTP/ACME header was introduced.

## Controlled production renewal and HSTS stage 1 — 2026-12-11 UTC / 2026-12-12 MSK

The owner authorized a one-time production renewal in place of waiting
for autonomous issuance as the current D3 acceptance gate. The host
already had a successful certbot.service exit at 22:26:14 UTC, with
certbot.timer active/enabled, four valid old certificates and a passing
nginx -t. The daily backup and latest full Restic check had successful
exits. The exact six-line deploy hook matched the reviewed version.

A first non-interactive forced renewal stopped at the command timeout:
the Certbot log showed a 443.085-second random sleep, exceeding the
180-second job budget; no issuance was observed. After confirming no
Certbot process remained, unchanged serials and reachable ACME directory,
the controlled retry used the installed Certbot 4.0.0 option
`--no-random-sleep-on-renew` only for this invocation. Each exact active
lineage was renewed separately with `certbot renew --cert-name`,
`--force-renewal` and `--non-interactive`. The process stopped on
any unexpected result. All four succeeded:

| HTTPS hostname | New serial (public certificate) | Expires UTC, 2027-03-11 | Nginx reload UTC, 2026-12-11 |
| --- | --- | --- | --- |
| zolotoy.dev | 06CFE70887D3093369031F1BB2B544E7561C | 21:33:55 | 22:32:28 |
| maxzolotoy.com | 06E36041DD26BEFD72A96D0E14C6DB141DD7 | 21:34:06 | 22:32:39 |
| www.maxzolotoy.com | 05F0F8E6426AF9D4F2F862CA74B6B6FC2AA2 | 21:34:15 | 22:32:49 |
| origin.maxzolotoy.com | 050CFF38F5640B3E5E4CA0D9C4D3B45A13A1 | 21:34:25 | 22:32:58 |

The served serial matched the local lineage with trusted TLS and
hostname verification after each issuance. All four names retained
their expected 200/302/308/302 status after each renewal. Certbot
reported hook stderr because Nginx writes its successful syntax-check
messages there; journal Reloaded entries and the served new serials
confirmed success, not a hook failure. No manual replacement of
symlinks, persistent renewal-configuration change, timer change or
repeated issuance. The original archive certificates, chains and
matching private keys were verified in place. The temporary root-only
TLS rollback copy was removed after success; no actual keys or private
archive contents were published. The next normal timer run was scheduled
for Dec 12 04:50:35 UTC. D3 is accepted only in the agreed controlled
scope; future naturally scheduled issuance remains unobserved.

At approximately Dec 11 22:35:40 UTC the two existing deployment locks
were held, initial file digests matched, root-only original and candidate
copies were saved, and an independent four-minute timed rollback was
armed. Exactly three occurrences in /etc/nginx/nginx.conf and one in
/etc/nginx/zolotoy-routes.conf changed from max-age=300 to max-age=604800.
Both files passed nginx -t and graceful reload. 32 before/after GET
probes (24 verified HTTPS, eight HTTP including non-existent ACME
challenge paths) matched response statuses, SHA-256 body digests and
selected non-HSTS headers. Every HTTPS probe had exactly one
max-age=604800 header and every HTTP probe had none. The timed rollback
was cancelled only after acceptance. The protected original Nginx
configuration remains available for rollback. Browser-cached HSTS
cannot be immediately revoked for clients that cannot reconnect.

The temporary sudo rule and its persistent expiry units were removed
at approximately 22:37 UTC, and a fresh unprivileged Gateway session
confirmed sudo denied. All 11 drift manifest paths were rehashed and
ownership/mode compared at 22:38:26 UTC. Only the two authorized Nginx
digests changed. All nine HetrixTools monitors were subsequently UP.
Source synchronization is tracked by [Saypix #66](https://github.com/Officialsayp/maxzolotoy-com/pull/66)
and [frontend #53](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/53);
the frontend candidate reference exactly matched the live routing
file's Git blob. Merge only with passing required CI. No DNS, S3,
backup schedule, service package, application or CSP change. The next
routine backup is not yet evidence of these updated files.

Stage 1 remains under observation until no earlier than Dec 18
22:35:40 UTC / Dec 19 01:35:40 MSK. Review monitor incidents, TLS,
backup/check, drift and source-sync acceptance before a separately
approved transition to max-age=2592000, then observe 30 days before
max-age=31536000. No includeSubDomains/preload. Do not force further
certificate issuance. See the [acceptance index](operational-acceptance.md).

## Historical acceptance and safeguards — 2026-12-10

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
  reference sync: [saypix #61](https://github.com/Officialsayp/maxzolotoy-com/pull/61)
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

## Historical remaining operational gates — 2026-12-10 (superseded by current index)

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
