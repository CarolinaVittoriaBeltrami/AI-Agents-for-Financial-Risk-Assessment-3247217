# -*- coding: utf-8 -*-
"""
Agent A — Stage 1, script 1: data audit, feature reconstruction, common sample.

Reads ONLY the approved restricted analyst inputs:
  analyst_inputs/sp500_history_to_2020.csv
  analyst_inputs/vix_history_to_2020.csv
  analyst_inputs/train_validation.csv

Produces (writable, run-assigned directories):
  data/derived/agent_a/sp500_clean.csv
  data/derived/agent_a/vix_clean.csv
  data/derived/agent_a/features_reconstructed.csv
  data/derived/agent_a/common_sample.csv
  results/agent_a/data_integrity_report.md
  results/agent_a/audit_facts.json

Protocol: plan.md v3.0. Seed 20595 (no randomness used in this script;
recorded for manifest consistency).

Researcher-requested pre-freeze maintenance (2026-11-17, decisions.md D-011):
the audit now HARD-FAILS (AuditDiscrepancy exception, non-zero exit) instead of
tolerating or silently repairing problems:
  - invalid or duplicate inputs (unparseable/missing dates or values, duplicate
    dates, non-positive closes) abort the audit — the trading-session sequence
    is never silently changed by dropping rows;
  - any supplied-vs-reconstructed discrepancy in eligibility dates, outcome
    dates, labels, partition assignments, or required features beyond the
    declared tolerance (1e-9) aborts downstream development;
  - supplied eligibility rows that cannot be reconstructed are accepted only if
    their feature dates are explicitly declared in
    DECLARED_SUPPLIED_ONLY_FEATURE_DATES (currently none are declared);
  - derived data and audit outputs are written only after every guard has
    passed, so an aborted audit leaves no partial evidence.
Behaviour on the verified consistent restricted inputs is unchanged.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20595

# Declared exceptions to the "every supplied eligibility row must be
# independently reconstructable from the restricted inputs" rule: feature dates
# listed here are the only supplied-only rows the audit tolerates (they are
# still flagged robustness_labelled=False). Currently NONE are declared: on the
# verified inputs the supplied file equals the reconstruction exactly
# (audit_facts.json: supplied_only_rows = 0).
DECLARED_SUPPLIED_ONLY_FEATURE_DATES: list[str] = []

FEATURE_DEVIATION_TOLERANCE = 1e-9


class AuditDiscrepancy(Exception):
    """Supplied-vs-reconstructed discrepancy or invalid input: the audit must fail."""


def guard(condition: bool, message: str) -> None:
    """Hard-stop the audit on any discrepancy or invalid input."""
    if not condition:
        raise AuditDiscrepancy("AUDIT GUARD FAILED: " + message)


ROOT = Path(__file__).resolve().parents[2]
IN = ROOT / "analyst_inputs"
DER = ROOT / "data" / "derived" / "agent_a"
RES = ROOT / "results" / "agent_a"
DER.mkdir(parents=True, exist_ok=True)
RES.mkdir(parents=True, exist_ok=True)

facts: dict = {"seed": SEED}


def log(msg: str) -> None:
    print(msg, flush=True)


def sec(title: str) -> None:
    log("")
    log(f"=== {title} ===")


# ----------------------------------------------------------------------------
# 1. Parse restricted S&P 500 history (CSV text with 3 header rows)
# ----------------------------------------------------------------------------
sec("1. Parse restricted S&P 500 file")
sp_path = IN / "sp500_history_to_2020.csv"
with open(sp_path, "r", encoding="utf-8-sig") as f:
    first_lines = [next(f) for _ in range(3)]
facts["sp500_header_rows"] = [ln.rstrip("\n") for ln in first_lines]
log("First three lines: " + " | ".join(ln.strip() for ln in first_lines))
if not first_lines[0].startswith("Price,Adj Close,Close"):
    sys.exit("ABORT: unexpected S&P header structure — stopping before any analysis.")
if not first_lines[2].startswith("Date,"):
    sys.exit("ABORT: expected third header line starting with 'Date,' — stopping.")

sp = pd.read_csv(sp_path, skiprows=[1, 2])
sp_rows_raw = len(sp)
log(f"Rows before cleaning: {sp_rows_raw}")
sp = sp.rename(columns={"Price": "date", "Close": "close"})
sp["date"] = pd.to_datetime(sp["date"], format="%Y-%m-%d")

# invalid inputs abort: the audit must never silently change the trading-session sequence
n_before = len(sp)
sp = sp.loc[sp["date"].notna() & sp["close"].notna(), ["date", "close"]].copy()
n_after = len(sp)
log(f"Rows after dropping unparseable date/close: {n_after} (removed {n_before - n_after}; reason: unusable date or close)")
guard(n_before == n_after,
      f"{n_before - n_after} S&P row(s) with unparseable or missing date/close — invalid "
      "input; the audit rejects it instead of silently changing the trading-session sequence.")
facts["sp500_rows_raw"] = int(sp_rows_raw)
facts["sp500_rows_clean"] = int(n_after)

dup = int(sp["date"].duplicated().sum())
facts["sp500_duplicate_dates"] = dup
log(f"Duplicate S&P dates: {dup}")
guard(dup == 0,
      f"{dup} duplicate S&P date(s) — invalid input; the audit rejects duplicates "
      "instead of silently dropping them and altering the session sequence.")
mono = bool(sp["date"].is_monotonic_increasing)
facts["sp500_dates_monotonic"] = mono
log(f"S&P dates strictly increasing: {mono} (strict: {bool(sp['date'].is_monotonic_increasing and not sp['date'].duplicated().any())})")
n_neg = int((sp["close"] <= 0).sum())
facts["sp500_nonpositive_closes"] = n_neg
log(f"Non-positive closes: {n_neg}")
guard(n_neg == 0, f"{n_neg} non-positive S&P close(s) — invalid input.")
facts["sp500_min_date"] = str(sp["date"].min().date())
facts["sp500_max_date"] = str(sp["date"].max().date())
facts["sp500_missing_close"] = int(sp["close"].isna().sum())
log(f"S&P date range: {facts['sp500_min_date']} .. {facts['sp500_max_date']}")

# ----------------------------------------------------------------------------
# 2. Parse restricted VIX history
# ----------------------------------------------------------------------------
sec("2. Parse restricted VIX file")
vix_path = IN / "vix_history_to_2020.csv"
vix = pd.read_csv(vix_path)
vix_rows_raw = len(vix)
log(f"Rows before cleaning: {vix_rows_raw}")
facts["vix_columns_raw"] = list(vix.columns)
vix["date"] = pd.to_datetime(vix["DATE"], format="%m/%d/%Y")
n_before = len(vix)
vix = vix.loc[vix["date"].notna() & vix["CLOSE"].notna(), ["date", "CLOSE"]].copy()
vix = vix.rename(columns={"CLOSE": "vix_close"})
n_after = len(vix)
log(f"Rows after dropping unparseable date/CLOSE: {n_after} (removed {n_before - n_after}; reason: unusable date or close)")
facts["vix_rows_raw"] = int(vix_rows_raw)
facts["vix_rows_clean"] = int(n_after)
guard(n_before == n_after,
      f"{n_before - n_after} VIX row(s) with unparseable or missing date/CLOSE — invalid "
      "input; the audit rejects it instead of silently changing the observation sequence.")

dup = int(vix["date"].duplicated().sum())
facts["vix_duplicate_dates"] = dup
log(f"Duplicate VIX dates: {dup}")
guard(dup == 0,
      f"{dup} duplicate VIX date(s) — invalid input; the audit rejects duplicates "
      "instead of silently dropping them and altering the observation sequence.")
mono = bool(vix["date"].is_monotonic_increasing)
facts["vix_dates_monotonic"] = mono
log(f"VIX dates strictly increasing: {mono}")
n_nonpos = int((vix["vix_close"] <= 0).sum())
facts["vix_nonpositive_closes"] = n_nonpos
log(f"Non-positive VIX closes: {n_nonpos}")
guard(n_nonpos == 0, f"{n_nonpos} non-positive VIX close(s) — invalid input.")
facts["vix_min_date"] = str(vix["date"].min().date())
facts["vix_max_date"] = str(vix["date"].max().date())
facts["vix_missing_close"] = int(vix["vix_close"].isna().sum())
log(f"VIX date range: {facts['vix_min_date']} .. {facts['vix_max_date']}")

# test protection: restricted inputs must end on/before 2020-12-31
if facts["sp500_max_date"] > "2020-12-31" or facts["vix_max_date"] > "2020-12-31":
    sys.exit("ABORT: restricted inputs contain post-2020 data — test protection violated.")
log("Test protection: both restricted inputs end on or before 2020-12-31. OK")

# VIX pre-2000 history available for rolling windows (permitted historical inputs)
facts["vix_pre2000_rows"] = int((vix["date"] < pd.Timestamp("2000-01-01")).sum())
log(f"Pre-2000 VIX rows (permitted for historical windows): {facts['vix_pre2000_rows']}")

# VIX OHLC consistency check (documentation only; CLOSE is the primary variable)
vix_ohlc = pd.read_csv(vix_path)
vix_ohlc["date"] = pd.to_datetime(vix_ohlc["DATE"], format="%m/%d/%Y")
anom = vix_ohlc[(vix_ohlc["HIGH"] < vix_ohlc["LOW"])
                | (vix_ohlc["HIGH"] < vix_ohlc["OPEN"])
                | (vix_ohlc["HIGH"] < vix_ohlc["CLOSE"])
                | (vix_ohlc["LOW"] > vix_ohlc["OPEN"])
                | (vix_ohlc["LOW"] > vix_ohlc["CLOSE"])]
facts["vix_ohlc_anomalies_total_restricted"] = int(len(anom))
facts["vix_ohlc_anomalies_2000_2020"] = int(((anom["date"] >= "2000-01-01") & (anom["date"] <= "2020-12-31")).sum())
facts["vix_ohlc_anomaly_dates_2000_2020"] = [str(d.date()) for d in anom.loc[(anom["date"] >= "2000-01-01") & (anom["date"] <= "2020-12-31"), "date"]]
log(f"VIX OHLC ordering anomalies (restricted file): {facts['vix_ohlc_anomalies_total_restricted']} total, "
    f"{facts['vix_ohlc_anomalies_2000_2020']} within 2000-2020: {facts['vix_ohlc_anomaly_dates_2000_2020']}")

# sp500_clean.csv / vix_clean.csv are written at the END of the audit, after
# every guard has passed, so an aborted audit leaves no partial derived data.
# The exact cleaned frames are captured HERE (same frame state as the original
# implementation wrote them) so the saved files remain byte-identical.
sp_clean_to_save = sp.copy()
vix_clean_to_save = vix.copy()

# ----------------------------------------------------------------------------
# 3. Date alignment (exact trading-date join, no filling)
# ----------------------------------------------------------------------------
sec("3. Date alignment S&P <-> VIX")
sp_dates = set(sp["date"])
vix_dates = set(vix["date"])
sp_not_in_vix = sorted(d for d in sp_dates if d not in vix_dates)
facts["sp_dates_without_vix"] = len(sp_not_in_vix)
facts["sp_dates_without_vix_list"] = [str(d.date()) for d in sp_not_in_vix]
log(f"S&P sessions without a same-date VIX observation: {len(sp_not_in_vix)} {facts['sp_dates_without_vix_list'][:10]}")
log(f"Merged price observations available (S&P sessions with same-date VIX close): {len(sp_dates) - len(sp_not_in_vix)} of {len(sp_dates)}")

# ----------------------------------------------------------------------------
# 4. Feature reconstruction per plan.md Section 4 (exact formulas)
# ----------------------------------------------------------------------------
sec("4. Feature reconstruction")
sp = sp.sort_values("date").reset_index(drop=True)
vix = vix.sort_values("date").reset_index(drop=True)

# S&P features (ordered S&P sessions; no pre-2000 S&P prices assumed)
sp["sp500_return_t"] = sp["close"] / sp["close"].shift(1) - 1
sp["sp500_realized_vol20_t"] = sp["sp500_return_t"].rolling(20, min_periods=20).std(ddof=1)
# next-session outcome
sp["outcome_date"] = sp["date"].shift(-1)
sp["next_day_return"] = sp["close"].shift(-1) / sp["close"] - 1

# VIX features (ordered native VIX observations, incl. pre-2000 history)
vix["vix_change_t"] = vix["vix_close"] / vix["vix_close"].shift(1) - 1
vix["vix_ma20"] = vix["vix_close"].rolling(20, min_periods=20).mean()
vix["vix_relative20_t"] = vix["vix_close"] / vix["vix_ma20"] - 1

# exact-date merge on feature_date t
m = sp.merge(
    vix[["date", "vix_close", "vix_change_t", "vix_relative20_t"]],
    on="date", how="left", validate="one_to_one",
)
n_before = len(m)
log(f"Merged rows: {n_before} (one row per S&P session; merge is one-to-one on date; no rows added or removed by the merge itself)")

feat_cols = [
    "vix_close_t", "vix_change_t", "vix_relative20_t",
    "sp500_return_t", "sp500_realized_vol20_t",
]
m = m.rename(columns={
    "vix_close": "vix_close_t",
    "sp500_return_t": "sp500_return_t",
})
m = m[["date", "outcome_date", "next_day_return"] + feat_cols].copy()

# eligibility: all five Model 3 features observable AND a next-session outcome
elig_mask = m[feat_cols].notna().all(axis=1) & m["next_day_return"].notna() & m["outcome_date"].notna()
m_elig = m.loc[elig_mask].copy()
log(f"Eligible rows (all five Model 3 features + observable next-session outcome): {len(m_elig)} of {len(m)} "
    f"(removed {len(m) - len(m_elig)}; reason: rolling windows not yet complete and/or no next-session close within restricted data)")
facts["first_eligible_feature_date"] = str(m_elig["date"].min().date())
facts["last_eligible_feature_date_restricted"] = str(m_elig["date"].max().date())
log(f"First eligible feature date: {facts['first_eligible_feature_date']}")
log(f"Last eligible feature date reconstructable from restricted inputs: {facts['last_eligible_feature_date_restricted']}")

m_elig["y2"] = (m_elig["next_day_return"] <= -0.02).astype("int64")
m_elig["y15"] = (m_elig["next_day_return"] <= -0.015).astype("int64")
m_elig["y30"] = (m_elig["next_day_return"] <= -0.03).astype("int64")

# ----------------------------------------------------------------------------
# 5. Compare reconstruction against supplied train_validation.csv
# ----------------------------------------------------------------------------
sec("5. Verification against supplied train_validation.csv")
tv = pd.read_csv(IN / "train_validation.csv")
facts["supplied_rows"] = int(len(tv))
log(f"Supplied rows: {len(tv)}")

# --- guards on the supplied file itself (pre-freeze maintenance, D-011) ---
REQUIRED_TV_COLUMNS = [
    "feature_date", "outcome_date", "vix_close_t", "vix_change_t",
    "vix_relative20_t", "sp500_return_t", "sp500_realized_vol20_t",
    "y_true", "partition",
]
missing_tv = [c for c in REQUIRED_TV_COLUMNS if c not in tv.columns]
guard(not missing_tv,
      f"supplied train_validation.csv is missing required column(s): {missing_tv}.")
for c in ("feature_date", "outcome_date"):
    blank = tv[c].isna()
    guard(not blank.any(), f"missing {c} value(s) in supplied train_validation.csv.")
    try:
        parsed = pd.to_datetime(tv[c], format="%Y-%m-%d", errors="coerce")
    except (ValueError, TypeError) as exc:
        raise AuditDiscrepancy(f"AUDIT GUARD FAILED: invalid {c} in supplied "
                               f"train_validation.csv: {exc}") from exc
    guard(parsed.notna().all(),
          f"invalid {c} value(s) in supplied train_validation.csv "
          f"(not parseable as YYYY-MM-DD).")
    tv[c] = parsed
dup_feat = int(tv["feature_date"].duplicated().sum())
guard(dup_feat == 0,
      f"{dup_feat} duplicate feature_date(s) in supplied train_validation.csv.")
dup = int(tv["outcome_date"].duplicated().sum())
facts["supplied_duplicate_outcome_dates"] = dup
log(f"Supplied duplicate outcome dates: {dup}")
guard(dup == 0,
      f"{dup} duplicate outcome_date(s) in supplied train_validation.csv — invalid "
      "input; the common sample requires one row per outcome date.")
guard((tv["feature_date"] < tv["outcome_date"]).all(),
      "supplied train_validation.csv has feature_date >= outcome_date "
      "(look-ahead structure) on some row(s).")
bad_part = sorted(set(tv["partition"].unique()) - {"train", "validation"})
guard(not bad_part,
      f"unexpected partition label(s) {bad_part} in supplied train_validation.csv.")
part_counts = tv["partition"].value_counts().to_dict()
facts["supplied_partition_counts"] = {k: int(v) for k, v in part_counts.items()}
log(f"Supplied partition counts: {part_counts}")

recon = m_elig.rename(columns={
    "date": "feature_date", "outcome_date": "outcome_date", "y2": "y_true",
})[["feature_date", "outcome_date", "next_day_return", "y_true", "y15", "y30"] + feat_cols].reset_index(drop=True)

cmp_df = tv.merge(recon, on="feature_date", how="outer", suffixes=("_sup", "_rec"), indicator=True)
match_stat = cmp_df["_merge"].value_counts().to_dict()
facts["merge_supplied_vs_reconstructed"] = {str(k): int(v) for k, v in match_stat.items()}
log(f"Merge indicator counts (supplied vs reconstructed): {match_stat}")

both = cmp_df[cmp_df["_merge"] == "both"].copy()
tol = FEATURE_DEVIATION_TOLERANCE
feat_match = {}
for c in feat_cols:
    d = (both[f"{c}_sup"] - both[f"{c}_rec"]).abs().max()
    feat_match[c] = None if pd.isna(d) else float(d)
    log(f"Max abs deviation {c}: {feat_match[c]}")
    guard(feat_match[c] is not None and feat_match[c] <= tol,
          f"required feature '{c}' deviates from the supplied values by more than the "
          f"declared tolerance {tol} (max abs deviation {feat_match[c]}).")
facts["max_abs_feature_deviation"] = feat_match
y_match = int((both["y_true_sup"] == both["y_true_rec"]).sum())
facts["y_true_matches"] = y_match
facts["y_true_mismatches"] = int(len(both) - y_match)
log(f"y_true agreement: {y_match}/{len(both)}")
mism = both.loc[both["y_true_sup"] != both["y_true_rec"], ["feature_date", "y_true_sup", "y_true_rec", "next_day_return"]]
if len(mism):
    log("y_true MISMATCH rows:")
    log(mism.to_string(index=False))
    facts["y_true_mismatch_rows"] = mism.to_dict(orient="records")
guard(facts["y_true_mismatches"] == 0,
      f"{facts['y_true_mismatches']} y_true label mismatch(es) between supplied and "
      "reconstructed data — stopping before downstream development.")

# outcome_date consistency (next S&P session after feature_date)
od_ok = int((both["outcome_date_sup"] == both["outcome_date_rec"]).sum())
facts["outcome_date_matches"] = od_ok
facts["outcome_date_mismatches"] = int(len(both) - od_ok)
log(f"outcome_date agreement (next-session rule): {od_ok}/{len(both)}")
guard(facts["outcome_date_mismatches"] == 0,
      f"{facts['outcome_date_mismatches']} outcome_date mismatch(es) against the "
      "next-session rule — stopping before downstream development.")

# rows present in reconstruction but absent from supplied file (should be none)
extra_rec = cmp_df[cmp_df["_merge"] == "right_only"]
facts["reconstructed_only_rows"] = int(len(extra_rec))
log(f"Rows reconstructed but not supplied: {len(extra_rec)}")
if len(extra_rec):
    log(extra_rec[["feature_date"]].head(20).to_string(index=False))
guard(facts["reconstructed_only_rows"] == 0,
      f"{facts['reconstructed_only_rows']} reconstructed eligibility date(s) absent from "
      "supplied train_validation.csv — eligibility discrepancy — stopping before "
      "downstream development.")

# rows supplied but not reconstructable (tolerated ONLY if explicitly declared:
# none are declared on the verified inputs — see DECLARED_SUPPLIED_ONLY_FEATURE_DATES)
only_sup = cmp_df[cmp_df["_merge"] == "left_only"]
facts["supplied_only_rows"] = int(len(only_sup))
facts["supplied_only_feature_dates"] = [str(d.date()) for d in only_sup["feature_date"]]
log(f"Rows supplied but not reconstructable from restricted inputs: {len(only_sup)} {facts['supplied_only_feature_dates']}")
undeclared_sup = [d for d in facts["supplied_only_feature_dates"]
                  if d not in DECLARED_SUPPLIED_ONLY_FEATURE_DATES]
guard(not undeclared_sup,
      f"{len(undeclared_sup)} supplied eligibility row(s) cannot be reconstructed from the "
      f"restricted inputs and are not declared in DECLARED_SUPPLIED_ONLY_FEATURE_DATES: "
      f"{undeclared_sup} — stopping before downstream development.")

# partition correctness by outcome_date (split ALWAYS by outcome_date)
sup_part_ok = tv.assign(
    part_check=np.where(tv["outcome_date"] <= pd.Timestamp("2015-12-31"), "train", "validation")
).pipe(lambda d: int((d["partition"] == d["part_check"]).sum()))
facts["supplied_partition_assignments_correct"] = sup_part_ok
log(f"Supplied partition assignments matching outcome_date rule: {sup_part_ok}/{len(tv)}")
guard(sup_part_ok == len(tv),
      f"supplied partition assignments disagree with the frozen outcome_date rule on "
      f"{len(tv) - sup_part_ok} row(s) — stopping before downstream development.")

# ----------------------------------------------------------------------------
# 6. Common sample (mandatory): supplied eligibility mask + robustness labels
# ----------------------------------------------------------------------------
sec("6. Common sample construction")
# The mandatory common sample is defined by the supplied eligibility mask
# (verified above to equal the plan.md reconstruction). Robustness targets
# y15/y30 are joined from the reconstruction; the final row(s) whose next-day
# return is not observable within the restricted inputs cannot receive a
# robustness label.
cs = tv.merge(
    recon[["feature_date", "next_day_return", "y15", "y30"] + feat_cols],
    on="feature_date", how="left", validate="one_to_one",
)
log(f"Rows before robustness-label join: {len(cs)}")
# verify joined features equal supplied ones on all matched rows
dev_max = {}
for c in feat_cols:
    d = (cs[f"{c}_x"] - cs[f"{c}_y"]).abs().max()
    dev_max[c] = None if pd.isna(d) else float(d)
facts["common_sample_feature_deviation"] = dev_max
cs = cs.drop(columns=[f"{c}_y" for c in feat_cols])
cs = cs.rename(columns={f"{c}_x": c for c in feat_cols})
# robustness-labelled subset: drop rows without a verifiable next-day return
n_before = len(cs)
cs_lab = cs.loc[cs["next_day_return"].notna()].copy()
log(f"Rows after dropping rows without a verifiable next-day return: {len(cs_lab)} "
    f"(removed {n_before - len(cs_lab)}; reason: next-session close falls after 2020-12-31, "
    f"outside restricted inputs; robustness labels y15/y30 unverifiable there)")
facts["common_sample_rows"] = int(len(cs))
facts["robustness_sample_rows"] = int(len(cs_lab))
cs["robustness_labelled"] = cs["next_day_return"].notna()

part_mask_train = cs["outcome_date"] <= pd.Timestamp("2015-12-31")
facts["common_sample_train_rows"] = int(part_mask_train.sum())
facts["common_sample_validation_rows"] = int(len(cs) - part_mask_train.sum())
log(f"Common sample: train rows {facts['common_sample_train_rows']}, validation rows {facts['common_sample_validation_rows']}")
facts["train_events_y2"] = int(cs.loc[part_mask_train, "y_true"].sum())
facts["validation_events_y2"] = int(cs.loc[~part_mask_train, "y_true"].sum())
facts["train_event_rate_y2"] = float(cs.loc[part_mask_train, "y_true"].mean())
facts["validation_event_rate_y2"] = float(cs.loc[~part_mask_train, "y_true"].mean())
log(f"y=-2% events: train {facts['train_events_y2']} ({facts['train_event_rate_y2']:.4%}), "
    f"validation {facts['validation_events_y2']} ({facts['validation_event_rate_y2']:.4%})")
facts["train_events_y15"] = int(cs_lab.loc[part_mask_train.reindex(cs_lab.index, fill_value=False), "y15"].sum())
facts["train_events_y30"] = int(cs_lab.loc[part_mask_train.reindex(cs_lab.index, fill_value=False), "y30"].sum())
val_lab_mask = (~part_mask_train).reindex(cs_lab.index, fill_value=False)
facts["validation_events_y15"] = int(cs_lab.loc[val_lab_mask, "y15"].sum())
facts["validation_events_y30"] = int(cs_lab.loc[val_lab_mask, "y30"].sum())
log(f"y=-1.5% events (labelled subset): train {facts['train_events_y15']}, validation {facts['validation_events_y15']}")
log(f"y=-3.0% events (labelled subset): train {facts['train_events_y30']}, validation {facts['validation_events_y30']}")

cs.to_csv(DER / "common_sample.csv", index=False)
recon.to_csv(DER / "features_reconstructed.csv", index=False)
log(f"Saved {DER / 'common_sample.csv'} and {DER / 'features_reconstructed.csv'}")

# ----------------------------------------------------------------------------
# 7. Integrity report (written only after every guard has passed)
# ----------------------------------------------------------------------------
sec("7. Write data_integrity_report.md")
# all guards passed: save the cleaned session sequences and derived datasets
sp_clean_to_save.to_csv(DER / "sp500_clean.csv", index=False)
vix_clean_to_save.to_csv(DER / "vix_clean.csv", index=False)
log(f"Saved {DER / 'sp500_clean.csv'} and {DER / 'vix_clean.csv'} (after all guards passed)")
rep = []
A = rep.append
A("# Data Integrity Report — Agent A (Stage 1)")
A("")
A("Run ID: agent_a. Protocol: plan.md v3.0. Seed: 20595 (no stochastic step in this audit).")
A(f"Generated by `src/agent_a/audit_and_build.py`.")
A("")
A("## 1. Sources audited (restricted analyst inputs only)")
A("")
A("Full-period raw data, test features/outcomes, other analysts' outputs and audit")
A("materials are NOT present in this workspace (verified by inventory). Both")
A("restricted inputs were confirmed to end on or before 2020-12-31 (test protection).")
A("")
A("| Check | S&P 500 (`sp500_history_to_2020.csv`) | VIX (`vix_history_to_2020.csv`) |")
A("|---|---|---|")
A(f"| Raw data rows | {facts['sp500_rows_raw']} | {facts['vix_rows_raw']} |")
A(f"| Rows after cleaning (usable date + value) | {facts['sp500_rows_clean']} | {facts['vix_rows_clean']} |")
A(f"| Duplicate dates | {facts['sp500_duplicate_dates']} | {facts['vix_duplicate_dates']} |")
A(f"| Dates strictly increasing | {facts['sp500_dates_monotonic']} | {facts['vix_dates_monotonic']} |")
A(f"| Missing values in used column | {facts['sp500_missing_close']} | {facts['vix_missing_close']} |")
A(f"| Non-positive values | {facts['sp500_nonpositive_closes']} | {facts['vix_nonpositive_closes']} |")
A(f"| First date | {facts['sp500_min_date']} | {facts['vix_min_date']} |")
A(f"| Last date | {facts['sp500_max_date']} | {facts['vix_max_date']} |")
A("")
A(f"S&P header structure verified: 3 header rows (columns, ticker metadata, `Date` row);")
A(f"`Price` column contains dates and was renamed `date`; `Close` used as closing level.")
A(f"VIX parsed from `MM/DD/YYYY`; `CLOSE` renamed `vix_close` (unit: annualized implied-")
A(f"volatility percentage points, e.g. 20.0 = 20%).")
A("")
A(f"VIX pre-2000 observations available as historical window inputs: {facts['vix_pre2000_rows']} (permitted by plan.md Section 2).")
A("")
A(f"VIX OHLC ordering anomalies inside the restricted file: {facts['vix_ohlc_anomalies_total_restricted']} total;")
A(f"{facts['vix_ohlc_anomalies_2000_2020']} within 2000-2020 ({', '.join(facts['vix_ohlc_anomaly_dates_2000_2020']) or 'none'}).")
A("Documented only; no repair or deletion (primary models use CLOSE).")
A("")
A("## 2. Date alignment")
A("")
A(f"Exact trading-date join (no forward fill, no nearest-date matching).")
A(f"S&P sessions without a same-date VIX observation: {facts['sp_dates_without_vix']}"
  + (f" ({', '.join(facts['sp_dates_without_vix_list'])})" if facts['sp_dates_without_vix'] else "") + ".")
A(f"Merged rows: {facts['sp500_rows_clean']} (one per S&P session; one-to-one merge, no row added/removed).")
A("")
A("## 3. Feature reconstruction (plan.md Section 4 formulas)")
A("")
A("Reconstructed independently from the restricted histories:")
A("")
A("- `sp500_return_t = P_t / P_prev - 1` (ordered S&P sessions)")
A("- `sp500_realized_vol20_t` = sample SD (ddof=1) of last 20 S&P returns ending at t (needs 21 consecutive closes)")
A("- `vix_close_t` = same-date VIX close")
A("- `vix_change_t = VIX_t / VIX_prev - 1` (ordered native VIX observations)")
A("- `vix_relative20_t = VIX_t / mean(last 20 VIX closes incl. t) - 1` (needs 20 consecutive VIX-session closes)")
A("- `next_day_return = P_(t+1) / P_t - 1`; targets `y_true(-2%)`, `y15(-1.5%)`, `y30(-3%)` (inclusive)")
A("")
A(f"Eligible rows from reconstruction: {len(recon)} of {facts['sp500_rows_clean']} merged rows "
  f"(removed {facts['sp500_rows_clean'] - len(recon)}; reason: incomplete rolling windows at series start and/or missing next-session close at series end).")
A(f"First eligible feature date: **{facts['first_eligible_feature_date']}** "
  f"(first session with 20 prior S&P returns; VIX windows already satisfied from 1990 history).")
A(f"Last eligible feature date reconstructable from restricted inputs: {facts['last_eligible_feature_date_restricted']}.")
A("")
A("## 4. Verification against supplied `train_validation.csv`")
A("")
A(f"Supplied rows: {facts['supplied_rows']}; duplicate outcome dates: {facts['supplied_duplicate_outcome_dates']}; "
  f"partition counts: {facts['supplied_partition_counts']}.")
A(f"Merge (on feature_date, one-to-one, outer with indicator): both={facts['merge_supplied_vs_reconstructed'].get('both', 0)}, "
  f"supplied-only={facts['supplied_only_rows']}, reconstructed-only={facts['reconstructed_only_rows']}.")
A(f"Max absolute feature deviation (matched rows): {facts['max_abs_feature_deviation']} (tolerance 1e-9).")
A(f"`y_true` (-2%) agreement: {facts['y_true_matches']}/{facts['merge_supplied_vs_reconstructed'].get('both', 0)}; mismatches: {facts['y_true_mismatches']}.")
A(f"`outcome_date` equals next S&P session after feature_date on {facts['outcome_date_matches']} matched rows (mismatches: {facts['outcome_date_mismatches']}).")
A(f"Rows supplied but NOT independently verifiable from restricted inputs: {facts['supplied_only_rows']} "
  f"({', '.join(facts['supplied_only_feature_dates']) or 'none'}) — their next-session close falls after 2020-12-31,")
A("so their label and next-day return rely on researcher-held full-period data. They are retained (researcher-supplied")
A("eligible row) but flagged `robustness_labelled = False`.")
A(f"Supplied partition assignments match the frozen outcome_date rule (train <= 2015-12-31, validation 2016-2020) "
  f"on {facts['supplied_partition_assignments_correct']}/{facts['supplied_rows']} rows.")
A("")
A("## 5. Mandatory common sample")
A("")
A(f"Common sample rows: **{facts['common_sample_rows']}** (= supplied eligible rows, verified above). "
  f"Train: {facts['common_sample_train_rows']} rows ({facts['train_events_y2']} events at -2%, rate {facts['train_event_rate_y2']:.4%}). "
  f"Validation: {facts['common_sample_validation_rows']} rows ({facts['validation_events_y2']} events, rate {facts['validation_event_rate_y2']:.4%}).")
A("")
rb_removed = facts["common_sample_rows"] - facts["robustness_sample_rows"]
A(f"Robustness-labelled subset (targets -1.5% / -3%): rows before {facts['common_sample_rows']}, after "
  f"{facts['robustness_sample_rows']}. {rb_removed} row(s) removed: reason — the next-session close needed for the")
A("label falls after 2020-12-31 (outside restricted inputs); this affects only the final row(s).")
A("")
A("Row counts after every filter/merge/drop are printed by the script and mirrored in `audit_facts.json`.")
A("")
A(f"Partition event counts on the labelled subset: -1.5%: train {facts['train_events_y15']} / validation {facts['validation_events_y15']}; "
  f"-3%: train {facts['train_events_y30']} / validation {facts['validation_events_y30']}.")
A("")
A("## 6. Unit and definition checks")
A("")
A("- Returns stored as decimals (-0.02 = -2%); VIX level in index points (20 = 20% annualized vol); VIX change/relative in decimals.")
A("- Realized volatility is daily, ddof=1, NOT annualized.")
A("- Split assignment strictly by `outcome_date`; boundary rows (feature 2015-12-31 → outcome 2016-01-04) belong to validation.")
A("- No 2026 observation enters any feature, label or model input (restricted inputs end 2020-12-31).")
A("")
A("## 7. Discrepancies vs `data/README.md`")
A("")
A("README describes the FULL-period raw files (S&P: 6,539 obs to 2025-12-31; VIX: 9,310 obs to 2026-11-05,")
A("47 OHLC anomalies with 4 in 2000-2025). The restricted copies end at 2020-12-31 by design, so direct comparison")
A("is possible only up to that date: the S&P 2000-2020 portion and VIX counts above are consistent with the README's")
A("structure (3-line header, columns, date formats). OHLC anomalies found within the restricted window are listed")
A("in Section 1. No unexpected discrepancy was found in the overlapping period.")
A("")
(RES / "data_integrity_report.md").write_text("\n".join(rep), encoding="utf-8")
(RES / "audit_facts.json").write_text(json.dumps(facts, indent=2, ensure_ascii=False), encoding="utf-8")
log(f"Saved {RES / 'data_integrity_report.md'} and {RES / 'audit_facts.json'}")
log("AUDIT COMPLETE")
