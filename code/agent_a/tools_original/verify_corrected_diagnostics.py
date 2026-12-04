#!/usr/bin/env python3
"""Verify the corrected risk-group diagnostics from the published evidence.

Recomputes, for each target and model:

- the frozen `side="left"` bin assignment (`bisect_left(cuts, p) + 1`) from the
  original frozen prediction probabilities, the exact frozen cut points in
  `artifacts/<target>/selected_config.json`, and the audited evaluated labels;
- per-bin counts, events, observed rates and mean probabilities;
- the number of rows exactly equal to a cut point, the number of rows whose bin
  differs between the engine rule (`bisect_right`) and the frozen rule, and the
  empty corrected bins;
- the baseline diagnostics (constant and expanding frequencies), using the
  engine-recorded validation edges preserved in
  `historical/superseded_diagnostics/<case>/risk_bins.csv`;
- the per-row assignment-difference records.

All recomputed values are compared with `diagnostics_corrected/<case>/`.
Outputs go to a fresh `--output` directory; source evidence is never modified.
"""
from __future__ import annotations

import argparse
import bisect
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = [("primary", "primary", "threshold_-2_0pct"),
         ("m15", "robustness_m15", "threshold_-1_5pct"),
         ("m30", "robustness_m30", "threshold_-3_0pct")]
MODELS = ("model1", "model3", "sp500_only")
COLUMNS = {"model1": "p_model1", "model3": "p_model3", "sp500_only": "p_sp500_only"}
BASELINES = ("p_fixed", "p_expanding")


def read_rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def write_rows(path: Path, rows: list[dict]) -> None:
    with path.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True,
                        help="fresh directory for verification outputs")
    args = parser.parse_args()
    if args.output.exists():
        parser.error(f"output directory already exists: {args.output}")
    args.output.mkdir(parents=True)

    failures: list[str] = []
    passed = 0
    report: dict = {"cases": {}}

    for short, case, artifact in CASES:
        frozen = read_rows(ROOT / "predictions/frozen" / f"{short}.csv")
        evaluated = read_rows(ROOT / "predictions/evaluated" / f"{short}.csv")
        assert len(frozen) == len(evaluated) == 1255
        assert [r["outcome_date"] for r in frozen] == \
            [r["outcome_date"] for r in evaluated]
        labels = {r["outcome_date"]: int(r["y_true"]) for r in evaluated}
        assert len(labels) == 1255
        events = sum(labels.values())

        config = json.loads(
            (ROOT / "artifacts" / artifact / "selected_config.json").read_text(
                encoding="utf-8-sig"))
        frozen_cuts = config["risk_bin_cut_points_validation_percentiles_20_40_60_80"]

        stored_models = read_rows(
            ROOT / "diagnostics_corrected" / short / "corrected_risk_bins_models.csv")
        stored_summary = read_rows(
            ROOT / "diagnostics_corrected" / short / "assignment_comparison_summary.csv")
        stored_baselines = read_rows(
            ROOT / "diagnostics_corrected" / short / "corrected_risk_bins_baselines.csv")
        differences_path = ROOT / "diagnostics_corrected" / short / "assignment_differences.csv"
        stored_differences = read_rows(differences_path) \
            if differences_path.is_file() else []

        case_report = {"models": {}, "summary": {}, "baselines": {}, "differences": {}}
        recomputed_models: list[dict] = []

        for model in MODELS:
            column = COLUMNS[model]
            cuts = [float(c) for c in frozen_cuts[model]]
            corrected = [bisect.bisect_left(cuts, float(r[column])) + 1 for r in frozen]
            original = [bisect.bisect_right(cuts, float(r[column])) + 1 for r in frozen]
            buckets = {b: {"n": 0, "events": 0, "sum": 0.0} for b in range(1, 6)}
            for row, label in zip(frozen, corrected):
                info = buckets[label]
                info["n"] += 1
                info["events"] += labels[row["outcome_date"]]
                info["sum"] += float(row[column])
            recomputed = []
            for b in range(1, 6):
                info = buckets[b]
                recomputed.append({
                    "model": column, "bin": b, "n": info["n"],
                    "events": info["events"],
                    "observed_rate": (info["events"] / info["n"]) if info["n"] else "",
                    "mean_p": (info["sum"] / info["n"]) if info["n"] else "",
                })
                ref = next(r for r in stored_models
                           if r["model"] == column and int(r["bin"]) == b)
                ok = (int(ref["n"]) == info["n"]
                      and int(ref["events"]) == info["events"])
                for field in ("observed_rate", "mean_p"):
                    mine = recomputed[-1][field]
                    theirs = ref[field]
                    ok = ok and (mine == "" and theirs == ""
                                 or mine != "" and theirs != ""
                                 and math.isclose(float(mine), float(theirs),
                                                  rel_tol=1e-13, abs_tol=1e-15))
                case_report["models"][f"{column}:bin{b}"] = ok
                if not ok:
                    failures.append(f"{short} {column} bin {b}")
            recomputed_models.extend(recomputed)
            assert sum(r["n"] for r in recomputed) == 1255
            assert sum(r["events"] for r in recomputed) == events

            ties = sum(1 for row in frozen if float(row[column]) in cuts)
            differing = sum(1 for a, b in zip(original, corrected) if a != b)
            empty = [b for b, info in buckets.items() if info["n"] == 0]
            ref = next(r for r in stored_summary if r["model"] == column)
            ok = (int(ref["rows_equal_to_a_cut"]) == ties
                  and int(ref["rows_with_different_bin_right_vs_left"]) == differing
                  and json.loads(ref["empty_bins_corrected"]) == empty
                  and json.loads(ref["cut_points_frozen"]) == cuts)
            case_report["summary"][column] = ok
            if not ok:
                failures.append(f"{short} {column} assignment summary")

            recorded = [r for r in stored_differences if r["model"] == model]
            frozen_by_key = {
                (row["feature_date"], row["outcome_date"]): float(row[column])
                for row in frozen}
            ok = len(recorded) == differing and all(
                int(r["bin_corrected_left_rule"]) < int(r["bin_original_right_rule"])
                and math.isclose(float(r["probability"]),
                                 frozen_by_key[(r["feature_date"], r["outcome_date"])],
                                 rel_tol=1e-15, abs_tol=1e-15)
                for r in recorded)
            case_report["differences"][column] = ok
            if not ok:
                failures.append(f"{short} {column} per-row differences")

        write_rows(args.output / f"models_{short}.csv", recomputed_models)

        # Baseline diagnostics: edges as recorded by the engine in the original
        # (superseded) risk-bin table; p_fixed frozen, p_expanding evaluated.
        original_risk = read_rows(
            ROOT / "historical/superseded_diagnostics" / case / "risk_bins.csv")
        edges = {b: json.loads(next(
            r for r in original_risk if r["model"] == b and r["bin"] == "1")
            ["validation_bin_edges"]) for b in BASELINES}
        baseline_rows = [{"y_true": labels[f["outcome_date"]],
                          "p_fixed": float(f["p_fixed"]),
                          "p_expanding": float(e["p_expanding"])}
                         for f, e in zip(frozen, evaluated)]
        recomputed_baselines = []
        for baseline in BASELINES:
            cuts = edges[baseline]
            bins = [bisect.bisect_left(cuts, r[baseline]) + 1 for r in baseline_rows]
            for b in range(1, 6):
                idx = [i for i, x in enumerate(bins) if x == b]
                n = len(idx)
                ev = sum(baseline_rows[i]["y_true"] for i in idx)
                mean_p = sum(baseline_rows[i][baseline] for i in idx) / n if n else ""
                recomputed_baselines.append({
                    "model": baseline, "bin": b, "n": n, "events": ev,
                    "observed_rate": (ev / n) if n else "", "mean_p": mean_p,
                })
                ref = next(r for r in stored_baselines
                           if r["model"] == baseline and int(r["bin"]) == b)
                ok = int(ref["n"]) == n and int(ref["events"]) == ev
                for field in ("observed_rate", "mean_p"):
                    mine, theirs = recomputed_baselines[-1][field], ref[field]
                    ok = ok and (mine == "" and theirs == ""
                                 or mine != "" and theirs != ""
                                 and math.isclose(float(mine), float(theirs),
                                                  rel_tol=1e-13, abs_tol=1e-15))
                case_report["baselines"][f"{baseline}:bin{b}"] = ok
                if not ok:
                    failures.append(f"{short} baseline {baseline} bin {b}")
        write_rows(args.output / f"baselines_{short}.csv", recomputed_baselines)

        passed += sum(1 for section in case_report.values()
                      for ok in section.values() if ok)
        report["cases"][short] = {"n_test": len(frozen), "test_events": events,
                                  "checks": case_report}

    report["checks_passed"] = passed
    report["checks_failed"] = len(failures)
    (args.output / "corrected_diagnostics_report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"CORRECTED-DIAGNOSTIC CHECKS PASSED: {passed}")
    if failures:
        print(f"CORRECTED-DIAGNOSTIC CHECKS FAILED: {len(failures)}")
        for failure in failures:
            print("  FAIL:", failure)
        return 1
    print("CORRECTED DIAGNOSTICS VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
