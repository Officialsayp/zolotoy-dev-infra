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

### Observed external post-gzip result (2026-12-10)

[External audit run 48635864383](https://github.com/Officialsayp/zolotoy-dev-infra/actions/runs/48635864383)
independently matched the eight assets and the exact 326231 identity / 118675
wire bytes (63.62% less). Decompressed content and response contract matched.
Compared with [pre-gzip diagnostic run 48628259064](https://github.com/Officialsayp/zolotoy-dev-infra/actions/runs/48628259064),
the two public HTML document digests and CSP/HSTS identities were unchanged.
The frontend mobile Performance medians were 97 then 100; post-gzip all three
samples scored 100. Median FCP changed from 2161.389 to 1351.134 ms; LCP
2174.889 to 1365.464 ms; Speed Index 2284.598 to 1982.412 ms. TBT and CLS
remained zero in both observations. This is a comparable laboratory result,
not field CWV or a controlled estimate eliminating all runner/network variance.
The second site was not modified for this comparison and had median Performance
100 in both observations. Accessibility diagnostics remained present during
this audit; the separately reviewed frontend #48 change passed 317 unit,
210 Worker and 216 Caddy E2E executions, including both locales/themes and
both Chromium projects. Its public acceptance is distinct from this evidence.

### Final public accessibility acceptance (2026-12-10 UTC / 2026-12-11 MSK)

[Manual main audit 48649427367](https://github.com/Officialsayp/zolotoy-dev-infra/actions/runs/48649427367)
completed successfully after Saypix #62 and frontend #48 were deployed. Both
release pointers were independently observed: Saypix a5d9d523be5eb17fda060309ebe03120b7a783bd
and frontend e8d50ebfa88894fe91eeffad05d495e53584d8e0.
The public document identity and security headers remained unchanged during
the six-sample audit. All six reports contained no failed numeric accessibility
audits; Accessibility, Best Practices and SEO scored 100 in every sample.
The previously observed language-label mismatch and seven color-contrast
findings were not reproduced. This is scoped automated homepage acceptance,
not proof of full WCAG conformance across all pages or manual assistive
technology testing.

The Saypix mobile Performance samples were 76/100/100 (median 100);
frontend samples were 99/99/99. Median FCP/LCP/TBT/CLS/Speed Index were
753.062/900.353/0/0/1880.602 for Saypix and
1351.194/1402.537/0/0/2726.858 for frontend (times in ms).
The isolated Saypix low score included TBT 1110.5 ms; the cause is unknown.
Do not attribute it to the runner or application without reproducible evidence.
The frontend Speed Index increased relative to the preceding post-gzip
observation, while FCP and LCP remained close. No additional optimization is
justified by these scores alone.

The eight current frontend JS/CSS assets totalled 326318 identity bytes and
118697 wire bytes, a 63.63% reduction, with identical decompressed content
and unchanged negotiated security/cache headers. This was independently
confirmed on the VPS and external runner. Both public pages retained CSP
and HSTS max-age=300. The read-only VPS drift check matched all 11 approved
files. No new server or application change was needed for this acceptance.
Manual dispatch remains available for a materially changed release or a
reproducible regression; do not repeatedly run it to select a preferred score.
