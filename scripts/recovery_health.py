#!/usr/bin/python3
"""Read-only backup freshness assessment, with a restricted sanitized status export."""
import datetime as dt
import json
import os
from pathlib import Path
import subprocess
import tempfile

UTC = dt.timezone.utc
SOURCE = Path("/var/lib/site-recovery")
OUTPUT = Path("/var/lib/site-recovery-health")
POLICY = {
    "offsite": (28 * 3600, "maxzolotoy-offsite-backup.timer"),
    "check": (8 * 86400, "maxzolotoy-restic-check.timer"),
}

def load_age(path, mode, now):
    value = json.loads(path.read_text())
    if not isinstance(value, dict) or value.get("mode") != mode:
        raise ValueError("invalid mode")
    when = dt.datetime.fromisoformat(value["time"])
    if when.tzinfo is None:
        raise ValueError("timezone missing")
    age = int((now - when).total_seconds())
    if age < -300:
        raise ValueError("future timestamp")
    if value.get("result") not in ("success", "failed"):
        raise ValueError("invalid result")
    return value["result"], max(0, age)

def evaluate(source, now, timers):
    checks = {}
    for mode, (limit, timer) in POLICY.items():
        row = {"max_age_seconds": limit, "timer_active": bool(timers.get(timer))}
        reasons = []
        if not row["timer_active"]:
            reasons.append("timer_inactive")
        try:
            current, age = load_age(source / (mode + ".json"), mode, now)
            row.update(last_result=current, status_age_seconds=age)
            if current != "success":
                reasons.append("last_operation_failed")
            if age > limit:
                reasons.append("operation_status_stale")
        except (OSError, ValueError, TypeError, KeyError, OverflowError):
            reasons.append("operation_status_unavailable")
        try:
            last, age = load_age(source / (mode + ".last-success.json"), mode, now)
            row["last_success_age_seconds"] = age
            if last != "success":
                reasons.append("invalid_last_success")
            if age > limit:
                reasons.append("last_success_stale")
        except (OSError, ValueError, TypeError, KeyError, OverflowError):
            reasons.append("last_success_unavailable")
        row["healthy"] = not reasons
        row["reasons"] = reasons
        checks[mode] = row
    return {"schema": 1, "generated_at": now.isoformat(),
            "healthy": all(x["healthy"] for x in checks.values()), "checks": checks}

def main():
    if os.geteuid() != 0:
        raise SystemExit("root required")
    now = dt.datetime.now(UTC)
    timers = {}
    for _, timer in POLICY.values():
        try:
            timers[timer] = subprocess.run(
                ["/usr/bin/systemctl", "is-active", "--quiet", timer],
                timeout=5, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            ).returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            timers[timer] = False
    report = evaluate(SOURCE, now, timers)
    fd, temporary = tempfile.mkstemp(prefix=".health-", dir=OUTPUT)
    try:
        with os.fdopen(fd, "w") as stream:
            os.fchmod(stream.fileno(), 0o640)
            stream.write(json.dumps(report, sort_keys=True) + "\n")
        os.replace(temporary, OUTPUT / "health.json")
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    print("Recovery health:", "OK" if report["healthy"] else "FAIL",
          json.dumps({k:v["reasons"] for k,v in report["checks"].items()}))
    return 0 if report["healthy"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
