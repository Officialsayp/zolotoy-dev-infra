#!/usr/bin/env python3
"""Bounded public-site Lighthouse measurements; no credentials or deployment."""
from __future__ import annotations

import argparse
import gzip
import hashlib
from html.parser import HTMLParser
import io
import json
import math
import os
from pathlib import Path
import re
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


ASSET_LIMIT = 2 * 1024 * 1024
ASSET_PATTERN = re.compile(r"/assets/[A-Za-z0-9._-]+-[A-Za-z0-9_-]{8,}[.](?:js|css)")


class InitialAssets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = set()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        candidate = None
        if tag == "script":
            candidate = values.get("src")
        elif tag == "link" and values.get("rel") in ("stylesheet", "modulepreload"):
            candidate = values.get("href")
        if candidate and ASSET_PATTERN.fullmatch(candidate):
            self.paths.add(candidate)


def bounded_read(handle, limit=ASSET_LIMIT):
    data = handle.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Public payload exceeds audit limit")
    return data


def decode_gzip(data):
    with gzip.GzipFile(fileobj=io.BytesIO(data)) as handle:
        return bounded_read(handle)


def public_fetch(url, encoding):
    request = urllib.request.Request(url, headers={
        "User-Agent": "public-performance-audit", "Accept-Encoding": encoding,
    })
    with urllib.request.urlopen(request, timeout=10) as response:
        if response.status != 200 or response.geturl() != url:
            raise RuntimeError("Unexpected public asset response")
        return bounded_read(response), response.headers


def frontend_asset_probe():
    origin = "https://zolotoy.dev"
    parser = InitialAssets()
    for path in ("/", "/demo/"):
        body, headers = public_fetch(origin + path, "identity")
        if headers.get("Content-Encoding") is not None:
            raise RuntimeError("Unexpected encoded identity HTML")
        parser.feed(body.decode("utf-8"))
    if not 1 <= len(parser.paths) <= 20:
        raise RuntimeError("Unexpected number of initial assets")
    rows = []
    for path in sorted(parser.paths):
        identity, plain = public_fetch(origin + path, "identity")
        wire, negotiated = public_fetch(origin + path, "gzip")
        encoding = negotiated.get("Content-Encoding")
        if plain.get("Content-Encoding") is not None:
            raise RuntimeError("Identity response unexpectedly encoded")
        if len(identity) >= 1024:
            if negotiated.get_all("Content-Encoding") != ["gzip"]:
                raise RuntimeError("Expected negotiated gzip missing")
            decoded = decode_gzip(wire)
        else:
            if encoding is not None:
                raise RuntimeError("Small asset unexpectedly encoded")
            decoded = wire
        if decoded != identity:
            raise RuntimeError("Negotiated representation changed asset content")
        for key in ("Content-Type", "Cache-Control", "Content-Security-Policy",
                    "Strict-Transport-Security", "X-Content-Type-Options"):
            if not plain.get(key) or plain.get_all(key) != negotiated.get_all(key):
                raise RuntimeError("Asset contract changed between representations")
        if negotiated.get_all("Vary") != ["Accept-Encoding"]:
            raise RuntimeError("Unexpected Vary header")
        rows.append({"path": path, "sha256": hashlib.sha256(identity).hexdigest(),
                     "identity_bytes": len(identity), "wire_bytes": len(wire),
                     "encoding": encoding})
    raw = sum(row["identity_bytes"] for row in rows)
    wire = sum(row["wire_bytes"] for row in rows)
    if not raw:
        raise RuntimeError("Empty asset set")
    return {"assets": rows, "identity_bytes": raw, "wire_bytes": wire,
            "reduction_pct": round(100 * (1 - wire / raw), 2)}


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
    asset_before = frontend_asset_probe()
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
    if before != after or asset_before != frontend_asset_probe():
        raise RuntimeError("Public document, asset representation or security policy changed during the measurement")
    summary = {
        "schema": 1,
        "lighthouse_version": VERSION,
        "environment": "GitHub-hosted Chrome, simulated mobile; not PSI or CrUX",
        "frontend_asset_transfer": asset_before,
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
