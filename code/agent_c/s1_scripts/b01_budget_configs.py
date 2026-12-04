"""b01_budget_configs.py — targeted consistency checks (S1 supplement).

Counts, from the saved CSVs only (no rerun of any fitting):
- Agent A selection_table.csv: candidate configurations per feature set per
  threshold, split into raw vs Platt variants;
- Agent B model_selection_candidates.csv: candidates per model per threshold,
  split by family; calibration_selection.csv: methods, OOF rows/events;
- workflow grid_search_results.csv: C values, configs, thresholds;
- B pipeline_config.json refit description vs 03_develop_models.py stage order
  (already verified at code level; recorded here for the record).
"""
import csv
import json
import os
from collections import Counter

# Curated-layout path adaptation (2026-12-05): the historical absolute audit
# workspace path (originally 'C:\\Users\\carol\\vix-agent-c') is now resolved from the VIX_AUDIT_ROOT
# environment variable, defaulting to this repository's root. Only path
# resolution changed; no check logic was modified. Executing these scripts
# requires the archived historical C workspace layout documented in
# results/audit/audit_run_manifest.md; see code/README.md.
ROOT = os.environ.get("VIX_AUDIT_ROOT") or os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
OUT = r"C:\Users\carol\vix-agent-c\results\audit\S1_supplement_20261127_124513\outputs"
os.makedirs(OUT, exist_ok=True)


def load(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    res = {}

    # Agent A
    a = load(os.path.join(ROOT, "inputs", "agent_a", "results", "agent_a", "selection_table.csv"))
    cols = a[0].keys()
    thr_field = next((c for c in cols if "threshold" in c or "target" in c), None)
    by_thr = Counter(r.get(thr_field, "?") for r in a)
    tag_counts = Counter()
    per_thr_model = {}
    for r in a:
        key = (r.get(thr_field, "?"), r.get("model", r.get("feature_set", "?")))
        per_thr_model.setdefault(key, 0)
        per_thr_model[key] += 1
        tag = r.get("tag", r.get("candidate_tag", ""))
        tag_counts["platt" if "platt" in tag else "raw_or_lr"] += 1
    res["agent_a"] = {"columns": list(cols), "threshold_field": thr_field,
                      "rows_total": len(a), "by_threshold": dict(by_thr),
                      "per_threshold_model": {f"{k[0]}|{k[1]}": v for k, v in per_thr_model.items()},
                      "raw_vs_platt_all_rows": dict(tag_counts)}

    # Agent B
    b = load(os.path.join(ROOT, "inputs", "agent_b", "results", "agent_b",
                          "model_selection_candidates.csv"))
    res["agent_b"] = {"columns": list(b.columns()) if hasattr(b, "columns") else list(b[0].keys()),
                      "rows_total": len(b)}
    fam = Counter((r["threshold"], r["model"], r["family"]) for r in b)
    res["agent_b"]["per_threshold_model_family"] = {f"{k[0]}|{k[1]}|{k[2]}": v for k, v in fam.items()}
    cal = load(os.path.join(ROOT, "inputs", "agent_b", "results", "agent_b", "calibration_selection.csv"))
    cal_counts = Counter((r["threshold"], r["calibration"]) for r in cal)
    res["agent_b"]["calibration_methods_per_threshold"] = {f"{k[0]}|{k[1]}": v for k, v in cal_counts.items()}
    res["agent_b"]["oof_rows_events_by_threshold"] = {
        t: sorted({(r["oof_rows"], r["oof_events"]) for r in cal if r["threshold"] == t})
        for t in sorted({r["threshold"] for r in cal})}

    # B frozen configs: refit description + calibration selected
    cfg = json.load(open(os.path.join(ROOT, "inputs", "agent_b", "results", "agent_b",
                                      "pipeline_config.json"), encoding="utf-8-sig"))
    res["agent_b"]["pipeline_config_refit"] = cfg["refit"]
    res["agent_b"]["pipeline_config_selected"] = cfg["selected"]

    # Workflow grid
    wf = load(os.path.join(ROOT, "inputs", "workflow", "results", "workflow", "grid_search_results.csv"))
    res["workflow"] = {"columns": list(wf[0].keys()), "rows_total": len(wf)}
    res["workflow"]["by_threshold"] = dict(Counter(r.get("threshold", "?") for r in wf))
    cfgw = json.load(open(os.path.join(ROOT, "inputs", "workflow", "results", "workflow",
                                       "model_config.json"), encoding="utf-8-sig"))
    res["workflow"]["model_config_keys"] = list(cfgw.keys())
    for k in ("preprocessing", "calibration", "final_fit", "selection"):
        if k in cfgw:
            res["workflow"][k] = cfgw[k]

    with open(os.path.join(OUT, "b01_budget_configs.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
