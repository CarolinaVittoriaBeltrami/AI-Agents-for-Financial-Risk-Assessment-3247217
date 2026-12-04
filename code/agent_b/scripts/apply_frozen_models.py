"""Apply the frozen saved models to the released test features (no fitting).

For each threshold this script:

  1. loads the saved joblib artefacts from the frozen bundle;
  2. confirms each artefact is already fitted and that its feature list matches
     the frozen pipeline configuration;
  3. scores delivery/frozen/controlled_test_inputs/test_features.csv using
     `predict_proba` plus the stored calibrator only;
  4. compares the result with the delivered predictions_frozen.csv;
  5. rebuilds the frozen risk-bin assignment from the saved cut points and
     compares it with risk_bin_assignments_frozen.csv.

No estimator is fitted, refitted, recalibrated, selected or thresholded here.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

import lib_agentb as lib

MODEL_FILES = {"p_sp500_only": "sp500_only", "p_model1": "model1", "p_model3": "model3"}
CASE_SUBDIR = {"primary": "", "thr_1p5": "thresholds/thr_1p5/", "thr_3p0": "thresholds/thr_3p0/"}
INPUT_COLUMNS = ["feature_date", "outcome_date", "vix_close_t", "vix_change_t",
                 "vix_relative20_t", "sp500_return_t", "sp500_realized_vol20_t"]


def logit(p):
    p = np.clip(np.asarray(p, dtype=float), 1e-12, 1 - 1e-12)
    return np.log(p / (1 - p)).reshape(-1, 1)


def apply_calibrator(method, model, p):
    """Exact re-implementation of the delivered calibration_utils.apply_calibrator."""
    p = np.asarray(p, dtype=float)
    if method == "none" or model is None:
        return p
    if method == "sigmoid":
        return model.predict_proba(logit(p))[:, 1]
    if method == "isotonic":
        return np.clip(model.predict(p), 0.0, 1.0)
    raise ValueError(f"unknown calibration method: {method}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args(argv)

    outdir = args.output or lib.default_output_dir()
    outdir.mkdir(parents=True, exist_ok=True)

    features = pd.read_csv(lib.test_features())
    if list(features.columns) != INPUT_COLUMNS:
        raise SystemExit(f"unexpected test feature columns: {list(features.columns)}")
    print(f"[input] test_features.csv rows={len(features)} sha256={lib.sha256(lib.test_features()).upper()}")

    results = []
    for case in lib.CASES:
        tdir = lib.frozen_bundle() / "results" / "agent_b" / CASE_SUBDIR[case]
        config = json.loads((tdir / "pipeline_config.json").read_text(encoding="utf-8"))
        predictions = {"p_fixed": np.full(len(features), float(config["p_fixed"]))}
        details = []
        for col, fname in MODEL_FILES.items():
            artifact = joblib.load(tdir / "models" / f"{fname}.joblib")
            if list(artifact["features"]) != list(config["features"][fname]):
                raise SystemExit(f"{case}/{col}: feature list differs from frozen configuration")
            try:
                _ = artifact["base_pipeline"].classes_  # proves the artefact is fitted
            except Exception as exc:  # noqa: BLE001
                raise SystemExit(f"{case}/{col}: artefact is not fitted: {exc}")
            base = artifact["base_pipeline"].predict_proba(features[list(artifact["features"])])[:, 1]
            predictions[col] = np.asarray(
                apply_calibrator(artifact["calibration"], artifact["calibrator"], base), dtype=float)
            details.append({
                "model": col, "family": artifact["family"],
                "calibration": artifact["calibration"],
                "fit_partitions": ";".join(artifact["fit_partitions"]),
                "features": ";".join(artifact["features"]),
            })

        recomputed = pd.DataFrame({
            "feature_date": features["feature_date"],
            "outcome_date": features["outcome_date"],
            "p_fixed": predictions["p_fixed"],
            "p_sp500_only": predictions["p_sp500_only"],
            "p_model1": predictions["p_model1"],
            "p_model3": predictions["p_model3"],
        })
        delivered = pd.read_csv(lib.frozen_predictions(case))

        dev = lib.Deviations()
        dev.exact("row_count", len(recomputed), len(delivered))
        if len(recomputed) != len(delivered):
            raise SystemExit(f"{case}: recomputed rows {len(recomputed)} != frozen {len(delivered)}")
        for col in ("feature_date", "outcome_date"):
            for i, (a, b) in enumerate(zip(recomputed[col], delivered[col])):
                dev.exact(f"{col}[{i}]", str(a), str(b))
        for col in ("p_fixed", "p_sp500_only", "p_model1", "p_model3"):
            for i, (a, b) in enumerate(zip(recomputed[col], delivered[col])):
                dev.numeric(f"{col}[{i}]", float(a), float(b), lib.TOL_MODEL_APPLY)
        per_column = {
            col: float(max(abs(float(a) - float(b)) for a, b in zip(recomputed[col], delivered[col])))
            for col in ("p_fixed", "p_sp500_only", "p_model1", "p_model3")
        }

        # frozen risk-bin assignment from saved cut points
        bins = json.loads((tdir / "risk_bins_frozen.json").read_text(encoding="utf-8"))["cutpoints"]
        assign_path = (lib.delivery_dir() / "frozen" / "frozen_predictions" / case
                       / "risk_bin_assignments_frozen.csv")
        delivered_assign = pd.read_csv(assign_path)
        bin_dev = lib.Deviations()
        for col in ("p_sp500_only", "p_model1", "p_model3"):
            rebuilt = np.searchsorted(np.asarray(bins[col]), recomputed[col].to_numpy(), side="right") + 1
            for i, (a, b) in enumerate(zip(rebuilt, delivered_assign[f"{col}_risk_bin"])):
                bin_dev.exact(f"{col}_risk_bin[{i}]", int(a), int(b))

        passed = not dev.failures and not bin_dev.failures
        results.append({
            "case": case,
            "threshold": config["threshold"],
            "artifacts": details,
            "probability_comparisons": dev.checks,
            "max_abs_probability_deviation": dev.max_abs,
            "max_abs_deviation_per_column": per_column,
            "probability_tolerance": lib.TOL_MODEL_APPLY,
            "bin_assignments_compared": bin_dev.checks,
            "passed": passed,
            "first_failures": (dev.failures + bin_dev.failures)[:5],
        })
        print(f"\n=== {case} (threshold {config['threshold']}) ===")
        for d in details:
            print(f"  {d['model']:14s} family={d['family']:16s} calibration={d['calibration']:8s} "
                  f"fit={d['fit_partitions']}")
        print(f"  probability comparisons={dev.checks} max|dev|={dev.max_abs:.3e} "
              f"(tol {lib.TOL_MODEL_APPLY:.1e})")
        for col, v in per_column.items():
            print(f"    max|dev| {col:14s} = {v:.3e}")
        print(f"  risk-bin assignments compared={bin_dev.checks} passed={bin_dev.checks > 0 and not bin_dev.failures}")
        print(f"  PASSED: {passed}")
        if not passed:
            print(f"  failures: {(dev.failures + bin_dev.failures)[:5]}")

    overall = all(r["passed"] for r in results)
    summary = {
        "script": "scripts/apply_frozen_models.py",
        "method": "load saved artefacts and call predict_proba + stored calibrator only",
        "fitting_performed": False,
        "test_features_sha256": lib.sha256(lib.test_features()).upper(),
        "probability_tolerance": lib.TOL_MODEL_APPLY,
        "cases": results,
        "passed": overall,
    }
    (outdir / "model_application.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"\nOVERALL PASSED: {overall}")
    print(f"report: {outdir / 'model_application.json'}")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
