"""Agent B — fit and predict, two separate execution stages.

Stage 1 (development, already executed for this run):
    uv run python src/agent_b/fit_and_predict.py develop

Stage 2 (frozen prediction, to be executed by the researcher in a controlled
environment after the code and artefacts are frozen):
    uv run python src/agent_b/fit_and_predict.py predict-frozen \
        --features <test_features.csv> \
        --threshold -0.02 \
        --out results/agent_b/predictions_frozen.csv

`predict-frozen` only loads the pipelines saved during development and
predicts. It does not fit, refit, recalibrate, select or threshold anything,
and it refuses any input containing outcome labels. It writes the analyst-stage
contract columns only:

    feature_date, outcome_date, p_fixed, p_sp500_only, p_model1, p_model3

No y_true and no p_expanding column is written: the independent evaluator adds
the outcomes and the test expanding-frequency baseline.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_common as rc  # noqa: E402
import calibration_utils as cu  # noqa: E402

SUPPORTED_THRESHOLDS = {round(rc.PRIMARY_THRESHOLD, 6), *[round(t, 6) for t in rc.ROBUSTNESS_THRESHOLDS]}
OUTPUT_COLUMNS = ["feature_date", "outcome_date", "p_fixed", "p_sp500_only", "p_model1", "p_model3"]
MODEL_FILES = {"p_sp500_only": "sp500_only", "p_model1": "model1", "p_model3": "model3"}


def threshold_dir(threshold: float) -> Path:
    res = rc.results_dir()
    if round(threshold, 6) == round(rc.PRIMARY_THRESHOLD, 6):
        return res
    return res / "thresholds" / f"thr_{abs(threshold) * 100:.1f}".replace(".", "p")


# --------------------------------------------------------------------------
# Stage 1 — development (wraps the three analytical scripts)
# --------------------------------------------------------------------------

def stage_develop() -> None:
    here = Path(__file__).resolve().parent
    for script in ("01_data_audit.py", "02_build_dataset.py", "03_develop_models.py"):
        print(f"\n=== running {script} ===")
        result = subprocess.run([sys.executable, str(here / script)], check=False)
        if result.returncode != 0:
            raise SystemExit(f"STOP: {script} failed with exit code {result.returncode}.")
    print("\nDevelopment stage complete. Artefacts are ready for freezing.")


# --------------------------------------------------------------------------
# Stage 2 — frozen prediction
# --------------------------------------------------------------------------

def validate_features(df: pd.DataFrame) -> pd.DataFrame:
    required = ["feature_date", "outcome_date"] + rc.FEATURES_ALL
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise SystemExit(f"STOP: test feature file is missing columns: {missing}")
    forbidden = [c for c in df.columns if c.lower() in {"y_true", "y", "target", "label", "next_day_return"}]
    if forbidden:
        raise SystemExit(f"STOP: test feature file contains outcome information: {forbidden}")
    out = df[required].copy()
    out["feature_date"] = pd.to_datetime(out["feature_date"], format="%Y-%m-%d", errors="raise")
    out["outcome_date"] = pd.to_datetime(out["outcome_date"], format="%Y-%m-%d", errors="raise")
    if out["feature_date"].duplicated().any():
        raise SystemExit("STOP: duplicate feature_date values in test features.")
    if out["outcome_date"].duplicated().any():
        raise SystemExit("STOP: duplicate outcome_date values in test features.")
    if not out["feature_date"].is_monotonic_increasing:
        out = out.sort_values("feature_date").reset_index(drop=True)
    if not (out["feature_date"] < out["outcome_date"]).all():
        raise SystemExit("STOP: found rows where feature_date is not before outcome_date.")
    if not out["outcome_date"].is_monotonic_increasing:
        raise SystemExit("STOP: outcome_date is not chronological after sorting.")
    if out[rc.FEATURES_ALL].isna().any().any():
        bad = int(out[rc.FEATURES_ALL].isna().any(axis=1).sum())
        raise SystemExit(f"STOP: {bad} test rows have missing required features.")
    return out


def stage_predict_frozen(features_path: Path, threshold: float, out_path: Path,
                         risk_bins_out: Path | None) -> None:
    if round(threshold, 6) not in SUPPORTED_THRESHOLDS:
        raise SystemExit(f"STOP: unsupported threshold {threshold}; expected one of {sorted(SUPPORTED_THRESHOLDS)}")

    tdir = threshold_dir(threshold)
    config_path = tdir / "pipeline_config.json"
    if not config_path.exists():
        raise SystemExit(f"STOP: frozen configuration not found at {config_path}")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    if round(float(config["threshold"]), 6) != round(threshold, 6):
        raise SystemExit("STOP: configuration threshold does not match the requested threshold.")

    features = validate_features(pd.read_csv(features_path))
    print(f"[input] rows={len(features)} "
          f"first_outcome={features['outcome_date'].min().date()} "
          f"last_outcome={features['outcome_date'].max().date()}")

    predictions = {"p_fixed": np.full(len(features), float(config["p_fixed"]))}
    for col, fname in MODEL_FILES.items():
        artifact_path = tdir / "models" / f"{fname}.joblib"
        if not artifact_path.exists():
            raise SystemExit(f"STOP: frozen model not found at {artifact_path}")
        artifact = joblib.load(artifact_path)
        if list(artifact["features"]) != list(config["features"][fname]):
            raise SystemExit(f"STOP: feature list mismatch for frozen artifact {fname}.")
        feats = list(artifact["features"])
        base = artifact["base_pipeline"].predict_proba(features[feats])[:, 1]
        p = cu.apply_calibrator(artifact["calibration"], artifact["calibrator"], base)
        predictions[col] = np.asarray(p, dtype=float)
        print(f"[predict] {fname}: family={artifact['family']} calibration={artifact['calibration']} "
              f"fit_partitions={artifact['fit_partitions']}")

    out = pd.DataFrame(
        {
            "feature_date": features["feature_date"].dt.strftime("%Y-%m-%d"),
            "outcome_date": features["outcome_date"].dt.strftime("%Y-%m-%d"),
            "p_fixed": predictions["p_fixed"],
            "p_sp500_only": predictions["p_sp500_only"],
            "p_model1": predictions["p_model1"],
            "p_model3": predictions["p_model3"],
        }
    )[OUTPUT_COLUMNS]

    if out.isna().any().any():
        raise SystemExit("STOP: null values produced in the frozen prediction file.")
    for col in ["p_fixed", "p_sp500_only", "p_model1", "p_model3"]:
        if not np.all((out[col] >= 0) & (out[col] <= 1)):
            raise SystemExit(f"STOP: probabilities outside [0,1] in column {col}.")
    if out["outcome_date"].duplicated().any():
        raise SystemExit("STOP: duplicate outcome dates in the frozen prediction file.")
    if len(out) != len(features):
        raise SystemExit("STOP: row count changed during prediction.")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(out_path, index=False)
    print(f"[save] {len(out)} frozen predictions -> {out_path}")

    if risk_bins_out is not None:
        bins = json.loads((tdir / "risk_bins_frozen.json").read_text(encoding="utf-8"))["cutpoints"]
        rb = out[["feature_date", "outcome_date"]].copy()
        for col, cuts in bins.items():
            rb[f"{col}_risk_bin"] = np.searchsorted(np.asarray(cuts), out[col].to_numpy(), side="right") + 1
        risk_bins_out.parent.mkdir(parents=True, exist_ok=True)
        rb.to_csv(risk_bins_out, index=False)
        print(f"[save] frozen risk-bin assignment -> {risk_bins_out}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Agent B fit-and-predict driver.")
    sub = parser.add_subparsers(dest="stage", required=True)
    sub.add_parser("develop", help="run data audit, dataset build, model development")
    p = sub.add_parser("predict-frozen", help="score test features with the frozen pipelines")
    p.add_argument("--features", type=Path, required=True)
    p.add_argument("--threshold", type=float, default=rc.PRIMARY_THRESHOLD)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--risk-bins-out", type=Path, default=None)
    args = parser.parse_args()

    if args.stage == "develop":
        stage_develop()
    else:
        stage_predict_frozen(args.features, args.threshold, args.out, args.risk_bins_out)


if __name__ == "__main__":
    main()
