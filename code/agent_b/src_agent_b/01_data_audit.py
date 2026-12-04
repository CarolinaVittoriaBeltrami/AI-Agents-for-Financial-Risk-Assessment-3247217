"""Agent B — Stage 1, step 1: independent audit of the restricted inputs.

Run: uv run python src/agent_b/01_data_audit.py

Purpose
-------
Re-verify, from the restricted input files alone, every data-integrity claim
that plan.md and data/README.md require an independent run to confirm, and
rebuild the five Model 3 features and the target from the two history files
in order to diff them against the supplied `analyst_inputs/train_validation.csv`.

Nothing here reads test data, raw full-period files or any other run's output.
All outputs are written to data/derived/agent_b/ and results/agent_b/audit/.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_common as rc  # noqa: E402
import audit_checks as ac  # noqa: E402

TOL = 1e-9


def section(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def main() -> None:
    parser = argparse.ArgumentParser(description="Agent B restricted-input data audit.")
    parser.add_argument(
        "--failure-dir",
        type=Path,
        default=None,
        help="where to write failure evidence if any check fails (default: results/agent_b/audit)",
    )
    args = parser.parse_args()

    out_dir = rc.results_dir() / "audit"
    out_dir.mkdir(parents=True, exist_ok=True)
    failure_dir = args.failure_dir or out_dir
    failure_dir.mkdir(parents=True, exist_ok=True)
    der = rc.derived_dir()

    failures: list[dict] = []

    def add_failure(check: str, detail: str, rows: int = 0) -> None:
        failures.append(ac.failure(check, detail, rows))
        print(f"[FAIL] {check}: {detail}")

    summary: list[dict] = []
    exclusions: list[dict] = []

    def add_summary(metric: str, value, note: str = "") -> None:
        summary.append({"metric": metric, "value": value, "note": note})
        print(f"  {metric}: {value}" + (f"  ({note})" if note else ""))

    def add_excl(step: str, before: int, after: int, reason: str) -> None:
        exclusions.append(
            {
                "step": step,
                "rows_before": int(before),
                "rows_after": int(after),
                "rows_removed": int(before - after),
                "reason": reason,
            }
        )
        print(f"[filter] {step}: before={before} after={after} removed={before - after} :: {reason}")

    # ------------------------------------------------------------------
    section("A. Structural audit of the restricted source copies")
    # ------------------------------------------------------------------
    sp_path = rc.inputs_dir() / "sp500_history_to_2020.csv"
    vix_path = rc.inputs_dir() / "vix_history_to_2020.csv"
    tv_path = rc.inputs_dir() / "train_validation.csv"

    raw_sp_lines = sp_path.read_text(encoding="utf-8").splitlines()
    raw_vix_lines = vix_path.read_text(encoding="utf-8").splitlines()

    add_summary("sp500_source_lines_including_3_header_lines", len(raw_sp_lines))
    add_summary("sp500_metadata_lines_skipped", 2, "ticker row and repeated header stub")
    add_summary("vix_source_lines_including_header", len(raw_vix_lines))
    print("  sp500 header row:", raw_sp_lines[0])
    print("  sp500 line 2    :", raw_sp_lines[1])
    print("  sp500 line 3    :", raw_sp_lines[2])
    print("  vix header row  :", raw_vix_lines[0])

    sp = rc.load_sp500(sp_path)
    vix = rc.load_vix(vix_path)

    add_summary("sp500_rows_parsed", len(sp))
    add_summary("sp500_columns", sp.shape[1], ",".join(sp.columns))
    add_summary("vix_rows_parsed", len(vix))
    add_summary("vix_original_columns", 5, "DATE, OPEN, HIGH, LOW, CLOSE")
    add_summary("sp500_first_date", str(sp["date"].min().date()))
    add_summary("sp500_last_date", str(sp["date"].max().date()))
    add_summary("vix_first_date", str(vix["date"].min().date()))
    add_summary("vix_last_date", str(vix["date"].max().date()))

    add_summary("sp500_duplicate_dates", int(sp["date"].duplicated().sum()))
    add_summary("vix_duplicate_dates", int(vix["date"].duplicated().sum()))
    add_summary("sp500_date_sorted_and_unique", bool(sp["date"].is_monotonic_increasing and sp["date"].is_unique))
    add_summary("vix_date_sorted_and_unique", bool(vix["date"].is_monotonic_increasing and vix["date"].is_unique))

    sp_explicit_na = int(sp.isna().sum().sum())
    vix_explicit_na = int(vix[["OPEN", "HIGH", "LOW", "vix_close_t"]].isna().sum().sum())
    add_summary("sp500_explicit_missing_cells", sp_explicit_na)
    add_summary("vix_explicit_missing_cells", vix_explicit_na)

    close_adj_equal = bool(np.allclose(sp["Close"], sp["Adj Close"], rtol=0, atol=0))
    add_summary("sp500_close_equals_adj_close", close_adj_equal, "primary analysis uses Close")
    add_summary("sp500_min_close_level", float(sp["Close"].min()))
    add_summary("sp500_nonpositive_close_levels", int((sp["Close"] <= 0).sum()))
    add_summary("vix_min_close_level", float(vix["vix_close_t"].min()))
    add_summary("vix_nonpositive_close_levels", int((vix["vix_close_t"] <= 0).sum()))

    zero_volume = sp.loc[sp["Volume"] == 0, "date"]
    add_summary("sp500_zero_volume_observations", len(zero_volume),
                ", ".join(str(d.date()) for d in zero_volume) or "none in restricted window")

    # VIX OHLC ordering anomalies (documented, never repaired).
    ohlc_bad = (
        (vix["HIGH"] < vix["LOW"])
        | (vix["HIGH"] < vix[["OPEN", "vix_close_t"]].max(axis=1))
        | (vix["LOW"] > vix[["OPEN", "vix_close_t"]].min(axis=1))
    )
    vix_bad = vix.loc[ohlc_bad].copy()
    add_summary("vix_ohlc_ordering_anomalies_restricted_window", int(len(vix_bad)))
    vix_bad_in_period = vix_bad[
        (vix_bad["date"] >= rc.OUTCOME_PERIOD_START) & (vix_bad["date"] <= rc.OUTCOME_PERIOD_END)
    ]
    add_summary("vix_ohlc_ordering_anomalies_2000_2020", int(len(vix_bad_in_period)))
    add_summary("vix_close_missing_on_anomaly_dates", int(vix_bad["vix_close_t"].isna().sum()))
    if len(vix_bad):
        vix_bad[["date", "OPEN", "HIGH", "LOW", "vix_close_t"]].to_csv(
            out_dir / "audit_vix_ohlc_anomalies.csv", index=False
        )

    # ------------------------------------------------------------------
    section("B. Exact-date alignment between the two restricted sources")
    # ------------------------------------------------------------------
    sp_dates = set(sp["date"])
    vix_dates = set(vix["date"])
    missing_vix = sorted(sp_dates - vix_dates)
    vix_only = sorted(vix_dates - sp_dates)
    add_summary("sp500_sessions_without_same_date_vix", len(missing_vix))
    add_summary("vix_observations_without_sp500_session", len(vix_only),
                "expected: VIX-only sessions and pre-2000 history")
    add_summary("vix_only_dates_before_2000", sum(1 for d in vix_only if d < rc.OUTCOME_PERIOD_START))
    if missing_vix:
        pd.DataFrame({"missing_vix_date": missing_vix}).to_csv(
            out_dir / "audit_missing_vix_dates.csv", index=False
        )

    # ------------------------------------------------------------------
    section("C. Rebuild features and target, then diff against the supplied package")
    # ------------------------------------------------------------------
    built = rc.build_features(sp, vix, verbose=True)

    # Row accounting through the eligibility pipeline.
    n_raw = len(built)
    add_summary("built_rows_all_sp500_sessions", n_raw)
    has_prev_sp = built["sp500_return_t"].notna()
    add_excl(
        "S&P 500 daily return requires a previous S&P session",
        n_raw,
        int(has_prev_sp.sum()),
        "no previous observed S&P 500 close (First session 2000-01-03)",
    )
    n_after_ret = int(has_prev_sp.sum())
    has_vol = built["sp500_realized_vol20_t"].notna()
    add_excl(
        "S&P 500 realized vol20 requires 20 valid returns (21 closes)",
        n_after_ret,
        int(has_vol.sum()),
        "trailing 20-return window incomplete; no partial-window imputation",
    )
    n_after_vol = int(has_vol.sum())
    has_vix_feats = built[["vix_close_t", "vix_change_t", "vix_relative20_t"]].notna().all(axis=1)
    add_excl(
        "VIX level, change and relative20 all present on the feature date",
        n_after_vol,
        int((has_vol & has_vix_feats).sum()),
        "same-date VIX observation or VIX history window unavailable",
    )
    n_after_vix = int((has_vol & has_vix_feats).sum())
    has_next = built["next_day_return"].notna() & built["outcome_date"].notna()
    add_excl(
        "next-session outcome observable",
        n_after_vix,
        int((has_vol & has_vix_feats & has_next).sum()),
        "no later S&P session in the restricted window (final session has no outcome)",
    )
    n_after_next = int((has_vol & has_vix_feats & has_next).sum())

    mask_period = (built["outcome_date"] >= rc.OUTCOME_PERIOD_START) & (
        built["outcome_date"] <= rc.OUTCOME_PERIOD_END
    )
    add_excl(
        "outcome_date inside 2000-01-01..2025-12-31",
        n_after_next,
        int((has_vol & has_vix_feats & has_next & mask_period).sum()),
        "outcome outside the permitted period",
    )

    eligible = built.loc[rc.eligibility_mask(built, verbose=True)].copy()
    eligible = eligible.sort_values("outcome_date").reset_index(drop=True)
    eligible["partition"] = rc.assign_partition(eligible["outcome_date"])
    eligible["y_true"] = (eligible["next_day_return"] <= rc.PRIMARY_THRESHOLD).astype(int)
    add_summary("eligible_common_sample_rows", len(eligible))
    add_summary("first_eligible_feature_date", str(eligible["feature_date"].min().date()))
    add_summary("first_eligible_outcome_date", str(eligible["outcome_date"].min().date()))
    add_summary("last_eligible_feature_date", str(eligible["feature_date"].max().date()))
    add_summary("last_eligible_outcome_date", str(eligible["outcome_date"].max().date()))
    all_sessions = np.sort(built["feature_date"].to_numpy(dtype="datetime64[ns]"))
    pos = np.searchsorted(all_sessions, eligible["feature_date"].to_numpy(dtype="datetime64[ns]"))
    nxt = np.where(
        pos + 1 < len(all_sessions),
        all_sessions[np.minimum(pos + 1, len(all_sessions) - 1)],
        np.datetime64("NaT", "ns"),
    )
    next_ok = bool((nxt == eligible["outcome_date"].to_numpy()).all())
    add_summary("outcome_date_is_immediate_next_sp500_session", next_ok,
                "checked against the ordered restricted S&P session calendar")
    if not next_ok:
        bad = int((nxt != eligible["outcome_date"].to_numpy()).sum())
        add_failure("outcome_not_next_session",
                    f"{bad} rows where outcome_date is not the immediate next S&P session", bad)

    # Structural checks on the recomputed sample before it is compared.
    for fail in ac.check_frame(eligible, "recomputed sample", require_labels=True):
        add_failure(fail["check"], fail["detail"], fail["rows"])

    # Diff against analyst_inputs/train_validation.csv.
    tv = pd.read_csv(tv_path)
    for c in ["feature_date", "outcome_date"]:
        tv[c] = pd.to_datetime(tv[c], format="%Y-%m-%d")
    for fail in ac.check_frame(tv, "analyst package", require_labels=True):
        add_failure(fail["check"], fail["detail"], fail["rows"])
    add_summary("package_rows", len(tv))
    add_summary("package_first_feature_date", str(tv["feature_date"].min().date()))
    add_summary("package_last_outcome_date", str(tv["outcome_date"].max().date()))

    comp_rows = []
    key = ["feature_date", "outcome_date"]
    joined = tv.merge(
        eligible[key + rc.FEATURES_ALL + ["next_day_return", "y_true"]],
        on=key,
        how="outer",
        suffixes=("_pkg", "_calc"),
        indicator=True,
    )
    add_summary("date_pairs_only_in_package", int((joined["_merge"] == "left_only").sum()))
    add_summary("date_pairs_only_in_recomputation", int((joined["_merge"] == "right_only").sum()))

    both = joined[joined["_merge"] == "both"]
    for feat in rc.FEATURES_ALL:
        a = both[f"{feat}_pkg"].to_numpy(dtype=float)
        b = both[f"{feat}_calc"].to_numpy(dtype=float)
        diff = np.abs(a - b)
        comp_rows.append(
            {
                "feature": feat,
                "n_compared": int(len(diff)),
                "max_abs_diff": float(np.max(diff)) if len(diff) else float("nan"),
                "mean_abs_diff": float(np.mean(diff)) if len(diff) else float("nan"),
                "n_diff_gt_1e-9": int((diff > TOL).sum()),
                "matches_within_1e-9": bool(np.all(diff <= TOL)) if len(diff) else False,
            }
        )
    comp = pd.DataFrame(comp_rows)
    print(comp.to_string(index=False))
    comp.to_csv(out_dir / "audit_feature_comparison.csv", index=False)

    calc_y = (both["next_day_return"].to_numpy(dtype=float) <= rc.PRIMARY_THRESHOLD).astype(int)
    pkg_y = both["y_true_pkg"].to_numpy(dtype=int)
    add_summary("target_mismatch_count_vs_recomputed_return", int((calc_y != pkg_y).sum()))

    # Independent partition check on the package.
    pkg_part = rc.assign_partition(tv["outcome_date"])
    add_summary("package_partition_mismatch_count", int((pkg_part != tv["partition"]).sum()))

    # Full alignment checks: duplicate/missing date pairs, feature values,
    # target and partition labels.
    for fail in ac.check_alignment(tv, eligible, tol=TOL):
        add_failure(fail["check"], fail["detail"], fail["rows"])

    # Abort before any downstream diagnostic that assumes unique date pairs.
    if failures:
        pd.DataFrame(summary).to_csv(out_dir / "audit_summary.csv", index=False)
        pd.DataFrame(exclusions).to_csv(out_dir / "audit_exclusions.csv", index=False)
        fail_path = failure_dir / "audit_failures.csv"
        pd.DataFrame(failures).to_csv(fail_path, index=False)
        print(f"\n[FAIL] {len(failures)} integrity check(s) failed.")
        print(f"[FAIL] evidence -> {fail_path}")
        print("[STOP] production derived datasets were NOT written.")
        raise SystemExit(1)

    add_summary("package_train_rows", int((tv["partition"] == "train").sum()))
    add_summary("package_validation_rows", int((tv["partition"] == "validation").sum()))
    add_summary("package_unknown_partition_rows", int(tv["partition"].isna().sum()))
    add_summary("package_train_events", int(tv.loc[tv["partition"] == "train", "y_true"].sum()))
    add_summary("package_validation_events", int(tv.loc[tv["partition"] == "validation", "y_true"].sum()))
    add_summary("package_train_event_rate", round(float(
        tv.loc[tv["partition"] == "train", "y_true"].mean()), 6))
    add_summary("package_validation_event_rate", round(float(
        tv.loc[tv["partition"] == "validation", "y_true"].mean()), 6))

    # Crisis-period retention check: eligible rows per key calendar year.
    for year in (2008, 2011, 2018, 2020):
        n_year = int((eligible["outcome_date"].dt.year == year).sum())
        add_summary(f"eligible_rows_outcome_year_{year}", n_year,
                    "crisis and stress periods are retained, not filtered")

    # Threshold audit: how many events each threshold would yield.
    thr_rows = []
    for thr in (rc.PRIMARY_THRESHOLD, *rc.ROBUSTNESS_THRESHOLDS):
        # next_day_return is not shipped in the package; rebuild it from the recomputation.
        j = tv[key].merge(
            eligible[key + ["next_day_return"]], on=key, how="left", validate="one_to_one"
        )
        yall = (j["next_day_return"].to_numpy() <= thr).astype(int)
        part = tv["partition"].to_numpy()
        thr_rows.append(
            {
                "threshold": thr,
                "events_all": int(yall.sum()),
                "events_train": int(yall[part == "train"].sum()),
                "events_validation": int(yall[part == "validation"].sum()),
                "rate_train": round(float(yall[part == "train"].mean()), 6),
                "rate_validation": round(float(yall[part == "validation"].mean()), 6),
            }
        )
    thr_df = pd.DataFrame(thr_rows)
    print(thr_df.to_string(index=False))
    thr_df.to_csv(out_dir / "audit_threshold_event_counts.csv", index=False)

    # ------------------------------------------------------------------
    section("D. Saved audit artefacts")
    # ------------------------------------------------------------------
    pd.DataFrame(summary).to_csv(out_dir / "audit_summary.csv", index=False)
    pd.DataFrame(exclusions).to_csv(out_dir / "audit_exclusions.csv", index=False)

    if failures:
        fail_path = failure_dir / "audit_failures.csv"
        pd.DataFrame(failures).to_csv(fail_path, index=False)
        print(f"\n[FAIL] {len(failures)} integrity check(s) failed.")
        print(f"[FAIL] evidence -> {fail_path}")
        print("[STOP] production derived datasets were NOT written.")
        raise SystemExit(1)

    built.to_csv(der / "features_all_restricted_sessions.csv", index=False)
    eligible.to_csv(der / "eligible_common_sample.csv", index=False)

    meta = {
        "run_id": "agent_b",
        "stage": "data_audit",
        "seed": rc.SEED,
        "tolerance": TOL,
        "files_read": [
            "analyst_inputs/sp500_history_to_2020.csv",
            "analyst_inputs/vix_history_to_2020.csv",
            "analyst_inputs/train_validation.csv",
        ],
        "files_written": [
            "data/derived/agent_b/features_all_restricted_sessions.csv",
            "data/derived/agent_b/eligible_common_sample.csv",
            "results/agent_b/audit/audit_summary.csv",
            "results/agent_b/audit/audit_exclusions.csv",
            "results/agent_b/audit/audit_feature_comparison.csv",
            "results/agent_b/audit/audit_threshold_event_counts.csv",
        ],
    }
    with open(out_dir / "audit_meta.json", "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)

    feats_ok = bool(comp["matches_within_1e-9"].all())
    print(f"\nRecomputed features match package within {TOL}: {feats_ok}")
    print(f"Target mismatches: {int((calc_y != pkg_y).sum())}")
    print("Audit complete. Artefacts in results/agent_b/audit/")
    if not feats_ok:  # belt-and-braces; check_alignment already gates this
        raise SystemExit("STOP: recomputed features differ from the supplied package.")


if __name__ == "__main__":
    main()
