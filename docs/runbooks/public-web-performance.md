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
