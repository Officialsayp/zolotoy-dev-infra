# Nginx explicit default reject — C2 runbook and live evidence

**Status: installed and accepted on the production VPS on 2026-12-10.**

The observed Nginx 1.28.3 Ubuntu wrapper includes four active HTTP/TLS
hostnames (maxzolotoy.com, www.maxzolotoy.com, origin.maxzolotoy.com and
zolotoy.dev), plus the retired origin.zolotoy.dev HTTP 410/TLS reject.
It previously had no explicit default_server. Unknown Host/SNI could
therefore select an implicit site. Normal TLS hostname verification remains
mandatory; this change adds server-side rejection rather than replacing it.

Review [the exact snippet](../../config/nginx/default-reject.conf). It is an
include within the existing http context, not a standalone nginx.conf.
HTTP requests to unmatched hosts receive 404. Unknown/no-SNI TLS handshakes
are rejected without presenting another site's certificate. A known SNI with
an unknown Host receives 404, without site content. IPv4 and IPv6 are both
covered. Preserve HTTP/2 on the TLS default for legitimate hosts.

Known-to-known Host routing is intentionally unchanged; the policy does
not enforce strict equality of SNI and Host. The fixture explicitly tests
that behavior. The retired hostname retains HTTP 410 and handshake reject,
including HTTP 410 when selected by Host after a known SNI handshake.
Known-host ACME challenge handling, redirects, TLS protocols, njs,
security headers, and application route configuration are untouched.

## Verification before live changes

- The representative loopback fixture passed on the actual VPS Nginx
  1.28.3, including IPv4/IPv6, unmatched/no Host, unknown/no SNI,
  mixed Host/SNI, retired host and HTTP/2. A temporary copy of the actual
  wrapper with the snippet inserted passed nginx -t; live wrapper bytes
  remained unchanged. No production Nginx reload occurred.
- The checked-in test reads the exact snippet and replaces only its four
  listen directives with isolated loopback high ports. It runs unprivileged,
  with a short-lived synthetic certificate, no production keys or network
  targets, and cleans up the fixture process and directory. Run:
  ~~~bash
  python3 -B scripts/test_nginx_default_reject.py
  ~~~
  CI additionally runs it in Ubuntu 26.04 and records the image digest.
  Passing this test is not authorization to install the snippet.
- Before apply, re-read main and verify exact candidate file SHA-256,
  current live wrapper and routes hashes, current release pointers,
  Nginx syntax, known HTTP/HTTPS routes and ACME behavior. Do not reuse stale
  baseline evidence if the wrapper or routes have changed.

## Guarded live installation (separate operator-approved action)

1. Establish root access, a working independent administrative session and
   sufficient time for rollback. Capture baseline response status, Location,
   body hash, MIME, canonical/Link, cache policy, security headers, HTTP/2,
   TLS certificate verification, release identity and the two live pointers.
   Use actual representative routes for both sites, including Markdown,
   llms.txt, health, static assets, origin/noindex, www and ACME. Check unknown
   Host/SNI intentionally with bounded loopback probes; never disable TLS
   verification on legitimate endpoints.
2. Save exact prior wrapper bytes, owner/mode and hashes in a root-only
   directory outside include globs. Verify absence of conflicting default
   servers and a unique http insertion point. Install the exact reviewed
   snippet as a separate root-owned config file and one explicit include
   inside http; no wildcard include or unrelated vhost rewrite. Validate a
   staged wrapper with nginx -t first. Atomic file replacement, then live
   nginx -t, then graceful reload (not restart). Protect the operation with
   an independently scheduled rollback, cancelled only after acceptance.
3. Re-run the known-host baseline; require exact semantic/byte continuity,
   unchanged release pointers, valid TLS, successful HTTP/2, working known
   ACME paths, HTTP 404 for unmatched Host (including mixed known SNI/unknown
   Host), TLS rejection for unknown/no SNI, and preserved retired 410.
   Test IPv4 and IPv6 locally; do not claim independent external IPv6
   reachability solely from loopback tests. Check public sites separately.
4. On mismatch, restore the exact previous wrapper, remove only the newly
   created snippet, validate syntax, reload, and recheck baseline. A
   timeout, disconnect or unexpected config drift is a stop/rollback gate.
   Do not overwrite another operator's concurrent changes.
5. Record the applied config hashes and actual smoke evidence, and create
   a new verified Recovery Set after temporary sudo rules/timers are removed.

No deployment job is added here, no live configuration changes are
performed by CI, and no retired site is recreated.

## Live acceptance — 2026-12-10

After [infra PR #12](https://github.com/Officialsayp/zolotoy-dev-infra/pull/12)
merged and both main workflows passed, re-read the exact snippet from
main commit `455011a668a53bbfa745665246ba359e0af71ea6`. The original live
wrapper and routing profiles matched the reviewed baseline. Installed
`/etc/nginx/default-reject.conf` and one explicit include inside http,
after checking the staged wrapper with nginx -t. The operation preserved
the original wrapper in a root-only recovery directory and armed a separate
five-minute systemd rollback before replacing either live file. The
graceful reload retained the Nginx main PID.

- 148 known-host response signatures matched before/after, including GET
  body hashes, HEAD headers, status, protocol, MIME, canonical Link,
  redirects, caching, noindex, range/conditional/method behavior, static
  resources, all public Markdown, llms.txt and synthetic known-host ACME
  challenge content. No production challenge was modified; the synthetic
  file was removed. The first pre-apply diagnostic incorrectly interpreted
  curl --head output as body and stopped before modifying Nginx; corrected
  measurement before installation.
- All 14 negative IPv4/IPv6 loopback Host/SNI checks passed: unknown/no
  Host, unknown/no SNI, retired hostname and known SNI with unknown Host.
  TLS rejection was checked for the unrecognized_name alert, not merely a
  certificate-name mismatch.
- A new Gateway connection verified 11 public HTTPS responses and verified
  TLS/HTTP2; six direct raw TLS HEAD checks over IPv4/IPv6 confirmed zero
  body bytes. Both release pointers remained unchanged. Cancelled timed
  rollback after independent acceptance. Public probes originated from the
  VPS; no independent external IPv6 or regional monitoring claim.
- Final configuration SHA-256:
  - `nginx.conf`: `e577c7f7f469ad17e3eae6a8689b0b05e9cab610084606311ea5377552fa26f2`
  - `default-reject.conf`: `a9461cce031ea8123ff58433ca5036dd50db8c04d3fe51319491b114efc40b52`
- The subsequent C3 profile change preserved these two hashes and passed
  all 14 C2 negative tests again. See
  [VPS security baseline](../security.md) and [backup evidence](../backups.md).
  The fresh Recovery Set includes both files, verified against live bytes.

The rollback instructions above describe the original C2 transaction. For
later changes, use the immediate pre-change baseline; do not restore an
old wrapper blindly over a newer reviewed configuration.
