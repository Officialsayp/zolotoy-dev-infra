import datetime as dt
import json
from pathlib import Path
import runpy
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HEALTH = runpy.run_path(str(ROOT / "scripts/recovery_health.py"))
HEARTBEAT = runpy.run_path(str(ROOT / "scripts/recovery_heartbeat_check.py"))
NOW = dt.datetime(2026, 12, 10, 15, tzinfo=dt.timezone.utc)
POLICY = HEALTH["POLICY"]


class RecoveryHealthTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.timers = {timer: True for _, timer in POLICY.values()}
        for mode in POLICY:
            self.write(mode, mode + ".json", 60)
            self.write(mode, mode + ".last-success.json", 60)

    def write(self, mode, name, age, result="success"):
        (self.root / name).write_text(json.dumps({
            "mode": mode, "time": (NOW - dt.timedelta(seconds=age)).isoformat(),
            "result": result, "snapshot_id": "private-fixture",
        }))

    def evaluate(self):
        return HEALTH["evaluate"](self.root, NOW, self.timers)

    def test_success_and_sanitized_output(self):
        report = self.evaluate()
        self.assertTrue(report["healthy"])
        self.assertNotIn("private-fixture", json.dumps(report))

    def test_last_operation_failed_even_after_recent_success(self):
        self.write("offsite", "offsite.json", 60, "failed")
        report = self.evaluate()
        self.assertFalse(report["healthy"])
        self.assertIn("last_operation_failed", report["checks"]["offsite"]["reasons"])

    def test_stale_backup_and_check(self):
        self.write("offsite", "offsite.last-success.json", 29 * 3600)
        self.write("check", "check.last-success.json", 9 * 86400)
        report = self.evaluate()
        for mode in POLICY:
            self.assertIn("last_success_stale", report["checks"][mode]["reasons"])

    def test_missing_and_malformed_status(self):
        (self.root / "check.json").unlink()
        (self.root / "offsite.json").write_text("not JSON")
        report = self.evaluate()
        for mode in POLICY:
            self.assertIn("operation_status_unavailable", report["checks"][mode]["reasons"])

    def test_inactive_timer(self):
        self.timers[POLICY["offsite"][1]] = False
        self.assertIn("timer_inactive", self.evaluate()["checks"]["offsite"]["reasons"])

    def test_future_timestamp(self):
        self.write("check", "check.json", -3600)
        self.assertFalse(self.evaluate()["healthy"])


class HeartbeatGateTests(unittest.TestCase):
    def test_only_recent_healthy_report(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "health.json"
            fresh = HEARTBEAT["fresh"]
            self.assertFalse(fresh(path, NOW))
            for healthy, age, expected in (
                (True, 30, True), (False, 30, False),
                (True, 121, False), (True, -1, False),
            ):
                with self.subTest(healthy=healthy, age=age):
                    path.write_text(json.dumps({
                        "schema": 1, "healthy": healthy,
                        "generated_at": (NOW - dt.timedelta(seconds=age)).isoformat(),
                    }))
                    self.assertEqual(fresh(path, NOW), expected)


if __name__ == "__main__":
    unittest.main()
