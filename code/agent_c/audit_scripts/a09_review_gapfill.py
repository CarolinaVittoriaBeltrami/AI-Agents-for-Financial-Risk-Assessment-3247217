"""a09_review_gapfill.py — Agent C check a09 (review-preparation gap fill).

Explicitly authorized-scope additions (read-only, DEC-011):

1. Closes the 6 a05 checks recorded as `recorded_actual` (agent_b closeout and
   evaluation-input frozen prediction files) by comparing their computed
   SHA-256 values with the sha256_frozen values recorded in the per-threshold
   evaluation_manifest.json files.
2. Produces the complete comparison mapping behind the decision-rule flags:
   run x threshold x comparison, recorded vs recomputed pass flags, and CI
   endpoint deltas, from a06_summary.json.
3. Verifies Agent B's per-date risk-bin membership (1,255 dates x 3 models x
   3 thresholds) against the frozen assignment files, using the right-on-ties
   rule that a06 established for the agent_b evaluator.

Standard library only.
"""
import bisect
import csv
import hashlib
import json
import os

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


def sha256(path):
    h = hashlib.sha256()
    with open(LONG + path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_csv(path):
    with open(LONG + path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    res = {}

    # ---- 1. close the six recorded_actual a05 checks ----
    co = os.path.join(VR, "agent_b_closeout_20261122_091105_245", "agent_b_delivery")
    manifests = {
        "primary": json.load(open(os.path.join(VR, "agent_b_evaluation_20261119_194851_241",
                                               "primary", "evaluation_manifest.json"), encoding="utf-8-sig")),
        "thr_1p5": json.load(open(os.path.join(VR, "agent_b_evaluation_20261119_194851_241",
                                               "thr_1p5", "evaluation_manifest.json"), encoding="utf-8-sig")),
        "thr_3p0": json.load(open(os.path.join(VR, "agent_b_evaluation_20261119_194851_241",
                                               "thr_3p0", "evaluation_manifest.json"), encoding="utf-8-sig")),
    }
    gap = []
    for sub, tag in [("frozen/frozen_predictions/primary/predictions_frozen.csv", "primary"),
                     ("frozen/frozen_predictions/thr_1p5/predictions_frozen.csv", "thr_1p5"),
                     ("frozen/frozen_predictions/thr_3p0/predictions_frozen.csv", "thr_3p0"),
                     ("evaluation/inputs/primary/predictions_frozen.csv", "primary"),
                     ("evaluation/inputs/thr_1p5/predictions_frozen.csv", "thr_1p5"),
                     ("evaluation/inputs/thr_3p0/predictions_frozen.csv", "thr_3p0")]:
        p = os.path.join(co, *sub.split("/"))
        actual = sha256(p)
        expected = manifests[tag]["sha256_frozen"].lower()
        gap.append({"file": sub, "expected_from_evaluation_manifest": expected,
                    "actual_a05": actual,
                    "result": "pass" if actual == expected else "FAIL"})
    res["a05_gap_closure"] = gap
    res["a05_gap_all_pass"] = all(g["result"] == "pass" for g in gap)

    # ---- 2. complete comparison mapping from a06 ----
    a06 = json.load(open(os.path.join(OUT, "a06_summary.json"), encoding="utf-8"))
    rows = []
    for ds in a06:
        for comp, c in ds["confirmatory_comparison"].items():
            model, bench = comp.split("_vs_")
            rows.append({
                "run": ds["run"], "threshold": ds["thr"],
                "model": model, "benchmark": bench,
                "recorded_passed": c.get("recorded_passed"),
                "my_passed": c.get("my_passed"),
                "flag_match": c.get("passed_flag_match"),
                "delta_match": c.get("delta_match"),
                "bss_match": c.get("bss_match"),
                "bs_model_match": c.get("bs_model_match"),
                "bs_bench_match": c.get("bs_bench_match"),
                "ci_lower_delta": c.get("ci_lower_delta"),
                "ci_upper_delta": c.get("ci_upper_delta"),
                "ci_lower_within_20pct_width": c.get("ci_lower_within_20pct_width"),
                "ci_upper_within_20pct_width": c.get("ci_upper_within_20pct_width"),
            })
    with open(os.path.join(OUT, "a09_comparison_map.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    n = len(rows)
    flag_ok = sum(1 for r in rows if r["flag_match"] is True)
    delta_ok = sum(1 for r in rows if r["delta_match"] is True)
    max_lo = max(abs(r["ci_lower_delta"]) for r in rows)
    max_hi = max(abs(r["ci_upper_delta"]) for r in rows)
    widths = []
    for r in rows:
        lo = r["ci_lower_delta"]; hi = r["ci_upper_delta"]
    # CI width from confirmatory CSV is needed for a relative statement; recompute width from a06 boot
    widths_by_comp = {}
    for ds in a06:
        for comp, b in ds["bootstrap_recomputed"].items():
            widths_by_comp[(ds["run"], ds["thr"], comp)] = b["ci_upper"] - b["ci_lower"]
    max_rel = 0.0
    for r in rows:
        key = (r["run"], r["threshold"], f"{r['model']}_vs_{r['benchmark']}")
        width = widths_by_comp.get(key, 0) or 1e-12
        rel = max(abs(r["ci_lower_delta"]), abs(r["ci_upper_delta"])) / width
        max_rel = max(max_rel, rel)
    res["comparison_map"] = {
        "total_comparisons": n, "flag_match": flag_ok, "delta_match": delta_ok,
        "max_abs_ci_lower_delta": max_lo, "max_abs_ci_upper_delta": max_hi,
        "max_abs_ci_delta_relative_to_width": max_rel,
    }

    # ---- 3. agent_b per-date risk-bin membership ----
    b_cut = {"20": os.path.join(ROOT, "inputs", "agent_b", "results", "agent_b", "risk_bins_frozen.json"),
             "15": os.path.join(ROOT, "inputs", "agent_b", "results", "agent_b", "thresholds", "thr_1p5", "risk_bins_frozen.json"),
             "30": os.path.join(ROOT, "inputs", "agent_b", "results", "agent_b", "thresholds", "thr_3p0", "risk_bins_frozen.json")}
    b_sub = {"20": "primary", "15": "thr_1p5", "30": "thr_3p0"}
    perdate = []
    for thr in ("20", "15", "30"):
        cuts = json.load(open(LONG + b_cut[thr], encoding="utf-8-sig"))["cutpoints"]
        preds = load_csv(os.path.join(VR, "agent_b_evaluation_20261119_194851_241",
                                      b_sub[thr], "predictions.csv"))
        assign = load_csv(os.path.join(co, "evaluation", "inputs", b_sub[thr],
                                       "risk_bin_assignments_frozen.csv"))
        amap = {r["outcome_date"]: r for r in assign}
        mism = 0
        checked = 0
        for r in preds:
            a = amap.get(r["outcome_date"])
            if a is None:
                mism += 1
                continue
            for col in ("p_sp500_only", "p_model1", "p_model3"):
                p = float(r[col])
                b = bisect.bisect_right(cuts[col], p) + 1
                checked += 1
                if int(a[f"{col}_risk_bin"]) != b:
                    mism += 1
                    if len(perdate) < 10:
                        perdate.append({"threshold": thr, "outcome_date": r["outcome_date"],
                                        "model": col, "recorded": a[f"{col}_risk_bin"], "mine": b})
        res.setdefault("agent_b_perdate", {})[thr] = {
            "dates": len(preds), "cells_checked": checked, "mismatches": mism}
    res["agent_b_perdate_sample_mismatches"] = perdate

    with open(os.path.join(OUT, "a09_summary.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
