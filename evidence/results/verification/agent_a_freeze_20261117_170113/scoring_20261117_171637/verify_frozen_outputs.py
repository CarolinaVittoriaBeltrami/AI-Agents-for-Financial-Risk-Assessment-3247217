"""Researcher-support verifier for frozen test-prediction outputs.

Structural checks only. Prints schema, row/date agreement with the controlled
input, uniqueness/chronology, probability finiteness and [0,1] bounds (min/max
aggregates), and per-file hash/size/timestamp evidence. Never prints prediction
values beyond those bounds and never prints any outcome data.

Usage: python verify_frozen_outputs.py <features_csv> <out1> <out2> <out3>
"""
import hashlib
import os
import sys
from datetime import datetime

import numpy as np
import pandas as pd

EXPECTED_COLS = ["feature_date", "outcome_date", "p_fixed", "p_sp500_only", "p_model1", "p_model3"]
FORBIDDEN = {"y_true", "y15", "y30", "p_expanding", "brier", "metric", "metrics"}
TARGETS = ["primary", "m15", "m30"]


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    features_path = sys.argv[1]
    outs = sys.argv[2:5]

    feats = pd.read_csv(features_path)
    f_pairs = set(
        map(tuple, pd.DataFrame({
            "f": pd.to_datetime(feats["feature_date"]).dt.strftime("%Y-%m-%d"),
            "o": pd.to_datetime(feats["outcome_date"]).dt.strftime("%Y-%m-%d"),
        }).to_numpy())
    )
    n_expected = len(feats)
    print(f"controlled input rows: {n_expected}")

    all_ok = True
    for target, out in zip(TARGETS, outs):
        print(f"--- target {target}: {out}")
        ok = os.path.exists(out)
        if not ok:
            print("PRESENT: False")
            all_ok = False
            continue
        df = pd.read_csv(out)
        cols_ok = list(df.columns) == EXPECTED_COLS
        forbidden_present = [c for c in df.columns if c.lower() in FORBIDDEN]
        fdt = pd.to_datetime(df["feature_date"], errors="coerce")
        odt = pd.to_datetime(df["outcome_date"], errors="coerce")
        pairs = set(map(tuple, pd.DataFrame({
            "f": fdt.dt.strftime("%Y-%m-%d"),
            "o": odt.dt.strftime("%Y-%m-%d"),
        }).to_numpy()))
        checks = {
            "present": True,
            "schema_exact": cols_ok,
            "forbidden_columns": forbidden_present if forbidden_present else "none",
            "rows_match_input": len(df) == n_expected,
            "pairs_match_input_exactly": pairs == f_pairs,
            "feature_dates_unique": bool(fdt.is_unique),
            "outcome_dates_unique": bool(odt.is_unique),
            "chronological_by_feature_date": bool(fdt.is_monotonic_increasing),
            "outcome_after_feature": bool((odt > fdt).all()),
        }
        for c in EXPECTED_COLS[2:]:
            vals = pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float)
            checks[f"{c}_non_finite"] = int((~np.isfinite(vals)).sum())
            checks[f"{c}_min"] = float(np.nanmin(vals))
            checks[f"{c}_max"] = float(np.nanmax(vals))
            checks[f"{c}_in_0_1"] = bool((vals >= 0).all() and (vals <= 1).all() and (~np.isfinite(vals)).sum() == 0)
        local_ok = (
            checks["schema_exact"] and not forbidden_present and checks["rows_match_input"]
            and checks["pairs_match_input_exactly"] and checks["feature_dates_unique"]
            and checks["outcome_dates_unique"] and checks["chronological_by_feature_date"]
            and checks["outcome_after_feature"]
            and all(checks[f"{c}_in_0_1"] for c in EXPECTED_COLS[2:])
        )
        checks["FILE_VERIFIED"] = local_ok
        for k, v in checks.items():
            print(f"  {k}: {v}")
        st = os.stat(out)
        mtime = datetime.fromtimestamp(st.st_mtime).astimezone().strftime("%Y-%m-%dT%H:%M:%S%z")
        print(f"  sha256: {sha256(out)}")
        print(f"  bytes: {st.st_size}")
        print(f"  rows: {len(df)}")
        print(f"  target: {target}")
        print(f"  written_utc_offset: {mtime}")
        all_ok = all_ok and local_ok
    print(f"ALL_OUTPUTS_VERIFIED: {all_ok}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
