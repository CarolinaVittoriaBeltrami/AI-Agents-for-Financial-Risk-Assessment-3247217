#!/usr/bin/env python3
"""Reproduce the independent evaluation results from the published audited files.

The evaluator itself (`code/verification/evaluate.py`) is imported unmodified and
its own metric and bootstrap functions are used, so the reproduction exercises
the same code that produced the historical outputs:

- Brier score, average precision, ROC-AUC, mean predicted probability;
- Delta_BS, Brier skill score, 95% moving-block bootstrap intervals
  (block length 20, 2,000 resamples, seed 20595);
- test precision/recall at the frozen, validation-selected alert thresholds.

Inputs: `predictions/evaluated/<case>.csv` (audited per-date predictions,
including y_true) and `artifacts/<target>/selected_config.json`.
Outputs are written to a fresh `--output` directory and compared with
`evaluation/<case>/metrics.csv`, `confirmatory_tests.csv` and
`alert_threshold_performance.csv`.

Scope note: independent label reconstruction and test-feature scoring require
the researcher-held raw sources and test features, which are not distributed.
This tool verifies every reported metric and interval from the audited join.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True  # keep the repository free of __pycache__ artifacts
sys.path.insert(0, str(ROOT / "code" / "verification"))
import evaluate as engine  # noqa: E402  (byte-identical evaluator)

CASES = [("primary", "primary", "threshold_-2_0pct"),
         ("m15", "robustness_m15", "threshold_-1_5pct"),
         ("m30", "robustness_m30", "threshold_-3_0pct")]
MODEL_COLUMNS = {"model1": "p_model1", "model3": "p_model3",
                 "sp500_only": "p_sp500_only"}
MODELS = ("p_sp500_only", "p_model1", "p_model3")
BASELINES = ("p_fixed", "p_expanding")


def read_rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def write_rows(path: Path, rows: list[dict]) -> None:
    with path.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def same(a: float, b: float) -> bool:
    # Stored values are 16-significant-digit serialisations, so reproduction
    # equality is required at 1e-12 relative / 1e-15 absolute.
    return a == b or math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-15)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True,
                        help="fresh directory for reproduced outputs")
    args = parser.parse_args()
    if args.output.exists():
        parser.error(f"output directory already exists: {args.output}")
    args.output.mkdir(parents=True)

    failures: list[str] = []
    passed = 0
    report: dict = {"cases": {}}

    for short, case, artifact in CASES:
        rows = read_rows(ROOT / "predictions/evaluated" / f"{short}.csv")
        ys = [int(r["y_true"]) for r in rows]
        events = sum(ys)
        metrics = []
        for column in engine.PROB_COLS:
            ps = [float(r[column]) for r in rows]
            metrics.append({
                "model": column, "n_test": len(ys), "test_events": events,
                "event_prevalence": events / len(ys),
                "brier_score": engine.brier(ps, ys),
                "average_precision": engine.average_precision(ps, ys),
                "roc_auc": engine.roc_auc(ps, ys),
                "mean_predicted_probability": statistics_mean(ps),
            })
        write_rows(args.output / f"metrics_{short}.csv", metrics)

        comparisons = [(m, b) for m in MODELS for b in BASELINES] + \
            [("p_model3", "p_sp500_only")]
        confirm = []
        for model, benchmark in comparisons:
            loss_model = [(float(r[model]) - int(r["y_true"])) ** 2 for r in rows]
            loss_bench = [(float(r[benchmark]) - int(r["y_true"])) ** 2 for r in rows]
            diffs = [x - y for x, y in zip(loss_bench, loss_model)]
            lower, upper, valid = engine.block_ci(diffs)
            bm, bb = statistics_mean(loss_model), statistics_mean(loss_bench)
            confirm.append({
                "model": model, "benchmark": benchmark, "n_test": len(ys),
                "test_events": events, "bs_model": bm, "bs_benchmark": bb,
                "delta_bs": bb - bm,
                "brier_skill_score": 1 - bm / bb if bb else float("nan"),
                "ci_lower": lower, "ci_upper": upper,
                "bootstrap_valid": valid,
                "bootstrap_block_length": engine.BLOCK,
                "bootstrap_seed": engine.SEED,
                "passed": (bb - bm) > 0 and lower > 0,
            })
        write_rows(args.output / f"confirmatory_{short}.csv", confirm)

        config = json.loads(
            (ROOT / "artifacts" / artifact / "selected_config.json").read_text(
                encoding="utf-8-sig"))
        alerts = []
        for model, column in MODEL_COLUMNS.items():
            threshold = config["alert_thresholds_validation_selected"][model]["threshold"]
            flagged = [float(r[column]) >= threshold for r in rows]
            n_alerted = sum(flagged)
            true_positives = sum(1 for a, y in zip(flagged, ys) if a and y)
            alerts.append({
                "model": model, "frozen_threshold": threshold,
                "rule": "p >= threshold (frozen, validation-selected)",
                "n_test": len(ys), "test_events": events, "n_alerted": n_alerted,
                "true_positives": true_positives,
                "precision": (true_positives / n_alerted) if n_alerted else "",
                "recall": (true_positives / events) if events else "",
            })
        write_rows(args.output / f"alerts_{short}.csv", alerts)

        # Compare with the stored evaluation outputs.
        stored_metrics = {(r["model"]): r
                          for r in read_rows(ROOT / "evaluation" / short / "metrics.csv")}
        stored_confirm = {(r["model"], r["benchmark"]): r
                          for r in read_rows(ROOT / "evaluation" / short / "confirmatory_tests.csv")}
        stored_alerts = {r["model"]: r
                         for r in read_rows(ROOT / "evaluation" / short
                                            / "alert_threshold_performance.csv")}
        case_report = {"metrics": {}, "confirmatory": {}, "alerts": {}}
        for row in metrics:
            ref = stored_metrics[row["model"]]
            for field in ("brier_score", "average_precision", "roc_auc",
                          "mean_predicted_probability", "event_prevalence"):
                ok = same(float(row[field]), float(ref[field]))
                case_report["metrics"][f'{row["model"]}:{field}'] = ok
                if not ok:
                    failures.append(f'{short} {row["model"]} {field}')
        for row in confirm:
            ref = stored_confirm[(row["model"], row["benchmark"])]
            for field in ("bs_model", "bs_benchmark", "delta_bs",
                          "brier_skill_score", "ci_lower", "ci_upper"):
                ok = same(float(row[field]), float(ref[field]))
                case_report["confirmatory"][
                    f'{row["model"]}|{row["benchmark"]}:{field}'] = ok
                if not ok:
                    failures.append(f'{short} {row["model"]} vs {row["benchmark"]} {field}')
            ok = row["bootstrap_valid"] == int(ref["bootstrap_valid"]) == 2000
            case_report["confirmatory"][
                f'{row["model"]}|{row["benchmark"]}:bootstrap_valid'] = ok
            if not ok:
                failures.append(f'{short} {row["model"]} vs {row["benchmark"]} bootstrap_valid')
            ok = row["passed"] == (ref["passed"] == "True")
            case_report["confirmatory"][
                f'{row["model"]}|{row["benchmark"]}:passed'] = ok
            if not ok:
                failures.append(f'{short} {row["model"]} vs {row["benchmark"]} passed flag')
        for row in alerts:
            ref = stored_alerts[row["model"]]
            for field in ("frozen_threshold", "n_alerted", "true_positives",
                          "precision", "recall"):
                a, b = row[field], ref[field]
                ok = (same(float(a), float(b))
                      if a not in ("", None) and b not in ("", None) else a == b)
                case_report["alerts"][f'{row["model"]}:{field}'] = ok
                if not ok:
                    failures.append(f'{short} alert {row["model"]} {field}')
        passed += sum(1 for section in case_report.values() for ok in section.values() if ok)
        report["cases"][short] = {
            "n_test": len(ys), "test_events": events,
            "confirmatory_passed": {f'{r["model"]}|{r["benchmark"]}':
                                    bool(r["passed"]) for r in confirm},
            "comparisons": case_report,
        }

    report["checks_passed"] = passed
    report["checks_failed"] = len(failures)
    (args.output / "reproduction_report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"REPRODUCTION CHECKS PASSED: {passed}")
    if failures:
        print(f"REPRODUCTION CHECKS FAILED: {len(failures)}")
        for failure in failures:
            print("  FAIL:", failure)
        return 1
    print("EVALUATION RESULTS REPRODUCED")
    return 0


def statistics_mean(values):
    return sum(values) / len(values)


if __name__ == "__main__":
    sys.exit(main())
