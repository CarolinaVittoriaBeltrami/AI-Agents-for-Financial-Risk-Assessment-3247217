"""a11b_riskbin_reconciliation.py â€” Focused risk-bin reconciliation (C5).

Traces every assignment rule to its frozen/documented source (no empirical
rule choice):

- Evaluator engine (all runs): `bisect_right(cut, row[model]) + 1`, documented
  in evaluate.py line 318 ("right-on-ties"), with cut values = the engine's own
  recorded `validation_bin_edges` (recomputed by the engine from the
  validation-predictions CSV), applied to the probabilities of the FROZEN
  predictions CSV that the engine read (the same file whose SHA-256 the
  evaluation manifest recorded).
- Agent A corrected tables (D-014): `bisect.bisect_left(cuts, p) + 1`
  (frozen side="left" rule per correct_risk_bins.py), cuts = exact values from
  the frozen selected_config.json, probabilities = the frozen bundle CSV at
  full precision; baselines use the engine-recorded edges with the left rule
  (p_fixed from the frozen CSV, p_expanding from the evaluated CSV), exactly as
  correct_risk_bins.py documents.

Compares reconstructed per-date assignments and aggregates (n, events,
observed_rate, mean_p) with the saved tables, keyed by
run / threshold / model / bin. Also quantifies precision differences between
frozen and evaluated CSV probability text, and between frozen cut points and
engine-recomputed edges.

Read-only; standard library only. Labels (events) come from Agent C's
independent reconstruction (verified identical to the evaluated labels in a06
V12); mean_p uses the same probability source as the corresponding saved table.
"""
import bisect
import csv
import json
import os
import statistics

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
LONG = "\\\\?\\"

THR_DEC = {"20": -0.02, "15": -0.015, "30": -0.03}
PROB_COLS = ["p_fixed", "p_expanding", "p_sp500_only", "p_model1", "p_model3"]
MODEL_COLS = ["p_sp500_only", "p_model1", "p_model3"]


def read(path):
    path = os.path.normpath(path)
    with open(LONG + path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def recon_labels():
    rec = read(os.path.join(OUT, "a03_reconstructed_common_sample.csv"))
    out = {}
    for r in rec:
        od = r["outcome_date"]
        out[od] = {t: 1 if float(r["r_next"]) <= THR_DEC[t] else 0 for t in THR_DEC}
    return out


def engine_edges_from_table(path):
    """engine-recorded validation_bin_edges per model from a saved risk_bins.csv"""
    rows = read(path)
    edges = {}
    for r in rows:
        if r["model"] not in edges:
            edges[r["model"]] = json.loads(r["validation_bin_edges"])
    return edges


def aggregate(per_date_bins, p_by_date, y_by_date):
    aggs = {}
    for model, bins in per_date_bins.items():
        members = {b: [] for b in range(1, 6)}
        for od, b in bins.items():
            members[b].append(od)
        for b in range(1, 6):
            ods = members[b]
            n = len(ods)
            ps = [p_by_date[model][od] for od in ods]
            ev = sum(y_by_date[od] for od in ods)
            aggs[(model, b)] = {
                "n": n,
                "events": ev,
                "observed_rate": (ev / n) if n else None,
                "mean_p": (sum(ps) / n) if n else None,
            }
    return aggs


def compare_aggs(tag, mine, saved_rows, results, kind):
    saved = {}
    for r in saved_rows:
        key = (r["model"], int(r["bin"]))
        saved[key] = r
    for key in sorted(set(mine) | set(saved), key=lambda k: (k[0], k[1])):
        m = mine.get(key)
        s = saved.get(key)
        row = {"comparison": tag, "model": key[0], "bin": key[1]}
        if kind == "engine":
            # engine tables report event_rate (rate), not an events count
            fields = [("n", "n"), ("mean_p", "mean_p"), ("observed_rate", "event_rate")]
        else:
            fields = [("n", "n"), ("events", "events"),
                      ("observed_rate", "observed_rate"), ("mean_p", "mean_p")]
        for field, col in fields:
            sv = s.get(col) if s else None
            mv = m.get(field) if m else None
            if isinstance(sv, str) and sv.strip() == "":
                sv = None
            ok = None
            if sv is None and mv is None:
                ok = True
            elif sv is None or mv is None:
                ok = False
            else:
                try:
                    ok = abs(float(sv) - float(mv)) <= 1e-9 * max(1.0, abs(float(sv)))
                except (TypeError, ValueError):
                    ok = str(sv) == str(mv)
            row[f"{field}_recorded"] = sv
            row[f"{field}_reconstructed"] = mv
            row[f"{field}_match"] = ok
        results.append(row)


def main():
    labels = recon_labels()  # outcome_date -> {thr: y}
    results = []
    precision = {}

    WF = os.path.join(ROOT, "inputs", "workflow", "results", "workflow")
    datasets = []
    # workflow: engine tables risk_bins.csv; frozen CSV = predictions_frozen*.csv
    for sub, thr, fz in [("", "20", "predictions_frozen.csv"),
                         ("robustness_m15/", "15", "predictions_frozen_m15.csv"),
                         ("robustness_m30/", "30", "predictions_frozen_m30.csv")]:
        datasets.append({
            "run": "workflow", "thr": thr,
            "frozen_csv": os.path.join(WF, fz),
            "eval_csv": os.path.join(WF, f"{sub}predictions.csv"),
            "engine_table": os.path.join(WF, f"{sub}risk_bins.csv"),
            "engine_p_source": "frozen_csv",
        })
    # agent_a: frozen CSV in bundle; engine tables in originals/; corrected tables
    a_freeze = os.path.join(VR, "agent_a_freeze_20261117_170113", "bundle", "results", "agent_a")
    a_eval = os.path.join(VR, "agent_a_evaluation_20261117_182907")
    a_cor = os.path.join(VR, "agent_a_diagnostic_correction_20261117_184237")
    a_sub = {"20": "primary", "15": "robustness_m15", "30": "robustness_m30"}
    a_rel = {"20": "predictions_frozen.csv",
             "15": "robustness/threshold_-1_5pct/predictions_frozen.csv",
             "30": "robustness/threshold_-3_0pct/predictions_frozen.csv"}
    a_art = {"20": "threshold_-2_0pct", "15": "threshold_-1_5pct", "30": "threshold_-3_0pct"}
    for thr in ("20", "15", "30"):
        datasets.append({
            "run": "agent_a", "thr": thr,
            "frozen_csv": os.path.join(a_freeze, *a_rel[thr].split("/")),
            "eval_csv": os.path.join(a_eval, a_sub[thr], "predictions.csv"),
            "engine_table": os.path.join(a_cor, "originals", a_sub[thr], "risk_bins.csv"),
            "engine_p_source": "frozen_csv",
            "corrected_models_table": os.path.join(a_cor, a_sub[thr], "corrected_risk_bins_models.csv"),
            "corrected_baselines_table": os.path.join(a_cor, a_sub[thr], "corrected_risk_bins_baselines.csv"),
            "frozen_cuts_json": os.path.join(a_freeze, "artifacts", a_art[thr], "selected_config.json"),
        })
    # agent_b: frozen CSV = evaluation inputs copy (same hash as frozen dir, a05)
    b_eval = os.path.join(VR, "agent_b_evaluation_20261119_194851_241")
    co = os.path.join(VR, "agent_b_closeout_20261122_091105_245", "agent_b_delivery")
    b_sub = {"20": "primary", "15": "thr_1p5", "30": "thr_3p0"}
    for thr in ("20", "15", "30"):
        datasets.append({
            "run": "agent_b", "thr": thr,
            "frozen_csv": os.path.join(co, "evaluation", "inputs", b_sub[thr], "predictions_frozen.csv"),
            "eval_csv": os.path.join(b_eval, b_sub[thr], "predictions.csv"),
            "engine_table": os.path.join(b_eval, b_sub[thr], "risk_bins.csv"),
            "engine_p_source": "frozen_csv",
        })

    summary = []
    for ds in datasets:
        run, thr = ds["run"], ds["thr"]
        frozen_rows = read(ds["frozen_csv"])
        eval_rows = read(ds["eval_csv"])
        assert len(frozen_rows) == 1255 and len(eval_rows) == 1255
        # precision: frozen vs evaluated text (only columns present in both files)
        common_cols = [c for c in PROB_COLS if c in frozen_rows[0] and c in eval_rows[0]]
        txt_diff = {c: sum(1 for a, b in zip(frozen_rows, eval_rows) if a[c] != b[c])
                    for c in common_cols}
        precision[f"{run}/thr{thr}"] = {"frozen_vs_evaluated_text_diffs": txt_diff}

        # per-date p values
        p_frozen = {c: {r["outcome_date"]: float(r[c]) for r in frozen_rows} for c in PROB_COLS
                    if c in frozen_rows[0]}
        p_eval = {c: {r["outcome_date"]: float(r[c]) for r in eval_rows} for c in PROB_COLS}
        # p_expanding at full precision: engine formula event_count/outcome_count over
        # all eligible outcomes with outcome_date <= feature date (chronological)
        rec = read(os.path.join(OUT, "a03_reconstructed_common_sample.csv"))
        rec_sorted = sorted(rec, key=lambda r: r["outcome_date"])
        ythr_full = {r["outcome_date"]: 1 if float(r["r_next"]) <= THR_DEC[thr] else 0
                     for r in rec}
        cum_n = cum_e = 0
        ptr = 0
        p_expand_full = {}
        for fd in sorted({r["feature_date"] for r in rec}):
            while ptr < len(rec_sorted) and rec_sorted[ptr]["outcome_date"] <= fd:
                cum_e += ythr_full[rec_sorted[ptr]["outcome_date"]]
                cum_n += 1
                ptr += 1
            p_expand_full[fd] = cum_e / cum_n if cum_n else None
        # test feature dates map to outcome dates 1:1 in the frozen CSV
        p_frozen["p_expanding"] = {r["outcome_date"]: p_expand_full[r["feature_date"]]
                                   for r in frozen_rows}
        y = {r["outcome_date"]: labels[r["outcome_date"]][thr] for r in frozen_rows}

        # ---- engine reproduction: engine edges + bisect_right + frozen CSV p ----
        engine_edges = engine_edges_from_table(ds["engine_table"])
        per_date = {}
        for c in PROB_COLS:
            cuts = engine_edges[c]
            per_date[c] = {od: bisect.bisect_right(cuts, p_frozen[c][od]) + 1
                           for od in p_frozen[c]}
        eng_aggs = aggregate(per_date, p_frozen, y)
        compare_aggs(f"{run}/thr{thr}/engine", eng_aggs, read(ds["engine_table"]), results, "engine")

        # ---- frozen cut points vs engine-recorded edges ----
        frozen_spec = None
        if run == "workflow":
            rr = read(os.path.join(WF, "risk_bins_frozen.csv"))
            frozen_spec = {r["prediction_column"]: [float(r[f"cut{q}"]) for q in (20, 40, 60, 80)]
                           for r in rr if r["threshold"] == thr}
        elif run == "agent_a":
            cfg = json.load(open(LONG + ds["frozen_cuts_json"], encoding="utf-8-sig"))
            src = cfg["risk_bin_cut_points_validation_percentiles_20_40_60_80"]
            m = {"p_sp500_only": "sp500_only", "p_model1": "model1", "p_model3": "model3"}
            frozen_spec = {c: [float(x) for x in src[m[c]]] for c in MODEL_COLS}
        elif run == "agent_b":
            cuts_p = {"20": os.path.join(ROOT, "inputs", "agent_b", "results", "agent_b", "risk_bins_frozen.json"),
                      "15": os.path.join(ROOT, "inputs", "agent_b", "results", "agent_b", "thresholds", "thr_1p5", "risk_bins_frozen.json"),
                      "30": os.path.join(ROOT, "inputs", "agent_b", "results", "agent_b", "thresholds", "thr_3p0", "risk_bins_frozen.json")}
            src = json.load(open(LONG + cuts_p[thr], encoding="utf-8-sig"))["cutpoints"]
            frozen_spec = {c: [float(x) for x in src[c]] for c in MODEL_COLS}
        edge_cmp = {}
        if frozen_spec:
            for c, fc in frozen_spec.items():
                ee = engine_edges[c]
                diffs = [abs(a - b) for a, b in zip(fc, ee)]
                exact = sum(1 for a, b in zip(fc, ee) if a == b)
                edge_cmp[c] = {"exact_matches": exact, "max_abs_delta": max(diffs)}
            precision[f"{run}/thr{thr}"]["frozen_cuts_vs_engine_edges"] = edge_cmp

        # ---- agent_a corrected tables: frozen cuts + left rule + frozen CSV p ----
        if run == "agent_a":
            cfg = json.load(open(LONG + ds["frozen_cuts_json"], encoding="utf-8-sig"))
            src = cfg["risk_bin_cut_points_validation_percentiles_20_40_60_80"]
            m = {"p_sp500_only": "sp500_only", "p_model1": "model1", "p_model3": "model3"}
            per_date_c = {}
            for c in MODEL_COLS:
                cuts = [float(x) for x in src[m[c]]]
                per_date_c[c] = {od: bisect.bisect_left(cuts, p_frozen[c][od]) + 1
                                 for od in p_frozen[c]}
            # ties actually observed at frozen cuts (full precision frozen CSV)
            ties = {c: sum(1 for od in p_frozen[c] if p_frozen[c][od] in
                           [float(x) for x in src[m[c]]]) for c in MODEL_COLS}
            precision[f"{run}/thr{thr}"]["exact_ties_frozen_csv_models"] = ties
            corrected_aggs = aggregate(per_date_c, p_frozen, y)
            compare_aggs(f"{run}/thr{thr}/corrected_models", corrected_aggs,
                         read(ds["corrected_models_table"]), results, "corrected")
            # baselines: engine-recorded edges + left rule (p_fixed frozen, p_expanding evaluated)
            base_p = {"p_fixed": p_frozen["p_fixed"], "p_expanding": p_eval["p_expanding"]}
            per_date_b = {c: {od: bisect.bisect_left(engine_edges[c], base_p[c][od]) + 1
                              for od in base_p[c]} for c in ("p_fixed", "p_expanding")}
            base_aggs = aggregate(per_date_b, base_p, y)
            compare_aggs(f"{run}/thr{thr}/corrected_baselines", base_aggs,
                         read(ds["corrected_baselines_table"]), results, "corrected")

        # per-dataset verdict
        rel_rows = [r for r in results if r["comparison"].startswith(f"{run}/thr{thr}/")]
        n_bad = sum(1 for r in rel_rows for k, v in r.items()
                    if k.endswith("_match") and v is False)
        summary.append({"dataset": f"{run}/thr{thr}", "aggregate_rows_compared": len(rel_rows),
                        "field_mismatches": n_bad})

    with open(os.path.join(OUT, "a11b_aggregate_compare.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["comparison", "model", "bin"] +
                          [f"{fld}_{sfx}" for fld in ("n", "events", "observed_rate", "mean_p")
                           for sfx in ("recorded", "reconstructed", "match")])
        w.writeheader()
        for r in results:
            w.writerow(r)
    with open(os.path.join(OUT, "a11b_precision.json"), "w", encoding="utf-8") as f:
        json.dump(precision, f, indent=2)
    with open(os.path.join(OUT, "a11b_summary.json"), "w", encoding="utf-8") as f:
        json.dump({"datasets": summary,
                   "total_field_mismatches": sum(s["field_mismatches"] for s in summary)},
                  f, indent=2)
    print(json.dumps({"datasets": summary,
                      "total_field_mismatches": sum(s["field_mismatches"] for s in summary)}, indent=2))


if __name__ == "__main__":
    main()

