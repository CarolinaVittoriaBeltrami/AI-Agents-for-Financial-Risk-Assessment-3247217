"""Reusable data-integrity checks for Agent B's audit and dataset build.

These checks are deliberately pure functions: they take data frames and return
a list of failure records instead of printing or raising. Callers decide when to
abort. This makes the checks directly testable on synthetic data and lets the
audit script collect *all* failures before writing anything.

Failure record keys
-------------------
check : short machine-readable check name
detail: human-readable description of what was wrong
rows  : number of affected rows (0 when not applicable)
"""

from __future__ import annotations

import numpy as np
import pandas as pd

import run_common as rc

DATE_COLUMNS = ["feature_date", "outcome_date"]
LABEL_COLUMNS = ["partition", "y_true"]


def failure(check: str, detail: str, rows: int = 0) -> dict:
    return {"check": check, "detail": detail, "rows": int(rows)}


def _as_dates(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    out = df.copy()
    for col in cols:
        out[col] = pd.to_datetime(out[col], format="%Y-%m-%d", errors="coerce")
    return out


def check_frame(df: pd.DataFrame, name: str, require_labels: bool) -> list[dict]:
    """Structural checks on one data frame.

    Covers required columns, duplicate or missing date pairs, unparseable or
    non-chronological dates, non-finite feature values, and (when the frame
    carries labels) legal partition names and a binary target.
    """
    fails: list[dict] = []
    required = DATE_COLUMNS + rc.FEATURES_ALL + (LABEL_COLUMNS if require_labels else [])
    missing = [c for c in required if c not in df.columns]
    if missing:
        fails.append(failure("missing_columns", f"{name}: missing required columns {missing}"))
        return fails

    if len(df) == 0:
        fails.append(failure("empty_frame", f"{name}: no rows"))
        return fails

    d = _as_dates(df, DATE_COLUMNS)
    for col in DATE_COLUMNS:
        bad = int(d[col].isna().sum())
        if bad:
            fails.append(failure("unparseable_date", f"{name}: {bad} unparseable {col} values", bad))

    dup = int(d.duplicated(subset=DATE_COLUMNS).sum())
    if dup:
        fails.append(
            failure("duplicate_date_pair", f"{name}: {dup} duplicate (feature_date, outcome_date) rows", dup)
        )
    dup_f = int(d["feature_date"].duplicated().sum())
    if dup_f:
        fails.append(failure("duplicate_feature_date", f"{name}: {dup_f} duplicate feature_date values", dup_f))
    dup_o = int(d["outcome_date"].duplicated().sum())
    if dup_o:
        fails.append(failure("duplicate_outcome_date", f"{name}: {dup_o} duplicate outcome_date values", dup_o))

    if d["outcome_date"].notna().all():
        if not d["outcome_date"].is_monotonic_increasing:
            fails.append(failure("unsorted_outcome_date", f"{name}: outcome_date is not chronological"))
        bad_order = int((d["feature_date"] >= d["outcome_date"]).sum())
        if bad_order:
            fails.append(
                failure("feature_not_before_outcome", f"{name}: {bad_order} rows with feature_date >= outcome_date", bad_order)
            )

    for col in rc.FEATURES_ALL:
        vals = pd.to_numeric(df[col], errors="coerce")
        non_numeric = int(vals.isna().sum())
        if non_numeric:
            fails.append(failure("non_numeric_feature", f"{name}: {col} has {non_numeric} non-numeric/missing values", non_numeric))
            continue
        arr = vals.to_numpy(dtype=float)
        non_finite = int((~np.isfinite(arr)).sum())
        if non_finite:
            fails.append(failure("non_finite_feature", f"{name}: {col} has {non_finite} non-finite values", non_finite))

    if require_labels:
        parts = set(df["partition"].astype(str).unique())
        illegal = sorted(parts - {"train", "validation"})
        if illegal:
            fails.append(failure("illegal_partition", f"{name}: unexpected partition labels {illegal}"))
        y = pd.to_numeric(df["y_true"], errors="coerce")
        bad_y = int((~y.isin([0, 1])).sum())
        if bad_y:
            fails.append(failure("non_binary_target", f"{name}: {bad_y} y_true values outside {0, 1}", bad_y))
    return fails


def check_alignment(pkg: pd.DataFrame, calc: pd.DataFrame, tol: float = 1e-9) -> list[dict]:
    """Compare the supplied package with the independently recomputed sample.

    Checks date-pair coverage in both directions, recomputed feature values,
    the target implied by the recomputed next-day return, and the partition
    assignment. `calc` must carry `next_day_return`.
    """
    fails: list[dict] = []
    key = DATE_COLUMNS

    p = pkg.copy()
    c = calc.copy()
    if not set(key).issubset(p.columns) or not set(key).issubset(c.columns):
        fails.append(failure("missing_date_key", "package or recomputation lacks the date key columns"))
        return fails

    p["feature_date"] = pd.to_datetime(p["feature_date"], format="%Y-%m-%d", errors="coerce")
    p["outcome_date"] = pd.to_datetime(p["outcome_date"], format="%Y-%m-%d", errors="coerce")
    c["feature_date"] = pd.to_datetime(c["feature_date"], format="%Y-%m-%d", errors="coerce")
    c["outcome_date"] = pd.to_datetime(c["outcome_date"], format="%Y-%m-%d", errors="coerce")

    joined = p.merge(
        c[key + rc.FEATURES_ALL + ["next_day_return"]],
        on=key,
        how="outer",
        suffixes=("_pkg", "_calc"),
        indicator=True,
    )
    only_pkg = int((joined["_merge"] == "left_only").sum())
    only_calc = int((joined["_merge"] == "right_only").sum())
    if only_pkg:
        fails.append(failure("date_pairs_only_in_package", f"{only_pkg} package date pairs absent from recomputation", only_pkg))
    if only_calc:
        fails.append(failure("date_pairs_only_in_recomputation", f"{only_calc} recomputed date pairs absent from package", only_calc))

    both = joined[joined["_merge"] == "both"]
    if len(both) == 0:
        fails.append(failure("no_overlap", "package and recomputation share no date pairs"))
        return fails

    for feat in rc.FEATURES_ALL:
        a = pd.to_numeric(both[f"{feat}_pkg"], errors="coerce").to_numpy(dtype=float)
        b = pd.to_numeric(both[f"{feat}_calc"], errors="coerce").to_numpy(dtype=float)
        diff = np.abs(a - b)
        bad = int(np.sum(~(diff <= tol)))
        if bad:
            fails.append(
                failure(
                    "feature_discrepancy",
                    f"{feat}: {bad} rows differ by more than {tol:g} (max {np.nanmax(diff):.3e})",
                    bad,
                )
            )

    if "y_true" in both.columns:
        if "next_day_return_calc" in both.columns:
            nxt = both["next_day_return_calc"].to_numpy(dtype=float)
        elif "next_day_return" in both.columns:
            nxt = both["next_day_return"].to_numpy(dtype=float)
        else:
            nxt = None
        if nxt is not None:
            calc_y = (nxt <= rc.PRIMARY_THRESHOLD).astype(int)
            pkg_y = pd.to_numeric(both["y_true"], errors="coerce").to_numpy()
            bad = int(np.sum(calc_y != pkg_y))
            if bad:
                fails.append(failure("target_mismatch", f"{bad} rows where y_true disagrees with the recomputed return", bad))

    if "partition" in both.columns:
        calc_part = rc.assign_partition(both["outcome_date"]).astype(str)
        pkg_part = both["partition"].astype(str)
        bad = int(np.sum(calc_part.to_numpy() != pkg_part.to_numpy()))
        if bad:
            fails.append(failure("partition_mismatch", f"{bad} rows with a partition label that contradicts the split rule", bad))

    return fails

