# -*- coding: utf-8 -*-
"""
Agent A — Stage 1 development: model selection, validation diagnostics,
artifact saving for one target threshold.

Implements exactly the pre-registered procedure in results/agent_a/decisions.md
(D-005, D-006). Uses ONLY the common-sample training (2000-2015) and validation
(2016-2020) partitions. No test data exists in this workspace.

Usage:
    python develop_models.py            # primary -2% target (results at root)
    python develop_models.py -1.5pct    # robustness target
    python develop_models.py -3.0pct    # robustness target
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model_lib as ml

RES = ml.ROOT / "results" / "agent_a"


def out_dirs(target_key: str) -> tuple[Path, Path]:
    if target_key == "-2.0pct":
        base = RES
    else:
        base = RES / "robustness" / f"threshold_{target_key.replace('.', '_')}"
    base.mkdir(parents=True, exist_ok=True)
    fig = base / "figures"
    fig.mkdir(exist_ok=True)
    art = RES / "artifacts" / f"threshold_{target_key.replace('.', '_')}"
    art.mkdir(parents=True, exist_ok=True)
    return base, art


def run(target_key: str = "-2.0pct") -> dict:
    t0 = time.time()
    base, art = out_dirs(target_key)
    ycol = ml.TARGETS[target_key]
    thr_label = {"-2.0pct": "-2%", "-1.5pct": "-1.5%", "-3.0pct": "-3%"}[target_key]

    cs = ml.load_common_sample()
    tr, va = ml.split(cs)
    assert set(tr["partition"]) == {"train"} and set(va["partition"]) == {"validation"}, \
        "partition labels must agree with the frozen outcome_date split"

    feats_all = ml.FEATURE_SETS
    X_tr = {k: tr[f] for k, f in feats_all.items()}
    X_va = {k: va[f] for k, f in feats_all.items()}
    y_tr = tr[ycol].to_numpy(dtype=int)
    y_va = va[ycol].to_numpy(dtype=int)
    n_tr, n_va = len(tr), len(va)
    print(f"[{target_key}] train rows {n_tr} (events {int(y_tr.sum())}), "
          f"validation rows {n_va} (events {int(y_va.sum())})")

    # ------------------------------------------------------------------
    # Baselines
    # ------------------------------------------------------------------
    p_fixed = ml.baseline_fixed(y_tr)
    p_exp_all = ml.baseline_expanding(cs, ycol)
    p_exp_va = p_exp_all.loc[va.index].to_numpy()
    print(f"[{target_key}] Baseline A (fixed train frequency): {p_fixed:.6f}")

    # ------------------------------------------------------------------
    # Candidate selection (train/validation only) — D-005
    # ------------------------------------------------------------------
    rows = []
    fitted = {}
    for key in ("model1", "model3", "sp500_only"):
        for cand in ml.candidates(key):
            pipe = ml.make_pipeline(cand["family"], cand["params"], cand["features"],
                                    cand["calibrated"])
            t1 = time.time()
            pipe.fit(X_tr[key], y_tr)
            p = pipe.predict_proba(X_va[key])[:, 1]
            fit_s = time.time() - t1
            m = ml.prob_metrics(y_va, p)
            p_in = pipe.predict_proba(X_tr[key])[:, 1]
            rows.append({
                "feature_set": key, "family": cand["family"],
                "calibrated": cand["calibrated"], "params": json.dumps(cand["params"]),
                "tag": cand["tag"],
                "val_brier": m["brier"], "val_average_precision": m["average_precision"],
                "val_roc_auc": m["roc_auc"], "train_brier_insample": float(np.mean((p_in - y_tr) ** 2)),
                "fit_seconds": round(fit_s, 2),
            })
            fitted[(key, cand["tag"])] = (pipe, p)
    sel = pd.DataFrame(rows)
    sel = sel.sort_values(["val_brier", "family", "tag"], key=lambda s: s.map(ml.FAMILY_ORDER) if s.name == "family" else s)
    sel.to_csv(base / "selection_table.csv", index=False)
    print(f"[{target_key}] candidate fits: {len(sel)} — saved selection_table.csv")

    def pick(feature_set: str, family: str | None = None):
        d = sel[sel["feature_set"] == feature_set]
        if family is not None:
            d = d[d["family"] == family]
        assert len(d) > 0
        best = d.iloc[0]
        tag = best["tag"]
        pipe, p = fitted[(feature_set, tag)]
        return {
            "feature_set": feature_set, "family": best["family"],
            "calibrated": bool(best["calibrated"]),
            "params": json.loads(best["params"]), "tag": tag,
            "pipeline": pipe, "p_val": np.asarray(p, dtype=float),
            "val_brier": float(best["val_brier"]),
        }

    best_m1 = pick("model1")
    best_m3 = pick("model3")
    # S&P-only: algorithm-matched to Model 3 (same family; same grid/budget;
    # calibration variant chosen by validation Brier within that family)
    best_sp = pick("sp500_only", family=best_m3["family"])
    print(f"[{target_key}] selected model1 : {best_m1['tag']} (val Brier {best_m1['val_brier']:.6f})")
    print(f"[{target_key}] selected model3 : {best_m3['tag']} (val Brier {best_m3['val_brier']:.6f})")
    print(f"[{target_key}] selected sp_only: {best_sp['tag']} (val Brier {best_sp['val_brier']:.6f}) "
          f"[family matched to model3: {best_m3['family']}]")

    # common logistic-regression control (extra analysis, D-005)
    controls = {}
    for key in ("model1", "model3"):
        c = ml.make_pipeline("logistic", {"C": 1.0}, feats_all[key], False)
        c.fit(X_tr[key], y_tr)
        controls[key] = c.predict_proba(X_va[key])[:, 1]

    # ------------------------------------------------------------------
    # Validation predictions CSV (D-006a)
    # ------------------------------------------------------------------
    vpred = pd.DataFrame({
        "feature_date": va["feature_date"].dt.strftime("%Y-%m-%d").to_numpy(),
        "outcome_date": va["outcome_date"].dt.strftime("%Y-%m-%d").to_numpy(),
        "y_true": y_va,
        "p_fixed": p_fixed,
        "p_expanding": p_exp_va,
        "p_sp500_only": best_sp["p_val"],
        "p_model1": best_m1["p_val"],
        "p_model3": best_m3["p_val"],
        "p_model1_logistic_control_extra": controls["model1"],
        "p_model3_logistic_control_extra": controls["model3"],
    })
    assert not vpred["outcome_date"].duplicated().any()
    assert vpred["outcome_date"].is_monotonic_increasing
    assert (vpred["feature_date"] < vpred["outcome_date"]).all()
    prob_cols = [c for c in vpred.columns if c.startswith("p_")]
    assert vpred[prob_cols].isna().sum().sum() == 0
    assert ((vpred[prob_cols] >= 0) & (vpred[prob_cols] <= 1)).all().all()
    vpred.to_csv(base / "validation_predictions.csv", index=False)
    print(f"[{target_key}] saved validation_predictions.csv ({len(vpred)} rows)")

    # ------------------------------------------------------------------
    # Metrics (D-006b)
    # ------------------------------------------------------------------
    mrows = []
    series = {
        "baseline_fixed": np.full(n_va, p_fixed),
        "baseline_expanding": p_exp_va,
        "sp500_only": best_sp["p_val"],
        "model1": best_m1["p_val"],
        "model3": best_m3["p_val"],
        "model1_logistic_control_extra": controls["model1"],
        "model3_logistic_control_extra": controls["model3"],
    }
    for name, p in series.items():
        m = ml.prob_metrics(y_va, p)
        mrows.append({"model": name, **m})
    for name, p in series.items():
        for bench in ("baseline_fixed", "baseline_expanding"):
            if name == bench:
                continue
            bs_m = float(np.mean((p - y_va) ** 2))
            bs_b = float(np.mean((series[bench] - y_va) ** 2))
            mrows.append({
                "model": name, "comparison": f"delta_bs_vs_{bench}",
                "delta_bs": bs_b - bs_m,
                "bss": 1.0 - bs_m / bs_b if bs_b > 0 else np.nan,
            })
    vmet = pd.DataFrame(mrows)
    vmet.to_csv(base / "validation_metrics.csv", index=False)
    print(f"[{target_key}] saved validation_metrics.csv")

    # ------------------------------------------------------------------
    # Validation moving-block bootstrap diagnostics (D-006f; NOT confirmatory)
    # ------------------------------------------------------------------
    brows = []
    for name in ("model1", "model3", "sp500_only"):
        for bench in ("baseline_fixed", "baseline_expanding"):
            for block in (20, 10, 40):
                r = ml.moving_block_bootstrap_delta_bs(
                    y_va, series[name], series[bench], block=block)
                brows.append({
                    "model": name, "benchmark": bench,
                    "block": block, "n_resamples": 2000, "seed": ml.SEED,
                    "delta_bs_point": r["delta_bs_point"],
                    "ci_lower": r["lower"], "ci_upper": r["upper"],
                    "bss": r["bss"], "usable_draws": r["draws"],
                    "label": "PRIMARY (diagnostic on validation)" if block == 20 else "EXPLORATORY block sensitivity",
                })
        if name != "sp500_only":
            continue
        for block in (20,):
            r = ml.moving_block_bootstrap_delta_bs(
                y_va, series["model3"], series["sp500_only"], block=block)
            brows.append({
                "model": "model3", "benchmark": "sp500_only",
                "block": block, "n_resamples": 2000, "seed": ml.SEED,
                "delta_bs_point": r["delta_bs_point"],
                "ci_lower": r["lower"], "ci_upper": r["upper"],
                "bss": r["bss"], "usable_draws": r["draws"],
                "label": "PRIMARY (diagnostic on validation)",
            })
    bdf = pd.DataFrame(brows)
    bdf.to_csv(base / "validation_bootstrap.csv", index=False)
    print(f"[{target_key}] saved validation_bootstrap.csv")

    # ------------------------------------------------------------------
    # Risk bins — cut points frozen from VALIDATION predictions (D-006c)
    # ------------------------------------------------------------------
    cuts, ties_all = {}, []
    for name in ("model1", "model3", "sp500_only"):
        c = ml.risk_cut_points(series[name])
        cuts[name] = c
        tab, ties = ml.risk_bin_table(series[name], y_va, c)
        tab.insert(0, "model", name)
        tab.to_csv(base / f"risk_bins_{name}.csv", index=False)
        for t in ties:
            t["model"] = name
        ties_all.extend(ties)
        empty = tab.loc[tab["n"] == 0, "bin"].tolist()
        print(f"[{target_key}] {name}: frozen cut points {['%.6g' % v for v in c]} "
              f"(ties at cuts: {[t['n_equal'] for t in ties]}; empty bins: {empty or 'none'})")
    pd.DataFrame(ties_all).to_csv(base / "risk_bin_ties.csv", index=False)

    # ------------------------------------------------------------------
    # Alert thresholds — selected on VALIDATION only (D-006e)
    # ------------------------------------------------------------------
    alerts = {}
    for name in ("model1", "model3", "sp500_only"):
        a = ml.select_alert_threshold(series[name], y_va)
        alerts[name] = a
        print(f"[{target_key}] {name}: validation alert threshold {a['threshold']:.6f} "
              f"(precision {a['precision']:.3f}, recall {a['recall']:.3f}, F1 {a['f1']:.3f})")

    # ------------------------------------------------------------------
    # Reliability diagrams (D-006d)
    # ------------------------------------------------------------------
    for name, p in series.items():
        fig, ax = plt.subplots(figsize=(4.6, 4.2))
        ys = None
        if np.std(p) < 1e-12:
            ax.scatter([p.mean()], [y_va.mean()], s=45, color="tab:red", zorder=3)
        else:
            qs = np.quantile(p, np.linspace(0, 1, 11))
            qs[0], qs[-1] = -np.inf, np.inf
            b = np.digitize(p, qs[1:-1], right=True)
            xs, ys, ns = [], [], []
            for bb in range(10):
                s = b == bb
                if s.any():
                    xs.append(p[s].mean()); ys.append(y_va[s].mean()); ns.append(int(s.sum()))
            ax.scatter(xs, ys, s=28, zorder=3)
            for x, y_, n in zip(xs, ys, ns):
                ax.annotate(str(n), (x, y_), textcoords="offset points",
                            xytext=(4, -6), fontsize=7, color="dimgray")
            ax.plot([0, 1], [0, 1], "k--", lw=0.8, alpha=0.6)
        ymax_data = max(float(np.max(ys)), float(y_va.mean())) if ys else float(y_va.mean())
        ax.set_xlim(0, max(0.02, float(np.max(p)) * 1.05))
        ax.set_ylim(0, max(0.02, ymax_data * 1.15))
        ax.set_xlabel("mean predicted probability (bin)")
        ax.set_ylabel("observed event rate (bin)")
        ax.set_title(f"Reliability — {name} ({thr_label} target), validation 2016–2020")
        fig.tight_layout()
        fig.savefig(base / "figures" / f"reliability_{target_key}_{name}.png", dpi=150)
        plt.close(fig)
    print(f"[{target_key}] saved reliability diagrams")

    # ------------------------------------------------------------------
    # Save frozen-ready artifacts (pipelines + configuration)
    # ------------------------------------------------------------------
    config = {
        "run_id": "agent_a",
        "protocol": "plan.md v3.0",
        "target_threshold_decimal": {"-2.0pct": -0.02, "-1.5pct": -0.015, "-3.0pct": -0.03}[target_key],
        "target_column": ycol,
        "seed": ml.SEED,
        "split_rule": "by outcome_date: train <= 2015-12-31, validation 2016-2020",
        "final_refit_on_train_plus_validation": False,
        "baseline_fixed_definition": "mean(y) over common-sample TRAIN rows only",
        "baseline_expanding_definition": "event frequency over common-sample rows with outcome_date <= feature_date t; test values computed by the independent evaluator",
        "p_fixed_train_frequency": p_fixed,
        "models": {},
        "risk_bin_cut_points_validation_percentiles_20_40_60_80": cuts,
        "alert_thresholds_validation_selected": alerts,
        "environment": ml.environment_versions(),
        "generated_by": "src/agent_a/develop_models.py",
    }
    for name, best in (("model1", best_m1), ("model3", best_m3), ("sp500_only", best_sp)):
        config["models"][name] = {
            "family": best["family"], "params": best["params"],
            "platt_calibrated_on_training_oof": best["calibrated"],
            "features": feats_all[best["feature_set"]],
            "candidate_tag": best["tag"],
            "validation_brier": best["val_brier"],
        }
        joblib.dump(best["pipeline"], art / f"{name}.joblib")
    (art / "selected_config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
    if target_key == "-2.0pct":
        (base / "selected_config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
    print(f"[{target_key}] saved pipelines + selected_config.json -> {art}")
    print(f"[{target_key}] done in {time.time() - t0:.1f} s")
    return config


if __name__ == "__main__":
    key = sys.argv[1] if len(sys.argv) > 1 else "-2.0pct"
    assert key in ml.TARGETS, f"unknown target key {key}"
    run(key)
