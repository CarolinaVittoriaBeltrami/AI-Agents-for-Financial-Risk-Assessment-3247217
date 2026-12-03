"""Build a single traceable results summary from the delivered evaluation CSVs.

Reads only delivery/evaluation/<case>/{metrics.csv,confirmatory_tests.csv} and
writes:

  docs/results_summary.csv   one row per case x model with Brier score, the
                             three primary comparisons and the H1 flags
  docs/h1_decision.json      the pre-specified decision outcome per threshold

The README quotes these files; no number is typed by hand.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import lib_agentb as lib


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=lib.repo_root() / "docs")
    args = parser.parse_args(argv)
    outdir = args.output_dir
    outdir.mkdir(parents=True, exist_ok=True)

    rows = []
    decisions = {}
    for case, (threshold, role) in lib.CASES.items():
        evdir = lib.evaluation_dir(case)
        metrics = {r["model"]: r for r in lib.read_rows(evdir / "metrics.csv")}
        confirm = lib.read_rows(evdir / "confirmatory_tests.csv")
        by_pair = {(r["model"], r["benchmark"]): r for r in confirm}

        def pair(model, bench):
            r = by_pair.get((model, bench))
            if r is None:
                return {"delta_bs": "", "ci_lower": "", "ci_upper": "", "passed": ""}
            return {
                "delta_bs": float(r["delta_bs"]),
                "ci_lower": float(r["ci_lower"]),
                "ci_upper": float(r["ci_upper"]),
                "passed": r["passed"],
            }

        for model in lib.PROB_COLS:
            m = metrics[model]
            row = {
                "case": case,
                "threshold": threshold,
                "role": role,
                "model": model,
                "n_test": int(m["n_test"]),
                "test_events": int(m["test_events"]),
                "event_prevalence": float(m["event_prevalence"]),
                "brier_score": float(m["brier_score"]),
                "average_precision": float(m["average_precision"]),
                "roc_auc": float(m["roc_auc"]),
                "mean_predicted_probability": float(m["mean_predicted_probability"]),
            }
            for bench in ("p_fixed", "p_expanding", "p_sp500_only"):
                tag = {"p_fixed": "vs_fixed", "p_expanding": "vs_expanding",
                       "p_sp500_only": "vs_sp500_only"}[bench]
                if model == bench:
                    row[f"delta_bs_{tag}"] = ""
                    row[f"ci_lower_{tag}"] = ""
                    row[f"ci_upper_{tag}"] = ""
                    row[f"passed_{tag}"] = ""
                else:
                    p = pair(model, bench)
                    row[f"delta_bs_{tag}"] = p["delta_bs"]
                    row[f"ci_lower_{tag}"] = p["ci_lower"]
                    row[f"ci_upper_{tag}"] = p["ci_upper"]
                    row[f"passed_{tag}"] = p["passed"]
            rows.append(row)

        m3 = {b: pair("p_model3", b) for b in ("p_fixed", "p_expanding", "p_sp500_only")}
        m1 = {b: pair("p_model1", b) for b in ("p_fixed", "p_expanding", "p_sp500_only")}
        decisions[case] = {
            "threshold": threshold,
            "role": role,
            "n_test": int(metrics["p_model3"]["n_test"]),
            "test_events": int(metrics["p_model3"]["test_events"]),
            "model3_all_three_primary_comparisons_passed": all(
                m3[b]["passed"] == "True" for b in m3),
            "model3_comparisons": m3,
            "model1_passed_comparisons": [b for b in m1 if m1[b]["passed"] == "True"],
        }

    lib.save_rows(outdir / "results_summary.csv", rows)
    (outdir / "h1_decision.json").write_text(
        json.dumps({"primary_decision_rule": "Model 3 must pass all three paired "
                    "Brier comparisons in order; otherwise H1 is not supported.",
                    "cases": decisions}, indent=2) + "\n", encoding="utf-8")

    print("=== H1 DECISION (pre-specified rule) ===")
    for case, d in decisions.items():
        print(f"{case:8s} threshold={d['threshold']:+.3f} n={d['n_test']} "
              f"events={d['test_events']} model3_all_pass="
              f"{d['model3_all_three_primary_comparisons_passed']} "
              f"model1_passed={d['model1_passed_comparisons']}")
    print(f"written: {outdir / 'results_summary.csv'}")
    print(f"written: {outdir / 'h1_decision.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
