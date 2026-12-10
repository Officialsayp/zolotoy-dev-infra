# F4 — repeatable public-site performance audit

The [public-web workflow](../../.github/workflows/public-web-performance.yml)
measures the two fixed public pages through a GitHub-hosted runner, not from
the small production VPS. It runs only for a PR changing its own audit files
or by manual dispatch on main. There is no SSH, deployment, secret input or
production modification. It uses three sequential, interleaved mobile
Lighthouse 13.5.0 runs per site and reports all samples, medians and ranges.
The direct tool version is intentionally fixed to the historical comparison
version; actual Chrome/Node versions and resolved npm lock hash are logged.
Transitive dependency resolution and runner hardware may vary, so these
are qualified comparisons, not perfectly identical laboratory conditions.

Before and after the samples it checks document SHA-256, CSP and HSTS
identity to reject a site change during measurement. Runtime errors,
unexpected target URL or missing metrics fail rather than producing a score.
Raw reports are not uploaded or persisted; the sanitized JSON summary is
printed to the job log. A public page is measured without authentication.

This is not PageSpeed Insights, real-user CrUX data or a promise of
equivalence to a historical PSI score. Do not optimize purely to reach 100.
After an authorized candidate deployment, compare against this baseline
using the same audit version, mobile simulation and comparable runner
conditions; report variance and actual payload changes separately. Do not
repeat failed PSI requests just to obtain a score.

Failed numeric accessibility audits are also summarized using audit IDs,
item counts and bounded public DOM selectors only. No raw HTML, node text,
full reports or screenshots are retained. The initial six-run observation
found Saypix performance 92/100/100, all other categories 100; frontend
performance 97/97/96, accessibility 96 in all samples, other categories 100.
Median LCP was 0.900 s and 2.174 s respectively. This is pre-gzip evidence;
variation is retained and a failing accessibility audit is a diagnostic,
not authorization to redesign the interface.

## F4 production gzip — 2026-12-10 19:54 UTC

The exact frontend [PR #47](https://github.com/Officialsayp/zolotoy-dev-frontend/pull/47)
candidate passed all four required checks, 66 paired loopback response checks,
and 57 live HTTP/TLS checks after applying both routing files under existing
deployment locks with exact old/new SHA-256, private rollback copies, nginx -t,
graceful reload, readiness and a ten-minute rollback timer. Independent
unprivileged checks passed; all nine external monitors were UP. The rollback
timer was stopped and PR #47 was squash-merged. Only the two authorized Nginx
routing files changed. The new drift manifest was checked without sudo; all
11 files match content/owner/mode. No HTML, unversioned assets, MSW, cache TTL
or security policy change.

Eight initial fingerprinted JS/CSS resources total 326231 identity bytes
versus 118675 wire bytes with gzip (207556 bytes / 63.62% less).
This is an observed payload reduction, not a measured improvement to real-user
Core Web Vitals. The current public measurement baseline has three samples
per site; do not compare one score as an exact before/after claim.

The diagnostic run on unchanged pre-gzip documents also reported a numeric
label-content-name-mismatch audit for two Saypix language links despite
aggregate accessibility 100, and color-contrast for seven frontend public
page elements in all three runs (aggregate accessibility 96). These are
separate accessibility defects for scoped source-side review, not changes
to Nginx or grounds for an interface redesign.

## External transfer evidence

The public audit also measures fingerprinted JS/CSS initially referenced by
the fixed frontend homepage and demo HTML. It requests identity and gzip,
compares decompressed bytes, checks Vary and unchanged cache/security headers,
and records actual wire sizes and SHA-256 from the external runner. It rejects
changes to that set or representation during the six-run audit. Compressed
byte counts alone do not prove a field Core Web Vitals improvement.
