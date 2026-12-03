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
and it refuses any input containing outcome labels. Output columns are exactly:

    feature_date, outcome_date, p_fixed, p_sp500_only, p_model1, p_model3

No y_true and no p_expanding column is written: the independent evaluator adds
the outcomes and the test expanding-frequency baseline.

Safety properties (pre-freeze maintenance hardening)
----------------------------------------------------
1. Nothing is written until every check has passed: threshold, path aliases,
   required artefacts, existing destinations, input schema, feature values and
   date windows are all validated first.
2. Existing output files are never overwritten.
3. An output path may not alias the input features, the other output, any
   required artefact, or any directory.
4. Inputs must be non-empty, have unique column names and exactly the
   documented seven-column schema.
5. Features must be numeric and finite; dates must parse, be unique and
   chronological, with feature_date strictly before outcome_date.
6. Outcome dates must fall in 2021-01-01..2025-12-31, and feature dates in
   2020-12-31..2025-12-31 (the 2020-12-31 exception is the last session whose
   outcome is the first 2021 session). `--allow-non-test-dates` relaxes only
   this window, for the mechanics test on validation rows; every other check
   still applies, and future outcome dates remain impossible.
7. Outputs are written through a temporary file in the destination directory
   and atomically renamed, so a failure cannot leave a partial CSV that could
   be mistaken for a frozen prediction.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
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
INPUT_COLUMNS = ["feature_date", "outcome_date"] + rc.FEATURES_ALL

TEST_OUTCOME_MIN = pd.Timestamp("2021-01-01")
TEST_OUTCOME_MAX = pd.Timestamp("2025-12-31")
TEST_FEATURE_MIN = pd.Timestamp("2020-12-31")
TEST_FEATURE_MAX = pd.Timestamp("2025-12-31")


class ContractError(RuntimeError):
    """Raised when an input, path or artefact violates the prediction contract."""


def threshold_dir(threshold: float) -> Path:
    res = rc.results_dir()
    if round(threshold, 6) == round(rc.PRIMARY_THRESHOLD, 6):
        return res
    return res / "thresholds" / f"thr_{abs(threshold) * 100:.1f}".replace(".", "p")


def _norm(path: Path) -> str:
    """Case-insensitive absolute form used for alias detection (Windows)."""
    return os.path.normcase(os.path.abspath(str(path)))


def _assert_no_aliases(roles: dict[str, Path]) -> None:
    seen: dict[str, str] = {}
    for role, path in roles.items():
        key = _norm(path)
        if key in seen:
            raise ContractError(
                f"path alias detected: {role} and {seen[key]} resolve to the same file ({path})"
            )
        seen[key] = role


def _assert_destination_free(role: str, path: Path) -> None:
    if path.exists():
        raise ContractError(f"{role} already exists and will not be overwritten: {path}")
    if path.is_dir():
        raise ContractError(f"{role} points to a directory: {path}")


def _raw_header_columns(path: Path) -> list[str]:
    with open(path, "r", encoding="utf-8-sig", newline="") as fh:
        first = fh.readline()
    if not first.strip():
        raise ContractError(f"input file is empty: {path}")
    return [c.strip() for c in first.rstrip("\r\n").split(",")]


def _validate_features(path: Path, allow_non_test_dates: bool) -> pd.DataFrame:
    if not path.exists():
        raise ContractError(f"input feature file not found: {path}")
    if path.stat().st_size == 0:
        raise ContractError(f"input feature file is empty: {path}")

    header = _raw_header_columns(path)
    if len(set(header)) != len(header):
        dupes = sorted({c for c in header if header.count(c) > 1})
        raise ContractError(f"duplicate column names in input: {dupes}")
    if set(header) != set(INPUT_COLUMNS) or len(header) != len(INPUT_COLUMNS):
        missing = sorted(set(INPUT_COLUMNS) - set(header))
        extra = sorted(set(header) - set(INPUT_COLUMNS))
        raise ContractError(
            f"input schema mismatch: missing={missing}, unexpected={extra}, "
            f"expected exactly {INPUT_COLUMNS}"
        )

    df = pd.read_csv(path)
    if len(df) == 0:
        raise ContractError("input feature file contains no rows")
    if len(df.columns) != len(INPUT_COLUMNS) or not df.columns.is_unique:
        raise ContractError("input columns are not unique after parsing")
    forbidden = [c for c in df.columns if c.lower() in {"y_true", "y", "target", "label", "next_day_return"}]
    if forbidden:
        raise ContractError(f"input contains outcome information: {forbidden}")

    out = df[INPUT_COLUMNS].copy()
    try:
        out["feature_date"] = pd.to_datetime(out["feature_date"], format="%Y-%m-%d", errors="raise")
        out["outcome_date"] = pd.to_datetime(out["outcome_date"], format="%Y-%m-%d", errors="raise")
    except Exception as exc:
        raise ContractError(f"unparseable date column(s): {exc}") from exc

    for col in rc.FEATURES_ALL:
        converted = pd.to_numeric(out[col], errors="coerce")
        if converted.isna().any():
            bad = int(converted.isna().sum())
            raise ContractError(f"column {col} has {bad} non-numeric or missing value(s)")
        values = converted.to_numpy(dtype=float)
        if not np.all(np.isfinite(values)):
            raise ContractError(f"column {col} contains non-finite values (inf/-inf)")
        out[col] = values

    if out["feature_date"].duplicated().any():
        raise ContractError("duplicate feature_date values in input")
    if out["outcome_date"].duplicated().any():
        raise ContractError("duplicate outcome_date values in input")
    if not (out["feature_date"] < out["outcome_date"]).all():
        n_bad = int((~(out["feature_date"] < out["outcome_date"])).sum())
        raise ContractError(f"{n_bad} row(s) where feature_date is not before outcome_date")

    out = out.sort_values("outcome_date").reset_index(drop=True)
    if not out["outcome_date"].is_monotonic_increasing:
        raise ContractError("outcome_date is not chronological")
    if not out["feature_date"].is_monotonic_increasing:
        raise ContractError("feature_date is not chronological after sorting")

    # No future outcomes are ever permitted, even in the relaxed mechanics mode.
    if (out["outcome_date"] > TEST_OUTCOME_MAX).any():
        first = out.loc[out["outcome_date"] > TEST_OUTCOME_MAX, "outcome_date"].min()
        raise ContractError(
            f"outcome_date after {TEST_OUTCOME_MAX.date()} is not permitted (first: {first.date()})"
        )

    if allow_non_test_dates:
        # Mechanics test only: earlier dates are tolerated so validation rows can
        # exercise the pipeline. Nothing else about the contract is relaxed.
        if (out["outcome_date"] < pd.Timestamp("2000-01-01")).any():
            raise ContractError("outcome_date before 2000-01-01 is not permitted")
    else:
        if (out["outcome_date"] < TEST_OUTCOME_MIN).any():
            first = out.loc[out["outcome_date"] < TEST_OUTCOME_MIN, "outcome_date"].min()
            raise ContractError(
                f"outcome_date before {TEST_OUTCOME_MIN.date()} is not a test-period outcome "
                f"(first: {first.date()}); use --allow-non-test-dates only for mechanics tests"
            )
        if (out["feature_date"] < TEST_FEATURE_MIN).any():
            first = out.loc[out["feature_date"] < TEST_FEATURE_MIN, "feature_date"].min()
            raise ContractError(
                f"feature_date before {TEST_FEATURE_MIN.date()} is not permitted (first: {first.date()})"
            )
        if (out["feature_date"] > TEST_FEATURE_MAX).any():
            last = out.loc[out["feature_date"] > TEST_FEATURE_MAX, "feature_date"].max()
            raise ContractError(
                f"feature_date after {TEST_FEATURE_MAX.date()} is not permitted (last: {last.date()})"
            )

    return out


def _assert_fitted(artifact: dict, name: str) -> None:
    """Refuse to continue if an artefact is not already fitted.

    Accessing `classes_` raises for an unfitted estimator, so this both proves
    the artefact is fitted and guarantees the frozen stage never needs to fit.
    """
    pipe = artifact.get("base_pipeline")
    if pipe is None:
        raise ContractError(f"frozen artefact {name} has no base pipeline")
    try:
        _ = pipe.classes_
    except Exception as exc:
        raise ContractError(f"frozen artefact {name} is not fitted: {exc}") from exc


def _atomic_write_csv(df: pd.DataFrame, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".csv", dir=str(destination.parent))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        df.to_csv(tmp_path, index=False)
        os.replace(tmp_path, destination)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink()
        raise


def stage_develop() -> None:
    here = Path(__file__).resolve().parent
    for script in ("01_data_audit.py", "02_build_dataset.py", "03_develop_models.py"):
        print(f"\n=== running {script} ===")
        result = subprocess.run([sys.executable, str(here / script)], check=False)
        if result.returncode != 0:
            raise SystemExit(f"STOP: {script} failed with exit code {result.returncode}.")
    print("\nDevelopment stage complete. Artefacts are ready for freezing.")


def stage_predict_frozen(features_path: Path, threshold: float, out_path: Path,
                         risk_bins_out: Path | None, allow_non_test_dates: bool = False) -> None:
    # ---- 1. Plan the run without touching the filesystem -----------------
    if round(threshold, 6) not in SUPPORTED_THRESHOLDS:
        raise ContractError(f"unsupported threshold {threshold}; expected one of {sorted(SUPPORTED_THRESHOLDS)}")

    tdir = threshold_dir(threshold)
    config_path = tdir / "pipeline_config.json"
    model_paths = {col: tdir / "models" / f"{fname}.joblib" for col, fname in MODEL_FILES.items()}
    bins_path = tdir / "risk_bins_frozen.json"

    roles: dict[str, Path] = {
        "input features": features_path,
        "primary output": out_path,
        "frozen configuration": config_path,
        "frozen risk bins": bins_path,
    }
    for col, p in model_paths.items():
        roles[f"frozen artefact {col}"] = p
    if risk_bins_out is not None:
        roles["risk-bin output"] = risk_bins_out
    _assert_no_aliases(roles)

    missing = [f"{role} -> {p}" for role, p in roles.items()
               if role not in {"primary output", "risk-bin output"} and not p.exists()]
    if missing:
        raise ContractError("missing required artefact(s): " + "; ".join(missing))

    _assert_destination_free("primary output", out_path)
    if risk_bins_out is not None:
        _assert_destination_free("risk-bin output", risk_bins_out)

    # ---- 2. Validate every input before producing anything --------------
    config = json.loads(config_path.read_text(encoding="utf-8"))
    if round(float(config["threshold"]), 6) != round(threshold, 6):
        raise ContractError("configuration threshold does not match the requested threshold")

    features = _validate_features(features_path, allow_non_test_dates)
    print(f"[input] rows={len(features)} "
          f"first_outcome={features['outcome_date'].min().date()} "
          f"last_outcome={features['outcome_date'].max().date()}"
          + ("  [mechanics mode: test-window check relaxed]" if allow_non_test_dates else ""))

    artifacts: dict[str, dict] = {}
    for col, path in model_paths.items():
        artifact = joblib.load(path)
        fname = MODEL_FILES[col]
        if list(artifact["features"]) != list(config["features"][fname]):
            raise ContractError(f"feature list mismatch for frozen artefact {col}")
        _assert_fitted(artifact, col)
        artifacts[col] = artifact

    # ---- 3. Predict (load and apply only; no fitting anywhere) ----------
    predictions = {"p_fixed": np.full(len(features), float(config["p_fixed"]))}
    for col, artifact in artifacts.items():
        base = artifact["base_pipeline"].predict_proba(features[list(artifact["features"])])[:, 1]
        predictions[col] = np.asarray(
            cu.apply_calibrator(artifact["calibration"], artifact["calibrator"], base), dtype=float
        )
        print(f"[predict] {MODEL_FILES[col]}: family={artifact['family']} "
              f"calibration={artifact['calibration']} fit_partitions={artifact['fit_partitions']}")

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

    # ---- 4. Validate the result, then write atomically -------------------
    if len(out) != len(features) or out["outcome_date"].duplicated().any():
        raise ContractError("row count or outcome-date uniqueness changed during prediction")
    if out[OUTPUT_COLUMNS[2:]].isna().any().any():
        raise ContractError("null values produced in the frozen prediction file")
    for col in OUTPUT_COLUMNS[2:]:
        vals = out[col].to_numpy(dtype=float)
        if not np.all(np.isfinite(vals)) or not np.all((vals >= 0) & (vals <= 1)):
            raise ContractError(f"probabilities outside [0,1] or non-finite in column {col}")

    if risk_bins_out is not None:
        bins = json.loads(bins_path.read_text(encoding="utf-8"))["cutpoints"]
        rb = out[["feature_date", "outcome_date"]].copy()
        for col, cuts in bins.items():
            rb[f"{col}_risk_bin"] = np.searchsorted(np.asarray(cuts), out[col].to_numpy(), side="right") + 1
        _atomic_write_csv(rb, risk_bins_out)
        print(f"[save] frozen risk-bin assignment -> {risk_bins_out}")

    _atomic_write_csv(out, out_path)
    print(f"[save] {len(out)} frozen predictions -> {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Agent B fit-and-predict driver.")
    sub = parser.add_subparsers(dest="stage", required=True)
    sub.add_parser("develop", help="run data audit, dataset build, model development")
    p = sub.add_parser("predict-frozen", help="score test features with the frozen pipelines")
    p.add_argument("--features", type=Path, required=True)
    p.add_argument("--threshold", type=float, default=rc.PRIMARY_THRESHOLD)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--risk-bins-out", type=Path, default=None)
    p.add_argument(
        "--allow-non-test-dates",
        action="store_true",
        help="MECHANICS TESTS ONLY: relax the 2021-2025 outcome window so validation rows "
             "can exercise the pipeline. All other checks, and the ban on future outcomes, "
             "still apply. Never use this to produce a frozen prediction file.",
    )
    args = parser.parse_args()

    if args.stage == "develop":
        stage_develop()
        return

    try:
        stage_predict_frozen(args.features, args.threshold, args.out,
                             args.risk_bins_out, args.allow_non_test_dates)
    except ContractError as exc:
        print(f"STOP: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
