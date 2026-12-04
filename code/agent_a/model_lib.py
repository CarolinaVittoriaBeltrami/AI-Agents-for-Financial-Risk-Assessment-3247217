# -*- coding: utf-8 -*-
"""
Agent A — shared modelling library.

Implements the pre-registered procedure of decisions.md D-005:
  - exact feature sets (plan.md Section 4),
  - candidate pipelines (LR / RF / GB) with fixed seeds,
  - Baseline A (fixed train frequency) and Baseline B (expanding),
  - training-only Platt calibration for tree/boosting candidates,
  - metrics (Brier, AP, ROC-AUC) and paired moving-block bootstrap.
Seed 20595 everywhere. Train/validation use only.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn import __version__ as sk_version
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

SEED = 20595
ROOT = Path(__file__).resolve().parents[2]

FEATURE_SETS = {
    "model1": ["vix_close_t"],
    "model3": [
        "vix_close_t", "vix_change_t", "vix_relative20_t",
        "sp500_return_t", "sp500_realized_vol20_t",
    ],
    "sp500_only": ["sp500_return_t", "sp500_realized_vol20_t"],
}

TARGETS = {
    "-2.0pct": "y_true",
    "-1.5pct": "y15",
    "-3.0pct": "y30",
}


def load_common_sample() -> pd.DataFrame:
    """Load the verified common sample (audit_and_build.py output)."""
    path = ROOT / "data" / "derived" / "agent_a" / "common_sample.csv"
    cs = pd.read_csv(path)
    cs["feature_date"] = pd.to_datetime(cs["feature_date"], format="%Y-%m-%d")
    cs["outcome_date"] = pd.to_datetime(cs["outcome_date"], format="%Y-%m-%d")
    cs = cs.sort_values("outcome_date").reset_index(drop=True)
    # enforce chronological uniqueness of outcome dates (verified in audit)
    assert cs["outcome_date"].is_monotonic_increasing and not cs["outcome_date"].duplicated().any()
    assert (cs["feature_date"] < cs["outcome_date"]).all()
    return cs


def split(cs: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split ALWAYS by outcome_date (plan.md Section 3)."""
    tr = cs[cs["outcome_date"] <= pd.Timestamp("2015-12-31")].copy()
    va = cs[cs["outcome_date"] > pd.Timestamp("2015-12-31")].copy()
    return tr, va


# ---------------------------------------------------------------------------
# Candidate definitions (D-005)
# ---------------------------------------------------------------------------
LR_GRID = [{"C": c} for c in (0.01, 0.1, 1, 10)]
RF_GRID = [
    {"max_depth": d, "min_samples_leaf": l}
    for d, l in ((3, 20), (3, 50), (5, 20), (5, 50), (8, 20), (None, 50))
]
GB_GRID = [
    {"n_estimators": n, "learning_rate": lr, "max_depth": d}
    for n, lr, d in ((100, 0.01, 2), (100, 0.05, 2), (300, 0.01, 2),
                     (100, 0.05, 3), (300, 0.05, 2), (200, 0.02, 3))
]

FAMILY_ORDER = {"logistic": 0, "gb": 1, "rf": 2}  # tie-break order, D-005


def _base_estimator(family: str, params: dict):
    if family == "logistic":
        return LogisticRegression(
            penalty="l2", solver="lbfgs", max_iter=5000,
            C=params["C"], random_state=SEED,
        )
    if family == "rf":
        return RandomForestClassifier(
            n_estimators=500, random_state=SEED, n_jobs=1,
            max_depth=params["max_depth"], min_samples_leaf=params["min_samples_leaf"],
        )
    if family == "gb":
        return GradientBoostingClassifier(
            random_state=SEED,
            n_estimators=params["n_estimators"],
            learning_rate=params["learning_rate"],
            max_depth=params["max_depth"],
        )
    raise ValueError(family)


def make_pipeline(family: str, params: dict, features: list[str], calibrated: bool):
    """Build an unfitted pipeline. LR is always scaled; trees keep raw features.
    calibrated=True wraps the estimator with training-only OOF Platt calibration
    (CalibratedClassifierCV, sigmoid, TimeSeriesSplit(5)) — never fitted on
    validation or test data."""
    est = _base_estimator(family, params)
    if calibrated:
        est = CalibratedClassifierCV(
            estimator=est, method="sigmoid",
            cv=TimeSeriesSplit(n_splits=5),
        )
    steps = []
    if family == "logistic":
        steps.append(("scaler", StandardScaler()))
    steps.append(("model", est))
    return Pipeline(steps)


def candidates(features_key: str) -> list[dict]:
    """Full pre-registered candidate list for one feature set."""
    feats = FEATURE_SETS[features_key]
    out = []
    for params in LR_GRID:
        out.append(dict(family="logistic", params=params, calibrated=False,
                        features=feats, tag=f"logistic_C{params['C']}"))
    for params in RF_GRID:
        cal_opts = (False, True)
        for cal in cal_opts:
            out.append(dict(family="rf", params=params, calibrated=cal,
                            features=feats,
                            tag=f"rf_d{params['max_depth']}_l{params['min_samples_leaf']}"
                                + ("_platt" if cal else "")))
    for params in GB_GRID:
        cal_opts = (False, True)
        for cal in cal_opts:
            out.append(dict(family="gb", params=params, calibrated=cal,
                            features=feats,
                            tag=f"gb_n{params['n_estimators']}_lr{params['learning_rate']}"
                                f"_d{params['max_depth']}" + ("_platt" if cal else "")))
    return out


# ---------------------------------------------------------------------------
# Baselines (plan.md Section 5)
# ---------------------------------------------------------------------------
def baseline_fixed(y_train: np.ndarray) -> float:
    """Baseline A: constant event probability from common-sample TRAIN rows only."""
    return float(np.mean(y_train))


def baseline_expanding(cs: pd.DataFrame, y_col: str) -> pd.Series:
    """Baseline B: for a forecast at feature_date t, event frequency over all
    common-sample rows with outcome_date <= t. Because rows are ordered by
    outcome_date and feature_date_i == outcome_date_{i-1} (next-session rule),
    this equals the shifted cumulative mean of y over outcome_date order.
    Update uses only outcomes already observable at t (no y at t+1 or later)."""
    y = cs[y_col].to_numpy(dtype=float)
    cum_mean = np.cumsum(y) / np.arange(1, len(y) + 1)
    p_exp = np.empty(len(y))
    p_exp[0] = np.nan          # no observable outcome before the first row
    p_exp[1:] = cum_mean[:-1]
    return pd.Series(p_exp, index=cs.index)


# ---------------------------------------------------------------------------
# Metrics and bootstrap (plan.md Sections 1 and 6)
# ---------------------------------------------------------------------------
def prob_metrics(y: np.ndarray, p: np.ndarray) -> dict:
    y = np.asarray(y)
    p = np.asarray(p, dtype=float)
    return {
        "n": int(len(y)),
        "events": int(y.sum()),
        "prevalence": float(y.mean()),
        "mean_pred": float(p.mean()),
        "brier": float(np.mean((p - y) ** 2)),
        "average_precision": float(average_precision_score(y, p)),
        "roc_auc": float(roc_auc_score(y, p)),
    }


def moving_block_bootstrap_delta_bs(
    y: np.ndarray,
    p_model: np.ndarray,
    p_benchmark: np.ndarray,
    block: int = 20,
    n_resamples: int = 2000,
    seed: int = SEED,
) -> dict:
    """95% two-sided percentile moving-block bootstrap CI for
    Delta_BS = BS(benchmark) - BS(model) (positive favours the model).
    Paired per-date squared-error differences resampled in chronological order
    with overlapping blocks of `block` sessions, `n_resamples` draws, seed 20595.
    Blocks sampled with replacement, concatenated, truncated to original length."""
    y = np.asarray(y, dtype=float)
    sq_m = (np.asarray(p_model, dtype=float) - y) ** 2
    sq_b = (np.asarray(p_benchmark, dtype=float) - y) ** 2
    d = sq_b - sq_m                       # per-date loss difference
    n = len(d)
    rng = np.random.default_rng(seed)
    n_blocks = n - block + 1              # overlapping blocks
    if n_blocks <= 0:
        return {"lower": np.nan, "upper": np.nan, "draws": 0, "failed": True}
    deltas = np.empty(n_resamples)
    for i in range(n_resamples):
        # one resample: concatenate randomly chosen overlapping blocks
        # (sampled with replacement) until length n is reached, then truncate
        pieces = []
        while sum(len(p) for p in pieces) < n:
            s2 = int(rng.integers(0, n_blocks))
            pieces.append(d[s2:s2 + block])
        res = np.concatenate(pieces)[:n]
        deltas[i] = res.mean()
    lo, hi = np.percentile(deltas, [2.5, 97.5])
    return {
        "lower": float(lo), "upper": float(hi),
        "draws": int(n_resamples), "failed": False,
        "delta_bs_point": float(d.mean()),
        "bs_model": float(sq_m.mean()),
        "bs_benchmark": float(sq_b.mean()),
        "bss": float(1.0 - sq_m.mean() / sq_b.mean()) if sq_b.mean() > 0 else np.nan,
    }


# ---------------------------------------------------------------------------
# Risk bins and alert threshold (plan.md Section 6)
# ---------------------------------------------------------------------------
def risk_cut_points(p_val: np.ndarray) -> list[float]:
    """Cut points frozen at the 20/40/60/80 percentiles of the VALIDATION
    predicted probabilities of that model (before test scoring)."""
    return [float(v) for v in np.percentile(np.asarray(p_val, dtype=float), [20, 40, 60, 80], method="linear")]


def risk_bin_table(p: np.ndarray, y: np.ndarray, cuts: list[float]) -> pd.DataFrame:
    """Five bins using frozen cut points; bins are (edges]: (-inf,c1],(c1,c2],..."""
    p = np.asarray(p, dtype=float)
    y = np.asarray(y, dtype=float)
    edges = [-np.inf] + list(cuts) + [np.inf]
    # bin i = (edges[i], edges[i+1]] ... assign via searchsorted on cuts
    bins = np.searchsorted(np.array(cuts), p, side="left")  # 0..4
    rows = []
    ties = []
    for b in range(5):
        sel = bins == b
        rows.append({
            "bin": b + 1,
            "lower_edge_open": None if b == 0 else cuts[b - 1],
            "upper_edge_closed": None if b == 4 else cuts[b],
            "n": int(sel.sum()),
            "events": int(y[sel].sum()),
            "observed_rate": float(y[sel].mean()) if sel.any() else np.nan,
            "mean_pred": float(p[sel].mean()) if sel.any() else np.nan,
        })
    tab = pd.DataFrame(rows)
    # tie report: how many validation probabilities equal a cut point exactly
    for i, c in enumerate(cuts):
        ties.append({"cut": c, "n_equal": int((p == c).sum())})
    return tab, ties


def select_alert_threshold(p_val: np.ndarray, y_val: np.ndarray) -> dict:
    """Alert threshold selected on VALIDATION only: maximize F1; ties resolved
    toward the higher threshold (higher precision)."""
    p = np.asarray(p_val, dtype=float)
    y = np.asarray(y_val, dtype=float)
    cands = np.unique(p)
    best = None
    for thr in cands:
        pred = p >= thr
        tp = float(((pred) & (y == 1)).sum())
        fp = float(((pred) & (y == 0)).sum())
        fn = float(((~pred) & (y == 1)).sum())
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0
        if best is None or f1 > best["f1"] or (f1 == best["f1"] and thr > best["threshold"]):
            best = {"threshold": float(thr), "f1": float(f1),
                    "precision": float(prec), "recall": float(rec)}
    return best


def environment_versions() -> dict:
    import sys
    import matplotlib
    return {
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scikit_learn": sk_version,
        "matplotlib": matplotlib.__version__,
        "seed": SEED,
    }
