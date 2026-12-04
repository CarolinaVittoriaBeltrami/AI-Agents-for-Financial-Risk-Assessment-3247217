#!/usr/bin/env python3
"""Check saved VIX study results using only Python's standard library.

This is a post-hoc numerical consistency check, not a reconstruction of the
historical agent sessions. It does not refit models, rerun bootstrap intervals,
load serialized models, or establish that test information was withheld.

Packaging adaptation (2026-12-04, curated submission): this script is adapted
from the original assembly-time verifier (`submission/verify_saved_results.py`
at commit 1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055). Only the dataset path
constants below were translated to the curated `results/` layout; the checking
logic, tolerances and expected values are unchanged. It is not byte-identical
to the original.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
from datetime import date, datetime, timezone
from pathlib import Path
import platform
import sys
import zipfile


TOLERANCE = 1e-12
PROBABILITIES = (
    "p_fixed", "p_expanding", "p_sp500_only", "p_model1", "p_model3"
)
PREDICTION_COLUMNS = ("feature_date", "outcome_date", "y_true") + PROBABILITIES
PAIRS = {
    ("p_sp500_only", "p_fixed"),
    ("p_sp500_only", "p_expanding"),
    ("p_model1", "p_fixed"),
    ("p_model1", "p_expanding"),
    ("p_model3", "p_fixed"),
    ("p_model3", "p_expanding"),
    ("p_model3", "p_sp500_only"),
}
DATASETS = (
    ("workflow", "-2%", "results/workflow/primary", 40),
    ("workflow", "-1.5%", "results/workflow/robustness_m15", 82),
    ("workflow", "-3%", "results/workflow/robustness_m30", 11),
    ("agent_a", "-2%", "results/agent_a/evaluation/primary", 40),
    ("agent_a", "-1.5%", "results/agent_a/evaluation/m15", 82),
    ("agent_a", "-3%", "results/agent_a/evaluation/m30", 11),
    ("agent_b", "-2%", "results/agent_b/evaluation/primary", 40),
    ("agent_b", "-1.5%", "results/agent_b/evaluation/thr_1p5", 82),
    ("agent_b", "-3%", "results/agent_b/evaluation/thr_3p0", 11),
)
B05_PATH = "results/audit/saved_comparisons.csv"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def numeric(value: str, context: str) -> float:
    number = float(value)
    require(math.isfinite(number), f"Non-finite value: {context}")
    return number


def flag(value: str) -> bool:
    require(value in ("True", "False"), f"Invalid saved Boolean: {value!r}")
    return value == "True"


def near(actual: float, expected: float, context: str) -> float:
    difference = abs(actual - expected)
    require(difference <= TOLERANCE,
            f"Mismatch in {context}: {actual!r} vs {expected!r}; "
            f"absolute difference {difference!r}")
    return difference


class Source:
    def __init__(self, source_zip: Path | None, repo_root: Path):
        self.archive = zipfile.ZipFile(source_zip) if source_zip else None
        # Curated layout: dataset paths are relative to the repository root.
        self.root = repo_root.resolve()
        self.source_zip = source_zip.resolve() if source_zip else None
        self.reads: dict[str, dict] = {}

    def exists(self, relative: str) -> bool:
        if self.archive:
            return relative in self.archive.namelist()
        return (self.root / relative).is_file()

    def rows(self, relative: str) -> tuple[list[str], list[dict[str, str]]]:
        data = (self.archive.read(relative) if self.archive
                else (self.root / relative).read_bytes())
        self.reads[relative] = {
            "source_path": relative,
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
        }
        reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
        columns = reader.fieldnames or []
        require(len(columns) == len(set(columns)),
                f"Duplicate header in {relative}")
        rows = list(reader)
        require(bool(rows), f"Empty CSV: {relative}")
        require(all(None not in row and None not in row.values() for row in rows),
                f"Malformed CSV row in {relative}")
        return columns, rows

    def close(self) -> None:
        if self.archive:
            self.archive.close()


def verify(source: Source, report: dict) -> list[dict]:
    if source.archive is None:
        require(source.exists(B05_PATH),
                "Completed repository is missing C's required consolidated table: " + B05_PATH)
    comparisons: list[dict] = []
    common_dates = None
    labels_by_threshold: dict[str, list[int]] = {}
    baselines_by_threshold: dict[str, dict[str, list[float]]] = {}
    max_brier_difference = 0.0
    max_comparison_difference = 0.0
    for run, threshold, directory, expected_events in DATASETS:
        prefix = f"{directory}"
        prediction_path = f"{prefix}/predictions.csv"
        metrics_path = f"{prefix}/metrics.csv"
        tests_path = f"{prefix}/confirmatory_tests.csv"
        columns, predictions = source.rows(prediction_path)
        require(set(columns) == set(PREDICTION_COLUMNS),
                f"Unexpected prediction schema in {prediction_path}")
        require(len(predictions) == 1255,
                f"Unexpected sample size in {prediction_path}")
        dates = []
        feature_dates = []
        labels = []
        probabilities = {name: [] for name in PROBABILITIES}
        for index, row in enumerate(predictions, 2):
            context = f"{prediction_path}, row {index}"
            feature = date.fromisoformat(row["feature_date"])
            outcome = date.fromisoformat(row["outcome_date"])
            require(feature.isoformat() == row["feature_date"] and
                    outcome.isoformat() == row["outcome_date"],
                    f"Dates must use ISO YYYY-MM-DD: {context}")
            require(feature < outcome, f"Invalid temporal order: {context}")
            require(date(2021, 1, 1) <= outcome <= date(2025, 12, 31),
                    f"Outcome outside the prescribed test period: {context}")
            require(row["y_true"] in ("0", "1"),
                    f"Invalid binary target: {context}")
            dates.append(row["outcome_date"])
            feature_dates.append(row["feature_date"])
            labels.append(int(row["y_true"]))
            for name in PROBABILITIES:
                p = numeric(row[name], f"{context}, {name}")
                require(0.0 <= p <= 1.0, f"Invalid probability: {context}, {name}")
                probabilities[name].append(p)
        require(dates == sorted(dates) and len(dates) == len(set(dates)),
                f"Outcome dates must be unique and chronological: {prediction_path}")
        require(feature_dates == sorted(feature_dates) and
                len(feature_dates) == len(set(feature_dates)),
                f"Feature dates must be unique and chronological: {prediction_path}")
        require(sum(labels) == expected_events,
                f"Unexpected event count: {prediction_path}")
        if common_dates is None:
            common_dates = (feature_dates, dates)
        require((feature_dates, dates) == common_dates,
                f"Test dates differ across runs/thresholds: {prediction_path}")
        if threshold in labels_by_threshold:
            require(labels == labels_by_threshold[threshold],
                    f"Labels differ across runs for {threshold}")
            for name in ("p_fixed", "p_expanding"):
                for actual, expected in zip(probabilities[name], baselines_by_threshold[threshold][name]):
                    near(actual, expected, f"Cross-run baseline {name} at {threshold}")
        else:
            labels_by_threshold[threshold] = labels
            baselines_by_threshold[threshold] = {
                name: probabilities[name] for name in ("p_fixed", "p_expanding")
            }
        briers = {
            name: math.fsum((p - y) ** 2 for p, y in zip(values, labels)) / len(labels)
            for name, values in probabilities.items()
        }
        _, metrics = source.rows(metrics_path)
        require(len(metrics) == 5 and
                {row["model"] for row in metrics} == set(PROBABILITIES),
                f"Expected exactly five model metrics: {metrics_path}")
        for row in metrics:
            name = row["model"]
            require(int(row["n_test"]) == len(labels) and
                    int(row["test_events"]) == expected_events,
                    f"Metric sample/event count mismatch: {metrics_path}, {name}")
            difference = near(briers[name], numeric(row["brier_score"], metrics_path),
                              f"Brier score: {metrics_path}, {name}")
            max_brier_difference = max(max_brier_difference, difference)
            near(numeric(row["event_prevalence"], metrics_path),
                 expected_events / len(labels), f"Prevalence: {metrics_path}, {name}")
            near(numeric(row["mean_predicted_probability"], metrics_path),
                 math.fsum(probabilities[name]) / len(labels),
                 f"Mean probability: {metrics_path}, {name}")
        _, tests = source.rows(tests_path)
        require(len(tests) == 7 and
                {(row["model"], row["benchmark"]) for row in tests} == PAIRS,
                f"Expected exactly the seven prescribed comparisons: {tests_path}")
        for row in tests:
            name, benchmark = row["model"], row["benchmark"]
            context = f"{tests_path}, {name} vs {benchmark}"
            require(int(row["n_test"]) == len(labels) and
                    int(row["test_events"]) == expected_events,
                    f"Comparison sample/event count mismatch: {context}")
            require(int(row["bootstrap_valid"]) == 2000 and
                    int(row["bootstrap_block_length"]) == 20 and
                    int(row["bootstrap_seed"]) == 20595,
                    f"Unexpected saved bootstrap settings: {context}")
            delta = briers[benchmark] - briers[name]
            bss = 1 - briers[name] / briers[benchmark]
            values = {
                "bs_model": briers[name], "bs_benchmark": briers[benchmark],
                "delta_bs": delta, "brier_skill_score": bss,
            }
            for field, value in values.items():
                difference = near(value, numeric(row[field], context), f"{context}, {field}")
                max_comparison_difference = max(max_comparison_difference, difference)
            lower = numeric(row["ci_lower"], context)
            upper = numeric(row["ci_upper"], context)
            require(lower <= upper, f"Invalid saved CI order: {context}")
            saved_pass = flag(row["passed"])
            recalculated_pass = delta > 0 and lower > 0
            require(saved_pass == recalculated_pass, f"Decision-rule mismatch: {context}")
            comparisons.append({
                "run": run, "threshold": threshold, "model": name,
                "benchmark": benchmark, "n_test": len(labels),
                "test_events": expected_events,
                "bs_model_saved": numeric(row["bs_model"], context),
                "bs_model_recomputed": briers[name],
                "bs_benchmark_saved": numeric(row["bs_benchmark"], context),
                "bs_benchmark_recomputed": briers[benchmark],
                "delta_bs_saved": numeric(row["delta_bs"], context),
                "delta_bs_recomputed": delta,
                "bss_saved": numeric(row["brier_skill_score"], context),
                "bss_recomputed": bss,
                "ci_lower_saved": lower, "ci_upper_saved": upper,
                "passed_saved": saved_pass,
                "passed_from_saved_interval": recalculated_pass,
                "predictions_source": prediction_path,
                "metrics_source": metrics_path,
                "confirmatory_source": tests_path,
            })
        dataset_rows = [r for r in comparisons if r["run"] == run and r["threshold"] == threshold]
        decisive = {r["benchmark"]: r["passed_saved"] for r in dataset_rows if r["model"] == "p_model3"}
        report["datasets"].append({
            "run": run, "threshold": threshold, "n_test": len(labels),
            "test_events": expected_events,
            "brier_scores_recomputed": briers,
            "saved_comparisons_passed": sum(r["passed_saved"] for r in dataset_rows),
            "model3_decisions_fixed_expanding_sp500": [decisive[b] for b in ("p_fixed", "p_expanding", "p_sp500_only")],
        })
    report["brier_scores_recomputed"] = 45
    report["comparisons_verified"] = len(comparisons)
    report["max_absolute_brier_difference"] = max_brier_difference
    report["max_absolute_comparison_difference"] = max_comparison_difference
    if source.exists(B05_PATH):
        _, b05 = source.rows(B05_PATH)
        require(len(b05) == 63, "Expected 63 rows in C's consolidated table")
        keyed = {(r["run"], r["threshold"], r["model"], r["benchmark"]): r for r in b05}
        require(len(keyed) == 63, "Duplicate key in C's consolidated table")
        greatest = 0.0
        fields = {
            "bs_model_saved": "bs_model_saved",
            "bs_model_metrics_csv": "bs_model_recomputed",
            "bs_benchmark_saved": "bs_benchmark_saved",
            "delta_bs": "delta_bs_saved", "bss": "bss_saved",
            "ci_lower": "ci_lower_saved", "ci_upper": "ci_upper_saved",
        }
        for row in comparisons:
            key = tuple(row[name] for name in ("run", "threshold", "model", "benchmark"))
            require(key in keyed, f"Missing comparison in C's consolidated table: {key}")
            saved = keyed[key]
            require(flag(saved["passed_saved"]) == row["passed_saved"],
                    f"C consolidated decision mismatch: {key}")
            for saved_field, comparison_field in fields.items():
                difference = near(numeric(saved[saved_field], B05_PATH), row[comparison_field],
                                  f"C consolidated table {key}, {saved_field}")
                greatest = max(greatest, difference)
        report["c_consolidated_table"] = {
            "status": "verified", "rows": 63, "numeric_values_compared": 441,
            "max_absolute_difference": greatest, "source_path": B05_PATH,
        }
    else:
        report["c_consolidated_table"] = {
            "status": "not available in this input source; not checked",
            "expected_source_path": B05_PATH,
        }
    return comparisons


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--source-zip", type=Path,
                        help="Original results.zip; members must retain their results/ prefix")
    inputs.add_argument("--repo-root", type=Path, default=Path("."),
                        help="Repository root containing evidence/results/ (default: current directory)")
    parser.add_argument("--output-dir", type=Path, required=True,
                        help="New directory for outputs; existing directories are refused")
    args = parser.parse_args()
    # Reserve a fresh output directory first; existing evidence is never replaced.
    try:
        args.output_dir.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        parser.error("--output-dir already exists; choose a fresh directory")
    report = {
        "status": "running",
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": platform.python_version(),
        "absolute_tolerance": TOLERANCE,
        "input_mode": "source_zip" if args.source_zip else "repository_evidence",
        "input_location": str((args.source_zip or args.repo_root).resolve()),
        "datasets": [],
        "limitations": [
            "The labels and prediction dates are checked for consistency, not reconstructed from raw market prices.",
            "Immediate-next-session timing and original feature construction are not independently established by this script.",
            "Confidence intervals and their reported bootstrap settings are read from saved files; bootstrap resampling is not rerun.",
            "No model is refitted or loaded from a serialized object; prediction regeneration is not checked.",
            "Present numerical agreement does not prove historical freeze timing, access isolation, absence of leakage, or complete model-call logging.",
            "This automated post-hoc check is not independent human numerical verification.",
        ],
    }
    source = None
    exit_code = 0
    try:
        source = Source(args.source_zip, args.repo_root)
        comparisons = verify(source, report)
        with (args.output_dir / "verified_comparisons.csv").open("x", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(comparisons[0]))
            writer.writeheader()
            writer.writerows(comparisons)
        report["status"] = "passed"
    except Exception as exc:
        report["status"] = "failed"
        report["error"] = f"{type(exc).__name__}: {exc}"
        exit_code = 1
    finally:
        if source is not None:
            report["source_files"] = list(source.reads.values())
            source.close()
        with (args.output_dir / "verification_summary.json").open("x", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2, allow_nan=False)
            handle.write("\n")
    print(json.dumps({
        "status": report["status"],
        "datasets_verified": len(report["datasets"]),
        "brier_scores_recomputed": report.get("brier_scores_recomputed", 0),
        "comparisons_verified": report.get("comparisons_verified", 0),
        "summary": str((args.output_dir / "verification_summary.json").resolve()),
        **({"error": report["error"]} if "error" in report else {}),
    }))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
