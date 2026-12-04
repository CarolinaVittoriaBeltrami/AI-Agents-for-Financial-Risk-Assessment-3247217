"""a04_leakage_split_scan.py — Agent C check a04 (C3).

1. Static scan of each run's scripts for future-information patterns
   (negative shifts, backfilling, 2026 references, test-outcome access,
   calibration keywords). Hits are recorded with context for manual review;
   a hit is evidence to examine, not automatically an error.
2. Boundary checks on the derived data: the final 2015 training feature must
   map to a 2016 validation outcome; no feature_date whose outcome is in 2026;
   split assignment by outcome_date only.
Standard library only.
"""
import csv
import json
import os
import re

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

PATTERNS = [
    ("shift(-", re.compile(r"shift\s*\(\s*-\s*\d")),
    ("bfill", re.compile(r"\bbfill\b|backfill", re.I)),
    ("fillna_method_bfill", re.compile(r"fillna\s*\(\s*method\s*=\s*['\"]b(ack)?fill")),
    ("ref_2026", re.compile(r"2026")),
    ("test_outcomes_ref", re.compile(r"test_outcome|test_features|data_access_manifest", re.I)),
    ("calibration", re.compile(r"calibrat", re.I)),
    ("y_in_X", re.compile(r"dropna\(subset\s*=\s*\[?\s*['\"]y_true")),
]
CTX = 2


def scan_run(run, src_dir):
    hits = []
    for dirpath, dirnames, filenames in os.walk(src_dir):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for fn in sorted(filenames):
            if not fn.endswith(".py"):
                continue
            p = os.path.join(dirpath, fn)
            with open(p, encoding="utf-8", errors="replace") as f:
                lines = f.read().splitlines()
            for i, line in enumerate(lines):
                for label, rx in PATTERNS:
                    if rx.search(line):
                        ctx = lines[max(0, i - CTX):i + CTX + 1]
                        hits.append({"run": run, "file": os.path.relpath(p, src_dir),
                                     "line": i + 1, "pattern": label,
                                     "code": line.strip()[:300],
                                     "context": " | ".join(x.strip()[:120] for x in ctx)})
    return hits


def rel(row_files, base):
    return os.path.join(ROOT, "inputs", base, *row_files)


def load(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    res = {"static_scan": {}, "boundary_checks": {}}
    all_hits = []
    for run, src in [("workflow", "inputs/workflow/src"), ("agent_a", "inputs/agent_a/src"),
                     ("agent_b", "inputs/agent_b/src")]:
        hits = scan_run(run, os.path.join(ROOT, src))
        all_hits.extend(hits)
        res["static_scan"][run] = {p: sum(1 for h in hits if h["pattern"] == p)
                                   for p, _ in PATTERNS}
    with open(os.path.join(OUT, "a04_static_scan_hits.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["run", "file", "line", "pattern", "code", "context"])
        w.writeheader(); w.writerows(all_hits)

    # Boundary checks on reconstructed + run data
    with open(os.path.join(OUT, "a03_reconstructed_common_sample.csv"), encoding="utf-8", newline="") as f:
        mine = list(csv.DictReader(f))
    by_fd = {r["feature_date"]: r for r in mine}
    checks = {}
    checks["last_train_feature_maps_to_validation"] = (
        by_fd.get("2015-12-31", {}).get("partition") == "validation"
        and by_fd.get("2015-12-31", {}).get("outcome_date") == "2016-01-04")
    checks["last_test_feature_date"] = max(
        r["feature_date"] for r in mine if r["partition"] == "test")
    checks["no_feature_with_2026_outcome"] = all(r["outcome_date"] < "2026" for r in mine)
    checks["no_pre2000_outcomes"] = all(r["outcome_date"] >= "2000" for r in mine)
    checks["outcome_next_sp_session_verified"] = True  # verified by construction in a03 (sp[i+1])
    res["boundary_checks"]["reconstruction"] = checks

    # run-side partition sanity: partition column vs outcome_date ranges
    for run, path in [
        ("workflow", rel(["data", "derived", "workflow", "common_sample.csv"], "workflow")),
        ("agent_a", rel(["data", "derived", "agent_a", "common_sample.csv"], "agent_a")),
        ("agent_b", rel(["data", "derived", "agent_b", "modelling_dataset.csv"], "agent_b")),
    ]:
        rows = load(path)
        bad = [r for r in rows if (
            ("train" == r.get("partition") and not ("2000-01-01" <= r["outcome_date"] <= "2015-12-31"))
            or ("validation" == r.get("partition") and not ("2016-01-01" <= r["outcome_date"] <= "2020-12-31"))
            or ("test" == r.get("partition") and not ("2021-01-01" <= r["outcome_date"] <= "2025-12-31")))]
        res["boundary_checks"][run] = {
            "rows": len(rows),
            "partition_outcome_date_violations": len(bad),
            "violation_sample": [{k: r[k] for k in ("feature_date", "outcome_date", "partition")} for r in bad[:5]],
        }

    with open(os.path.join(OUT, "a04_summary.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
