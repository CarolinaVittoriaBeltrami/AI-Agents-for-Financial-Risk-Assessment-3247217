"""a11a_precision_probe.py — compare frozen vs evaluated CSV probability text.

Focused probe for the risk-bin reconciliation: determines whether the Agent A
frozen bundle CSV (used by correct_risk_bins.py) and the evaluated predictions
CSV (used by a06) differ in serialized probability text, and where the exact
ties at the frozen cut points are.
Read-only.
"""
import csv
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
LONG = "\\\\?\\"

FROZEN = os.path.join(ROOT, "inputs", "verification", "results", "verification",
                      "agent_a_freeze_20261117_170113", "bundle", "results", "agent_a",
                      "robustness", "threshold_-3_0pct", "predictions_frozen.csv")
EVAL = os.path.join(ROOT, "inputs", "verification", "results", "verification",
                    "agent_a_evaluation_20261117_182907", "robustness_m30", "predictions.csv")
CFG = os.path.join(ROOT, "inputs", "verification", "results", "verification",
                   "agent_a_freeze_20261117_170113", "bundle", "results", "agent_a",
                   "artifacts", "threshold_-3_0pct", "selected_config.json")


def rows(p):
    with open(LONG + p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    fz, ev = rows(FROZEN), rows(EVAL)
    assert len(fz) == len(ev) == 1255
    assert all(a["outcome_date"] == b["outcome_date"] for a, b in zip(fz, ev))
    cfg = json.load(open(LONG + CFG, encoding="utf-8-sig"))
    cuts = [float(c) for c in cfg["risk_bin_cut_points_validation_percentiles_20_40_60_80"]["model1"]]
    print("cuts(model1):", [repr(c) for c in cuts])
    for col in ("p_model1", "p_sp500_only"):
        diff_text = sum(1 for a, b in zip(fz, ev) if a[col] != b[col])
        fz_ties = sum(1 for a in fz if float(a[col]) in cuts if col == "p_model1")
        ev_ties = sum(1 for a in ev if float(a[col]) in cuts if col == "p_model1")
        if col == "p_model1":
            print(f"{col}: differing TEXT rows frozen-vs-evaluated: {diff_text}")
            print(f"{col}: exact ties at frozen cuts — frozen CSV: {fz_ties}, evaluated CSV: {ev_ties}")
            for i, (a, b) in enumerate(zip(fz, ev)):
                pf, pe = float(a[col]), float(b[col])
                if pf != pe:
                    d = abs(pf - pe)
                    if d <= 4 * 2.0 ** -900:
                        pass
                    print("sample:", a["outcome_date"], repr(a[col]), repr(b[col]),
                          "delta:", d)
                    break
        else:
            print(f"{col}: differing TEXT rows: {diff_text}")


if __name__ == "__main__":
    main()
