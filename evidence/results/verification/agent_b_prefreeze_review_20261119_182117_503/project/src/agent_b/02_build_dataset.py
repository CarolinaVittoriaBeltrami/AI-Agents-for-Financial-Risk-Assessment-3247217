"""Agent B — Stage 1, step 2: build the modelling dataset.

Run: uv run python src/agent_b/02_build_dataset.py

Takes the recomputed, audited common sample from step 1 and writes one
chronological dataset containing the five Model 3 features, the three
pre-specified targets (-2% primary, -1.5% and -3% robustness) and the
partition label. Verifies that the recomputed features still match the
supplied analyst package before the labels are added.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_common as rc  # noqa: E402


def main() -> None:
    der = rc.derived_dir()
    res = rc.results_dir()

    sp = rc.load_sp500()
    vix = rc.load_vix()
    built = rc.build_features(sp, vix, verbose=True)

    eligible = built.loc[rc.eligibility_mask(built, verbose=True)].copy()
    eligible = eligible.sort_values("outcome_date").reset_index(drop=True)
    eligible["partition"] = rc.assign_partition(eligible["outcome_date"])

    if eligible["partition"].isna().any():
        raise SystemExit("STOP: unassigned partition rows found.")

    # Cross-check against the supplied package (dates and features).
    tv = pd.read_csv(rc.inputs_dir() / "train_validation.csv")
    for c in ["feature_date", "outcome_date"]:
        tv[c] = pd.to_datetime(tv[c], format="%Y-%m-%d")
    chk = tv[["feature_date", "outcome_date"] + rc.FEATURES_ALL].merge(
        eligible[["feature_date", "outcome_date"] + rc.FEATURES_ALL],
        on=["feature_date", "outcome_date"],
        how="outer",
        suffixes=("_pkg", "_calc"),
        indicator=True,
    )
    n_left = int((chk["_merge"] == "left_only").sum())
    n_right = int((chk["_merge"] == "right_only").sum())
    both = chk[chk["_merge"] == "both"]
    max_diff = max(
        float(np.max(np.abs(both[f"{f}_pkg"].to_numpy(float) - both[f"{f}_calc"].to_numpy(float))))
        for f in rc.FEATURES_ALL
    )
    print(f"\n[verify] package rows={len(tv)}, recomputed rows={len(eligible)}")
    print(f"[verify] date pairs only in package={n_left}, only in recomputation={n_right}")
    print(f"[verify] max absolute feature diff={max_diff:.3e}")
    if n_left or n_right or max_diff > 1e-9:
        raise SystemExit("STOP: recomputed dataset does not reproduce the analyst package.")

    # Labels for the three pre-specified thresholds (inclusive comparisons).
    for thr in (rc.PRIMARY_THRESHOLD, *rc.ROBUSTNESS_THRESHOLDS):
        col = f"y_{abs(thr) * 100:.1f}".replace(".", "p")
        eligible[col] = (eligible["next_day_return"] <= thr).astype(int)
        print(f"[label] {col}: <= {thr:.3f} -> {int(eligible[col].sum())} events")

    eligible["y_true"] = eligible["y_2p0"]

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
