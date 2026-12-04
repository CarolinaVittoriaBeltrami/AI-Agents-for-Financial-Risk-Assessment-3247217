"""Separate, simple headline-Brier verification.

Reads each evaluated predictions.csv directly and recomputes
BS = mean((p - y)^2) for every probability column, plus the point estimates
Delta_BS for the confirmatory comparisons, using nothing but csv + statistics.
Compares with the evaluator's metrics.csv / confirmatory_tests.csv values.
No modelling functions are imported.
"""
import csv
import math
import sys
from pathlib import Path

ROOT = Path(r"C:\Users\carol\my-analysis\results\verification\agent_a_evaluation_20261117_182907")
CASES = ["primary", "robustness_m15", "robustness_m30"]
COLUMNS = ["p_fixed", "p_expanding", "p_sp500_only", "p_model1", "p_model3"]
COMPARISONS = [("p_sp500_only", "p_fixed"), ("p_sp500_only", "p_expanding"),
               ("p_model1", "p_fixed"), ("p_model1", "p_expanding"),
               ("p_model3", "p_fixed"), ("p_model3", "p_expanding"),
               ("p_model3", "p_sp500_only")]


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def close(a, b, tol=1e-12):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


failures = 0
for case in CASES:
    rows = read_rows(ROOT / case / "predictions.csv")
    ys = [int(r["y_true"]) for r in rows]
    bs = {}
    for col in COLUMNS:
        ps = [float(r[col]) for r in rows]
        assert all(0.0 <= p <= 1.0 and math.isfinite(p) for p in ps), f"bad probability {case}/{col}"
        bs[col] = sum((p - y) ** 2 for p, y in zip(ps, ys)) / len(ys)
    metrics = {m["model"]: m for m in read_rows(ROOT / case / "metrics.csv")}
    for col in COLUMNS:
        reported = float(metrics[col]["brier_score"])
        ok = close(bs[col], reported)
        print(f"{case} | {col:13s} | BS recomputed={bs[col]:.12f} | metrics.csv={reported:.12f} | match={ok}")
        if not ok:
            failures += 1
    confirm = read_rows(ROOT / case / "confirmatory_tests.csv")
    for model, benchmark in COMPARISONS:
        row = next(r for r in confirm if r["model"] == model and r["benchmark"] == benchmark)
        delta = bs[benchmark] - bs[model]
        ok = close(delta, float(row["delta_bs"]))
        bss = 1 - bs[model] / bs[benchmark] if bs[benchmark] else float("nan")
        ok_bss = (math.isnan(bss) and row["brier_skill_score"] == "nan") or close(bss, float(row["brier_skill_score"]))
        print(f"{case} | {model:13s} vs {benchmark:12s} | Delta_BS recomputed={delta:.12g} | match={ok} | BSS match={ok_bss}")
        if not (ok and ok_bss):
            failures += 1
    prevalence = sum(ys) / len(ys)
    ok_prev = close(prevalence, float(metrics["p_fixed"]["event_prevalence"]))
    print(f"{case} | prevalence recomputed={prevalence:.12g} | match={ok_prev} | n={len(ys)} events={sum(ys)}")
    if not ok_prev:
        failures += 1
print(f"BRIER_RECALCULATION_MATCHES: {failures == 0}")
sys.exit(0 if failures == 0 else 1)
