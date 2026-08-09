import json
import unittest
from pathlib import Path

from validate_report import evaluate, render
from benchmark import inference_session_options, peak_rss_bytes


ROOT = Path(__file__).resolve().parents[1]


class ValidationTest(unittest.TestCase):
    def setUp(self):
        self.report = json.loads((ROOT / "results/arm64-report.json").read_text())
        self.policy = json.loads((ROOT / "armbench-policy.json").read_text())

    def test_committed_arm64_report_passes_policy(self):
        checks = evaluate(self.report, self.policy)
        self.assertTrue(all(check.passed for check in checks))
        self.assertIn("optimization gate: PASS", render(checks))

    def test_rejects_non_arm_result(self):
        self.report["system"]["architecture"] = "x86_64"
        checks = evaluate(self.report, self.policy)
        self.assertFalse(checks[0].passed)

    def test_rejects_accuracy_regression(self):
        self.report["comparison"]["accuracy_delta"] = -0.5
        checks = evaluate(self.report, self.policy)
        accuracy = next(check for check in checks if check.name == "Accuracy delta")
        self.assertFalse(accuracy.passed)

    def test_rejects_insufficient_throughput_gain(self):
        self.report["comparison"]["throughput_speedup"] = 1.1
        checks = evaluate(self.report, self.policy)
        throughput = next(check for check in checks if check.name == "Median throughput speedup")
        self.assertFalse(throughput.passed)

    def test_rejects_runtime_protocol_drift(self):
        self.report["measurement"]["intra_op_threads"] = 0
        checks = evaluate(self.report, self.policy)
        protocol = next(
            check
            for check in checks
            if check.name == "Measurement protocol: intra_op_threads"
        )
        self.assertFalse(protocol.passed)

    def test_missing_comparison_metric_fails_closed(self):
        del self.report["comparison"]["throughput_speedup"]
        checks = evaluate(self.report, self.policy)
        derivation = next(
            check
            for check in checks
            if check.name == "Median throughput speedup derivation"
        )
        threshold = next(
            check
            for check in checks
            if check.name == "Median throughput speedup"
        )
        self.assertFalse(derivation.passed)
        self.assertFalse(threshold.passed)

    def test_rejects_invalid_peak_rss(self):
        self.report["peak_rss_bytes"] = 0
        checks = evaluate(self.report, self.policy)
        raw = next(check for check in checks if check.name == "Raw metrics")
        self.assertFalse(raw.passed)

    def test_rejects_tampered_derived_metric_even_when_policy_passes(self):
        self.report["comparison"]["throughput_speedup"] = 99.0
        checks = evaluate(self.report, self.policy)
        derivation = next(
            check for check in checks if check.name == "Median throughput speedup derivation"
        )
        self.assertFalse(derivation.passed)

    def test_rejects_non_finite_raw_metric(self):
        self.report["int8"]["accuracy"] = float("nan")
        checks = evaluate(self.report, self.policy)
        raw = next(check for check in checks if check.name == "Raw metrics")
        self.assertFalse(raw.passed)

    def test_benchmark_uses_controlled_single_thread_execution(self):
        options = inference_session_options()
        self.assertEqual(1, options.intra_op_num_threads)
        self.assertEqual(1, options.inter_op_num_threads)

    def test_peak_rss_is_a_positive_byte_count(self):
        self.assertGreater(peak_rss_bytes(), 0)


if __name__ == "__main__":
    unittest.main()
