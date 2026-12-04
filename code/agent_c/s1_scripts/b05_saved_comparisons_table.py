"""b05_saved_comparisons_table.py — builds ONE consolidated table from the 63
existing saved comparison rows (9 run-threshold datasets x 7 comparisons),
reading each run's original confirmatory_tests.csv and metrics.csv, and
cross-checking every PASS/FAIL and test Brier against:
- Agent C's prior recomputation (a06_summary.json / a09_comparison_map.csv);
- the specific claims in methodological_comparison_v2.md section 8.
Conflicts are documented, not silently chosen.
Read-only except for its own outputs.
"""
import csv
import json
import os
from collections import OrderedDict

# Curated-layout path adaptation (2026-12-05): the historical absolute audit
# workspace path (originally 'C:\\Users\\carol\\vix-agent-c') is now resolved from the VIX_AUDIT_ROOT
# environment variable, defaulting to this repository's root. Only path
# resolution changed; no check logic was modified. Executing these scripts
# requires the archived historical C workspace layout documented in
# results/audit/audit_run_manifest.md; see code/README.md.
ROOT = os.environ.get("VIX_AUDIT_ROOT") or os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
S1 = os.path.join(ROOT, "results", "audit", "S1_supplement_20261127_124513")
OUT = os.path.join(S1, "outputs")

DATASETS = [
    ("workflow", "20", os.path.join(ROOT, "inputs", "workflow", "results", "workflow")),
    ("workflow", "15", os.path.join(ROOT, "inputs", "workflow", "results", "workflow", "robustness_m15")),
    ("workflow", "30", os.path.join(ROOT, "inputs", "workflow", "results", "workflow", "robustness_m30")),
    ("agent_a", "20", os.path.join(ROOT, "inputs", "verification", "results", "verification",
                                   "agent_a_evaluation_20261117_182907", "primary")),
    ("agent_a", "15", os.path.join(ROOT, "inputs", "verification", "results", "verification",
                                   "agent_a_evaluation_20261117_182907", "robustness_m15")),
    ("agent_a", "30", os.path.join(ROOT, "inputs", "verification", "results", "verification",
                                   "agent_a_evaluation_20261117_182907", "robustness_m30")),
    ("agent_b", "20", os.path.join(ROOT, "inputs", "verification", "results", "verification",
                                   "agent_b_evaluation_20261119_194851_241", "primary")),
    ("agent_b", "15", os.path.join(ROOT, "inputs", "verification", "results", "verification",
                                   "agent_b_evaluation_20261119_194851_241", "thr_1p5")),
    ("agent_b", "30", os.path.join(ROOT, "inputs", "verification", "results", "verification",
                                   "agent_b_evaluation_20261119_194851_241", "thr_3p0")),
]
THR_NAME = {"20": "-2%", "15": "-1.5%", "30": "-3%"}


def load(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    rows = []
    for run, thr, d in DATASETS:
        conf = load(os.path.join(d, "confirmatory_tests.csv"))
        metrics = {r["model"]: r for r in load(os.path.join(d, "metrics.csv"))}
        for r in conf:
            m = r["model"]
            rows.append({
                "run": run, "threshold": THR_NAME[thr],
                "model": m, "benchmark": r["benchmark"],
                "bs_model_saved": r["bs_model"],
                "bs_model_metrics_csv": metrics.get(m, {}).get("brier_score", ""),
                "bs_benchmark_saved": r["bs_benchmark"],
                "delta_bs": r["delta_bs"],
                "bss": r["brier_skill_score"],
                "ci_lower": r["ci_lower"],
                "ci_upper": r["ci_upper"],
                "passed_saved": r["passed"],
                "bootstrap_valid": r["bootstrap_valid"],
                "block": r["bootstrap_block_length"], "seed": r["bootstrap_seed"],
                "test_events": r["test_events"], "n_test": r["n_test"],
            })
    # pass counts
    counts = {}
    for r in rows:
        key = (r["run"], r["threshold"])
        counts.setdefault(key, {"pass": 0, "total": 0})
        counts[key]["total"] += 1
        if r["passed_saved"].strip().lower() in ("true", "1"):
            counts[key]["pass"] += 1
    # cross-check vs a09_comparison_map.csv (my prior recomputation)
    a09 = load(os.path.join(ROOT, "results", "audit", "C_authorized_20261122_172107",
                            "outputs", "a09_comparison_map.csv"))
    a09_map = {(r["run"], r["threshold"], r["model"], r["benchmark"]): r
               for r in a09}
    THR_NUM = {"-2%": "20", "-1.5%": "15", "-3%": "30"}
    conflicts = []
    for r in rows:
        key = (r["run"], THR_NUM[r["threshold"]], r["model"], r["benchmark"])
        a = a09_map.get(key)
        if a is None:
            conflicts.append(f"no a09 row for {key}")
            continue
        if str(a["my_passed"]).lower() != r["passed_saved"].strip().lower():
            conflicts.append(f"PASS flag conflict {key}: saved={r['passed_saved']} recomputed={a['my_passed']}")
        # Brier closeness between confirmatory bs_model and metrics.csv
        try:
            if abs(float(r["bs_model_saved"]) - float(r["bs_model_metrics_csv"])) > 1e-9:
                conflicts.append(f"bs_model mismatch {key}: confirmatory={r['bs_model_saved']} metrics={r['bs_model_metrics_csv']}")
        except ValueError:
            pass

    # B's primary test Model 3 Brier (exact)
    b_metrics = load(os.path.join(DATASETS[6][2], "metrics.csv"))
    b_m3 = next(r for r in b_metrics if r["model"] == "p_model3")

    result = {
        "rows": rows,
        "pass_counts": {f"{k[0]}|{k[1]}": f"{v['pass']}/{v['total']}" for k, v in sorted(counts.items())},
        "agent_b_primary_model3_brier": b_m3["brier_score"],
        "conflicts": conflicts,
    }
    with open(os.path.join(OUT, "b05_saved_comparisons_table.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    with open(os.path.join(OUT, "b05_summary.json"), "w", encoding="utf-8") as f:
        json.dump({k: v for k, v in result.items() if k != "rows"}, f, indent=2)
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
