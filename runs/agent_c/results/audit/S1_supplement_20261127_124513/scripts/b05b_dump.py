import csv

rows = list(csv.DictReader(open(
    r"C:\Users\carol\vix-agent-c\results\audit\S1_supplement_20261127_124513\outputs\b05_saved_comparisons_table.csv",
    encoding="utf-8-sig")))
THR = {"15": "-1.5%", "30": "-3%", "20": "-2%"}
for run, thr in [("workflow", "15"), ("workflow", "30"), ("agent_a", "20"),
                 ("agent_a", "15"), ("agent_b", "20")]:
    print("===", run, thr)
    for r in rows:
        if r["run"] == run and r["threshold"] == THR[thr]:
            print("  {m:<13} vs {b:<11} passed={p:<5} bs={bs:.6f} delta={d:+.7f} "
                  "ci=[{lo:+.7f},{hi:+.7f}]".format(
                      m=r["model"], b=r["benchmark"], p=r["passed_saved"],
                      bs=float(r["bs_model_saved"]), d=float(r["delta_bs"]),
                      lo=float(r["ci_lower"]), hi=float(r["ci_upper"])))
