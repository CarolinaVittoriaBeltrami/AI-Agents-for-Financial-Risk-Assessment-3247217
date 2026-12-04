"""Reproduce the independent evaluation for all three thresholds.

For each case (primary -2.0%, thr_1p5 -1.5%, thr_3p0 -3.0%) this script:

  A. rebuilds the common sample and the target from delivery/researcher_raw
     without importing analyst code or trained models;
  B. rebuilds the fixed and expanding frequency benchmarks;
  C. recomputes Brier / AP / ROC-AUC / mean probability for all five forecasts;
  D. recomputes the paired moving-block bootstrap (block 20, 2,000 draws,
     seed 20595) plus the exploratory blocks 10 and 40;
  E. recomputes the alert diagnostics at the frozen validation thresholds;
  F. recomputes the validation risk-bin cut points, checks the frozen per-row
     bin assignments and the aggregate test risk-bin table;
  G. compares every recomputed number with the delivered evaluation outputs
     and reports the maximum absolute deviation for each group.

It writes only into a new verification_output/<timestamp>/ directory.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from bisect import bisect_right
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import lib_agentb as lib


def _num(x):
    return float(x)


def _compare_rows(dev: lib.Deviations, label: str, got_rows, want_rows, keys, tol):
    if len(got_rows) != len(want_rows):
        dev.failures.append(f"{label}: row count {len(got_rows)} != {len(want_rows)}")
        return
    for i, (g, w) in enumerate(zip(got_rows, want_rows)):
        for key in keys:
            gv, wv = g.get(key), w.get(key)
            if isinstance(wv, str) and wv.strip() == "":
                dev.exact(f"{label}[{i}].{key}", (gv or "").strip() if isinstance(gv, str) else gv, "")
            elif isinstance(gv, str) and not isinstance(wv, (int, float)):
                dev.exact(f"{label}[{i}].{key}", gv, wv)
            else:
                dev.numeric(f"{label}[{i}].{key}", float(gv), float(wv), tol)


def reconcile_case(case: str, sp, vix, outdir: Path) -> dict:
    threshold, role = lib.CASES[case]
    evdir = lib.evaluation_dir(case)
    manifest = json.loads((evdir / "evaluation_manifest.json").read_text(encoding="utf-8"))

    rows = lib.independent_labels(sp, vix, threshold)
    train, validation, test = lib.split(rows)

    structure = lib.Deviations()
    structure.exact("n_train", len(train), manifest["n_train"])
    structure.exact("n_test", len(test), manifest["n_test"])
    structure.exact("test_events", sum(r["y_true"] for r in test), manifest["test_events"])

    fixed = sum(r["y_true"] for r in train) / len(train)
    structure.numeric("fixed_baseline", fixed, manifest["fixed_baseline"], lib.TOL_PROB)

    # ---- frozen predictions and the evaluated predictions -----------------
    frozen_rows = lib.read_rows(lib.frozen_predictions(case))
    frozen_sha = lib.sha256(lib.frozen_predictions(case))
    structure.exact("frozen_sha256", frozen_sha.lower(), manifest["sha256_frozen"].lower())
    structure.exact("frozen_row_count", len(frozen_rows), len(test))
    if len(frozen_rows) != len(test):
        raise SystemExit(f"{case}: frozen predictions cover {len(frozen_rows)} rows, sample has {len(test)}")

    prior = [r for r in rows if r["outcome_date"] < lib.TEST_START]
    event_count, outcome_count = sum(r["y_true"] for r in prior), len(prior)
    rebuilt = []
    for frozen, truth in zip(frozen_rows, test):
        structure.exact("frozen.feature_date", frozen["feature_date"], truth["feature_date"].isoformat())
        structure.exact("frozen.outcome_date", frozen["outcome_date"], truth["outcome_date"].isoformat())
        item = {
            "feature_date": truth["feature_date"].isoformat(),
            "outcome_date": truth["outcome_date"].isoformat(),
            "y_true": truth["y_true"],
            "p_fixed": _num(frozen["p_fixed"]),
            "p_expanding": event_count / outcome_count,
            "p_sp500_only": _num(frozen["p_sp500_only"]),
            "p_model1": _num(frozen["p_model1"]),
            "p_model3": _num(frozen["p_model3"]),
        }
        structure.numeric("frozen.p_fixed", item["p_fixed"], fixed, lib.TOL_PROB)
        rebuilt.append(item)
        event_count += truth["y_true"]
        outcome_count += 1

    evaluated = lib.read_rows(evdir / "predictions.csv")
    prob = lib.Deviations()
    _compare_rows(prob, "predictions", rebuilt, evaluated,
                  ["feature_date", "outcome_date", "y_true", "p_fixed", "p_expanding",
                   "p_sp500_only", "p_model1", "p_model3"], lib.TOL_PROB)

    # ---- metrics ----------------------------------------------------------
    ys = [r["y_true"] for r in rebuilt]
    metrics = []
    for model in lib.PROB_COLS:
        ps = [r[model] for r in rebuilt]
        metrics.append({
            "model": model,
            "n_test": len(ys),
            "test_events": sum(ys),
            "event_prevalence": sum(ys) / len(ys),
            "brier_score": lib.brier(ps, ys),
            "average_precision": lib.average_precision(ps, ys),
            "roc_auc": lib.roc_auc(ps, ys),
            "mean_predicted_probability": statistics.mean(ps),
        })
    delivered_metrics = lib.read_rows(evdir / "metrics.csv")
    met = lib.Deviations()
    _compare_rows(met, "metrics", metrics, delivered_metrics,
                  ["model", "n_test", "test_events", "event_prevalence", "brier_score",
                   "average_precision", "roc_auc", "mean_predicted_probability"], lib.TOL_METRIC)
    lib.save_rows(outdir / f"metrics_recomputed_{case}.csv", metrics)

    # ---- confirmatory bootstrap (block 20) --------------------------------
    confirm = []
    for model, benchmark in lib.COMPARISONS:
        lm = [(r[model] - r["y_true"]) ** 2 for r in rebuilt]
        lb = [(r[benchmark] - r["y_true"]) ** 2 for r in rebuilt]
        diffs = [a - b for a, b in zip(lb, lm)]
        lower, upper, valid = lib.block_ci(diffs)
        bm, bb = statistics.mean(lm), statistics.mean(lb)
        confirm.append({
            "model": model, "benchmark": benchmark, "n_test": len(ys), "test_events": sum(ys),
            "bs_model": bm, "bs_benchmark": bb, "delta_bs": bb - bm,
            "brier_skill_score": 1 - bm / bb if bb else float("nan"),
            "ci_lower": lower, "ci_upper": upper, "bootstrap_valid": valid,
            "bootstrap_block_length": lib.BLOCK, "bootstrap_seed": lib.SEED,
            "passed": (bb - bm) > 0 and lower > 0,
        })
    delivered_confirm = lib.read_rows(evdir / "confirmatory_tests.csv")
    boot = lib.Deviations()
    _compare_rows(boot, "confirmatory", confirm, delivered_confirm,
                  ["model", "benchmark", "n_test", "test_events", "bs_model", "bs_benchmark",
                   "delta_bs", "brier_skill_score", "ci_lower", "ci_upper", "bootstrap_valid",
                   "bootstrap_block_length", "bootstrap_seed"], lib.TOL_BOOT)
    for g, w in zip(confirm, delivered_confirm):
        boot.exact(f"confirmatory.passed[{g['model']} vs {g['benchmark']}]",
                   str(g["passed"]), str(w["passed"]))
    lib.save_rows(outdir / f"confirmatory_recomputed_{case}.csv", confirm)

    # ---- exploratory block lengths ---------------------------------------
    delivered_expl = lib.read_rows(evdir / "bootstrap_exploratory.csv")
    expl = []
    for block in lib.EXPLORATORY_BLOCKS:
        for model, benchmark in lib.COMPARISONS:
            diffs = [((r[benchmark] - r["y_true"]) ** 2) - ((r[model] - r["y_true"]) ** 2)
                     for r in rebuilt]
            low, high, valid = lib.block_ci(diffs, block=block)
            expl.append({
                "model": model, "benchmark": benchmark, "block_length": block,
                "resamples": valid, "seed": lib.SEED, "delta_bs": statistics.mean(diffs),
                "ci_lower": low, "ci_upper": high,
                "role": "exploratory; primary block remains 20",
            })
    expl_dev = lib.Deviations()
    _compare_rows(expl_dev, "exploratory", expl, delivered_expl,
                  ["model", "benchmark", "block_length", "resamples", "seed",
                   "delta_bs", "ci_lower", "ci_upper"], lib.TOL_BOOT)

    # ---- alert diagnostics at frozen thresholds --------------------------
    inputs = lib.delivery_dir() / "evaluation" / "inputs" / case
    alerts_json = json.loads((inputs / "alert_threshold_frozen.json").read_text(encoding="utf-8"))
    alert_rows = []
    for model in lib.MODELS:
        thr = float(alerts_json["models"][model]["threshold"])
        tp = fp = fn = tn = 0
        for r in rebuilt:
            flag = r[model] >= thr
            if flag and r["y_true"] == 1:
                tp += 1
            elif flag:
                fp += 1
            elif r["y_true"] == 1:
                fn += 1
            else:
                tn += 1
        alert_rows.append({
            "model": model, "alert_threshold_frozen_on_validation": thr,
            "classification_rule": "p >= frozen threshold", "n": len(rebuilt),
            "events": tp + fn, "flagged": tp + fp, "true_positives": tp,
            "false_positives": fp, "false_negatives": fn, "true_negatives": tn,
            "precision": tp / (tp + fp) if tp + fp else "",
            "recall": tp / (tp + fn) if tp + fn else "",
            "f1": 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else "",
        })
    delivered_alerts = lib.read_rows(evdir / "alert_diagnostics.csv")
    alert_dev = lib.Deviations()
    _compare_rows(alert_dev, "alerts", alert_rows, delivered_alerts,
                  ["model", "alert_threshold_frozen_on_validation", "classification_rule", "n",
                   "events", "flagged", "true_positives", "false_positives", "false_negatives",
                   "true_negatives", "precision", "recall", "f1"], lib.TOL_METRIC)
    lib.save_rows(outdir / f"alerts_recomputed_{case}.csv", alert_rows)

    # ---- validation risk bins --------------------------------------------
    val_pred = lib.read_rows(inputs / "validation_predictions.csv")
    val_truth = validation
    if len(val_pred) != len(val_truth):
        structure.failures.append(
            f"validation predictions cover {len(val_pred)} rows, sample has {len(val_truth)}")
    else:
        for row, truth in zip(val_pred, val_truth):
            structure.exact("validation.outcome_date", row["outcome_date"], truth["outcome_date"].isoformat())
    # Rebuild the expanding validation baseline exactly as the evaluator does.
    prior_count = sum(r["y_true"] for r in rows if r["outcome_date"] < lib.VALIDATION_START)
    prior_total = len([r for r in rows if r["outcome_date"] < lib.VALIDATION_START])
    for row, truth in zip(val_pred, val_truth):
        row["p_expanding"] = str(prior_count / prior_total)
        prior_count += truth["y_true"]
        prior_total += 1

    bins_json = json.loads((inputs / "risk_bins_frozen.json").read_text(encoding="utf-8"))
    edges = {}
    bins_dev = lib.Deviations()
    for model in lib.PROB_COLS:
        recomputed = lib.quantile_edges([float(r[model]) for r in val_pred])
        if model in bins_json["cutpoints"]:
            frozen_cuts = [float(x) for x in bins_json["cutpoints"][model]]
            for k, (a, b) in enumerate(zip(recomputed, frozen_cuts)):
                bins_dev.numeric(f"cutpoint[{model}][{k}]", a, b, lib.TOL_METRIC)
            edges[model] = frozen_cuts  # exact saved values govern model membership
        else:
            # Baseline cut points are not frozen in the model file: the shared
            # evaluator derives them from the validation probabilities.
            edges[model] = recomputed

    # frozen per-row assignments
    assign_path = lib.delivery_dir() / "frozen" / "frozen_predictions" / case / "risk_bin_assignments_frozen.csv"
    assign_rows = lib.read_rows(assign_path)
    assign_dev = lib.Deviations()
    if len(assign_rows) != len(frozen_rows):
        assign_dev.failures.append("risk-bin assignment coverage differs from frozen predictions")
    else:
        for pred, assigned in zip(frozen_rows, assign_rows):
            assign_dev.exact("assign.feature_date", pred["feature_date"], assigned["feature_date"])
            assign_dev.exact("assign.outcome_date", pred["outcome_date"], assigned["outcome_date"])
            for model in lib.MODELS:
                expected = bisect_right(edges[model], float(pred[model])) + 1
                assign_dev.exact(f"assign.{model}.{pred['outcome_date']}",
                                 str(expected), str(assigned[f"{model}_risk_bin"]))

    # aggregate test risk bins
    delivered_bins = lib.read_rows(evdir / "risk_bins.csv")
    agg_dev = lib.Deviations()
    for model in lib.PROB_COLS:
        cut = edges[model]
        buckets = [[] for _ in range(5)]
        for r in rebuilt:
            buckets[bisect_right(cut, r[model])].append(r)
        for i, bucket in enumerate(buckets):
            want = next(x for x in delivered_bins if x["model"] == model and x["bin"] == str(i + 1))
            agg_dev.exact(f"riskbin.n[{model}][{i+1}]", str(len(bucket)), want["n"])
            if bucket:
                agg_dev.numeric(f"riskbin.mean_p[{model}][{i+1}]",
                                statistics.mean(r[model] for r in bucket), float(want["mean_p"]),
                                lib.TOL_METRIC)
                agg_dev.numeric(f"riskbin.event_rate[{model}][{i+1}]",
                                statistics.mean(r["y_true"] for r in bucket), float(want["event_rate"]),
                                lib.TOL_METRIC)

    # ---- H1 decision ------------------------------------------------------
    model3_pass = [r["passed"] for r in confirm if r["model"] == "p_model3"
                   and r["benchmark"] in ("p_fixed", "p_expanding", "p_sp500_only")]
    strong = bool(model3_pass) and all(model3_pass)

    reconciliation = [
        structure.summary("structure_and_frozen_links", lib.TOL_PROB),
        prob.summary("evaluated_predictions", lib.TOL_PROB),
        met.summary("metrics", lib.TOL_METRIC),
        boot.summary("confirmatory_bootstrap_block20", lib.TOL_BOOT),
        expl_dev.summary("exploratory_blocks_10_40", lib.TOL_BOOT),
        alert_dev.summary("alert_diagnostics", lib.TOL_METRIC),
        bins_dev.summary("validation_risk_bin_cutpoints", lib.TOL_METRIC),
        assign_dev.summary("frozen_risk_bin_assignments", lib.TOL_EXACT),
        agg_dev.summary("aggregate_test_risk_bins", lib.TOL_METRIC),
    ]
    lib.save_rows(outdir / f"reconciliation_{case}.csv", reconciliation)

    passed = all(x["passed"] for x in reconciliation)
    return {
        "case": case,
        "threshold": threshold,
        "role": role,
        "n_train": len(train),
        "n_validation": len(validation),
        "n_test": len(test),
        "test_events": sum(ys),
        "frozen_sha256": frozen_sha,
        "reconciliation": reconciliation,
        "model3_passed_all_three_primary_comparisons": strong,
        "matches_delivered_strong_h1_support": strong == bool(manifest["strong_H1_support"]),
        "passed": passed,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args(argv)

    outdir = args.output or lib.default_output_dir()
    outdir.mkdir(parents=True, exist_ok=True)

    sp = lib.read_sp500(lib.raw_sp500())
    vix = lib.read_vix(lib.raw_vix())
    print(f"[inputs] S&P sessions={len(sp)}  VIX observations={len(vix)}")
    print(f"[inputs] sp500.xls sha256={lib.sha256(lib.raw_sp500()).upper()}")
    print(f"[inputs] VIX_History.csv sha256={lib.sha256(lib.raw_vix()).upper()}")

    results = []
    for case in lib.CASES:
        print(f"\n=== {case} ===")
        res = reconcile_case(case, sp, vix, outdir)
        results.append(res)
        print(f"n_train={res['n_train']} n_validation={res['n_validation']} "
              f"n_test={res['n_test']} events={res['test_events']}")
        for group in res["reconciliation"]:
            print(f"  {group['check_group']:34s} comparisons={group['comparisons']:5d} "
                  f"max|dev|={group['max_abs_deviation']:.3e} "
                  f"tol={group['tolerance']:.1e} passed={group['passed']}")
            if not group["passed"]:
                print(f"      failures: {group['first_failures']}")
        print(f"  Model 3 passes all three primary comparisons: "
              f"{res['model3_passed_all_three_primary_comparisons']} "
              f"(matches delivered: {res['matches_delivered_strong_h1_support']})")

    overall = all(r["passed"] for r in results) and all(
        r["matches_delivered_strong_h1_support"] for r in results)
    summary = {
        "script": "scripts/reproduce_evaluation.py",
        "python": sys.version.split()[0],
        "packages": _packages(),
        "seed": lib.SEED,
        "block_length": lib.BLOCK,
        "resamples": lib.RESAMPLES,
        "tolerances": {
            "probabilities": lib.TOL_PROB,
            "metrics": lib.TOL_METRIC,
            "bootstrap": lib.TOL_BOOT,
            "exact": lib.TOL_EXACT,
        },
        "cases": results,
        "passed": overall,
    }
    (outdir / "evaluation_reproduction.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"\nOVERALL PASSED: {overall}")
    print(f"report: {outdir / 'evaluation_reproduction.json'}")
    return 0 if overall else 1


def _packages():
    import joblib
    import matplotlib
    import numpy
    import pandas
    import scipy
    import sklearn
    return {
        "numpy": numpy.__version__, "pandas": pandas.__version__,
        "scikit-learn": sklearn.__version__, "matplotlib": matplotlib.__version__,
        "scipy": scipy.__version__, "joblib": joblib.__version__,
    }


if __name__ == "__main__":
    sys.exit(main())
