#!/usr/bin/python3
import datetime as dt
import json
from pathlib import Path
import sys
def fresh(path, now):
    try:
        d=json.loads(path.read_text())
        generated=dt.datetime.fromisoformat(d["generated_at"])
        age=(now-generated).total_seconds()
        return d.get("schema")==1 and d.get("healthy") is True and 0 <= age <= 120
    except (OSError,ValueError,TypeError,KeyError,OverflowError,AttributeError):
        return False
if __name__=="__main__":
    if not fresh(Path("/var/lib/site-recovery-health/health.json"),dt.datetime.now(dt.timezone.utc)):
        print("Heartbeat withheld: unhealthy or stale recovery status")
        sys.exit(1)
