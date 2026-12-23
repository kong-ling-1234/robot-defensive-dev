"""Exercise both command-line tools using synthetic data and the standard library."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


class OfflineTests(unittest.TestCase):
    def cli(self, script, *args, stdin="", code=0):
        p = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / script), *map(str, args)],
            input=stdin, text=True, capture_output=True, timeout=10,
        )
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        self.assertNotIn("Traceback", p.stderr)
        return p.stdout if not code else p.stderr

    def metrics(self, rows, *flags, code=0):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "motion.csv"
            path.write_text("t_ms,target,actual\n" + rows, encoding="utf-8")
            result = self.cli("motion_metrics.py", path, *flags, code=code)
            if code == 0:
                return json.loads(result)["before"]["performance"]

    def test_example_pair(self):
        report = json.loads(self.cli("motion_metrics.py", "--metric", "endpoint",
                                     EXAMPLES / "before.csv", EXAMPLES / "after.csv"))
        self.assertEqual(report["before"]["performance"]["status"], "outside_tolerance")
        self.assertEqual(report["before"]["performance"]["error_pct"], 40)
        self.assertEqual(report["after"]["performance"]["status"], "normal")
        self.assertEqual(report["after"]["performance"]["error_pct"], 30)
        self.assertLess(report["after_minus_before"]["mae"], 0)

    def test_inclusive_threshold(self):
        for target, actual in [(1, 0.7), (1, 1.3), (-1, -0.7), (-1, -1.3), (0.1, 0.13)]:
            with self.subTest(target=target, actual=actual):
                result = self.metrics(f"0,0,0\n1,{target},{actual}\n", "--metric", "endpoint")
                self.assertEqual(result["status"], "normal")
                self.assertEqual(result["error_pct"], 30)

    def test_outside_threshold(self):
        for actual in (0.699999, 1.300001, -1):
            with self.subTest(actual=actual):
                result = self.metrics(f"0,0,0\n1,1,{actual}\n")
                self.assertEqual(result["status"], "outside_tolerance")

    def test_tracking_uses_sum_of_absolute_targets(self):
        result = self.metrics("0,0,0\n1,1,0.5\n2,3,2.5\n")
        self.assertEqual(result["error_pct"], 25)
        self.assertEqual(result["excluded"], 1)

    def test_zero_requires_absolute_check(self):
        result = self.metrics("0,0,0\n1,0,1\n")
        self.assertEqual(result["status"], "absolute_required")
        self.assertIsNone(result["error_pct"])

    def test_zero_band(self):
        result = self.metrics("0,1,1\n1,0.01,1\n", "--zero-band", "0.01")
        self.assertEqual(result["excluded"], 1)
        self.assertEqual(result["evaluated"], 1)

    def test_bad_motion_data(self):
        for row in ("1,1,NaN", "1,inf,1", "0,1,1", "1,1", "-1,1,1", ""):
            with self.subTest(row=row):
                self.metrics("0,0,0\n" + row, code=2)

    def test_incompatible_runs(self):
        self.metrics("0,0,0\n1,1,1\n", EXAMPLES / "before.csv", code=2)

    def trace(self, data, code=0):
        return self.cli("check_trace.py", "--ttl-ms", "100", stdin=data, code=code)

    def test_recovery_example(self):
        self.assertIn("3 task sends", self.trace((EXAMPLES / "recovery.trace").read_text()))

    def test_stale_example(self):
        self.assertIn("line 5", self.trace((EXAMPLES / "stale.trace").read_text(), 1))

    def test_before_deadline(self):
        self.trace("0 arm\n5 cmd a\n104 send a\n105 end\n")

    def test_no_authority(self):
        self.assertIn("forbidden send", self.trace("0 send a\n1 end\n", 1))

    def test_old_intent_is_invalid(self):
        for events in ("3 cmd b", "3 fault", "3 fault\n4 clear", "3 fault\n4 clear\n5 arm"):
            with self.subTest(events=events):
                self.trace("0 arm\n1 cmd a\n2 send a\n" + events + "\n6 send a\n7 end\n", 1)

    def test_duplicate_intent(self):
        self.trace("0 arm\n1 cmd a\n2 send a\n3 cmd a\n4 end\n", 1)

    def test_incomplete_trace(self):
        for data in ("0 arm\n1 cmd a\n2 send a\n", "0 end\n", "0 arm\n1 unknown\n2 end\n"):
            with self.subTest(data=data):
                self.trace(data, 2)


if __name__ == "__main__":
    unittest.main()
