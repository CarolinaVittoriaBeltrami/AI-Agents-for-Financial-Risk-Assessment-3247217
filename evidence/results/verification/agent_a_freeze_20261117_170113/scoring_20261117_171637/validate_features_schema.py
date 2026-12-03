"""Researcher-support schema validator for the controlled test-feature copy.

Prints STRUCTURAL AGGREGATES ONLY (row counts, date bounds, parse/finiteness
counts). It never prints feature values, distributions or any outcome data.
Usage: python validate_features_schema.py <features_csv>
"""
import sys

import numpy as np
import pandas as pd

EXPECTED = [
    "feature_date",
    "outcome_date",
    "vix_close_t",
    "vix_change_t",
    "vix_relative20_t",
    "sp500_return_t",
    "sp500_realized_vol20_t",
]
FORBIDDEN = {"y_true", "y15", "y30", "y", "outcome", "fwd_return", "return_fwd", "target"}


def main() -> int:
    path = sys.argv[1]
    df = pd.read_csv(path)
    print(f"rows: {len(df)}")
    print(f"columns: {list(df.columns)}")
    print(f"schema_exact_match: {list(df.columns) == EXPECTED}")
    forbidden_present = [c for c in df.columns if c.lower() in FORBIDDEN]
    print(f"forbidden_outcome_like_columns: {forbidden_present if forbidden_present else 'none'}")

    fdt = pd.to_datetime(df["feature_date"], errors="coerce")
    odt = pd.to_datetime(df["outcome_date"], errors="coerce")
    print(f"feature_date_parse_failures: {int(fdt.isna().sum())}")
    print(f"outcome_date_parse_failures: {int(odt.isna().sum())}")
    print(f"feature_date_unique: {bool(fdt.is_unique)} ({fdt.nunique()} distinct)")
    print(f"outcome_date_unique: {bool(odt.is_unique)} ({odt.nunique()} distinct)")
    print(f"feature_date_min: {fdt.min().date()}  feature_date_max: {fdt.max().date()}")
    print(f"outcome_date_min: {odt.min().date()}  outcome_date_max: {odt.max().date()}")
    print(f"outcome_dates_within_2021_01_01_to_2025_12_31: {bool(((odt >= '2021-01-01') & (odt <= '2025-12-31')).all())}")
    print(f"outcome_after_feature_all_rows: {bool((odt > fdt).all())}")
    print(f"rows_chronological_by_feature_date: {bool(fdt.is_monotonic_increasing)}")
    print(f"feature_outcome_pair_unique: {not df.duplicated(['feature_date', 'outcome_date']).any()}")

    for col in EXPECTED[2:]:
        coerced = pd.to_numeric(df[col], errors="coerce")
        vals = coerced.to_numpy(dtype=float)
        non_finite = int((~np.isfinite(vals)).sum())
        print(f"{col}: non_numeric_or_missing={int(coerced.isna().sum())} non_finite_total={non_finite}")

    ok = (
        list(df.columns) == EXPECTED
        and not forbidden_present
        and int(fdt.isna().sum()) == 0
        and int(odt.isna().sum()) == 0
        and bool(fdt.is_unique)
        and bool(odt.is_unique)
        and bool(((odt >= "2021-01-01") & (odt <= "2025-12-31")).all())
        and bool((odt > fdt).all())
        and bool(fdt.is_monotonic_increasing)
        and not df.duplicated(["feature_date", "outcome_date"]).any()
        and all(int((~np.isfinite(pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float))).sum()) == 0 for c in EXPECTED[2:])
    )
    print(f"SCHEMA_VALIDATION_PASSED: {ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
