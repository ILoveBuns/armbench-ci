#!/usr/bin/env python3
"""Validate an ArmBench report against an explicit optimization policy."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Check:
    name: str
    actual: str
    requirement: str
    passed: bool


def derived_metrics(report: dict[str, Any]) -> dict[str, float]:
    """Recompute every claimed comparison from the recorded raw measurements."""
    fp32 = report["fp32"]
    int8 = report["int8"]
    return {
        "size_reduction_percent": (1.0 - float(int8["bytes"]) / float(fp32["bytes"])) * 100.0,
        "p50_speedup": float(fp32["latency_ms_p50"]) / float(int8["latency_ms_p50"]),
        "p95_speedup": float(fp32["latency_ms_p95"]) / float(int8["latency_ms_p95"]),
        "throughput_speedup": float(int8["throughput_samples_per_sec"])
        / float(fp32["throughput_samples_per_sec"]),
        "accuracy_delta": float(int8["accuracy"]) - float(fp32["accuracy"]),
    }


def evaluate(report: dict[str, Any], policy: dict[str, Any]) -> list[Check]:
    """Return every policy check so failures remain explainable in CI."""
    comparison = report["comparison"]
    architecture = str(report["system"]["architecture"]).lower()
    allowed = [str(value).lower() for value in policy["allowed_architectures"]]
    checks = [Check("Native Arm architecture", architecture, "one of " + ", ".join(allowed), architecture in allowed)]
    measurement = report.get("measurement", {})
    for key, expected in policy.get("required_measurement", {}).items():
        actual = measurement.get(key)
        checks.append(
            Check(
                "Measurement protocol: " + key,
                str(actual),
                str(expected),
                actual == expected,
            )
        )
    try:
        recomputed = derived_metrics(report)
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        recomputed = {}
    try:
        positive_raw = [
            float(report[model][field])
            for model in ("fp32", "int8")
            for field in (
                "bytes",
                "latency_ms_p50",
                "latency_ms_p95",
                "throughput_samples_per_sec",
            )
        ]
        positive_raw.append(float(report["peak_rss_bytes"]))
        accuracies = [float(report[model]["accuracy"]) for model in ("fp32", "int8")]
    except (KeyError, TypeError, ValueError):
        positive_raw, accuracies = [], []
    raw_valid = (
        len(recomputed) == 5
        and all(math.isfinite(value) for value in recomputed.values())
        and len(positive_raw) == 9
        and all(math.isfinite(value) and value > 0 for value in positive_raw)
        and len(accuracies) == 2
        and all(math.isfinite(value) and 0 <= value <= 1 for value in accuracies)
    )
    checks.append(
        Check(
            "Raw metrics",
            "valid" if raw_valid else "invalid",
            "positive finite measurements; accuracy in [0, 1]",
            raw_valid,
        )
    )
    metrics = [
        ("Size reduction", "size_reduction_percent", "minimum_size_reduction_percent", "%"),
        ("Median throughput speedup", "throughput_speedup", "minimum_throughput_speedup", "×"),
        ("p50 latency speedup", "p50_speedup", "minimum_p50_speedup", "×"),
        ("p95 latency speedup", "p95_speedup", "minimum_p95_speedup", "×"),
        ("Accuracy delta", "accuracy_delta", "minimum_accuracy_delta", ""),
    ]
    for label, report_key, policy_key, suffix in metrics:
        try:
            actual = float(comparison[report_key])
            minimum = float(policy[policy_key])
        except (KeyError, TypeError, ValueError):
            actual = float("nan")
            minimum = float("nan")
        consistent = raw_valid and math.isfinite(actual) and math.isclose(
            actual, recomputed.get(report_key, float("nan")), rel_tol=1e-9, abs_tol=1e-9
        )
        checks.append(
            Check(
                f"{label} derivation",
                f"{actual:.6g}{suffix}",
                f"recomputed {recomputed.get(report_key, float('nan')):.6g}{suffix}",
                consistent,
            )
        )
        checks.append(
            Check(
                label,
                f"{actual:.4f}{suffix}",
                f">= {minimum:.4f}{suffix}",
                math.isfinite(actual)
                and math.isfinite(minimum)
                and actual >= minimum,
            )
        )
    return checks


def render(checks: list[Check]) -> str:
    """Render a compact Markdown report suitable for a workflow summary."""
    verdict = "PASS" if all(check.passed for check in checks) else "FAIL"
    lines = [f"# ArmBench optimization gate: {verdict}", "", "| Check | Actual | Requirement | Result |", "|---|---:|---:|:---:|"]
    lines.extend(
        f"| {check.name} | {check.actual} | {check.requirement} | {'PASS' if check.passed else 'FAIL'} |"
        for check in checks
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--policy", type=Path, default=Path("armbench-policy.json"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    policy = json.loads(args.policy.read_text(encoding="utf-8"))
    checks = evaluate(report, policy)
    rendered = render(checks)
    print(rendered, end="")
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    return 0 if all(check.passed for check in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
