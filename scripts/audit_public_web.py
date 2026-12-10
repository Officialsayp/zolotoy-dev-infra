#!/usr/bin/env python3
"""Bounded public-site Lighthouse measurements; no credentials or deployment."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import urllib.request

TARGETS = ("https://maxzolotoy.com/en/", "https://zolotoy.dev/")
CATEGORIES = ("performance", "accessibility", "best-practices", "seo")
METRICS = ("first-contentful-paint", "largest-contentful-paint",
           "total-blocking-time", "cumulative-layout-shift", "speed-index",
           "server-response-time")
VERSION = "13.5.0"


def public_identity(url):
    request = urllib.request.Request(url, headers={
        "User-Agent": "public-performance-audit", "Accept-Encoding": "identity",
    })
    with urllib.request.urlopen(request, timeout=10) as response:
        if response.status != 200 or response.geturl() != url:
            raise RuntimeError("Unexpected public page response")
        body = response.read(1024 * 1024 + 1)
        if len(body) > 1024 * 1024:
            raise RuntimeError("Unexpected public page size")
        csp = response.headers.get_all("Content-Security-Policy")
        hsts = response.headers.get_all("Strict-Transport-Security")
        if not csp or len(csp) != 1 or not hsts or len(hsts) != 1:
            raise RuntimeError("Expected singleton security headers absent")
        return {
            "html_sha256": hashlib.sha256(body).hexdigest(),
            "html_identity_bytes": len(body),
            "csp_sha256": hashlib.sha256(csp[0].encode()).hexdigest(),
            "hsts": hsts[0],
        }


def finite_number(value):
    if (type(value) not in (int, float) or not math.isfinite(value) or value < 0):
        raise ValueError("Invalid Lighthouse measurement")
    return value


def failed_accessibility(report):
    """Report only failed audit IDs, counts and bounded public DOM selectors."""
    refs = report["categories"]["accessibility"].get("auditRefs")
    if not isinstance(refs, list):
        raise ValueError("Missing accessibility audit references")
    failures = []
    for ref in refs:
        key = ref["id"]
        audit = report["audits"].get(key, {})
        score = audit.get("score")
        if type(score) not in (int, float) or not 0 <= score < 1:
            continue
        if audit.get("scoreDisplayMode") in ("manual", "informative", "notApplicable"):
            continue
        items = audit.get("details", {}).get("items", [])
        items = items if isinstance(items, list) else []
        selectors = []
        for item in items[:20]:
            node = item.get("node") if isinstance(item, dict) else None
            selector = node.get("selector") if isinstance(node, dict) else None
            if isinstance(selector, str) and selector and len(selector) <= 300:
                selectors.append(selector)
        failures.append({"id": key, "score": score, "item_count": len(items),
                         "selectors": selectors})
    return failures


def summarize_report(report, url):
    if (report.get("runtimeError") or report.get("lighthouseVersion") != VERSION
            or report.get("requestedUrl") != url
            or report.get("finalDisplayedUrl", report.get("finalUrl")) != url):
        raise ValueError("Unexpected Lighthouse result")
    settings = report["configSettings"]
    if settings.get("formFactor") != "mobile" or settings.get("throttlingMethod") != "simulate":
        raise ValueError("Unexpected mobile measurement configuration")
    scores = {}
    for key in CATEGORIES:
        score = finite_number(report["categories"][key]["score"])
        if score > 1:
            raise ValueError("Invalid Lighthouse score")
        scores[key] = round(score * 100)
    metrics = {key: finite_number(report["audits"][key]["numericValue"]) for key in METRICS}
    return {
        "fetch_time": report.get("fetchTime"),
        "scores": scores,
        "metrics": metrics,
        "benchmark_index": report.get("environment", {}).get("benchmarkIndex"),
        "failed_accessibility": failed_accessibility(report),
        "throttling": settings.get("throttling"),
        "screen_emulation": settings.get("screenEmulation"),
    }


def aggregate(samples):
    output = {}
    for field in ("scores", "metrics"):
        keys = samples[0][field]
        output[field] = {
            key: {
                "median": round(statistics.median([s[field][key] for s in samples]), 3),
                "min": round(min(s[field][key] for s in samples), 3),
                "max": round(max(s[field][key] for s in samples), 3),
            } for key in keys
        }
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lighthouse", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    args.output_dir.mkdir(mode=0o700, parents=True, exist_ok=False)
    before = {url: public_identity(url) for url in TARGETS}
    samples = {url: [] for url in TARGETS}
    for repetition in range(3):
        for index, url in enumerate(TARGETS):
            path = args.output_dir / f"report-{index}-{repetition}.json"
            command = [str(args.lighthouse), url, "--quiet",
                       "--output=json", f"--output-path={path}",
                       "--chrome-flags=--headless=new",
                       "--form-factor=mobile", "--throttling-method=simulate",
                       "--disable-full-page-screenshot",
                       "--only-categories=" + ",".join(CATEGORIES)]
            subprocess.run(command, check=True, timeout=100)
            result = summarize_report(json.loads(path.read_text()), url)
            samples[url].append(result)
            path.unlink()
            print(json.dumps({"url": url, "sample": repetition + 1,
                              "scores": result["scores"], "metrics": result["metrics"]}), flush=True)
    after = {url: public_identity(url) for url in TARGETS}
    if before != after:
        raise RuntimeError("Public document or security policy changed during the measurement")
    summary = {
        "schema": 1,
        "lighthouse_version": VERSION,
        "environment": "GitHub-hosted Chrome, simulated mobile; not PSI or CrUX",
        "sites": {
            url: {"identity": before[url], "samples": samples[url], **aggregate(samples[url])}
            for url in TARGETS
        },
    }
    text = json.dumps(summary, indent=2, allow_nan=False)
    (args.output_dir / "summary.json").write_text(text + "\n")
    print("PUBLIC_WEB_PERFORMANCE_SUMMARY " + json.dumps(summary, allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
