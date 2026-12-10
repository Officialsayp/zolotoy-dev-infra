import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import audit_public_web as audit


class PerformanceReportTests(unittest.TestCase):
    def setUp(self):
        self.url = audit.TARGETS[0]
        self.report = {
            "lighthouseVersion": audit.VERSION,
            "requestedUrl": self.url, "finalDisplayedUrl": self.url,
            "configSettings": {"formFactor": "mobile", "throttlingMethod": "simulate"},
            "categories": {key: {"score": 0.99} for key in audit.CATEGORIES},
            "audits": {key: {"numericValue": 10} for key in audit.METRICS},
        }
        self.report["categories"]["accessibility"]["auditRefs"] = []

    def test_summary(self):
        self.assertEqual(audit.summarize_report(self.report, self.url)["scores"]["performance"], 99)

    def test_unexpected_report_refused(self):
        for changes in ({"runtimeError": {"code": "FAIL"}},
                        {"lighthouseVersion": "other"},
                        {"finalDisplayedUrl": "https://example.com/"},
                        {"configSettings": {"formFactor": "desktop"}}):
            with self.subTest(changes=changes):
                with self.assertRaises(ValueError):
                    audit.summarize_report({**self.report, **changes}, self.url)

    def test_non_numeric_measurement_refused(self):
        for value in (None, float("nan"), -1, True):
            with self.subTest(value=value):
                sample = copy.deepcopy(self.report)
                sample["audits"]["speed-index"]["numericValue"] = value
                with self.assertRaises(ValueError):
                    audit.summarize_report(sample, self.url)

    def test_accessibility_diagnostics(self):
        self.report["categories"]["accessibility"]["auditRefs"] = [
            {"id": "color-contrast"}, {"id": "manual-audit"}, {"id": "passing"},
        ]
        self.report["audits"].update({
            "color-contrast": {"score": 0, "details": {"items": [
                {"node": {"selector": ".example", "snippet": "not emitted"}},
            ]}},
            "manual-audit": {"score": 0, "scoreDisplayMode": "manual"},
            "passing": {"score": 1},
        })
        result = audit.summarize_report(self.report, self.url)["failed_accessibility"]
        self.assertEqual(result, [{"id": "color-contrast", "score": 0,
                                  "item_count": 1, "selectors": [".example"]}])
        self.assertNotIn("not emitted", str(result))

    def test_aggregate_median_and_range(self):
        sample = audit.summarize_report(self.report, self.url)
        samples = [copy.deepcopy(sample) for _ in range(3)]
        for row, value in zip(samples, (30, 10, 20)):
            row["metrics"]["speed-index"] = value
        self.assertEqual(audit.aggregate(samples)["metrics"]["speed-index"],
                         {"median": 20, "min": 10, "max": 30})


if __name__ == "__main__":
    unittest.main()
