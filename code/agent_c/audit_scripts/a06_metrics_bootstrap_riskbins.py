"""a06_metrics_bootstrap_riskbins.py — Agent C check a06 (C5).

For each run and loss threshold (-2%, -1.5%, -3%) this script, using ONLY the
supplied evaluator prediction files and the Agent C independent reconstruction
(a03):

1. Validates the prediction contract (columns, 1,255 unique chronological
   outcome dates, feature_date < outcome_date, y in {0,1}, probabilities in
   [0,1], no nulls).
2. Verifies y_true against the independent reconstruction from data/raw.
3. Recomputes Baseline A (fixed training frequency) and Baseline B (expanding
   event frequency over common-sample outcomes with outcome_date <= feature
   date) and compares with the p_fixed / p_expanding columns.
4. Recomputes Brier scores, Delta_BS, BSS, AP, ROC-AUC, prevalence and mean
   predicted probability; compares with metrics.csv (exact tolerances).
5. Recomputes the ACTUAL paired moving-block bootstrap comparisons (block
   length 20, 2,000 resamples, seed 20595, overlapping blocks sampled with
   replacement, concatenated and truncated) for all recorded comparisons and
   compares the decision rule with confirmatory_tests.csv. CI endpoints depend
   on the RNG stream; equality of the pass flags and endpoint proximity are
   reported separately.
6. Recomputes risk-bin assignments from the validation-frozen cut points under
   both tie rules (right-on-ties and left-on-ties) and compares with the
   evaluator/corrected risk-bin tables.

Standard library only. Seed 20595.
"""
import csv
import json
import math
import os
import random

# Curated-layout path adaptation (2026-12-05): the historical absolute audit
# workspace path (originally 'C:\\Users\\carol\\vix-agent-c') is now resolved from the VIX_AUDIT_ROOT
# environment variable, defaulting to this repository's root. Only path
# resolution changed; no check logic was modified. Executing these scripts
# requires the archived historical C workspace layout documented in
# results/audit/audit_run_manifest.md; see code/README.md.
ROOT = os.environ.get("VIX_AUDIT_ROOT") or os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
AUD = os.path.join(ROOT, "results", "audit", "C_authorized_20261122_172107")
OUT = os.path.join(AUD, "outputs")
VR = os.path.join(ROOT, "inputs", "verification", "results", "verification")
SEED = 20595
BLOCK = 20
NRES = 2000
TOL = 1e-9
COLUMNS = ["feature_date", "outcome_date", "y_true", "p_fixed", "p_expanding",
           "p_sp500_only", "p_model1", "p_model3"]
MODELS = ["p_sp500_only", "p_model1", "p_model3"]
BENCHES = ["p_fixed", "p_expanding"]


def load_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def percentile_linear(sorted_vals, q):
    # numpy 'linear' equivalent on an already-sorted list
    n = len(sorted_vals)
    k = (n - 1) * q
    f = math.floor(k)
    c = min(f + 1, n - 1)
    d = k - f
    return sorted_vals[f] * (1 - d) + sorted_vals[c] * d if d else sorted_vals[f]


def moving_block_ci(diffs, block=BLOCK, nres=NRES, seed=SEED):
    n = len(diffs)
    nb = n - block + 1
    bsum = [sum(diffs[s:s + block]) for s in range(nb)]
    tail_len = (n + block - 1) // block * block - n  # == 5 for n=1255, block=20
    nblocks = (n + block - 1) // block
    # suffix sums of each block for the truncated tail
    suffix = []
    for s in range(nb):
        seg = diffs[s:s + block]
        suffix.append(sum(seg[-tail_len:]) if tail_len else 0.0)
    rng = random.Random(seed)
    means = []
    target = nblocks * block
    for _ in range(nres):
        idx = [rng.randrange(nb) for _ in range(nblocks)]
        total = sum(bsum[i] for i in idx)
        if tail_len:
            total -= suffix[idx[-1]]
        means.append(total / n)
    means.sort()
    lo = percentile_linear(means, 0.025)
    hi = percentile_linear(means, 0.975)
    return lo, hi, nres


def brier_ap_auc(y, p):
    n = len(y)
    bs = sum((p[i] - y[i]) ** 2 for i in range(n)) / n
    # AP (sklearn-style, ties grouped)
    order = sorted(range(n), key=lambda i: (-p[i], i))
    pos = sum(y)
    ap = 0.0
    tp = fp = 0
    prev_rec = 0.0
    i = 0
    while i < n:
        j = i
        pv = p[order[i]]
        while j < n and p[order[j]] == pv:
            if y[order[j]] == 1:
                tp += 1
            else:
                fp += 1
            j += 1
        prec = tp / (tp + fp)
        rec = tp / pos
        ap += prec * (rec - prev_rec)
        prev_rec = rec
        i = j
    # ROC-AUC (average ranks for ties)
    rank = [0.0] * n
    idx = sorted(range(n), key=lambda i: p[i])
    i = 0
    while i < n:
        j = i
        while j < n and p[idx[j]] == p[idx[i]]:
            j += 1
        avg = (i + 1 + j) / 2.0
        for k in range(i, j):
            rank[idx[k]] = avg
        i = j
    rp = sum(rank[i] for i in range(n) if y[i] == 1)
    npos = sum(y)
    nneg = n - npos
    auc = (rp - npos * (npos + 1) / 2.0) / (npos * nneg)
    return bs, ap, auc


def assign_bins(cuts, p, side):
    # side='right': bin = searchsorted(cuts,p,'right')+1 ; 'left' analog
    import bisect
    b = bisect.bisect_right(cuts, p) if side == "right" else bisect.bisect_left(cuts, p)
    return b + 1


def close(a, b, tol=TOL):
    return a is not None and b is not None and abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def main():
    recon = load_csv(os.path.join(OUT, "a03_reconstructed_common_sample.csv"))
    rec_by_out = {r["outcome_date"]: r for r in recon}
    rec_sorted = sorted(recon, key=lambda r: r["outcome_date"])
    # expanding frequency per feature date: mean y over rows with outcome_date <= feature_date t
    cum_n = cum_e = 0
    expanding = {}
    ptr = 0
    dates_sorted = sorted(rec_by_out.keys())
    feat_dates_sorted = sorted({r["feature_date"] for r in recon})
    for fd in feat_dates_sorted:
        while ptr < len(rec_sorted) and rec_sorted[ptr]["outcome_date"] <= fd:
            cum_e += int(rec_sorted[ptr]["y_true"])
            cum_n += 1
            ptr += 1
        expanding[fd] = cum_e / cum_n if cum_n else None

    train_rows = [r for r in recon if r["partition"] == "train"]
    p_fixed_const = sum(int(r["y_true"]) for r in train_rows) / len(train_rows)

    datasets = []
    wf = os.path.join(ROOT, "inputs", "workflow", "results", "workflow")
    datasets.append({"run": "workflow", "thr": "20",
                     "pred": os.path.join(wf, "predictions.csv"),
                     "metrics": os.path.join(wf, "metrics.csv"),
                     "conf": os.path.join(wf, "confirmatory_tests.csv"),
                     "riskbins_eval": [os.path.join(wf, "risk_bins.csv")],
                     "cut_source": ("workflow_risk_bins_frozen.csv", os.path.join(wf, "risk_bins_frozen.csv")),
                     "rule": "right"})
    for sub, thr in [("robustness_m15", "15"), ("robustness_m30", "30")]:
        datasets.append({"run": "workflow", "thr": thr,
                         "pred": os.path.join(wf, sub, "predictions.csv"),
                         "metrics": os.path.join(wf, sub, "metrics.csv"),
                         "conf": os.path.join(wf, sub, "confirmatory_tests.csv"),
                         "riskbins_eval": [os.path.join(wf, sub, "risk_bins.csv")],
                         "cut_source": ("workflow_risk_bins_frozen.csv", os.path.join(wf, "risk_bins_frozen.csv")),
                         "rule": "right"})
    a_eval = os.path.join(VR, "agent_a_evaluation_20261117_182907")
    a_cor = os.path.join(VR, "agent_a_diagnostic_correction_20261117_184237")
    a_art = {"20": "threshold_-2_0pct", "15": "threshold_-1_5pct", "30": "threshold_-3_0pct"}
    a_sub = {"20": "primary", "15": "robustness_m15", "30": "robustness_m30"}
    for thr in ("20", "15", "30"):
        datasets.append({"run": "agent_a", "thr": thr,
                         "pred": os.path.join(a_eval, a_sub[thr], "predictions.csv"),
                         "metrics": os.path.join(a_eval, a_sub[thr], "metrics.csv"),
                         "conf": os.path.join(a_eval, a_sub[thr], "confirmatory_tests.csv"),
                         "riskbins_eval": [os.path.join(a_eval, a_sub[thr], "risk_bins.csv")],
                         "riskbins_corrected": [os.path.join(a_cor, a_sub[thr], "corrected_risk_bins_models.csv"),
                                                os.path.join(a_cor, a_sub[thr], "corrected_risk_bins_baselines.csv")],
                         "cut_source": ("agent_a selected_config.json",
                                        os.path.join(ROOT, "inputs", "agent_a", "results", "agent_a",
                                                     "artifacts", a_art[thr], "selected_config.json")),
                         "rule": "left"})
    b_eval = os.path.join(VR, "agent_b_evaluation_20261119_194851_241")
    b_sub = {"20": "primary", "15": "thr_1p5", "30": "thr_3p0"}
    b_cut = {"20": os.path.join(ROOT, "inputs", "agent_b", "results", "agent_b", "risk_bins_frozen.json"),
             "15": os.path.join(ROOT, "inputs", "agent_b", "results", "agent_b", "thresholds", "thr_1p5", "risk_bins_frozen.json"),
             "30": os.path.join(ROOT, "inputs", "agent_b", "results", "agent_b", "thresholds", "thr_3p0", "risk_bins_frozen.json")}
    for thr in ("20", "15", "30"):
        datasets.append({"run": "agent_b", "thr": thr,
                         "pred": os.path.join(b_eval, b_sub[thr], "predictions.csv"),
                         "metrics": os.path.join(b_eval, b_sub[thr], "metrics.csv"),
                         "conf": os.path.join(b_eval, b_sub[thr], "confirmatory_tests.csv"),
                         "riskbins_eval": [os.path.join(b_eval, b_sub[thr], "risk_bins.csv")],
                         "cut_source": ("agent_b risk_bins_frozen.json", b_cut[thr]),
                         "rule": None})  # determine empirically

    all_results = []
    for ds in datasets:
        res = {"run": ds["run"], "thr": ds["thr"]}
        preds = load_csv(ds["pred"])
        # 1 contract
        contract = {}
        contract["columns_ok"] = list(preds[0].keys()) == COLUMNS
        n = len(preds)
        contract["n_rows"] = n
        outs = [r["outcome_date"] for r in preds]
        fds = [r["feature_date"] for r in preds]
        contract["unique_chronological"] = outs == sorted(outs) and len(set(outs)) == n
        contract["feature_before_outcome"] = all(f < o for f, o in zip(fds, outs))
        contract["y_binary_no_nulls"] = all(r["y_true"] in ("0", "1") for r in preds)
        prob_cols = COLUMNS[3:]
        contract["probs_finite_01"] = all(
            r[c] not in ("", None) and 0.0 <= float(r[c]) <= 1.0 for r in preds for c in prob_cols)
        res["contract"] = contract
        thr_dec = {"20": -0.02, "15": -0.015, "30": -0.03}[ds["thr"]]
        # per-threshold labels from the independent reconstruction
        y_thr = {r["outcome_date"]: 1 if float(r["r_next"]) <= thr_dec else 0 for r in recon}
        train_y = [y_thr[r["outcome_date"]] for r in train_rows]
        p_fixed_const = sum(train_y) / len(train_y)
        cum_n = cum_e = 0
        expanding = {}
        ptr = 0
        for fd in feat_dates_sorted:
            while ptr < len(rec_sorted) and rec_sorted[ptr]["outcome_date"] <= fd:
                cum_e += y_thr[rec_sorted[ptr]["outcome_date"]]
                cum_n += 1
                ptr += 1
            expanding[fd] = cum_e / cum_n if cum_n else None
        # 2 y_true vs reconstruction
        y_mm = sum(1 for r in preds
                   if r["outcome_date"] in y_thr and y_thr[r["outcome_date"]] != int(r["y_true"]))
        unmatched = sum(1 for r in preds if r["outcome_date"] not in y_thr)
        res["y_true_check"] = {"mismatches": y_mm, "unmatched_dates": unmatched}
        y = [int(r["y_true"]) for r in preds]
        fd_list = fds
        # 3 baselines
        pf_dev = max(abs(float(r["p_fixed"]) - p_fixed_const) for r in preds)
        pe_dev = max(abs(float(r["p_expanding"]) - expanding[fd]) for r, fd in zip(preds, fd_list))
        res["baselines"] = {
            "p_fixed_constant_value": p_fixed_const,
            "p_fixed_max_abs_dev": pf_dev,
            "p_expanding_max_abs_dev": pe_dev,
        }
        # 4/5 metrics + bootstrap
        cols = {c: [float(r[c]) for r in preds] for c in prob_cols}
        metrics = {}
        for m in ["p_fixed", "p_expanding"] + MODELS:
            bs, ap, auc = brier_ap_auc(y, cols[m])
            metrics[m] = {"brier": bs, "ap": ap, "auc": auc,
                          "mean_p": sum(cols[m]) / n}
        res["metrics_recomputed"] = metrics
        # compare metrics.csv
        mrows = {r["model"]: r for r in load_csv(ds["metrics"])}
        mcmp = {}
        for m, r in mrows.items():
            key = m if m in metrics else None
            if key is None:
                mcmp[m] = "MODEL_NAME_UNMATCHED"
                continue
            mcmp[m] = {
                "brier_match": close(metrics[key]["brier"], float(r["brier_score"])),
                "ap_match": close(metrics[key]["ap"], float(r["average_precision"])),
                "auc_match": close(metrics[key]["auc"], float(r["roc_auc"])),
                "meanp_match": close(metrics[key]["mean_p"], float(r["mean_predicted_probability"])),
                "n_match": int(r["n_test"]) == n,
                "events_match": int(r["test_events"]) == sum(y),
                "prevalence_match": close(sum(y) / n, float(r["event_prevalence"])),
            }
        res["metrics_csv_comparison"] = mcmp
        # bootstrap comparisons
        comparisons = [(m, b) for m in MODELS for b in BENCHES] + [("p_model3", "p_sp500_only")]
        boot = {}
        for m, b in comparisons:
            diffs = [(cols[b][i] - y[i]) ** 2 - (cols[m][i] - y[i]) ** 2 for i in range(n)]
            delta = sum(diffs) / n
            bss = 1 - metrics[m]["brier"] / metrics[b]["brier"]
            lo, hi, valid = moving_block_ci(diffs)
            boot[f"{m}_vs_{b}"] = {"delta_bs": delta, "bss": bss,
                                   "ci_lower": lo, "ci_upper": hi, "valid": valid,
                                   "my_passed": delta > 0 and lo > 0}
        res["bootstrap_recomputed"] = boot
        # compare confirmatory_tests.csv
        crows = load_csv(ds["conf"])
        ccmp = {}
        for r in crows:
            key = f"{r['model']}_vs_{r['benchmark']}"
            if key not in boot:
                ccmp[key] = "KEY_UNMATCHED"
                continue
            b_ = boot[key]
            width = max(b_["ci_upper"] - b_["ci_lower"], 1e-12)
            ccmp[key] = {
                "delta_match": close(b_["delta_bs"], float(r["delta_bs"])),
                "bss_match": close(b_["bss"], float(r["brier_skill_score"])),
                "bs_model_match": close(metrics[r["model"]]["brier"], float(r["bs_model"])),
                "bs_bench_match": close(metrics[r["benchmark"]]["brier"], float(r["bs_benchmark"])),
                "ci_lower_delta": b_["ci_lower"] - float(r["ci_lower"]),
                "ci_upper_delta": b_["ci_upper"] - float(r["ci_upper"]),
                "ci_lower_within_20pct_width": abs(b_["ci_lower"] - float(r["ci_lower"])) <= 0.2 * width,
                "ci_upper_within_20pct_width": abs(b_["ci_upper"] - float(r["ci_upper"])) <= 0.2 * width,
                "bootstrap_valid_match": int(float(r["bootstrap_valid"])) == b_["valid"],
                "block_match": int(float(r["bootstrap_block_length"])) == BLOCK if r.get("bootstrap_block_length") else None,
                "seed_match": int(float(r["bootstrap_seed"])) == SEED if r.get("bootstrap_seed") else None,
                "passed_flag_match": (r["passed"] in ("True", "true", "1")) == b_["my_passed"],
                "recorded_passed": r["passed"], "my_passed": b_["my_passed"],
            }
        res["confirmatory_comparison"] = ccmp
        # 6 risk bins
        cuts = {}
        if ds["cut_source"][0].endswith(".csv"):
            rows = load_csv(ds["cut_source"][1])
            for col in prob_cols:
                thr_row = next(r for r in rows
                               if r["threshold"] == ds["thr"] and r["prediction_column"] == col)
                cuts[col] = [float(thr_row[f"cut{q}"]) for q in (20, 40, 60, 80)]
            res["cut_meta"] = {"quantile_method": thr_row.get("quantile_method"),
                               "assignment_rule": thr_row.get("assignment_rule"),
                               "ties_note": thr_row.get("notes")}
        else:
            cfg = json.load(open(ds["cut_source"][1], encoding="utf-8-sig"))
            if "risk_bin_cut_points_validation_percentiles_20_40_60_80" in cfg:
                src = cfg["risk_bin_cut_points_validation_percentiles_20_40_60_80"]
                mapping = {"p_sp500_only": "sp500_only", "p_model1": "model1", "p_model3": "model3"}
                for col in MODELS:
                    cuts[col] = src[mapping[col]]
            else:
                # agent_b risk_bins_frozen.json (threshold-scoped)
                src = cfg.get("cutpoints", cfg)
                for col in MODELS:
                    cuts[col] = src[col]
            # baselines: recompute cut points independently from the reconstruction
            # (p_fixed constant; p_expanding percentiles over the 1,259 validation feature dates)
            cuts["p_fixed"] = [p_fixed_const] * 4
            val_exp = sorted(expanding[r["feature_date"]] for r in recon if r["partition"] == "validation")
            cuts["p_expanding"] = [percentile_linear(val_exp, q) for q in (0.2, 0.4, 0.6, 0.8)]
        res["cut_points_used"] = {k: v for k, v in cuts.items()}
        # recompute bin counts under both rules and compare to eval tables
        def counts_for(side):
            out = {}
            for col in cuts:
                cnt = {k: 0 for k in range(1, 6)}
                for v in cols[col]:
                    b = assign_bins(cuts[col], v, side)
                    if b in cnt:
                        cnt[b] += 1
                out[col] = cnt
            return out
        my_counts = {side: counts_for(side) for side in ("right", "left")}
        eval_counts = []
        for path in ds.get("riskbins_eval", []):
            if os.path.isfile(path):
                for r in load_csv(path):
                    eval_counts.append((r["model"], int(r["bin"]), int(r["n"])))
        corrected_counts = []
        for path in ds.get("riskbins_corrected", []):
            if os.path.isfile(path):
                for r in load_csv(path):
                    corrected_counts.append((r["model"], int(r["bin"]), int(r["n"])))
        def match_counts(counts, side, pairs):
            bad = []
            checked = 0
            for model, bin_, n_ in pairs:
                col = model
                if col not in counts[side]:
                    continue
                checked += 1
                if counts[side][col].get(bin_) != n_:
                    bad.append({"model": model, "bin": bin_, "recorded": n_,
                                "mine": counts[side][col].get(bin_)})
            return {"checked": checked, "mismatches": len(bad), "sample": bad[:10]}
        res["riskbins"] = {
            "eval_vs_right": match_counts(my_counts, "right", eval_counts) if eval_counts else None,
            "eval_vs_left": match_counts(my_counts, "left", eval_counts) if eval_counts else None,
            "corrected_vs_left": match_counts(my_counts, "left", corrected_counts) if corrected_counts else None,
            "corrected_vs_right": match_counts(my_counts, "right", corrected_counts) if corrected_counts else None,
        }
        all_results.append(res)

    with open(os.path.join(OUT, "a06_summary.json"), "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2)
    # concise console summary
    for r in all_results:
        contract_ok = all(v is True for k, v in r["contract"].items() if k != "n_rows")
        ymm = r["y_true_check"]["mismatches"]
        bas_ok = r["baselines"]["p_fixed_max_abs_dev"] < TOL and r["baselines"]["p_expanding_max_abs_dev"] < TOL
        met_ok = all(all(v is True for v in c.values()) for c in r["metrics_csv_comparison"].values())
        conf_flags = [c.get("passed_flag_match") for c in r["confirmatory_comparison"].values() if isinstance(c, dict)]
        ci_ok = all(c.get("ci_lower_within_20pct_width") and c.get("ci_upper_within_20pct_width")
                    for c in r["confirmatory_comparison"].values() if isinstance(c, dict))
        rb = r["riskbins"]
        print(f"{r['run']:<9} thr={r['thr']:<3} contract={contract_ok} y_mism={ymm} baselines_ok={bas_ok} "
              f"metrics_ok={met_ok} pass_flags_match={all(conf_flags)} ci_close={ci_ok} "
              f"rb_eval_right_mism={rb['eval_vs_right']['mismatches'] if rb['eval_vs_right'] else '-'} "
              f"rb_eval_left_mism={rb['eval_vs_left']['mismatches'] if rb['eval_vs_left'] else '-'} "
              f"rb_corr_left_mism={rb['corrected_vs_left']['mismatches'] if rb['corrected_vs_left'] else '-'}")
    print("done")


if __name__ == "__main__":
    main()
