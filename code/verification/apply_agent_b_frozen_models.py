#!/usr/bin/env python3
"""Re-apply Agent B's frozen models to the released test features (no fitting).

Thin assembly-time wrapper (2026-12-04, curated submission). Agent B's frozen
verifier `scripts/apply_frozen_models.py` expects Agent B's original delivery
layout; this wrapper performs the same saved-model reapplication against the
curated layout, mirroring the frozen loading/calibration logic exactly:

- models:      results/agent_b/models/<case>/{model1,model3,sp500_only}.joblib
               (artefact dicts: features, base_pipeline, calibration,
               calibrator, family, fit_partitions)
- config:      results/agent_b/{pipeline_config.json (primary),
               thresholds/<case>/pipeline_config.json}
- test inputs: data/test_features/test_features.csv
- reference:   results/agent_b/frozen_predictions/<case>/predictions_frozen.csv

It performs NO fitting, selection or recalibration: it calls predict_proba on
the saved base pipeline and applies the stored calibrator exactly as the
delivered calibration logic does. Comparison tolerance is 1e-12 (numerical
equivalence; re-applying a random forest is not bit-reproducible).

Requires the environment pinned in code/agent_b/uv.lock (numpy, pandas,
scikit-learn, joblib). Run with `uv run --frozen python ...` from
code/agent_b/, or with an interpreter that has those packages.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

CASES = {"primary": "", "thr_1p5": "thr_1p5", "thr_3p0": "thr_3p0"}
MODEL_FILES = {"p_sp500_only": "sp500_only", "p_model1": "model1", "p_model3": "model3"}
INPUT_COLUMNS = ["feature_date", "outcome_date", "vix_close_t", "vix_change_t",
                 "vix_relative20_t", "sp500_return_t", "sp500_realized_vol20_t"]
TOLERANCE = 1e-12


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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--output-dir", type=Path, required=True,
                        help="fresh directory for the report; existing directories are refused")
    args = parser.parse_args()
    try:
        args.output_dir.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        parser.error("--output-dir already exists; choose a fresh directory")

    import joblib
    import pandas as pd

    root = args.repo_root.resolve()
    features = pd.read_csv(root / "data/test_features/test_features.csv")
    if list(features.columns) != INPUT_COLUMNS:
        raise SystemExit(f"unexpected test feature columns: {list(features.columns)}")

    results = []
    overall_ok = True
    for case, sub in CASES.items():
        rdir = root / "results/agent_b"
        cfg_dir = rdir if case == "primary" else rdir / "thresholds" / sub
        config = json.loads((cfg_dir / "pipeline_config.json").read_text(encoding="utf-8"))
        predictions = {"p_fixed": np.full(len(features), float(config["p_fixed"]))}
        for col, fname in MODEL_FILES.items():
            artifact = joblib.load(rdir / "models" / (sub if sub else "primary") / f"{fname}.joblib")
            if list(artifact["features"]) != list(config["features"][fname]):
                raise SystemExit(f"{case}/{col}: feature list differs from frozen configuration")
            try:
                _ = artifact["base_pipeline"].classes_  # proves the artefact is fitted
            except Exception as exc:  # noqa: BLE001
                raise SystemExit(f"{case}/{col}: artefact is not fitted: {exc}")
            base = artifact["base_pipeline"].predict_proba(features[list(artifact["features"])])[:, 1]
            predictions[col] = np.asarray(
                apply_calibrator(artifact["calibration"], artifact["calibrator"], base), dtype=float)

        delivered = pd.read_csv(root / f"results/agent_b/frozen_predictions/{case}/predictions_frozen.csv")
        for col in ("p_fixed", "p_sp500_only", "p_model1", "p_model3"):
            ref = delivered[col].to_numpy(dtype=float)
            max_dev = float(np.max(np.abs(predictions[col] - ref)))
            ok = max_dev <= TOLERANCE
            overall_ok = overall_ok and ok
            results.append({"case": case, "column": col, "n_test": len(ref),
                            "max_abs_deviation": max_dev, "tolerance": TOLERANCE, "ok": ok})

    report = {
        "wrapper": "code/verification/apply_agent_b_frozen_models.py (assembly-time adaptation)",
        "frozen_script": "code/agent_b/scripts/apply_frozen_models.py (unchanged, original layout)",
        "scope": "saved-model reapplication only; no fitting, selection or recalibration",
        "tolerance": TOLERANCE,
        "checks": results,
        "passed": overall_ok,
    }
    with (args.output_dir / "agent_b_model_application.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(results[0].keys()))
        w.writeheader()
        w.writerows(results)
    with (args.output_dir / "agent_b_model_application.json").open("w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(json.dumps({"checks": len(results), "passed": overall_ok}))
    return 0 if overall_ok else 1


if __name__ == "__main__":
    sys.exit(main())
