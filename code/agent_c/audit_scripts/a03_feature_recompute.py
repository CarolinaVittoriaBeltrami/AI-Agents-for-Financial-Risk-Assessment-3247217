"""a03_feature_recompute.py — Agent C checks a02b/a03 (C1, C2).

Reconstructs dates, features, eligibility, target and chronological partitions
from data/raw/ (read-only, authorized), then compares against each run's
derived datasets:

  workflow : inputs/workflow/data/derived/workflow/common_sample.csv
  agent_a  : inputs/agent_a/data/derived/agent_a/{features_reconstructed,common_sample}.csv
  agent_b  : inputs/agent_b/data/derived/agent_b/{features_all_restricted_sessions,eligible_common_sample,modelling_dataset}.csv

Feature definitions per plan.md v3.0 Section 4; target inclusive -2%;
partition assignment by outcome_date. Standard library only.
"""
import csv
import datetime as dt
import json
import math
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
OUT = os.path.join(ROOT, "results", "audit", "C_authorized_20261122_172107", "outputs")
os.makedirs(OUT, exist_ok=True)
REL_TOL = 1e-9
ABS_TOL = 1e-12


def close_eq(a, b):
    if a is None or b is None:
        return a is None and b is None
    if a == b:
        return True
    return math.isclose(float(a), float(b), rel_tol=REL_TOL, abs_tol=ABS_TOL)


def load_sp500():
    closes = {}
    with open(os.path.join(ROOT, "data", "raw", "sp500.xls"), encoding="utf-8-sig", newline="") as f:
        r = csv.reader(f)
        next(r); next(r); next(r)
        for line in r:
            if not line or all(x == "" for x in line):
                continue
            closes[dt.date.fromisoformat(line[0])] = float(line[2])  # Close column
    return sorted(closes.items())


def load_vix():
    closes = {}
    with open(os.path.join(ROOT, "data", "raw", "VIX_History.csv"), encoding="utf-8-sig", newline="") as f:
        r = csv.reader(f)
        next(r)
        for line in r:
            if not line or all(x == "" for x in line):
                continue
            closes[dt.datetime.strptime(line[0], "%m/%d/%Y").date()] = float(line[4])
    return sorted(closes.items())


def partition_of(outcome_date):
    if dt.date(2000, 1, 1) <= outcome_date <= dt.date(2015, 12, 31):
        return "train"
    if dt.date(2016, 1, 1) <= outcome_date <= dt.date(2020, 12, 31):
        return "validation"
    if dt.date(2021, 1, 1) <= outcome_date <= dt.date(2025, 12, 31):
        return "test"
    return None


def build():
    sp = load_sp500()
    vix = load_vix()
    vix_dates = [d for d, _ in vix]
    vix_close = dict(vix)
    sp_dates = [d for d, _ in sp]
    sp_close = dict(sp)

    # trailing VIX windows over native VIX sessions (pre-2000 permitted)
    vix_mean20 = {}
    for i, d in enumerate(vix_dates):
        if i >= 19:
            vix_mean20[d] = sum(vix_close[vix_dates[j]] for j in range(i - 19, i + 1)) / 20.0
    vix_prev = {d: (vix_close[vix_dates[i - 1]] if i > 0 else None)
                for i, d in enumerate(vix_dates)}

    rows = []
    sp_returns = {}  # t -> return vs previous S&P session
    for i, (t, p) in enumerate(sp):
        if i == 0:
            continue
        sp_returns[t] = p / sp[i - 1][1] - 1.0
    # realized vol: SD of last 20 returns ending at t (ddof=1) -> needs 21 closes
    sp_realvol = {}
    for i, (t, p) in enumerate(sp):
        if i >= 20:
            window = [sp_returns[sp[j][0]] for j in range(i - 19, i + 1)]
            sp_realvol[t] = statistics.stdev(window)  # sample SD, ddof=1

    for i in range(len(sp) - 1):  # need next S&P session for the outcome
        t, p = sp[i]
        t1, p1 = sp[i + 1]
        part = partition_of(t1)
        if part is None:
            continue
        v_close = vix_close.get(t)
        if v_close is None:  # plan.md: same-date VIX required, no filling
            continue
        v_change = None if vix_prev[t] in (None, 0) else v_close / vix_prev[t] - 1.0
        v_rel = None if t not in vix_mean20 or vix_mean20[t] == 0 else v_close / vix_mean20[t] - 1.0
        sp_ret = sp_returns.get(t)
        sp_vol = sp_realvol.get(t)
        if None in (v_change, v_rel, sp_ret, sp_vol):
            continue  # common-sample mask: all five Model 3 features required
        r_next = p1 / p - 1.0
        rows.append({
            "feature_date": t.isoformat(), "outcome_date": t1.isoformat(),
            "partition": part,
            "vix_close_t": v_close, "vix_change_t": v_change, "vix_relative20_t": v_rel,
            "sp500_return_t": sp_ret, "sp500_realized_vol20_t": sp_vol,
            "r_next": r_next, "y_true": 1 if r_next <= -0.02 else 0,
        })
    return rows


def load_run_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {row["feature_date"]: row for row in csv.DictReader(f)}


def compare(name, run_rows, mine_by_fd, fields):
    mismatches, only_mine, only_run, checked = [], [], [], 0
    for fd, r in run_rows.items():
        m = mine_by_fd.get(fd)
        if m is None:
            only_run.append(fd)
            continue
        checked += 1
        for f_run, f_mine in fields:
            a, b = r.get(f_run), m.get(f_mine)
            if a in (None, "",):
                continue
            try:
                ok = close_eq(float(a), b)
            except (TypeError, ValueError):
                ok = (str(a).strip() == str(b))
            if not ok:
                mismatches.append({"feature_date": fd, "field": f_mine,
                                   "run": a, "mine": b})
    for fd in mine_by_fd:
        if fd not in run_rows:
            only_mine.append(fd)
    return {"comparison": name, "rows_run": len(run_rows), "rows_mine": len(mine_by_fd),
            "overlapping_checked": checked, "value_mismatches": len(mismatches),
            "dates_only_in_run": only_run[:20], "dates_only_in_mine_count": len(only_mine),
            "mismatch_sample": mismatches[:20],
            "dates_only_in_mine_first": only_mine[:10],
            "dates_only_in_run_count": len(only_run)}


def main():
    rows = build()
    mine_by_fd = {r["feature_date"]: r for r in rows}
    with open(os.path.join(OUT, "a03_reconstructed_common_sample.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)

    part_counts = {}
    for r in rows:
        part_counts[r["partition"]] = part_counts.get(r["partition"], 0) + 1
    events = {p: sum(r["y_true"] for r in rows if r["partition"] == p)
              for p in part_counts}
    train_freq = events.get("train") / part_counts.get("train")

    results = {"reconstructed": {
        "rows_total": len(rows),
        "first_feature_date": rows[0]["feature_date"],
        "last_feature_date": rows[-1]["feature_date"],
        "first_outcome_date": rows[0]["outcome_date"],
        "last_outcome_date": rows[-1]["outcome_date"],
        "partition_counts": part_counts, "events": events,
        "train_event_frequency": train_freq,
    }}

    comps = []
    # workflow
    wf = load_run_csv(os.path.join(ROOT, "inputs", "workflow", "data", "derived",
                                   "workflow", "common_sample.csv"))
    fields = [("vix_close_t", "vix_close_t"), ("vix_change_t", "vix_change_t"),
              ("vix_relative20_t", "vix_relative20_t"), ("sp500_return_t", "sp500_return_t"),
              ("sp500_realized_vol20_t", "sp500_realized_vol20_t"), ("r_next", "r_next"),
              ("y_true_file", "y_true"), ("partition", "partition")]
    comps.append(compare("workflow/common_sample.csv", wf, mine_by_fd, fields))

    # agent_a
    aa_f = load_run_csv(os.path.join(ROOT, "inputs", "agent_a", "data", "derived",
                                     "agent_a", "features_reconstructed.csv"))
    fields_a = [("vix_close_t", "vix_close_t"), ("vix_change_t", "vix_change_t"),
                ("vix_relative20_t", "vix_relative20_t"), ("sp500_return_t", "sp500_return_t"),
                ("sp500_realized_vol20_t", "sp500_realized_vol20_t"),
                ("next_day_return", "r_next"), ("y_true", "y_true")]
    comps.append(compare("agent_a/features_reconstructed.csv", aa_f, mine_by_fd, fields_a))
    aa_c = load_run_csv(os.path.join(ROOT, "inputs", "agent_a", "data", "derived",
                                     "agent_a", "common_sample.csv"))
    fields_ac = fields_a + [("partition", "partition")]
    comps.append(compare("agent_a/common_sample.csv", aa_c, mine_by_fd, fields_ac))

    # agent_b
    ab_e = load_run_csv(os.path.join(ROOT, "inputs", "agent_b", "data", "derived",
                                     "agent_b", "eligible_common_sample.csv"))
    fields_b = [("vix_close_t", "vix_close_t"), ("vix_change_t", "vix_change_t"),
                ("vix_relative20_t", "vix_relative20_t"), ("sp500_return_t", "sp500_return_t"),
                ("sp500_realized_vol20_t", "sp500_realized_vol20_t"),
                ("next_day_return", "r_next"), ("y_true", "y_true"),
                ("partition", "partition")]
    comps.append(compare("agent_b/eligible_common_sample.csv", ab_e, mine_by_fd, fields_b))
    ab_m = load_run_csv(os.path.join(ROOT, "inputs", "agent_b", "data", "derived",
                                     "agent_b", "modelling_dataset.csv"))
    comps.append(compare("agent_b/modelling_dataset.csv", ab_m, mine_by_fd, fields_b))

    results["comparisons"] = comps
    with open(os.path.join(OUT, "a03_summary.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
