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
                                     [--target primary|m15|m30]
                                     [--output-redirect <path>]
    Loads the FROZEN pipelines and configuration saved by Stage 1 for the
    requested target selector and applies them WITHOUT any refitting,
    recalibration or model selection. It writes one frozen prediction file:

      primary : results/agent_a/predictions_frozen.csv
      m15     : results/agent_a/robustness/threshold_-1_5pct/predictions_frozen.csv
      m30     : results/agent_a/robustness/threshold_-3_0pct/predictions_frozen.csv

    Schema (frozen prediction contract, plan.md Section 6 / INPUTS_README.md):
      feature_date, outcome_date, p_fixed, p_sp500_only, p_model1, p_model3
    (one row per common test outcome date, chronological; NO y_true, NO
    p_expanding, NO metrics — the independent evaluator joins outcomes,
    computes Baseline B and all metrics).

    --output-redirect <path> sends the destination file to an explicitly given
    path instead of the real frozen-prediction paths. It exists ONLY for
    researcher-controlled synthetic checks and diagnostics; exclusive file
    creation applies to every destination, and redirecting to any of the real
    frozen-prediction paths is rejected.

Target selectors (researcher-requested pre-freeze maintenance, 2026-11-17;
recorded in results/agent_a/decisions.md D-011):
    primary -> -2.0%  (artifacts/threshold_-2_0pct,  target column y_true)
    m15     -> -1.5%  (artifacts/threshold_-1_5pct,  target column y15)
    m30     -> -3.0%  (artifacts/threshold_-3_0pct,  target column y30)
For each target the script loads THAT target's existing selected_config.json
and its three existing joblib pipelines, and verifies that the saved
configuration agrees with the requested target before predicting.

Maintenance hardening of Stage 2 (no change to any fitted pipeline):
  - strict input validation with explicit exceptions (FrozenInputError), not
    bare assertions: empty input; missing, duplicate or unexpected columns;
    missing or invalid dates; duplicate feature dates or outcome dates;
    feature_date >= outcome_date; outcome dates outside 2021-01-01 through
    2025-12-31; missing, non-numeric or non-finite feature values;
  - the valid boundary feature date 2020-12-31 is explicitly allowed (the
    first test-period forecast is made at the close of the last 2020 session);
  - exact next-trading-session verification remains the responsibility of the
    independent evaluator using its authoritative trading calendar;
  - outputs are written by exclusive file creation (FileExistsError on any
    existing destination): a frozen prediction file is never overwritten.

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

REQUIRED_FEATURE_COLUMNS = [
    "feature_date", "outcome_date", "vix_close_t", "vix_change_t",
    "vix_relative20_t", "sp500_return_t", "sp500_realized_vol20_t",
]
FORBIDDEN_COLUMNS = ["y_true", "y15", "y30", "next_day_return", "target", "label"]
OUTPUT_COLUMNS = [
    "feature_date", "outcome_date", "p_fixed", "p_sp500_only", "p_model1", "p_model3",
]
FEATURE_VALUE_COLUMNS = REQUIRED_FEATURE_COLUMNS[2:]

# Frozen test window (plan.md Section 3): split is ALWAYS by outcome_date, and
# the test partition is 2021-01-01 .. 2025-12-31 inclusive.
OUTCOME_DATE_MIN = pd.Timestamp("2021-01-01")
OUTCOME_DATE_MAX = pd.Timestamp("2025-12-31")


class FrozenInputError(Exception):
    """The incoming feature table violates the frozen prediction contract."""


class FrozenConfigError(Exception):
    """The saved frozen configuration/pipelines disagree with the requested target."""


class FrozenOutputExistsError(Exception):
    """The destination frozen-prediction file already exists (never overwritten)."""


TARGET_SELECTORS = {
    "primary": {
        "description": "-2.0% primary target",
        "threshold_decimal": -0.02,
        "target_column": "y_true",
        "artifacts_dir": RES / "artifacts" / "threshold_-2_0pct",
        "output_path": RES / "predictions_frozen.csv",
    },
    "m15": {
        "description": "-1.5% robustness target",
        "threshold_decimal": -0.015,
        "target_column": "y15",
        "artifacts_dir": RES / "artifacts" / "threshold_-1_5pct",
        "output_path": RES / "robustness" / "threshold_-1_5pct" / "predictions_frozen.csv",
    },
    "m30": {
        "description": "-3.0% robustness target",
        "threshold_decimal": -0.03,
        "target_column": "y30",
        "artifacts_dir": RES / "artifacts" / "threshold_-3_0pct",
        "output_path": RES / "robustness" / "threshold_-3_0pct" / "predictions_frozen.csv",
    },
}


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


def _read_header_names(features_path: Path) -> list[str]:
    """Read the raw CSV header so duplicate column names are detected even
    though pandas mangles them on read."""
    with open(features_path, "r", encoding="utf-8-sig") as f:
        header_line = f.readline()
    if not header_line.strip():
        raise FrozenInputError("features file has an empty header row.")
    return [c.strip() for c in header_line.strip().split(",")]


def _validate_feature_table(tf: pd.DataFrame, header_names: list[str]) -> pd.DataFrame:
    """Validate the incoming feature table against the frozen contract.
    Raises FrozenInputError on any violation; never repairs or imputes."""
    if len(tf) == 0:
        raise FrozenInputError("features file contains no data rows (empty input).")

    header_dups = sorted({c for c in header_names if header_names.count(c) > 1})
    if header_dups:
        raise FrozenInputError(
            f"duplicate column name(s) in the CSV header: {header_dups}."
        )

    missing = [c for c in REQUIRED_FEATURE_COLUMNS if c not in tf.columns]
    if missing:
        raise FrozenInputError(f"features file is missing required column(s): {missing}")

    unexpected = [c for c in tf.columns if c not in REQUIRED_FEATURE_COLUMNS]
    if unexpected:
        raise FrozenInputError(
            f"unexpected column(s) {unexpected} — the frozen contract requires "
            f"exactly {REQUIRED_FEATURE_COLUMNS}."
        )

    # Defence in depth: after the exact-column check above these can only be
    # present as header aliases; kept as an explicit outcome-protection guard.
    forbidden = [c for c in FORBIDDEN_COLUMNS if c in tf.columns]
    if forbidden:
        raise FrozenInputError(
            f"features file contains outcome-like column(s) {forbidden} — test labels "
            f"must never be provided to the analyst pipeline."
        )

    tf = tf[REQUIRED_FEATURE_COLUMNS].copy()

    for date_col in ("feature_date", "outcome_date"):
        raw = tf[date_col]
        blank = raw.isna()
        if blank.any():
            raise FrozenInputError(
                f"missing {date_col} value(s) on row(s) {list(tf.index[blank])[:5]}."
            )
        parsed = pd.to_datetime(raw, format="%Y-%m-%d", errors="coerce")
        invalid = parsed.isna()
        if invalid.any():
            examples = ", ".join(repr(v) for v in raw[invalid].unique()[:5])
            raise FrozenInputError(
                f"invalid {date_col} value(s), not parseable as YYYY-MM-DD: {examples}."
            )
        tf[date_col] = parsed

    dup_feat = tf["feature_date"].duplicated()
    if dup_feat.any():
        dates = ", ".join(str(d.date()) for d in tf.loc[dup_feat, "feature_date"].unique()[:5])
        raise FrozenInputError(f"duplicate feature_date(s): {dates}.")

    dup_out = tf["outcome_date"].duplicated()
    if dup_out.any():
        dates = ", ".join(str(d.date()) for d in tf.loc[dup_out, "outcome_date"].unique()[:5])
        raise FrozenInputError(f"duplicate outcome_date(s): {dates}.")

    if not (tf["feature_date"] < tf["outcome_date"]).all():
        bad = tf.loc[tf["feature_date"] >= tf["outcome_date"]]
        first = bad.iloc[0]
        raise FrozenInputError(
            "feature_date >= outcome_date detected (look-ahead structure) on "
            f"{len(bad)} row(s); first: feature_date {first['feature_date'].date()}, "
            f"outcome_date {first['outcome_date'].date()}."
        )

    outside = (tf["outcome_date"] < OUTCOME_DATE_MIN) | (tf["outcome_date"] > OUTCOME_DATE_MAX)
    if outside.any():
        dates = ", ".join(str(d.date()) for d in tf.loc[outside, "outcome_date"].unique()[:5])
        raise FrozenInputError(
            f"outcome date(s) outside the frozen test window "
            f"{OUTCOME_DATE_MIN.date()}..{OUTCOME_DATE_MAX.date()}: {dates}."
        )

    for col in FEATURE_VALUE_COLUMNS:
        coerced = pd.to_numeric(tf[col], errors="coerce")
        bad = coerced.isna()
        if bad.any():
            examples = ", ".join(repr(v) for v in tf.loc[bad, col].unique()[:5])
            raise FrozenInputError(
                f"column '{col}' has missing or non-numeric value(s): {examples}."
            )
        nonfinite = ~np.isfinite(coerced.to_numpy(dtype=float))
        if nonfinite.any():
            raise FrozenInputError(
                f"column '{col}' has non-finite value(s) (inf/-inf) on "
                f"{int(nonfinite.sum())} row(s)."
            )
        tf[col] = coerced.astype(float)

    # Chronological ordering by outcome_date; no row is added or removed.
    return tf.sort_values("outcome_date").reset_index(drop=True)


def _load_frozen_artifacts(spec: dict):
    """Load the selected configuration and the three frozen pipelines for one
    target selector, verifying agreement with the requested target.
    NO fitting, NO recalibration, NO selection happens here."""
    art = spec["artifacts_dir"]
    config_path = art / "selected_config.json"
    if not config_path.is_file():
        raise FrozenConfigError(f"frozen configuration not found: {config_path}")
    config = json.loads(config_path.read_text(encoding="utf-8"))

    print(f"Loaded frozen configuration: {config_path}")
    print(f"  target threshold: {config['target_threshold_decimal']}")
    print(f"  target column:    {config['target_column']}")
    print(f"  final refit on train+validation: {config['final_refit_on_train_plus_validation']}")

    if abs(float(config["target_threshold_decimal"]) - spec["threshold_decimal"]) > 1e-12:
        raise FrozenConfigError(
            f"selected_config.json at {art} targets "
            f"{config['target_threshold_decimal']}, which disagrees with the requested "
            f"selector ({spec['threshold_decimal']})."
        )
    if str(config["target_column"]) != spec["target_column"]:
        raise FrozenConfigError(
            f"selected_config.json target column {config['target_column']!r} disagrees "
            f"with the requested selector ({spec['target_column']!r})."
        )

    pipes = {}
    for name in ("sp500_only", "model1", "model3"):
        pipe_path = art / f"{name}.joblib"
        if not pipe_path.is_file():
            raise FrozenConfigError(f"frozen pipeline not found: {pipe_path}")
        unknown = [f for f in config["models"][name]["features"] if f not in FEATURE_VALUE_COLUMNS]
        if unknown:
            raise FrozenConfigError(
                f"frozen configuration for {name} requests unknown feature(s) {unknown}."
            )
        pipes[name] = joblib.load(pipe_path)
    print(f"Loaded frozen pipelines: model1, model3, sp500_only from {art}")
    return config, pipes


def write_frozen_csv(out: pd.DataFrame, dest: Path) -> None:
    """Write the frozen predictions with EXCLUSIVE file creation: an existing
    destination is never overwritten (frozen outputs are immutable evidence)."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    payload = out.to_csv(index=False, lineterminator="\n").encode("utf-8")
    try:
        with open(dest, "xb") as f:
            f.write(payload)
    except FileExistsError as exc:
        raise FrozenOutputExistsError(
            f"refusing to overwrite existing output: {dest}. Frozen prediction files "
            f"are never overwritten; if a correction is required, create a new "
            f"versioned file and preserve the original (AGENTS.md Section 9.3)."
        ) from exc
    print(f"Saved {dest} ({len(out)} rows, one per common test outcome date)")


def stage_test(features_path: str, target_selector: str = "primary",
               output_redirect: str | None = None) -> None:
    """Stage 2: frozen test prediction. NO fitting, NO recalibration, NO selection."""
    spec = TARGET_SELECTORS[target_selector]
    print(f"Target selector: {target_selector} -> {spec['description']}")

    dest = Path(output_redirect) if output_redirect else spec["output_path"]
    if output_redirect:
        real = {Path(s["output_path"]).resolve() for s in TARGET_SELECTORS.values()}
        if dest.resolve() in real:
            raise FrozenInputError(
                f"--output-redirect must not target a real frozen-prediction path "
                f"({dest}); use it only for researcher-controlled synthetic checks."
            )
        print(f"Output redirected for controlled checks to: {dest}")

    config, pipes = _load_frozen_artifacts(spec)

    src = Path(features_path)
    if not src.is_file():
        raise FrozenInputError(f"features file not found: {src}")
    header_names = _read_header_names(src)
    tf_raw = pd.read_csv(src)
    n0 = len(tf_raw)
    tf = _validate_feature_table(tf_raw, header_names)
    n1 = len(tf)
    print(f"Rows before/after loading and validation: {n0}/{n1} (no rows added or "
          f"removed; chronological sort by outcome_date only)")
    print(f"Feature dates {tf['feature_date'].min().date()} .. {tf['feature_date'].max().date()} "
          f"(boundary feature date 2020-12-31 is explicitly valid); outcome dates "
          f"{tf['outcome_date'].min().date()} .. {tf['outcome_date'].max().date()} "
          f"(frozen test window, split by outcome_date).")
    print("NOTE: exact next-trading-session verification is the responsibility of the "
          "independent evaluator using its authoritative calendar.")

    preds = {"p_fixed": np.full(len(tf), float(config["p_fixed_train_frequency"]), dtype=float)}
    for name in ("sp500_only", "model1", "model3"):
        feats = config["models"][name]["features"]
        # prediction only — the frozen pipeline is never refitted or recalibrated
        preds[f"p_{name}"] = pipes[name].predict_proba(tf[feats])[:, 1]

    out = pd.DataFrame({
        "feature_date": tf["feature_date"].dt.strftime("%Y-%m-%d"),
        "outcome_date": tf["outcome_date"].dt.strftime("%Y-%m-%d"),
        **preds,
    })[OUTPUT_COLUMNS]

    # Final output-contract checks — explicit exceptions, not bare assertions.
    if out.isna().any().any():
        cols = out.columns[out.isna().any()].tolist()
        raise FrozenInputError(f"internal error: nulls in frozen predictions, column(s) {cols}.")
    prob_cols = OUTPUT_COLUMNS[2:]
    if not ((out[prob_cols] >= 0) & (out[prob_cols] <= 1)).all().all():
        raise FrozenInputError("internal error: probabilities outside [0,1].")
    if out["outcome_date"].duplicated().any():
        raise FrozenInputError("internal error: duplicate outcome dates in predictions.")
    if len(out) != n0:
        raise FrozenInputError(
            f"internal error: row count changed ({n0} -> {len(out)}); no row may be "
            f"added or removed by frozen prediction."
        )

    write_frozen_csv(out, dest)
    print(out[prob_cols].describe().loc[["mean", "min", "max"]].to_string())
    print("No y_true written. No p_expanding written. No metrics computed. Do not modify "
          "this file (freeze evidence belongs to the researcher).")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Agent A fit-and-predict (two stages)")
    ap.add_argument("stage", choices=["dev", "test"])
    ap.add_argument("--features", help="path to test_features.csv (stage test only)")
    ap.add_argument("--target", choices=["primary", "m15", "m30"], default="primary",
                    help="target selector: primary=-2%%, m15=-1.5%%, m30=-3%% (default: primary)")
    ap.add_argument("--output-redirect", default=None,
                    help="redirect the output destination to an explicit path "
                         "(researcher-controlled synthetic checks only; exclusive "
                         "creation still applies, real frozen paths are rejected)")
    a = ap.parse_args()
    if a.stage == "dev":
        stage_dev()
    else:
        if not a.features:
            sys.exit("stage test requires --features <path to test_features.csv>")
        try:
            stage_test(a.features, target_selector=a.target, output_redirect=a.output_redirect)
        except (FrozenInputError, FrozenConfigError, FrozenOutputExistsError) as e:
            print(f"ABORT: {e}", file=sys.stderr)
            sys.exit(2)
