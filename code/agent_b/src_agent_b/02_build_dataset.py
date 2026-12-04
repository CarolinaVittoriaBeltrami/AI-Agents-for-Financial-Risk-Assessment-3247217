"""Agent B — Stage 1, step 2: build the modelling dataset.

Run: uv run python src/agent_b/02_build_dataset.py

Takes the recomputed, audited common sample from step 1 and writes one
chronological dataset containing the five Model 3 features, the three
pre-specified targets (-2% primary, -1.5% and -3% robustness) and the
partition label.

Every integrity check runs before anything is written. If any check fails, the
script writes failure evidence to the requested failure directory and exits
non-zero without creating `modelling_dataset.csv`.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_common as rc  # noqa: E402
import audit_checks as ac  # noqa: E402

TOL = 1e-9


def main() -> None:
    parser = argparse.ArgumentParser(description="Agent B modelling-dataset build.")
    parser.add_argument(
        "--failure-dir",
        type=Path,
        default=None,
        help="where to write failure evidence if any check fails (default: results/agent_b)",
    )
    args = parser.parse_args()

    der = rc.derived_dir()
    res = rc.results_dir()
    failure_dir = args.failure_dir or res
    failure_dir.mkdir(parents=True, exist_ok=True)

    failures: list[dict] = []

    def add_failure(check: str, detail: str, rows: int = 0) -> None:
        failures.append(ac.failure(check, detail, rows))
        print(f"[FAIL] {check}: {detail}")

    sp = rc.load_sp500()
    vix = rc.load_vix()
    built = rc.build_features(sp, vix, verbose=True)

    eligible = built.loc[rc.eligibility_mask(built, verbose=True)].copy()
    eligible = eligible.sort_values("outcome_date").reset_index(drop=True)
    eligible["partition"] = rc.assign_partition(eligible["outcome_date"])

    if eligible["partition"].isna().any():
        add_failure("unassigned_partition", "rows outside every declared chronological split",
                    int(eligible["partition"].isna().sum()))

    # Cross-check the recomputed sample against the supplied package.
    tv = pd.read_csv(rc.inputs_dir() / "train_validation.csv")
    for c in ["feature_date", "outcome_date"]:
        tv[c] = pd.to_datetime(tv[c], format="%Y-%m-%d")

    for fail in ac.check_frame(tv, "analyst package", require_labels=True):
        add_failure(fail["check"], fail["detail"], fail["rows"])
    for fail in ac.check_frame(eligible, "recomputed sample", require_labels=False):
        add_failure(fail["check"], fail["detail"], fail["rows"])
    for fail in ac.check_alignment(tv, eligible, tol=TOL):
        add_failure(fail["check"], fail["detail"], fail["rows"])

    _chk = tv[["feature_date", "outcome_date"] + rc.FEATURES_ALL].merge(
        eligible[["feature_date", "outcome_date"] + rc.FEATURES_ALL],
        on=["feature_date", "outcome_date"],
        how="inner",
        suffixes=("_pkg", "_calc"),
    )
    if len(_chk):
        max_diff = max(
            float(np.max(np.abs(_chk[f"{f}_pkg"].to_numpy(float) - _chk[f"{f}_calc"].to_numpy(float))))
            for f in rc.FEATURES_ALL
        )
    else:
        max_diff = float("nan")
    print(f"\n[verify] package rows={len(tv)}, recomputed rows={len(eligible)}")
    print(f"[verify] max absolute feature diff={max_diff:.3e}")

    # Labels for the three pre-specified thresholds (inclusive comparisons).
    for thr in (rc.PRIMARY_THRESHOLD, *rc.ROBUSTNESS_THRESHOLDS):
        col = f"y_{abs(thr) * 100:.1f}".replace(".", "p")
        eligible[col] = (eligible["next_day_return"] <= thr).astype(int)
        print(f"[label] {col}: <= {thr:.3f} -> {int(eligible[col].sum())} events")

    eligible["y_true"] = eligible["y_2p0"]

    for col in ["y_true", "y_1p5", "y_2p0", "y_3p0"]:
        bad = int((~eligible[col].isin([0, 1])).sum())
        if bad:
            add_failure("non_binary_target", f"{col}: {bad} values outside {{0, 1}}", bad)
    if not eligible["y_1p5"].ge(eligible["y_2p0"]).all() or not eligible["y_2p0"].ge(eligible["y_3p0"]).all():
        add_failure("threshold_labels_inconsistent",
                    "event sets are not nested: -1.5% must contain -2.0%, which must contain -3.0%")

    keep = (
        ["feature_date", "outcome_date", "partition"]
        + rc.FEATURES_ALL
        + ["next_day_return", "y_true", "y_1p5", "y_2p0", "y_3p0"]
    )
    dataset = eligible[keep].copy()
    dataset = dataset.sort_values("outcome_date").reset_index(drop=True)

    print("\n[partitions] rows and events per threshold")
    rows = []
    for thr_col in ["y_1p5", "y_2p0", "y_3p0"]:
        for part in ["train", "validation"]:
            sub = dataset[dataset["partition"] == part]
            rows.append(
                {
                    "threshold": thr_col,
                    "partition": part,
                    "rows": int(len(sub)),
                    "events": int(sub[thr_col].sum()),
                    "event_rate": round(float(sub[thr_col].mean()), 6),
                }
            )
    counts = pd.DataFrame(rows)
    print(counts.to_string(index=False))

    if failures:
        fail_path = failure_dir / "build_dataset_failures.csv"
        pd.DataFrame(failures).to_csv(fail_path, index=False)
        print(f"\n[FAIL] {len(failures)} integrity check(s) failed.")
        print(f"[FAIL] evidence -> {fail_path}")
        print("[STOP] modelling_dataset.csv was NOT written.")
        raise SystemExit(1)

    dataset.to_csv(der / "modelling_dataset.csv", index=False)
    counts.to_csv(res / "partition_counts.csv", index=False)

    # A compact integrity fingerprint used by the modelling step.
    fp = {
        "rows": int(len(dataset)),
        "first_outcome_date": str(dataset["outcome_date"].min().date()),
        "last_outcome_date": str(dataset["outcome_date"].max().date()),
        "max_feature_diff_vs_package": max_diff,
        "seed": rc.SEED,
    }
    pd.Series(fp).to_csv(res / "dataset_fingerprint.csv", header=["value"])
    print(f"\n[done] {len(dataset)} rows written to data/derived/agent_b/modelling_dataset.csv")


if __name__ == "__main__":
    main()
