"""Agent B — Stage 1, step 3: model development, selection and freezing.

Run: uv run python src/agent_b/03_develop_models.py

Everything in this script uses training and validation information only.
No test feature file, test outcome, raw full-period price file or other
run's output is read.

Protocol mapping (plan.md v3.0)
-------------------------------
* Model 1  = {vix_close_t}                                    (s.4)
* Model 3  = five required features                           (s.4)
* S&P-only = {sp500_return_t, sp500_realized_vol20_t}         (s.4)
* Baseline A = constant training event frequency              (s.5)
* Baseline B = expanding-window event frequency               (s.5)
* Selection uses validation Brier score only; ties break on AP, then on
  model complexity. Candidate grid, calibration procedure and the
  train+validation refit are all declared before the results are inspected.

Outputs per threshold (primary in results/agent_b/, robustness in
results/agent_b/thresholds/thr_<value>/): validation predictions, metrics,
bootstrap diagnostics, risk-bin definitions, alert threshold, calibration
plot, candidate table and the fitted frozen pipelines.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.model_selection import TimeSeriesSplit  # noqa: E402
from sklearn.pipeline import Pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_common as rc  # noqa: E402
import calibration_utils as cu  # noqa: E402

COMPLEXITY = {"logistic_regression": 1, "hist_gradient_boosting": 2, "random_forest": 3}
CALIBRATION_METHODS = cu.METHODS


# --------------------------------------------------------------------------
# Candidate grid (declared before any validation score is inspected)
# --------------------------------------------------------------------------

def candidate_grid() -> list[dict]:
    grid: list[dict] = []
    for C in (0.01, 0.1, 1.0, 10.0):
        for cw in (None, "balanced"):
            grid.append(
                {
                    "family": "logistic_regression",
                    "params": {"C": C, "class_weight": cw},
                }
            )
    for max_depth in (6, None):
        for leaf in (5, 20):
            for cw in (None, "balanced_subsample"):
                grid.append(
                    {
                        "family": "random_forest",
                        "params": {
                            "max_depth": max_depth,
                            "min_samples_leaf": leaf,
                            "class_weight": cw,
                        },
                    }
                )
    for leaves in (7, 15):
        for lr in (0.05, 0.1):
            for l2 in (0.0, 1.0):
                grid.append(
                    {
                        "family": "hist_gradient_boosting",
                        "params": {
                            "max_leaf_nodes": leaves,
                            "learning_rate": lr,
                            "l2_regularization": l2,
                        },
                    }
                )
    return grid


def build_pipeline(family: str, params: dict) -> Pipeline:
    if family == "logistic_regression":
        # L2 penalty expressed through l1_ratio=0 (sklearn >= 1.8 API; the
        # 'penalty' argument is deprecated). Version is pinned in uv.lock.
        clf = LogisticRegression(
            l1_ratio=0.0,
            C=params["C"],
            class_weight=params["class_weight"],
            solver="lbfgs",
            max_iter=5000,
            random_state=rc.SEED,
        )
        return Pipeline([("scaler", StandardScaler()), ("clf", clf)])
    if family == "random_forest":
        clf = RandomForestClassifier(
            n_estimators=500,
            max_depth=params["max_depth"],
            min_samples_leaf=params["min_samples_leaf"],
            class_weight=params["class_weight"],
            max_features="sqrt",
            random_state=rc.SEED,
            n_jobs=-1,
        )
        return Pipeline([("clf", clf)])
    if family == "hist_gradient_boosting":
        clf = HistGradientBoostingClassifier(
            max_leaf_nodes=params["max_leaf_nodes"],
            learning_rate=params["learning_rate"],
            l2_regularization=params["l2_regularization"],
            max_iter=300,
            early_stopping=False,
            random_state=rc.SEED,
        )
        return Pipeline([("clf", clf)])
    raise ValueError(family)


def params_label(cand: dict) -> str:
    inner = ", ".join(f"{k}={v}" for k, v in cand["params"].items())
    return f"{cand['family']}({inner})"


# --------------------------------------------------------------------------
# Calibration: out-of-fold, chronological, training-data-only
# --------------------------------------------------------------------------

def oof_predictions(X: pd.DataFrame, y: np.ndarray, family: str, params: dict, n_splits: int = 5):
    """Expanding-window out-of-fold probabilities (earlier data only).

    Folds whose training slice contains a single class are skipped (their
    probabilities stay NaN) rather than being forced, so no fold can leak
    information or silently produce a degenerate fit.
    """
    tscv = TimeSeriesSplit(n_splits=n_splits)
    p = np.full(len(y), np.nan)
    for tr_idx, te_idx in tscv.split(X):
        if len(np.unique(y[tr_idx])) < 2:
            continue
        try:
            pipe = build_pipeline(family, params)
            pipe.fit(X.iloc[tr_idx], y[tr_idx])
            p[te_idx] = pipe.predict_proba(X.iloc[te_idx])[:, 1]
        except Exception as exc:  # pragma: no cover - defensive
            print(f"[warn] OOF fold skipped for {family}: {exc}")
    mask = np.isfinite(p)
    return p[mask], y[mask], mask


# --------------------------------------------------------------------------
# Evaluation helpers
# --------------------------------------------------------------------------

def metric_row(name: str, y: np.ndarray, p: np.ndarray, p_fixed: float, p_exp: np.ndarray) -> dict:
    return {
        "model": name,
        "n": int(len(y)),
        "events": int(np.sum(y)),
        "prevalence": round(float(np.mean(y)), 6),
        "mean_predicted": round(float(np.mean(p)), 6),
        "brier_score": round(rc.brier(y, p), 8),
        "brier_skill_vs_fixed": round(1 - rc.brier(y, p) / rc.brier(y, np.full(len(y), p_fixed)), 6),
        "brier_skill_vs_expanding": round(1 - rc.brier(y, p) / rc.brier(y, p_exp), 6),
        "delta_bs_vs_fixed": round(rc.paired_delta(y, p, np.full(len(y), p_fixed)), 8),
        "delta_bs_vs_expanding": round(rc.paired_delta(y, p, p_exp), 8),
        "average_precision": round(rc.safe_ap(y, p), 6),
        "roc_auc": round(rc.safe_auc(y, p), 6),
        "log_loss": round(rc.safe_logloss(y, p), 6),
    }


def bootstrap_comparisons(y, preds: dict, comparisons: list[tuple[str, str]], label: str) -> pd.DataFrame:
    rows = []
    for model, bench in comparisons:
        diff = (preds[bench] - y) ** 2 - (preds[model] - y) ** 2
        for block in (rc.BLOCK_LENGTH, *rc.EXPLORATORY_BLOCK_LENGTHS):
            res = rc.moving_block_bootstrap(
                diff, block_length=block, n_boot=rc.N_BOOTSTRAP, seed=rc.SEED_BOOTSTRAP
            )
            rows.append(
                {
                    "sample": label,
                    "model": model,
                    "benchmark": bench,
                    "block_length": block,
                    "is_primary_block_length": block == rc.BLOCK_LENGTH,
                    "n_obs": int(len(y)),
                    "delta_bs": round(res["point_estimate"], 8),
                    "ci_lower": round(res["ci_lower"], 8),
                    "ci_upper": round(res["ci_upper"], 8),
                    "ci_level": rc.BOOTSTRAP_CI,
                    "n_boot": res["n_boot"],
                    "n_valid_draws": res["n_valid"],
                    "n_failed_draws": res["n_failed"],
                    "seed": res["seed"],
                    "ci_lower_above_zero": bool(res["ci_lower"] > 0),
                }
            )
    return pd.DataFrame(rows)


def risk_bin_table(name: str, p: np.ndarray, y: np.ndarray, cuts: list[float], sample: str) -> pd.DataFrame:
    idx = np.searchsorted(np.asarray(cuts), p, side="right")
    rows = []
    for b in range(len(cuts) + 1):
        m = idx == b
        rows.append(
            {
                "sample": sample,
                "model": name,
                "bin": b + 1,
                "lower_bound": "" if b == 0 else round(cuts[b - 1], 8),
                "upper_bound": "" if b == len(cuts) else round(cuts[b], 8),
                "n": int(m.sum()),
                "events": int(np.sum(y[m])) if m.any() else 0,
                "mean_predicted": round(float(np.mean(p[m])), 8) if m.any() else float("nan"),
                "observed_rate": round(float(np.mean(y[m])), 8) if m.any() else float("nan"),
                "empty_bin": bool(m.sum() == 0),
            }
        )
    return pd.DataFrame(rows)


def reliability_table(name: str, p: np.ndarray, y: np.ndarray, n_bins: int = 10) -> pd.DataFrame:
    qs = np.quantile(p, np.linspace(0, 1, n_bins + 1))
    qs = np.unique(qs)
    idx = np.searchsorted(qs[1:-1], p, side="right")
    rows = []
    for b in range(len(qs) - 1):
        m = idx == b
        if not m.any():
            continue
        rows.append(
            {
                "model": name,
                "bin": b + 1,
                "n": int(m.sum()),
                "mean_predicted": round(float(np.mean(p[m])), 6),
                "observed_rate": round(float(np.mean(y[m])), 6),
            }
        )
    return pd.DataFrame(rows)


def select_alert_threshold(p: np.ndarray, y: np.ndarray) -> dict:
    """Validation-only alert threshold: maximise F1, tie-break higher recall."""
    order = np.argsort(-p)
    p_sorted, y_sorted = p[order], y[order]
    tp = np.cumsum(y_sorted)
    fp = np.cumsum(1 - y_sorted)
    recall = tp / max(int(y.sum()), 1)
    precision = tp / np.maximum(tp + fp, 1)
    f1 = 2 * precision * recall / np.maximum(precision + recall, 1e-12)
    best = np.lexsort((p_sorted, recall, f1))[-1]
    thr = float(p_sorted[best])
    selected = p >= thr
    tp_sel = int(np.sum(y[selected]))
    fp_sel = int(np.sum(1 - y[selected]))
    fn_sel = int(np.sum(y[~selected]))
    return {
        "threshold": thr,
        "validation_precision": round(tp_sel / max(tp_sel + fp_sel, 1), 6),
        "validation_recall": round(tp_sel / max(tp_sel + fn_sel, 1), 6),
        "validation_f1": round(float(f1[best]), 6),
        "validation_flagged": int(selected.sum()),
        "validation_true_positives": tp_sel,
        "selection_rule": "max validation F1, tie-break higher recall, then higher threshold",
    }


# --------------------------------------------------------------------------
# Main development routine for one threshold
# --------------------------------------------------------------------------

def develop(threshold: float, out_root: Path, dataset: pd.DataFrame) -> dict:
    is_primary = abs(threshold - rc.PRIMARY_THRESHOLD) < 1e-12
    ycol = f"y_{abs(threshold) * 100:.1f}".replace(".", "p")
    out_dir = out_root if is_primary else out_root / "thresholds" / f"thr_{abs(threshold) * 100:.1f}".replace(".", "p")
    (out_dir / "models").mkdir(parents=True, exist_ok=True)

    print("\n" + "#" * 78)
    print(f"# THRESHOLD {threshold:.3f}  (label column {ycol})")
    print("#" * 78)

    df = dataset.copy()
    df["y"] = df[ycol].astype(int)
    train = df[df["partition"] == "train"].reset_index(drop=True)
    val = df[df["partition"] == "validation"].reset_index(drop=True)
    print(f"[rows] train={len(train)} events={int(train['y'].sum())}")
    print(f"[rows] validation={len(val)} events={int(val['y'].sum())}")
    print(f"[rows] total used={len(df)} (test period not present in analyst inputs)")

    y_tr, y_va = train["y"].to_numpy(), val["y"].to_numpy()

    # Baselines -------------------------------------------------------
    p_fixed = rc.fixed_frequency(y_tr)
    p_exp_va = rc.validation_expanding_frequency(df, y_col="y")  # train+validation only
    p_exp_va = p_exp_va[df["partition"].to_numpy() == "validation"]
    print(f"[baseline A] fixed training event frequency p_fixed={p_fixed:.6f}")
    print(f"[baseline B] expanding frequency: validation rows with a defined value={int(np.isfinite(p_exp_va).sum())}")

    # Candidate search -------------------------------------------------
    cand_rows = []
    fitted_val: dict[str, dict[tuple[str, str], np.ndarray]] = {}
    models = {
        "model1": rc.FEATURES_MODEL1,
        "model3": rc.FEATURES_MODEL3,
        "sp500_only": rc.FEATURES_SP500_ONLY,
    }
    grid = candidate_grid()
    selected_core: dict[str, dict] = {}
    cand_preds: dict[str, list] = {m: [] for m in models}

    for model_name in ("model1", "model3"):
        feats = models[model_name]
        for cand in grid:
            pipe = build_pipeline(cand["family"], cand["params"])
            pipe.fit(train[feats], y_tr)
            p_va = pipe.predict_proba(val[feats])[:, 1]
            bs = rc.brier(y_va, p_va)
            cand_preds[model_name].append((cand, p_va))
            cand_rows.append(
                {
                    "threshold": threshold,
                    "model": model_name,
                    "family": cand["family"],
                    "params": json.dumps(cand["params"], sort_keys=True),
                    "validation_brier": round(bs, 8),
                    "validation_ap": round(rc.safe_ap(y_va, p_va), 6),
                    "validation_auc": round(rc.safe_auc(y_va, p_va), 6),
                    "validation_log_loss": round(rc.safe_logloss(y_va, p_va), 6),
                }
            )
        # Selection rule, fixed in advance.
        rows = [r for r in cand_rows if r["model"] == model_name]
        pairs = list(zip(cand_preds[model_name], rows))  # (cand, p_va), row
        ranked = sorted(
            pairs,
            key=lambda kv: (kv[1]["validation_brier"], -kv[1]["validation_ap"], COMPLEXITY[kv[0][0]["family"]]),
        )
        best_cand, best_row = ranked[0][0][0], ranked[0][1]
        selected_core[model_name] = {
            "family": best_cand["family"],
            "params": best_cand["params"],
            "validation_brier_before_calibration": float(rc.brier(y_va, ranked[0][0][1])),
        }
        print(f"[select] {model_name}: {params_label(best_cand)} "
              f"validation Brier={selected_core[model_name]['validation_brier_before_calibration']:.6f}")

    # Algorithm-matched S&P-only model: same family as Model 3, own config.
    fam3 = selected_core["model3"]["family"]
    sp_feats = models["sp500_only"]
    for cand in grid:
        if cand["family"] != fam3:
            continue
        pipe = build_pipeline(cand["family"], cand["params"])
        pipe.fit(train[sp_feats], y_tr)
        p_va = pipe.predict_proba(val[sp_feats])[:, 1]
        cand_preds["sp500_only"].append((cand, p_va))
        cand_rows.append(
            {
                "threshold": threshold,
                "model": "sp500_only",
                "family": cand["family"],
                "params": json.dumps(cand["params"], sort_keys=True),
                "validation_brier": round(rc.brier(y_va, p_va), 8),
                "validation_ap": round(rc.safe_ap(y_va, p_va), 6),
                "validation_auc": round(rc.safe_auc(y_va, p_va), 6),
                "validation_log_loss": round(rc.safe_logloss(y_va, p_va), 6),
            }
        )
    rows = [r for r in cand_rows if r["model"] == "sp500_only"]
    pairs = list(zip(cand_preds["sp500_only"], rows))
    ranked = sorted(
        pairs,
        key=lambda kv: (kv[1]["validation_brier"], -kv[1]["validation_ap"], COMPLEXITY[kv[0][0]["family"]]),
    )
    best_cand, best_row = ranked[0][0][0], ranked[0][1]
    selected_core["sp500_only"] = {
        "family": best_cand["family"],
        "params": best_cand["params"],
        "validation_brier_before_calibration": float(rc.brier(y_va, ranked[0][0][1])),
    }
    print(f"[select] sp500_only forced to Model 3 family '{fam3}': {params_label(best_cand)} "
          f"validation Brier={selected_core['sp500_only']['validation_brier_before_calibration']:.6f}")

    cand_df = pd.DataFrame(cand_rows)
    cand_df.to_csv(out_dir / "model_selection_candidates.csv", index=False)

    # Calibration selection (out-of-fold on training data only) ---------
    calib_rows = []
    val_preds: dict[str, np.ndarray] = {}
    for model_name, feats in models.items():
        sel = selected_core[model_name]
        p_oof, y_oof, _ = oof_predictions(train[feats], y_tr, sel["family"], sel["params"])
        # Base (uncalibrated) validation prediction from a train-only fit.
        pipe = build_pipeline(sel["family"], sel["params"])
        pipe.fit(train[feats], y_tr)
        p_va_base = pipe.predict_proba(val[feats])[:, 1]
        best = None
        for method in CALIBRATION_METHODS:
            cal_method, cal_obj = cu.fit_calibrator(method, p_oof, y_oof)
            p_va = cu.apply_calibrator(cal_method, cal_obj, p_va_base)
            bs = rc.brier(y_va, p_va)
            calib_rows.append(
                {
                    "threshold": threshold,
                    "model": model_name,
                    "calibration": method,
                    "validation_brier": round(bs, 8),
                    "validation_ap": round(rc.safe_ap(y_va, p_va), 6),
                    "oof_rows": int(len(p_oof)),
                    "oof_events": int(np.sum(y_oof)),
                }
            )
            if best is None or bs < best[1] - 1e-12:
                best = (method, bs, p_va)
        selected_core[model_name]["calibration"] = best[0]
        val_preds[model_name] = best[2]
        print(f"[calibration] {model_name}: {best[0]} (validation Brier={best[1]:.6f})")

    pd.DataFrame(calib_rows).to_csv(out_dir / "calibration_selection.csv", index=False)

    preds = {
        "p_fixed": np.full(len(val), p_fixed),
        "p_expanding": p_exp_va,
        "p_sp500_only": val_preds["sp500_only"],
        "p_model1": val_preds["model1"],
        "p_model3": val_preds["model3"],
    }

    # Metrics -----------------------------------------------------------
    metric_rows = [
        metric_row(name, y_va, preds[name], p_fixed, p_exp_va)
        for name in ["p_fixed", "p_expanding", "p_sp500_only", "p_model1", "p_model3"]
    ]
    metrics = pd.DataFrame(metric_rows)
    metrics.insert(0, "threshold", threshold)
    metrics.to_csv(out_dir / "validation_metrics.csv", index=False)
    print(metrics[["model", "brier_score", "average_precision", "roc_auc"]].to_string(index=False))

    comparisons = [
        ("p_model1", "p_fixed"),
        ("p_model1", "p_expanding"),
        ("p_model3", "p_fixed"),
        ("p_model3", "p_expanding"),
        ("p_sp500_only", "p_fixed"),
        ("p_sp500_only", "p_expanding"),
        ("p_model3", "p_sp500_only"),
    ]
    finite_exp = bool(np.isfinite(p_exp_va).all())
    if not finite_exp:
        comparisons = [c for c in comparisons if "p_expanding" not in c]
        print("[warn] expanding baseline undefined for some validation rows; excluded from diagnostics")
    boot = bootstrap_comparisons(y_va, preds, comparisons, label="validation")
    boot.to_csv(out_dir / "validation_bootstrap.csv", index=False)

    # Validation predictions file ---------------------------------------
    vp = pd.DataFrame(
        {
            "feature_date": val["feature_date"].dt.strftime("%Y-%m-%d"),
            "outcome_date": val["outcome_date"].dt.strftime("%Y-%m-%d"),
            "y_true": y_va,
            "p_fixed": preds["p_fixed"],
            "p_expanding": preds["p_expanding"],
            "p_sp500_only": preds["p_sp500_only"],
            "p_model1": preds["p_model1"],
            "p_model3": preds["p_model3"],
        }
    )
    vp.to_csv(out_dir / "validation_predictions.csv", index=False)
    print(f"[save] validation predictions rows={len(vp)} -> {out_dir / 'validation_predictions.csv'}")

    # Frozen risk bins and alert thresholds (validation-defined) --------
    risk_rows, bins_json = [], {}
    alert_json = {}
    for name in ["p_sp500_only", "p_model1", "p_model3"]:
        cuts = rc.risk_bin_cutpoints(preds[name])
        bins_json[name] = cuts
        risk_rows.append(risk_bin_table(name, preds[name], y_va, cuts, "validation"))
        alert_json[name] = select_alert_threshold(preds[name], y_va)
    pd.concat(risk_rows, ignore_index=True).to_csv(out_dir / "risk_bins_validation.csv", index=False)
    with open(out_dir / "risk_bins_frozen.json", "w", encoding="utf-8") as fh:
        json.dump(
            {
                "threshold": threshold,
                "source_sample": "validation predicted probabilities",
                "quantiles": [0.2, 0.4, 0.6, 0.8],
                "cutpoints": bins_json,
                "frozen_at": datetime.now().astimezone().isoformat(),
                "note": "Cut points are fixed before any test scoring; ties may create empty bins.",
            },
            fh,
            indent=2,
        )
    with open(out_dir / "alert_threshold_frozen.json", "w", encoding="utf-8") as fh:
        json.dump(
            {
                "threshold": threshold,
                "selected_on": "validation",
                "models": alert_json,
                "frozen_at": datetime.now().astimezone().isoformat(),
                "note": "Diagnostic only; not used to change the pre-specified decision rule.",
            },
            fh,
            indent=2,
        )

    # Reliability table and calibration plot ---------------------------
    rel = pd.concat(
        [reliability_table(n, preds[n], y_va) for n in ["p_sp500_only", "p_model1", "p_model3"]],
        ignore_index=True,
    )
    rel.to_csv(out_dir / "validation_reliability.csv", index=False)

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.plot([0, 1], [0, 1], linestyle="--", color="grey", label="perfect calibration")
    for name, label in [("p_sp500_only", "S&P-only"), ("p_model1", "Model 1"), ("p_model3", "Model 3")]:
        sub = rel[rel["model"] == name]
        ax.plot(sub["mean_predicted"], sub["observed_rate"], marker="o", label=label)
    ax.set_xlabel("mean predicted probability (validation quantile bins)")
    ax.set_ylabel("observed event rate")
    ax.set_title(f"Validation reliability — threshold {threshold:.1%}")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "calibration_validation.png", dpi=150)
    plt.close(fig)

    # Final frozen artefacts: train+validation refit, recalibrated with
    # out-of-fold predictions generated over train+validation only. -----
    full = df.reset_index(drop=True)
    y_full = full["y"].to_numpy()
    artifacts = {}
    for model_name, feats in models.items():
        sel = selected_core[model_name]
        pipe = build_pipeline(sel["family"], sel["params"])
        pipe.fit(full[feats], y_full)
        if sel["calibration"] == "none":
            cal_method, cal = "none", None
        else:
            p_oof_full, y_oof_full, _ = oof_predictions(full[feats], y_full, sel["family"], sel["params"])
            cal_method, cal = cu.fit_calibrator(sel["calibration"], p_oof_full, y_oof_full)
        artifacts[model_name] = {
            "model_name": model_name,
            "threshold": threshold,
            "features": feats,
            "family": sel["family"],
            "params": sel["params"],
            "calibration": cal_method,
            "base_pipeline": pipe,
            "calibrator": cal,
            "fit_partitions": ["train", "validation"],
            "fit_rows": int(len(full)),
            "fit_events": int(y_full.sum()),
            "validation_brier": float(rc.brier(y_va, preds[f"p_{model_name}"])),
            "seed": rc.SEED,
            "frozen_at": datetime.now().astimezone().isoformat(),
        }
        joblib.dump(artifacts[model_name], out_dir / "models" / f"{model_name}.joblib")

    config = {
        "run_id": "agent_b",
        "threshold": threshold,
        "is_primary": is_primary,
        "label_column": ycol,
        "p_fixed": p_fixed,
        "p_fixed_source": "common-sample training event frequency (2000-2015 outcome dates)",
        "features": models,
        "selected": {
            k: {
                "family": v["family"],
                "params": v["params"],
                "calibration": v["calibration"],
            }
            for k, v in selected_core.items()
        },
        "refit": "base pipeline refit on train+validation with frozen hyperparameters; "
                 "calibrator refit on expanding out-of-fold predictions over train+validation",
        "risk_bins_file": "risk_bins_frozen.json",
        "alert_threshold_file": "alert_threshold_frozen.json",
        "seed": rc.SEED,
        "sklearn_version": __import__("sklearn").__version__,
        "pandas_version": pd.__version__,
        "numpy_version": np.__version__,
        "created_at": datetime.now().astimezone().isoformat(),
    }
    with open(out_dir / "pipeline_config.json", "w", encoding="utf-8") as fh:
        json.dump(config, fh, indent=2)

    return {
        "threshold": threshold,
        "out_dir": str(out_dir),
        "selected": config["selected"],
        "p_fixed": p_fixed,
        "validation_rows": int(len(val)),
        "validation_events": int(y_va.sum()),
    }


def main() -> None:
    res = rc.results_dir()
    dataset = pd.read_csv(rc.derived_dir() / "modelling_dataset.csv")
    dataset["feature_date"] = pd.to_datetime(dataset["feature_date"], format="%Y-%m-%d")
    dataset["outcome_date"] = pd.to_datetime(dataset["outcome_date"], format="%Y-%m-%d")
    if dataset["partition"].isin(["test"]).any():
        raise SystemExit("STOP: test rows present in the analyst dataset.")

    runs = []
    for thr in (rc.PRIMARY_THRESHOLD, *rc.ROBUSTNESS_THRESHOLDS):
        runs.append(develop(thr, res, dataset))

    summary = pd.DataFrame(
        [
            {
                "threshold": r["threshold"],
                "output_dir": r["out_dir"],
                "validation_rows": r["validation_rows"],
                "validation_events": r["validation_events"],
                "p_fixed": round(r["p_fixed"], 8),
                "model1": json.dumps(r["selected"]["model1"], sort_keys=True),
                "model3": json.dumps(r["selected"]["model3"], sort_keys=True),
                "sp500_only": json.dumps(r["selected"]["sp500_only"], sort_keys=True),
            }
            for r in runs
        ]
    )
    summary.to_csv(res / "development_summary.csv", index=False)
    print("\n" + "=" * 78)
    print(summary[["threshold", "validation_rows", "validation_events", "p_fixed"]].to_string(index=False))
    print("Stage 1 development complete. Frozen pipelines saved per threshold.")


if __name__ == "__main__":
    main()
