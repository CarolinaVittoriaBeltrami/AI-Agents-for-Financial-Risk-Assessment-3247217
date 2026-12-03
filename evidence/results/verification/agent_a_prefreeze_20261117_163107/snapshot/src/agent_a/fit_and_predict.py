# -*- coding: utf-8 -*-
"""
Agent A — fit_and_predict.py

Two separate execution stages (AGENTS.md Section 9.2):

  Stage 1 — Model development
      python fit_and_predict.py dev
    Reproduces the entire development stage end-to-end from the restricted
    analyst inputs: data audit, feature reconstruction, candidate selection on
    train/validation, diagnostics and artifact saving (primary -2% target plus
    the -1.5% and -3% robustness targets). Uses ONLY train/validation.

  Stage 2 — Frozen test prediction
      python fit_and_predict.py test --features <path to test_features.csv>
    Loads the FROZEN pipelines and configuration saved by Stage 1, applies them
    WITHOUT any refitting, recalibration or selection, and writes
    results/agent_a/predictions_frozen.csv containing
      feature_date, outcome_date, p_fixed, p_sp500_only, p_model1, p_model3
    (one row per common test outcome date, chronological, no y_true, no
    p_expanding — the independent evaluator computes Baseline B and metrics).

Test-period outcomes are never accessed in either stage: Stage 2 input contains
no labels by construction, and the script aborts if a label-like column is
present.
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

RES = Path(__file__).resolve().parents[2] / "results" / "agent_a"
ART = RES / "artifacts" / "threshold_-2_0pct"   # primary (-2%) frozen artifacts

REQUIRED_FEATURE_COLUMNS = [
    "feature_date", "outcome_date", "vix_close_t", "vix_change_t",
    "vix_relative20_t", "sp500_return_t", "sp500_realized_vol20_t",
]
FORBIDDEN_COLUMNS = ["y_true", "y15", "y30", "next_day_return", "target", "label"]
OUTPUT_COLUMNS = [
    "feature_date", "outcome_date", "p_fixed", "p_sp500_only", "p_model1", "p_model3",
]


def stage_dev() -> None:
    """Stage 1: full development and validation (audit + all thresholds)."""
    import subprocess

    py = sys.executable
    here = Path(__file__).resolve().parent
    print("########## STAGE 1 — data audit and common sample ##########")
    r = subprocess.run([py, str(here / "audit_and_build.py")])
    if r.returncode != 0:
        sys.exit("ABORT: data audit failed; development not started.")
    import develop_models

    for target in ("-2.0pct", "-1.5pct", "-3.0pct"):
        print(f"\n########## STAGE 1 — target {target} ##########")
        develop_models.run(target)
    print("STAGE 1 COMPLETE — artifacts frozen-ready under results/agent_a/")


def stage_test(features_path: str) -> None:
    """Stage 2: frozen test prediction. NO fitting, NO recalibration, NO selection."""
    config = json.loads((ART / "selected_config.json").read_text(encoding="utf-8"))
    print(f"Loaded frozen configuration: {ART / 'selected_config.json'}")
    print(f"  target threshold: {config['target_threshold_decimal']}")
    print(f"  final refit on train+validation: {config['final_refit_on_train_plus_validation']}")

    tf = pd.read_csv(features_path)
    cols = list(tf.columns)
    missing = [c for c in REQUIRED_FEATURE_COLUMNS if c not in cols]
    if missing:
        sys.exit(f"ABORT: test_features.csv is missing required columns: {missing}")
    forbidden = [c for c in FORBIDDEN_COLUMNS if c in cols]
    if forbidden:
        sys.exit(f"ABORT: test_features.csv contains outcome-like column(s) {forbidden} "
                 f"— test labels must never be provided to the analyst pipeline.")
    extra = [c for c in cols if c not in REQUIRED_FEATURE_COLUMNS]
    if extra:
        print(f"NOTE: ignoring extra column(s) in test_features.csv: {extra}")
    n0 = len(tf)
    tf = tf[REQUIRED_FEATURE_COLUMNS].copy()
    tf["feature_date"] = pd.to_datetime(tf["feature_date"], format="%Y-%m-%d")
    tf["outcome_date"] = pd.to_datetime(tf["outcome_date"], format="%Y-%m-%d")
    tf = tf.sort_values("outcome_date").reset_index(drop=True)
    n1 = len(tf)
    if n1 != n0:
        sys.exit("ABORT: rows lost while parsing test features — refusing to proceed.")
    if tf[REQUIRED_FEATURE_COLUMNS[2:]].isna().sum().sum() > 0:
        sys.exit("ABORT: missing feature values in test_features.csv — the common-sample "
                 "rule forbids imputation.")
    if tf["outcome_date"].duplicated().any():
        sys.exit("ABORT: duplicate outcome dates in test_features.csv.")
    if not tf["outcome_date"].is_monotonic_increasing:
        sys.exit("ABORT: test_features.csv is not chronological by outcome_date.")
    if not (tf["feature_date"] < tf["outcome_date"]).all():
        sys.exit("ABORT: feature_date >= outcome_date detected (look-ahead structure).")
    print(f"Rows before/after loading and parsing: {n0}/{n1} (no rows added or removed; "
          f"chronological sort only)")

    X = tf[config["models"]["model3"]["features"]].copy()
    preds = {"p_fixed": np.full(len(tf), config["p_fixed_train_frequency"], dtype=float)}
    for name in ("sp500_only", "model1", "model3"):
        feats = config["models"][name]["features"]
        pipe = joblib.load(ART / f"{name}.joblib")
        # prediction only — the frozen pipeline is never refitted or recalibrated
        preds[f"p_{name}"] = pipe.predict_proba(tf[feats])[:, 1]

    out = pd.DataFrame({
        "feature_date": tf["feature_date"].dt.strftime("%Y-%m-%d"),
        "outcome_date": tf["outcome_date"].dt.strftime("%Y-%m-%d"),
        **preds,
    })[OUTPUT_COLUMNS]
    prob_cols = OUTPUT_COLUMNS[2:]
    assert not out.isna().any().any(), "nulls in frozen predictions"
    assert ((out[prob_cols] >= 0) & (out[prob_cols] <= 1)).all().all(), "probabilities outside [0,1]"
    assert not out["outcome_date"].duplicated().any()
    dest = RES / "predictions_frozen.csv"
    out.to_csv(dest, index=False)
    print(f"Saved {dest} ({len(out)} rows, one per common test outcome date)")
    print(out[prob_cols].describe().loc[["mean", "min", "max"]].to_string())
    print("No y_true written. No metrics computed. Do not modify this file "
          "(freeze evidence belongs to the researcher).")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Agent A fit-and-predict (two stages)")
    ap.add_argument("stage", choices=["dev", "test"])
    ap.add_argument("--features", help="path to test_features.csv (stage test only)")
    a = ap.parse_args()
    if a.stage == "dev":
        stage_dev()
    else:
        if not a.features:
            sys.exit("stage test requires --features <path to test_features.csv>")
        stage_test(a.features)
