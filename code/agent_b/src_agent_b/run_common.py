"""Shared helpers for the Agent B independent run.

Project: AI Agents for Financial Risk Assessment (20595), protocol plan.md v3.0.
Run ID: agent_b.

This module contains only deterministic, side-effect-free helpers: path
constants, restricted-input loaders, the frozen feature definitions, the
target definition, the pre-specified moving-block bootstrap and the metric
functions. No file is written here.

Chronology rules implemented here (plan.md sections 2-4):
  * feature definitions use only observations dated <= t;
  * the S&P 500 outcome is the next S&P 500 trading session;
  * splits are assigned by outcome_date, never feature_date;
  * no filling, no nearest-date alignment, no partial rolling windows.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------
# Frozen constants (plan.md)
# --------------------------------------------------------------------------

SEED = 20595
SEED_BOOTSTRAP = 20595
BLOCK_LENGTH = 20
N_BOOTSTRAP = 2000
BOOTSTRAP_CI = 0.95
EXPLORATORY_BLOCK_LENGTHS = (10, 40)

PRIMARY_THRESHOLD = -0.02
ROBUSTNESS_THRESHOLDS = (-0.015, -0.03)

# Split boundaries are inclusive and applied to outcome_date (plan.md s.3).
TRAIN_START = pd.Timestamp("2000-01-01")
TRAIN_END = pd.Timestamp("2015-12-31")
VALIDATION_START = pd.Timestamp("2016-01-01")
VALIDATION_END = pd.Timestamp("2020-12-31")
TEST_START = pd.Timestamp("2021-01-01")
TEST_END = pd.Timestamp("2025-12-31")
OUTCOME_PERIOD_START = pd.Timestamp("2000-01-01")
OUTCOME_PERIOD_END = pd.Timestamp("2025-12-31")

# Exact required feature configurations (plan.md s.4).
FEATURES_ALL = [
    "vix_close_t",
    "vix_change_t",
    "vix_relative20_t",
    "sp500_return_t",
    "sp500_realized_vol20_t",
]
FEATURES_MODEL1 = ["vix_close_t"]
FEATURES_MODEL3 = list(FEATURES_ALL)
FEATURES_SP500_ONLY = ["sp500_return_t", "sp500_realized_vol20_t"]

MODEL_ORDER = ["p_fixed", "p_expanding", "p_sp500_only", "p_model1", "p_model3"]


def project_root() -> Path:
    """Return the project root, inferred from this file's location."""
    return Path(__file__).resolve().parents[2]


def inputs_dir() -> Path:
    return project_root() / "analyst_inputs"


def derived_dir() -> Path:
    d = project_root() / "data" / "derived" / "agent_b"
    d.mkdir(parents=True, exist_ok=True)
    return d


def results_dir() -> Path:
    d = project_root() / "results" / "agent_b"
    d.mkdir(parents=True, exist_ok=True)
    return d


# --------------------------------------------------------------------------
# Restricted input loaders
# --------------------------------------------------------------------------

def load_sp500(path: Path | None = None) -> pd.DataFrame:
    """Load the restricted S&P 500 copy (2000-01-03 .. 2020-12-31).

    The source file is CSV text behind an .xls extension and carries two
    metadata rows after the header (data/README.md s.3.2). Row 2 names the
    ticker, row 3 is a repeated header stub; both are skipped, not parsed as
    observations.
    """
    path = Path(path) if path is not None else inputs_dir() / "sp500_history_to_2020.csv"
    df = pd.read_csv(path, skiprows=[1, 2])
    df = df.rename(columns={"Price": "date"})
    df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d")
    for col in ["Adj Close", "Close", "High", "Low", "Open", "Volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.sort_values("date").reset_index(drop=True)
    return df


def load_vix(path: Path | None = None) -> pd.DataFrame:
    """Load the restricted VIX copy (1990-01-02 .. 2020-12-31).

    Pre-2000 VIX observations are retained: plan.md permits them purely as
    historical inputs for VIX change and trailing-window features.
    """
    path = Path(path) if path is not None else inputs_dir() / "vix_history_to_2020.csv"
    df = pd.read_csv(path)
    df.columns = [c.strip().upper() for c in df.columns]
    df["DATE"] = pd.to_datetime(df["DATE"], format="%m/%d/%Y")
    for col in ["OPEN", "HIGH", "LOW", "CLOSE"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.rename(columns={"DATE": "date", "CLOSE": "vix_close_t"})
    df = df.sort_values("date").reset_index(drop=True)
    return df


# --------------------------------------------------------------------------
# Feature construction (exact protocol definitions)
# --------------------------------------------------------------------------

def build_features(sp: pd.DataFrame, vix: pd.DataFrame, verbose: bool = True) -> pd.DataFrame:
    """Construct the five Model 3 features, the target and outcome dates.

    All rolling windows use observed sessions only and end at t (no centred
    windows, no partial windows, no imputation).
    """
    sp = sp.copy()
    sp["sp500_return_t"] = sp["Close"] / sp["Close"].shift(1) - 1.0
    sp["sp500_realized_vol20_t"] = (
        sp["sp500_return_t"].rolling(window=20, min_periods=20).std(ddof=1)
    )
    sp["outcome_date"] = sp["date"].shift(-1)
    sp["next_close"] = sp["Close"].shift(-1)
    sp["next_day_return"] = sp["next_close"] / sp["Close"] - 1.0

    vix = vix.copy()
    vix["vix_change_t"] = vix["vix_close_t"] / vix["vix_close_t"].shift(1) - 1.0
    vix["vix_relative20_t"] = (
        vix["vix_close_t"]
        / vix["vix_close_t"].rolling(window=20, min_periods=20).mean()
        - 1.0
    )

    n_sp, n_vix = len(sp), len(vix)
    merged = sp.merge(
        vix[["date", "vix_close_t", "vix_change_t", "vix_relative20_t"]],
        on="date",
        how="left",
        validate="one_to_one",
    )
    merged = merged.rename(columns={"date": "feature_date"})
    if verbose:
        print(f"[merge] S&P sessions={n_sp}, VIX observations={n_vix}")
        print(f"[merge] rows after exact-date left merge={len(merged)} (no row added by merge)")
        missing_vix = int(merged["vix_close_t"].isna().sum())
        print(f"[merge] S&P sessions without same-date VIX close={missing_vix}")
    return merged


def add_labels(df: pd.DataFrame, threshold: float) -> pd.DataFrame:
    """Add the binary target for a given loss threshold (inclusive)."""
    out = df.copy()
    out["y_true"] = (out["next_day_return"] <= threshold).astype("Int64")
    out.loc[out["next_day_return"].isna(), "y_true"] = pd.NA
    return out


def assign_partition(outcome_date: pd.Series) -> pd.Series:
    """Assign partition by outcome_date (plan.md s.3)."""
    d = pd.to_datetime(outcome_date)
    part = pd.Series(pd.NA, index=d.index, dtype="object")
    part[(d >= TRAIN_START) & (d <= TRAIN_END)] = "train"
    part[(d >= VALIDATION_START) & (d <= VALIDATION_END)] = "validation"
    part[(d >= TEST_START) & (d <= TEST_END)] = "test"
    return part


def eligibility_mask(df: pd.DataFrame, verbose: bool = True, label: str = "") -> pd.Series:
    """Common-sample mask: observable target inside the outcome period and all
    five Model 3 features present (plan.md s.4, mandatory common sample)."""
    has_outcome = df["next_day_return"].notna() & df["outcome_date"].notna()
    in_period = (df["outcome_date"] >= OUTCOME_PERIOD_START) & (
        df["outcome_date"] <= OUTCOME_PERIOD_END
    )
    has_features = df[FEATURES_ALL].notna().all(axis=1)
    mask = has_outcome & in_period & has_features
    if verbose:
        n0 = len(df)
        n1 = int(has_outcome.sum())
        n2 = int((has_outcome & in_period).sum())
        n3 = int(mask.sum())
        print(f"[eligibility{(' ' + label) if label else ''}] rows before={n0}")
        print(f"[eligibility] with observable next-session outcome={n1} (removed {n0 - n1})")
        print(f"[eligibility] outcome within 2000-01-01..2025-12-31={n2} (removed {n1 - n2})")
        print(f"[eligibility] all five Model 3 features present={n3} (removed {n2 - n3})")
        print(f"[eligibility] eligible common-sample rows={n3}")
    return mask


def build_eligible_dataset(
    sp: pd.DataFrame,
    vix: pd.DataFrame,
    thresholds: tuple[float, ...] = (PRIMARY_THRESHOLD,),
    verbose: bool = True,
) -> dict[float, pd.DataFrame]:
    """Return one eligible, chronologically ordered frame per threshold."""
    base = build_features(sp, vix, verbose=verbose)
    mask = eligibility_mask(base, verbose=verbose)
    eligible = base.loc[mask].copy().sort_values("outcome_date").reset_index(drop=True)
    eligible["partition"] = assign_partition(eligible["outcome_date"])
    out: dict[float, pd.DataFrame] = {}
    for thr in thresholds:
        df = add_labels(eligible, thr)
        df = df[df["y_true"].notna()].copy()
        df["y_true"] = df["y_true"].astype(int)
        out[thr] = df
    return out


# --------------------------------------------------------------------------
# Benchmarks
# --------------------------------------------------------------------------

def fixed_frequency(train_y: np.ndarray) -> float:
    """Baseline A: constant training-only event frequency (plan.md s.5)."""
    return float(np.mean(train_y))


def expanding_frequency(known_outcome_dates, known_y, target_feature_dates) -> np.ndarray:
    """Baseline B: expanding-window event frequency using outcomes already
    observable at the feature date.

    For a forecast at close t the estimate uses all common-sample outcomes
    whose outcome_date <= t. This is the pre-specified ONLINE benchmark: the
    sequence of previously observed outcomes is part of the definition, not
    tuning. It is provided here as a reference implementation for the
    independent evaluator, which owns the test-period computation.

    Returns NaN when no outcome is yet observable at the feature date.
    """
    dates = np.asarray(pd.to_datetime(pd.Series(known_outcome_dates)), dtype="datetime64[ns]")
    y = np.asarray(known_y, dtype=float)
    order = np.argsort(dates, kind="mergesort")
    dates, y = dates[order], y[order]
    cum = np.cumsum(y)
    out = np.full(len(target_feature_dates), np.nan)
    for i, t in enumerate(pd.to_datetime(pd.Series(target_feature_dates))):
        t64 = np.datetime64(t, "ns")
        k = int(np.searchsorted(dates, t64, side="right"))  # outcomes with date <= t
        if k > 0:
            out[i] = cum[k - 1] / k
    return out


def validation_expanding_frequency(df_chrono: pd.DataFrame, y_col: str = "y") -> np.ndarray:
    """Expanding-frequency predictions for the fully labelled train+validation
    sample. Rows must be sorted by outcome_date and unique.

    `y_col` must carry the label of the threshold being modelled, so the
    robustness thresholds are benchmarked against their own event definition.
    """
    known_dates = df_chrono["outcome_date"].to_numpy()
    known_y = df_chrono[y_col].to_numpy()
    return expanding_frequency(known_dates, known_y, df_chrono["feature_date"].to_numpy())


# --------------------------------------------------------------------------
# Metrics and uncertainty
# --------------------------------------------------------------------------

def brier(y: np.ndarray, p: np.ndarray) -> float:
    y = np.asarray(y, dtype=float)
    p = np.asarray(p, dtype=float)
    return float(np.mean((p - y) ** 2))


def safe_auc(y, p) -> float:
    from sklearn.metrics import roc_auc_score

    y = np.asarray(y)
    if y.min() == y.max():
        return float("nan")
    return float(roc_auc_score(y, p))


def safe_ap(y, p) -> float:
    from sklearn.metrics import average_precision_score

    y = np.asarray(y)
    if y.min() == y.max():
        return float("nan")
    return float(average_precision_score(y, p))


def safe_logloss(y, p, eps: float = 1e-15) -> float:
    from sklearn.metrics import log_loss

    y = np.asarray(y, dtype=int)
    p = np.clip(np.asarray(p, dtype=float), eps, 1 - eps)
    return float(log_loss(y, p, labels=[0, 1]))


def paired_delta(y, p_model, p_bench) -> float:
    """Delta_BS = BS(benchmark) - BS(model); positive favours the model."""
    return brier(y, p_bench) - brier(y, p_model)


def moving_block_bootstrap(
    per_date_sq_diff: np.ndarray,
    block_length: int = BLOCK_LENGTH,
    n_boot: int = N_BOOTSTRAP,
    seed: int = SEED_BOOTSTRAP,
    ci: float = BOOTSTRAP_CI,
) -> dict:
    """Percentile moving-block bootstrap for the mean paired loss difference.

    Blocks overlap, are drawn with replacement, concatenated and truncated to
    the original length (plan.md s.1).
    """
    x = np.asarray(per_date_sq_diff, dtype=float)
    n = len(x)
    if n == 0:
        return {
            "block_length": block_length,
            "n_boot": n_boot,
            "seed": seed,
            "point_estimate": float("nan"),
            "ci_lower": float("nan"),
            "ci_upper": float("nan"),
            "n_valid": 0,
            "n_failed": n_boot,
        }
    rng = np.random.default_rng(seed)
    n_blocks = int(np.ceil(n / block_length))
    starts_all = np.arange(0, max(n - block_length + 1, 1))
    means = np.empty(n_boot)
    failed = 0
    for b in range(n_boot):
        try:
            starts = rng.choice(starts_all, size=n_blocks, replace=True)
            idx = (starts[:, None] + np.arange(block_length)[None, :]).ravel()[:n]
            idx = idx[idx < n]
            if len(idx) != n:
                failed += 1
                means[b] = np.nan
                continue
            means[b] = float(np.mean(x[idx]))
        except Exception:
            failed += 1
            means[b] = np.nan
    valid = means[np.isfinite(means)]
    alpha = (1.0 - ci) / 2.0
    return {
        "block_length": block_length,
        "n_boot": n_boot,
        "seed": seed,
        "point_estimate": float(np.mean(x)),
        "ci_lower": float(np.quantile(valid, alpha)) if len(valid) else float("nan"),
        "ci_upper": float(np.quantile(valid, 1 - alpha)) if len(valid) else float("nan"),
        "n_valid": int(len(valid)),
        "n_failed": int(failed),
    }


def risk_bin_cutpoints(p: np.ndarray, qs=(0.2, 0.4, 0.6, 0.8)) -> list[float]:
    """Cut points of a model's validation predicted probabilities."""
    return [float(np.quantile(np.asarray(p, dtype=float), q)) for q in qs]
