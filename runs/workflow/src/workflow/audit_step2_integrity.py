"""Step 2 — Read-only data-integrity audit of the three restricted analyst inputs.

Run ID: workflow (supervised session).

Authorized scope (see results/workflow/decisions.md, DEC-003):
    Read-only audit of exactly:
      analyst_inputs/sp500_history_to_2020.csv
      analyst_inputs/vix_history_to_2020.csv
      analyst_inputs/train_validation.csv
    following plan.md v3.0, data/README.md v1.0 and
    analyst_inputs/INPUTS_README.md. Extends the completed structural
    Step 1 (results/workflow/audit_step1_structure.csv), which verified
    headers, record categories and that physical lines coincide with
    CSV records for all three files (5287 / 7810 / 5264).

Checks implemented (check ledger in audit_step2_findings.csv):
    C2.01 date parsing, explicit documented formats
          (YYYY-MM-DD: S&P and train_validation; MM/DD/YYYY: VIX);
          invalid non-empty date strings reported with record references
    C2.02 original file-order chronology (ascending check on parsed dates)
    C2.03 duplicate parsed dates per source
    C2.04 actual chronological minima/maxima (parsed dates)
    C2.05 field-level missing values (empty cells), with references
    C2.06 malformed rows (unexpected field counts, blank records)
    C2.07 invalid numeric values (non-empty, unparsable as float)
    C2.08 non-finite numbers (parses as float but NaN/±inf)
    C2.09 restricted-history cutoff: no observation after 2020-12-31;
          permitted pre-2000 VIX history preserved and counted
    C2.10 train_validation unique feature dates
    C2.11 train_validation unique outcome dates (and unique date pairs)
    C2.12 train_validation feature_date < outcome_date (exact)
    C2.13 train_validation outcome_date == immediate next observed S&P
          session after feature_date (exact date join)
    C2.14 partition labels ('train'/'validation' only) and outcome-date
          ranges (train 2000-01-01..2015-12-31; validation 2016-01-01..2020-12-31)
    C2.15 y_true binary (exactly '0' or '1')
    C2.16 independent reconstruction of the five Model 3 features and the
          inclusive -2% next-session target from the restricted histories
          (S&P `Close`, VIX `CLOSE`, native VIX sessions, full rolling
          windows, sample SD with ddof=1), for outcome dates <= 2020-12-31
    C2.17 common-sample comparison: pairs in the reconstruction missing
          from train_validation
    C2.18 common-sample comparison: pairs in train_validation absent from
          the reconstruction (extra pairs)
    C2.19 feature-by-feature numeric comparison of matched pairs
    C2.20 exact y_true comparison of matched pairs
    C2.21 calculated first/last eligible feature and outcome dates

Implementation tolerances (documented, per researcher instruction):
    - Numeric feature comparisons use math.isclose(rel_tol=1e-8,
      abs_tol=1e-10); maximum absolute discrepancies are reported per
      compared quantity and overall.
    - Date, partition, y_true and (feature_date, outcome_date)
      comparisons are exact.

Anomaly policy:
    - The source data is never sorted, deduplicated, repaired, filtered
      silently or modified. Anomalies are preserved and reported with
      1-based CSV record references (header = record 1; the two S&P
      metadata records are 2 and 3). Step 1 verified that record numbers
      equal physical line numbers for these files; if that ever ceases
      to hold, a note is emitted and references state 'record N'.
    - If an anomaly prevents a reliable subsequent check, that check is
      marked NOT ASSESSABLE instead of silently correcting data.
      Reconstruction-dependent checks additionally require the file
      order to be chronologically ascending with unique parsed dates;
      otherwise they are NOT ASSESSABLE.
    - Rows are excluded from reconstruction only when a REQUIRED value
      (date, S&P Close, VIX CLOSE) is missing, unparseable or non-finite.
      Anomalies in non-required columns (e.g. Open/High/Low/Volume,
      Adj Close, VIX OPEN/HIGH/LOW) are reported but do not exclude rows.
      Every exclusion is logged with before/after counts and reasons.
    - Reconstruction windows use consecutive valid observed closes
      (S&P) / observations (VIX) in file order. No imputation, no
      forward fill, no nearest-date alignment (plan.md §2; README §5.2).

Constraints:
    - Python 3.12 standard library only (csv, math, os, sys, datetime,
      statistics, collections). No package installation, no network
      access, no external files, no test-period information.
    - No prevalence calculation, no model fitting, no evaluation of
      predictions.
    - Rows before/after are printed for every in-memory filter, merge
      or drop, with reasons.

Outputs (created exclusively at execution time, never overwritten;
both paths are checked before any write):
    results/workflow/audit_step2_integrity.csv
        one summary row per input file plus one common-sample row
    results/workflow/audit_step2_findings.csv
        check ledger (C2.01..C2.21) with statuses PASS / ANOMALY /
        NOT ASSESSABLE / INFO, affected counts and capped record refs
"""

import csv
import math
import os
import sys
from collections import Counter
from datetime import datetime
from statistics import mean, stdev

# --------------------------------------------------------------------------
# Paths and constants
# --------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))

SP500_PATH = os.path.join(PROJECT_ROOT, "analyst_inputs", "sp500_history_to_2020.csv")
VIX_PATH = os.path.join(PROJECT_ROOT, "analyst_inputs", "vix_history_to_2020.csv")
TV_PATH = os.path.join(PROJECT_ROOT, "analyst_inputs", "train_validation.csv")

OUTPUT_INTEGRITY = os.path.join(PROJECT_ROOT, "results", "workflow", "audit_step2_integrity.csv")
OUTPUT_FINDINGS = os.path.join(PROJECT_ROOT, "results", "workflow", "audit_step2_findings.csv")

RUN_ID = "workflow"

SP500_EXPECTED_HEADER = ["Price", "Adj Close", "Close", "High", "Low", "Open", "Volume"]
VIX_EXPECTED_HEADER = ["DATE", "OPEN", "HIGH", "LOW", "CLOSE"]
TV_EXPECTED_HEADER = [
    "feature_date", "outcome_date", "vix_close_t", "vix_change_t",
    "vix_relative20_t", "sp500_return_t", "sp500_realized_vol20_t",
    "y_true", "partition",
]

FEATURE_NAMES = [
    "vix_close_t", "vix_change_t", "vix_relative20_t",
    "sp500_return_t", "sp500_realized_vol20_t",
]

REL_TOL = 1e-8
ABS_TOL = 1e-10
TOLERANCE_NOTE = "numeric: math.isclose(rel_tol=1e-08, abs_tol=1e-10); dates/partition/y_true/pairs: exact"

CUTOFF = datetime.strptime("2020-12-31", "%Y-%m-%d").date()
TRAIN_START = datetime.strptime("2000-01-01", "%Y-%m-%d").date()
TRAIN_END = datetime.strptime("2015-12-31", "%Y-%m-%d").date()
VALID_START = datetime.strptime("2016-01-01", "%Y-%m-%d").date()
PRE2000 = datetime.strptime("2000-01-01", "%Y-%m-%d").date()

MAX_REFS = 25          # maximum record references listed per finding/CSV cell
FEATURE_IDX = {0: "feature_date", 1: "outcome_date", 2: "vix_close_t",
               3: "vix_change_t", 4: "vix_relative20_t", 5: "sp500_return_t",
               6: "sp500_realized_vol20_t", 7: "y_true", 8: "partition"}

findings = []


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------
def log_rows(action, before, after, reason):
    print("ROWS | %-62s | before=%d after=%d removed=%d | %s"
          % (action, before, after, before - after, reason))


def format_refs(refs):
    """refs: list of hashable reference items; rendered compactly, capped."""
    if not refs:
        return "none"
    items = [str(r) for r in refs[:MAX_REFS]]
    text = ";".join(items)
    if len(refs) > MAX_REFS:
        text += ";(+%d more not listed)" % (len(refs) - MAX_REFS)
    return text


def add_finding(check_id, file_name, status, n_affected, refs, details):
    findings.append({
        "run_id": RUN_ID,
        "check_id": check_id,
        "file": file_name,
        "status": status,
        "n_affected": n_affected,
        "record_refs": format_refs(refs),
        "details": details,
    })


def read_file_records(path):
    with open(path, "r", newline="", encoding="utf-8-sig") as fh:
        lines = fh.readlines()
    records = list(csv.reader(lines))
    return lines, records


def parse_float(raw):
    s = raw.strip()
    if s == "":
        return None, "missing"
    try:
        v = float(s)
    except ValueError:
        return None, "invalid"
    if not math.isfinite(v):
        return None, "non-finite"
    return v, "ok"


def parse_date(raw, fmt):
    s = raw.strip()
    if s == "":
        return None, "missing"
    try:
        return datetime.strptime(s, fmt).date(), "ok"
    except ValueError:
        return None, "invalid"


def ratio(num, den):
    """num/den - 1 as used by every return-style feature; None if not
    computable as a finite number (zero denominator or non-finite result)."""
    if den == 0:
        return None
    v = num / den - 1
    return v if math.isfinite(v) else None


def verify_header(raw_fields, expected):
    actual = [f.strip() for f in raw_fields]
    if actual == expected:
        return True
    add_finding("C2.00", "header", "ANOMALY", 1, [1],
                "header does not match the documented names/order; raw: %r"
                % (raw_fields,))
    return False


# --------------------------------------------------------------------------
# Per-file audits
# --------------------------------------------------------------------------
def audit_sp500(path):
    res = {
        "assessable": True, "lines_eq_records": True, "note": [],
        "total_csv_records": 0, "header_records": 0, "metadata_records": 0,
        "data_records": 0, "malformed_rows": 0, "malformed_refs": [],
        "invalid_date_rows": 0, "invalid_date_refs": [],
        "missing_date_cells": 0, "missing_date_refs": [],
        "missing_value_cells": 0, "missing_value_rowset": set(),
        "missing_value_refs": [],
        "invalid_numeric_cells": 0, "invalid_numeric_rowset": set(),
        "invalid_numeric_refs": [],
        "non_finite_cells": 0, "non_finite_rowset": set(),
        "non_finite_refs": [],
        "dates_all": [], "duplicate_dates": [], "chrono": "NOT ASSESSABLE",
        "min_date": "", "max_date": "",
        "rows_after_cutoff": 0, "rows_after_cutoff_refs": [],
        "pre_2000_rows": "n/a",
        "valid_sessions": [],  # list of (date, close, rec_no), file order
        "excluded_sessions": [],
    }
    lines, records = read_file_records(path)
    res["total_csv_records"] = len(records)
    if len(lines) != len(records):
        res["lines_eq_records"] = False
        res["note"].append(
            "physical lines (%d) and CSV records (%d) differ; references "
            "state 'record N' (1-based CSV record)" % (len(lines), len(records)))
        add_finding("C2.00", "sp500_history_to_2020", "INFO", 0, [], res["note"][0])
    if not records or not verify_header(records[0], SP500_EXPECTED_HEADER):
        res["assessable"] = False
        add_finding("C2.01", "sp500_history_to_2020", "NOT ASSESSABLE", "", [],
                    "header verification failed; per-file checks skipped (conservative)")
        return res
    res["header_records"] = 1

    # Metadata rows 2 and 3 must match the documented pattern.
    ok_meta = False
    if len(records) >= 3:
        row2, row3 = records[1], records[2]
        ok2 = row2 and row2[0].strip() == "Ticker"
        ok3 = row3 and row3[0].strip() == "Date" and all(f.strip() == "" for f in row3[1:])
        ok_meta = bool(ok2 and ok3)
    if not ok_meta:
        res["assessable"] = False
        add_finding("C2.00", "sp500_history_to_2020", "NOT ASSESSABLE", "", [],
                    "metadata rows 2-3 do not match the documented pattern; "
                    "no record treated as data (conservative)")
        return res
    res["metadata_records"] = 2

    data = [(i, rec) for i, rec in enumerate(records[3:], start=4)]
    log_rows("S&P: exclude header + 2 metadata records", len(records), len(data),
             "documented structure: record 1 header, records 2-3 metadata")
    res["data_records"] = len(data)

    # Filter 1: malformed rows (unexpected field count or blank record).
    kept = []
    for rec_no, rec in data:
        if len(rec) != 7 or all(f.strip() == "" for f in rec):
            res["malformed_rows"] += 1
            res["malformed_refs"].append(rec_no)
        else:
            kept.append((rec_no, rec))
    log_rows("S&P: drop malformed rows", len(data), len(kept),
             "field count != 7 or blank record; refs preserved in C2.06")

    # Per-row scans on structurally well-formed rows.
    kept2 = []
    for rec_no, rec in kept:
        d, dkind = parse_date(rec[0], "%Y-%m-%d")
        if dkind == "missing":
            res["missing_date_cells"] += 1
            res["missing_date_refs"].append(rec_no)
            res["missing_value_cells"] += 1
            res["missing_value_rowset"].add(rec_no)
            res["missing_value_refs"].append((rec_no, 0))
        elif dkind == "invalid":
            res["invalid_date_rows"] += 1
            res["invalid_date_refs"].append((rec_no, rec[0]))
        for idx in range(1, 7):
            v, kind = parse_float(rec[idx])
            if kind == "missing":
                res["missing_value_cells"] += 1
                res["missing_value_rowset"].add(rec_no)
                res["missing_value_refs"].append((rec_no, idx))
            elif kind == "invalid":
                res["invalid_numeric_cells"] += 1
                res["invalid_numeric_rowset"].add(rec_no)
                res["invalid_numeric_refs"].append((rec_no, SP500_EXPECTED_HEADER[idx], rec[idx]))
            elif kind == "non-finite":
                res["non_finite_cells"] += 1
                res["non_finite_rowset"].add(rec_no)
                res["non_finite_refs"].append((rec_no, SP500_EXPECTED_HEADER[idx], rec[idx]))
        if d is not None:
            res["dates_all"].append(d)
        # A row stays eligible for reconstruction only with a parsed date
        # AND a valid finite Close (column index 2). Anomalies in other
        # columns are reported but do not exclude the row (documented).
        close, ckind = parse_float(rec[2])
        if d is not None and ckind == "ok":
            kept2.append((d, close, rec_no))
        elif d is not None:
            res["excluded_sessions"].append((rec_no, "invalid/missing/non-finite Close"))
    log_rows("S&P: drop rows without parsed date or valid finite Close",
             len(kept), len(kept2),
             "required values for reconstruction (date, Close); refs in C2.01/C2.05/C2.07/C2.08")

    res["valid_sessions"] = kept2

    # Duplicates and chronology on ALL parseable dates (not only valid ones).
    counts = Counter(res["dates_all"])
    dups = sorted(d for d, n in counts.items() if n > 1)
    res["duplicate_dates"] = dups
    seq = res["dates_all"]
    res["chrono"] = "ASCENDING" if all(seq[i] < seq[i + 1] for i in range(len(seq) - 1)) else "NOT ASCENDING"
    if seq:
        res["min_date"] = min(seq).isoformat()
        res["max_date"] = max(seq).isoformat()

    late = [(rec_no, d) for rec_no, rec in data
            for d in [parse_date(rec[0], "%Y-%m-%d")[0]] if d is not None and d > CUTOFF]
    res["rows_after_cutoff"] = len(late)
    res["rows_after_cutoff_refs"] = late
    return res


def audit_vix(path):
    res = {
        "assessable": True, "lines_eq_records": True, "note": [],
        "total_csv_records": 0, "header_records": 0, "metadata_records": 0,
        "data_records": 0, "malformed_rows": 0, "malformed_refs": [],
        "invalid_date_rows": 0, "invalid_date_refs": [],
        "missing_date_cells": 0, "missing_date_refs": [],
        "missing_value_cells": 0, "missing_value_rowset": set(),
        "missing_value_refs": [],
        "invalid_numeric_cells": 0, "invalid_numeric_rowset": set(),
        "invalid_numeric_refs": [],
        "non_finite_cells": 0, "non_finite_rowset": set(),
        "non_finite_refs": [],
        "dates_all": [], "duplicate_dates": [], "chrono": "NOT ASSESSABLE",
        "min_date": "", "max_date": "",
        "rows_after_cutoff": 0, "rows_after_cutoff_refs": [],
        "pre_2000_rows": 0,
        "valid_sessions": [],
        "excluded_sessions": [],
    }
    lines, records = read_file_records(path)
    res["total_csv_records"] = len(records)
    if len(lines) != len(records):
        res["lines_eq_records"] = False
        res["note"].append(
            "physical lines (%d) and CSV records (%d) differ; references "
            "state 'record N'" % (len(lines), len(records)))
        add_finding("C2.00", "vix_history_to_2020", "INFO", 0, [], res["note"][0])
    if not records or not verify_header(records[0], VIX_EXPECTED_HEADER):
        res["assessable"] = False
        add_finding("C2.01", "vix_history_to_2020", "NOT ASSESSABLE", "", [],
                    "header verification failed; per-file checks skipped (conservative)")
        return res
    res["header_records"] = 1

    data = [(i, rec) for i, rec in enumerate(records[1:], start=2)]
    log_rows("VIX: exclude header record", len(records), len(data),
             "documented structure: record 1 header, no metadata rows")
    res["data_records"] = len(data)

    kept = []
    for rec_no, rec in data:
        if len(rec) != 5 or all(f.strip() == "" for f in rec):
            res["malformed_rows"] += 1
            res["malformed_refs"].append(rec_no)
        else:
            kept.append((rec_no, rec))
    log_rows("VIX: drop malformed rows", len(data), len(kept),
             "field count != 5 or blank record; refs preserved in C2.06")

    kept2 = []
    for rec_no, rec in kept:
        d, dkind = parse_date(rec[0], "%m/%d/%Y")
        if dkind == "missing":
            res["missing_date_cells"] += 1
            res["missing_date_refs"].append(rec_no)
            res["missing_value_cells"] += 1
            res["missing_value_rowset"].add(rec_no)
            res["missing_value_refs"].append((rec_no, 0))
        elif dkind == "invalid":
            res["invalid_date_rows"] += 1
            res["invalid_date_refs"].append((rec_no, rec[0]))
        for idx in range(1, 5):
            v, kind = parse_float(rec[idx])
            if kind == "missing":
                res["missing_value_cells"] += 1
                res["missing_value_rowset"].add(rec_no)
                res["missing_value_refs"].append((rec_no, idx))
            elif kind == "invalid":
                res["invalid_numeric_cells"] += 1
                res["invalid_numeric_rowset"].add(rec_no)
                res["invalid_numeric_refs"].append((rec_no, VIX_EXPECTED_HEADER[idx], rec[idx]))
            elif kind == "non-finite":
                res["non_finite_cells"] += 1
                res["non_finite_rowset"].add(rec_no)
                res["non_finite_refs"].append((rec_no, VIX_EXPECTED_HEADER[idx], rec[idx]))
        if d is not None:
            res["dates_all"].append(d)
            if d < PRE2000:
                res["pre_2000_rows"] += 1
            if d > CUTOFF:
                res["rows_after_cutoff"] += 1
                res["rows_after_cutoff_refs"].append((rec_no, d))
        close, ckind = parse_float(rec[4])  # CLOSE column
        if d is not None and ckind == "ok":
            kept2.append((d, close, rec_no))
        elif d is not None:
            res["excluded_sessions"].append((rec_no, "invalid/missing/non-finite CLOSE"))
    log_rows("VIX: drop rows without parsed date or valid finite CLOSE",
             len(kept), len(kept2),
             "required values for reconstruction (date, CLOSE); refs in C2.01/C2.05/C2.07/C2.08")

    res["valid_sessions"] = kept2
    counts = Counter(res["dates_all"])
    res["duplicate_dates"] = sorted(d for d, n in counts.items() if n > 1)
    seq = res["dates_all"]
    res["chrono"] = "ASCENDING" if all(seq[i] < seq[i + 1] for i in range(len(seq) - 1)) else "NOT ASCENDING"
    if seq:
        res["min_date"] = min(seq).isoformat()
        res["max_date"] = max(seq).isoformat()
    return res


def audit_tv(path):
    res = {
        "assessable": True, "lines_eq_records": True, "note": [],
        "total_csv_records": 0, "header_records": 0, "metadata_records": 0,
        "data_records": 0, "malformed_rows": 0, "malformed_refs": [],
        "invalid_date_rows": 0, "invalid_date_refs": [],
        "missing_date_cells": 0, "missing_date_refs": [],
        "missing_value_cells": 0, "missing_value_rowset": set(),
        "missing_value_refs": [],
        "invalid_numeric_cells": 0, "invalid_numeric_rowset": set(),
        "invalid_numeric_refs": [],
        "non_finite_cells": 0, "non_finite_rowset": set(),
        "non_finite_refs": [],
        "rows_after_cutoff": 0, "rows_after_cutoff_refs": [],
        "pre_2000_rows": "n/a",
        "feature_dates": [], "outcome_dates": [],
        "duplicate_feature_dates": [], "duplicate_outcome_dates": [],
        "duplicate_pairs": [],
        "feature_lt_outcome_violations": [],
        "partition_counter": Counter(), "unexpected_partition_rows": [],
        "train_out_of_range": [], "validation_out_of_range": [],
        "invalid_y_true_rows": [],
        "rows": [],   # list of row dicts for the comparison stage
        "pair_map": {},
    }
    lines, records = read_file_records(path)
    res["total_csv_records"] = len(records)
    if len(lines) != len(records):
        res["lines_eq_records"] = False
        res["note"].append(
            "physical lines (%d) and CSV records (%d) differ; references "
            "state 'record N'" % (len(lines), len(records)))
        add_finding("C2.00", "train_validation", "INFO", 0, [], res["note"][0])
    if not records or not verify_header(records[0], TV_EXPECTED_HEADER):
        res["assessable"] = False
        add_finding("C2.01", "train_validation", "NOT ASSESSABLE", "", [],
                    "header verification failed; per-file checks skipped (conservative)")
        return res
    res["header_records"] = 1

    data = [(i, rec) for i, rec in enumerate(records[1:], start=2)]
    log_rows("TV: exclude header record", len(records), len(data),
             "documented structure: record 1 header, no metadata rows")
    res["data_records"] = len(data)

    kept = []
    for rec_no, rec in data:
        if len(rec) != 9 or all(f.strip() == "" for f in rec):
            res["malformed_rows"] += 1
            res["malformed_refs"].append(rec_no)
        else:
            kept.append((rec_no, rec))
    log_rows("TV: drop malformed rows", len(data), len(kept),
             "field count != 9 or blank record; refs preserved in C2.06")

    for rec_no, rec in kept:
        fd, fdkind = parse_date(rec[0], "%Y-%m-%d")
        od, odkind = parse_date(rec[1], "%Y-%m-%d")
        for kind_i, (dt, dkind) in enumerate(((fd, fdkind), (od, odkind))):
            if dkind == "missing":
                res["missing_date_cells"] += 1
                res["missing_date_refs"].append(rec_no)
                res["missing_value_cells"] += 1
                res["missing_value_rowset"].add(rec_no)
                res["missing_value_refs"].append((rec_no, kind_i))
            elif dkind == "invalid":
                res["invalid_date_rows"] += 1
                res["invalid_date_refs"].append((rec_no, FEATURE_IDX[kind_i], rec[kind_i]))
        for idx in range(2, 7):
            v, kind = parse_float(rec[idx])
            if kind == "missing":
                res["missing_value_cells"] += 1
                res["missing_value_rowset"].add(rec_no)
                res["missing_value_refs"].append((rec_no, FEATURE_IDX[idx]))
            elif kind == "invalid":
                res["invalid_numeric_cells"] += 1
                res["invalid_numeric_rowset"].add(rec_no)
                res["invalid_numeric_refs"].append((rec_no, FEATURE_IDX[idx], rec[idx]))
            elif kind == "non-finite":
                res["non_finite_cells"] += 1
                res["non_finite_rowset"].add(rec_no)
                res["non_finite_refs"].append((rec_no, FEATURE_IDX[idx], rec[idx]))
        if fd is not None:
            res["feature_dates"].append(fd)
        if od is not None:
            res["outcome_dates"].append(od)
            if od > CUTOFF:
                res["rows_after_cutoff"] += 1
                res["rows_after_cutoff_refs"].append((rec_no, od))

        y_raw = rec[7].strip()
        part_raw = rec[8].strip()
        res["partition_counter"][part_raw if part_raw else "<missing>"] += 1
        if part_raw not in ("train", "validation"):
            res["unexpected_partition_rows"].append((rec_no, part_raw))
        if y_raw not in ("0", "1"):
            res["invalid_y_true_rows"].append((rec_no, y_raw))
        if fd is not None and od is not None:
            if fd >= od:
                res["feature_lt_outcome_violations"].append((rec_no, fd.isoformat(), od.isoformat()))
            if part_raw == "train" and not (TRAIN_START <= od <= TRAIN_END):
                res["train_out_of_range"].append((rec_no, od.isoformat()))
            if part_raw == "validation" and not (VALID_START <= od <= CUTOFF):
                res["validation_out_of_range"].append((rec_no, od.isoformat()))
            res["rows"].append({
                "rec_no": rec_no, "fd": fd, "od": od,
                "features_raw": [rec[i] for i in range(2, 7)],
                "y_raw": y_raw, "partition": part_raw,
            })
        else:
            res["rows"].append({
                "rec_no": rec_no, "fd": fd, "od": od,
                "features_raw": [rec[i] for i in range(2, 7)],
                "y_raw": y_raw, "partition": part_raw,
            })

    log_rows("TV: assemble parsed rows for cross-checks", len(kept), len(res["rows"]),
             "all structurally well-formed rows retained; anomalies preserved")

    cfd = Counter(res["feature_dates"])
    cod = Counter(res["outcome_dates"])
    res["duplicate_feature_dates"] = sorted(d for d, n in cfd.items() if n > 1)
    res["duplicate_outcome_dates"] = sorted(d for d, n in cod.items() if n > 1)
    pair_counts = Counter((r["fd"], r["od"]) for r in res["rows"] if r["fd"] and r["od"])
    res["duplicate_pairs"] = sorted(k for k, n in pair_counts.items() if n > 1)

    # First-occurrence pair map for the comparison stage; duplicate pairs,
    # if any, make the comparison NOT ASSESSABLE (checked downstream).
    for r in res["rows"]:
        if r["fd"] is not None and r["od"] is not None:
            res["pair_map"].setdefault((r["fd"], r["od"]), r)
    return res


# --------------------------------------------------------------------------
# Cross-checks and reconstruction
# --------------------------------------------------------------------------
def next_session_check(sp, tv):
    check_id = "C2.13"
    if not (sp["assessable"] and sp["chrono"] == "ASCENDING" and not sp["duplicate_dates"]):
        add_finding(check_id, "train_validation", "NOT ASSESSABLE", "", [],
                    "requires the S&P history to be chronologically ascending "
                    "with unique parsed dates; condition failed")
        return ""
    index_of = {d: i for i, (d, c, rn) in enumerate(sp["valid_sessions"])}
    n = len(sp["valid_sessions"])
    violations = []
    for r in tv["rows"]:
        fd, od = r["fd"], r["od"]
        if fd is None or od is None:
            continue
        if fd not in index_of:
            violations.append((r["rec_no"], fd.isoformat(), "feature_date is not an observed S&P session with a valid Close"))
            continue
        i = index_of[fd]
        if i + 1 >= n:
            violations.append((r["rec_no"], fd.isoformat(), "no next S&P session exists in the restricted history"))
        elif sp["valid_sessions"][i + 1][0] != od:
            violations.append((r["rec_no"], fd.isoformat(),
                               "outcome_date %s != next observed S&P session %s"
                               % (od.isoformat(), sp["valid_sessions"][i + 1][0].isoformat())))
    status = "ANOMALY" if violations else "PASS"
    add_finding(check_id, "train_validation", status, len(violations), violations,
                "outcome_date must equal the immediate next observed S&P session after feature_date (exact date join)")
    return "ok" if not violations else "violations=%d" % len(violations)


def reconstruct_common_sample(sp, vix):
    """Rebuild the eligible common sample (outcome dates <= 2020-12-31)
    from the restricted histories. Returns (recon_dict, status, extremes)
    where recon_dict maps (feature_date, outcome_date) ->
    (5 features..., y_true)."""
    name = "common_sample_reconstruction"
    gate = (sp["assessable"] and vix["assessable"]
            and sp["chrono"] == "ASCENDING" and not sp["duplicate_dates"]
            and vix["chrono"] == "ASCENDING" and not vix["duplicate_dates"])
    if not gate:
        add_finding("C2.16", name, "NOT ASSESSABLE", "", [],
                    "requires both histories chronologically ascending with "
                    "unique parsed dates and verified headers; condition failed")
        return {}, "NOT ASSESSABLE", None

    sessions = sp["valid_sessions"]            # (date, close, rec_no)
    vix_obs = vix["valid_sessions"]            # (date, close, rec_no)
    n_sess = len(sessions)

    # S&P returns between consecutive valid observed closes.
    ret = [None] * n_sess
    for i in range(1, n_sess):
        ret[i] = ratio(sessions[i][1], sessions[i - 1][1])
    nonfinite_ret = sum(1 for v in ret[1:] if v is None)
    if nonfinite_ret:
        add_finding("C2.16", name, "ANOMALY", nonfinite_ret, [],
                    "%d consecutive-close S&P return(s) not computable as "
                    "finite numbers (zero denominator or overflow)" % nonfinite_ret)

    vix_index_of = {d: j for j, (d, c, rn) in enumerate(vix_obs)}
    vix_close = [v[1] for v in vix_obs]

    # Sequential eligibility filters, each logged with before/after counts.
    before = n_sess
    cand1 = []
    target_returns = {}
    for i in range(n_sess - 1):
        r_next = ratio(sessions[i + 1][1], sessions[i][1])
        if r_next is not None:
            cand1.append(i)
            target_returns[i] = r_next
    log_rows("Reconstruction: require observable next-session outcome", before, len(cand1),
             "next S&P session must exist with valid finite closes (target)")

    cand2 = [i for i in cand1 if i >= 1 and ret[i] is not None]
    log_rows("Reconstruction: require sp500_return_t", len(cand1), len(cand2),
             "previous observed S&P session with valid finite close")

    cand3 = [i for i in cand2 if i >= 20 and all(ret[j] is not None for j in range(i - 19, i + 1))]
    log_rows("Reconstruction: require sp500_realized_vol20_t (full 20-return window)",
             len(cand2), len(cand3),
             "20 consecutive valid daily returns ending at t (21 observed closes)")

    cand4 = [i for i in cand3 if sessions[i][0] in vix_index_of]
    log_rows("Reconstruction: require vix_close_t (same-date VIX observation)",
             len(cand3), len(cand4),
             "VIX close observed on the feature date itself; no filling/alignment")

    cand5 = []
    for i in cand4:
        j = vix_index_of[sessions[i][0]]
        if j >= 1 and ratio(vix_close[j], vix_close[j - 1]) is not None:
            cand5.append(i)
    log_rows("Reconstruction: require vix_change_t", len(cand4), len(cand5),
             "previous native VIX session with valid finite CLOSE")

    cand6 = []
    for i in cand5:
        j = vix_index_of[sessions[i][0]]
        m = mean(vix_close[j - 19:j + 1])
        if ratio(vix_close[j], m) is not None:
            cand6.append(i)
    log_rows("Reconstruction: require vix_relative20_t (full 20-observation window)",
             len(cand5), len(cand6),
             "latest 20 valid VIX closes ending at t inclusive (needs 20 VIX observations)")

    recon = {}
    for i in cand6:
        od = sessions[i + 1][0]
        if od > CUTOFF:
            continue
        d_t = sessions[i][0]
        j = vix_index_of[d_t]
        feats = (
            vix_close[j],
            ratio(vix_close[j], vix_close[j - 1]),
            ratio(vix_close[j], mean(vix_close[j - 19:j + 1])),
            ret[i],
            stdev(ret[i - 19:i + 1]),  # sample SD, ddof=1
        )
        y = 1 if target_returns[i] <= -0.02 else 0
        recon[(d_t, od)] = feats + (y,)
    log_rows("Reconstruction: restrict outcome_date <= 2020-12-31", len(cand6), len(recon),
             "restricted-history cutoff (permitted pre-2000 VIX history preserved upstream)")

    if recon:
        keys_sorted = sorted(recon.keys())
        extremes = {
            "first_feature": keys_sorted[0][0].isoformat(),
            "last_feature": keys_sorted[-1][0].isoformat(),
            "first_outcome": keys_sorted[0][1].isoformat(),
            "last_outcome": keys_sorted[-1][1].isoformat(),
        }
        add_finding("C2.21", name, "INFO", 0, [],
                    "calculated eligible extremes (parsed dates, chronological): "
                    "feature %s..%s, outcome %s..%s"
                    % (extremes["first_feature"], extremes["last_feature"],
                       extremes["first_outcome"], extremes["last_outcome"]))
    else:
        extremes = None
        add_finding("C2.21", name, "NOT ASSESSABLE", "", [],
                    "reconstruction produced an empty common sample")
    return recon, "COMPLETED", extremes


def compare_with_train_validation(recon, recon_status, tv, extremes):
    name = "common_sample_comparison"
    summary = {
        "reconstruction_status": recon_status,
        "reconstructed_eligible_outcomes": len(recon),
        "matched_pairs": "", "missing_pairs": "", "extra_pairs": "",
        "feature_mismatch_pairs": "", "target_mismatch_pairs": "",
        "max_abs_discrepancy_overall": "",
        "first_eligible_feature_date": extremes["first_feature"] if extremes else "",
        "last_eligible_feature_date": extremes["last_feature"] if extremes else "",
        "first_eligible_outcome_date": extremes["first_outcome"] if extremes else "",
        "last_eligible_outcome_date": extremes["last_outcome"] if extremes else "",
        "max_abs_by_feature": {f: 0.0 for f in FEATURE_NAMES},
    }
    if recon_status != "COMPLETED":
        add_finding("C2.17", name, "NOT ASSESSABLE", "", [],
                    "upstream reconstruction is NOT ASSESSABLE")
        add_finding("C2.18", name, "NOT ASSESSABLE", "", [],
                    "upstream reconstruction is NOT ASSESSABLE")
        add_finding("C2.19", name, "NOT ASSESSABLE", "", [],
                    "upstream reconstruction is NOT ASSESSABLE")
        add_finding("C2.20", name, "NOT ASSESSABLE", "", [],
                    "upstream reconstruction is NOT ASSESSABLE")
        return summary
    if tv["duplicate_pairs"]:
        add_finding("C2.17", name, "NOT ASSESSABLE", len(tv["duplicate_pairs"]),
                    [(fd.isoformat(), od.isoformat()) for fd, od in tv["duplicate_pairs"]],
                    "duplicate (feature_date, outcome_date) pairs in train_validation")
        for cid in ("C2.18", "C2.19", "C2.20"):
            add_finding(cid, name, "NOT ASSESSABLE", "", [],
                        "duplicate (feature_date, outcome_date) pairs in train_validation")
        summary["max_abs_discrepancy_overall"] = "NOT ASSESSABLE"
        return summary

    tv_keys = set(tv["pair_map"].keys())
    recon_keys = set(recon.keys())
    missing = sorted(recon_keys - tv_keys)
    extra = sorted(tv_keys - recon_keys)
    matched = sorted(recon_keys & tv_keys)

    add_finding("C2.17", name, "ANOMALY" if missing else "PASS", len(missing),
                ["feature=%s outcome=%s" % (fd.isoformat(), od.isoformat()) for fd, od in missing],
                "pairs present in the reconstruction but absent from train_validation")
    add_finding("C2.18", name, "ANOMALY" if extra else "PASS", len(extra),
                ["feature=%s outcome=%s (record %s)" % (fd.isoformat(), od.isoformat(), tv["pair_map"][(fd, od)]["rec_no"])
                 for fd, od in extra],
                "pairs present in train_validation but absent from the reconstruction (extra pairs)")

    feature_mismatches = []
    target_mismatches = []
    overall_max = 0.0
    for key in matched:
        row = tv["pair_map"][key]
        feats_recon = recon[key]
        pair_bad = False
        for k, fname in enumerate(FEATURE_NAMES):
            v_file, kind = parse_float(row["features_raw"][k])
            v_rec = feats_recon[k]
            if kind != "ok":
                pair_bad = True
                feature_mismatches.append((row["rec_no"], fname, "file value not a valid finite number: %r" % row["features_raw"][k]))
                summary["max_abs_by_feature"][fname] = ""
                continue
            diff = abs(v_file - v_rec)
            if isinstance(summary["max_abs_by_feature"][fname], float):
                summary["max_abs_by_feature"][fname] = max(summary["max_abs_by_feature"][fname], diff)
            overall_max = max(overall_max, diff)
            if not math.isclose(v_file, v_rec, rel_tol=REL_TOL, abs_tol=ABS_TOL):
                pair_bad = True
                feature_mismatches.append((row["rec_no"], fname,
                                           "file=%.17g reconstructed=%.17g |diff|=%.3g" % (v_file, v_rec, diff)))
        y_file_ok = row["y_raw"] in ("0", "1")
        y_file = int(row["y_raw"]) if y_file_ok else None
        if not y_file_ok or y_file != feats_recon[5]:
            target_mismatches.append((row["rec_no"], key[0].isoformat(), key[1].isoformat(),
                                      "file y_true=%r reconstructed=%d" % (row["y_raw"], feats_recon[5])))

    add_finding("C2.19", name, "ANOMALY" if feature_mismatches else "PASS",
                len(feature_mismatches), feature_mismatches,
                "per-feature numeric comparison of matched pairs "
                "(tolerance %s); max |diff| per feature: %s"
                % (TOLERANCE_NOTE,
                   "; ".join("%s=%s" % (f, ("%.17g" % v) if isinstance(v, float) else v)
                             for f, v in summary["max_abs_by_feature"].items())))
    add_finding("C2.20", name, "ANOMALY" if target_mismatches else "PASS",
                len(target_mismatches), target_mismatches,
                "exact y_true comparison of matched pairs (inclusive -2% target)")

    summary["matched_pairs"] = len(matched)
    summary["missing_pairs"] = len(missing)
    summary["extra_pairs"] = len(extra)
    summary["feature_mismatch_pairs"] = len(feature_mismatches)
    summary["target_mismatch_pairs"] = len(target_mismatches)
    summary["max_abs_discrepancy_overall"] = "%.17g" % overall_max
    return summary


# --------------------------------------------------------------------------
# Findings emission for the per-file checks
# --------------------------------------------------------------------------
def emit_file_findings(res, file_label, is_vix=False, is_tv=False):
    f = file_label
    if not res["assessable"]:
        return
    add_finding("C2.01", f, "ANOMALY" if (res["invalid_date_rows"] or res["missing_date_cells"]) else "PASS",
                res["invalid_date_rows"] + res["missing_date_cells"],
                res["invalid_date_refs"] + [(r, "missing date cell") for r in res["missing_date_refs"]],
                "strict parsing with the documented format; missing date cells are counted under C2.05 too")
    add_finding("C2.02", f, "ANOMALY" if res["chrono"] != "ASCENDING" else "PASS", 0, [],
                "file-order chronology on parsed dates: %s" % res["chrono"])
    add_finding("C2.03", f, "ANOMALY" if res["duplicate_dates"] else "PASS", len(res["duplicate_dates"]),
                res["duplicate_dates"],
                "duplicate parsed dates in file order (distinct duplicated dates)")
    add_finding("C2.04", f, "INFO", 0, [],
                "parsed chronological min=%s max=%s (from %d parseable dates)"
                % (res["min_date"] or "none", res["max_date"] or "none", len(res["dates_all"])))
    add_finding("C2.05", f, "ANOMALY" if res["missing_value_cells"] else "PASS",
                res["missing_value_cells"], res["missing_value_refs"],
                "missing (empty) cells; %d row(s) affected" % len(res["missing_value_rowset"]))
    add_finding("C2.06", f, "ANOMALY" if res["malformed_rows"] else "PASS",
                res["malformed_rows"], res["malformed_refs"],
                "malformed rows (unexpected field count or blank record)")
    add_finding("C2.07", f, "ANOMALY" if res["invalid_numeric_cells"] else "PASS",
                res["invalid_numeric_cells"], res["invalid_numeric_refs"],
                "invalid numeric values (non-empty, unparsable as float); %d row(s) affected"
                % len(res["invalid_numeric_rowset"]))
    add_finding("C2.08", f, "ANOMALY" if res["non_finite_cells"] else "PASS",
                res["non_finite_cells"], res["non_finite_refs"],
                "non-finite numbers (NaN/inf); %d row(s) affected" % len(res["non_finite_rowset"]))
    add_finding("C2.09", f, "ANOMALY" if res["rows_after_cutoff"] else "PASS",
                res["rows_after_cutoff"], res["rows_after_cutoff_refs"],
                "observations dated after 2020-12-31 (restricted-history cutoff)")
    if is_vix:
        add_finding("C2.09", f, "INFO", res["pre_2000_rows"], [],
                    "pre-2000 VIX observations preserved (permitted historical inputs)")
    if is_tv:
        add_finding("C2.10", f, "ANOMALY" if res["duplicate_feature_dates"] else "PASS",
                    len(res["duplicate_feature_dates"]), res["duplicate_feature_dates"],
                    "duplicate feature dates")
        add_finding("C2.11", f, "ANOMALY" if (res["duplicate_outcome_dates"] or res["duplicate_pairs"]) else "PASS",
                    len(res["duplicate_outcome_dates"]) + len(res["duplicate_pairs"]),
                    res["duplicate_outcome_dates"] + res["duplicate_pairs"],
                    "duplicate outcome dates / duplicate (feature,outcome) pairs")
        add_finding("C2.12", f, "ANOMALY" if res["feature_lt_outcome_violations"] else "PASS",
                    len(res["feature_lt_outcome_violations"]), res["feature_lt_outcome_violations"],
                    "feature_date < outcome_date must hold (exact date comparison)")
        add_finding("C2.14", f,
                    "ANOMALY" if (res["unexpected_partition_rows"] or res["train_out_of_range"]
                                  or res["validation_out_of_range"]) else "PASS",
                    len(res["unexpected_partition_rows"]) + len(res["train_out_of_range"])
                    + len(res["validation_out_of_range"]),
                    res["unexpected_partition_rows"] + res["train_out_of_range"]
                    + res["validation_out_of_range"],
                    "partition labels found: %s; train outcomes must lie in %s..%s, "
                    "validation in %s..%s (by outcome_date)"
                    % (dict(res["partition_counter"]), TRAIN_START.isoformat(),
                       TRAIN_END.isoformat(), VALID_START.isoformat(), CUTOFF.isoformat()))
        add_finding("C2.15", f, "ANOMALY" if res["invalid_y_true_rows"] else "PASS",
                    len(res["invalid_y_true_rows"]), res["invalid_y_true_rows"],
                    "y_true must be exactly '0' or '1'")


# --------------------------------------------------------------------------
# Output writing (exclusive; both paths checked before any write)
# --------------------------------------------------------------------------
INTEGRITY_COLUMNS = [
    "run_id", "file",
    "total_csv_records", "header_records", "metadata_records", "data_records",
    "assessable",
    "malformed_rows",
    "invalid_date_rows", "missing_date_cells",
    "duplicate_date_count", "duplicate_date_values_capped",
    "file_order_chronological",
    "min_parsed_date", "max_parsed_date",
    "missing_value_cells", "missing_value_rows",
    "invalid_numeric_cells", "invalid_numeric_rows",
    "non_finite_cells", "non_finite_rows",
    "rows_after_2020_12_31", "pre_2000_rows",
    "unique_feature_dates", "duplicate_feature_date_values_capped",
    "unique_outcome_dates", "duplicate_outcome_date_values_capped",
    "feature_lt_outcome_violations",
    "outcome_not_next_session_violations",
    "partition_labels_found", "unexpected_partition_rows",
    "train_rows_out_of_range", "validation_rows_out_of_range",
    "invalid_y_true_rows",
    "reconstruction_status",
    "reconstructed_eligible_outcomes",
    "matched_pairs", "missing_pairs", "extra_pairs",
    "feature_mismatch_pairs", "target_mismatch_pairs",
    "max_abs_discrepancy_overall",
    "first_eligible_feature_date", "last_eligible_feature_date",
    "first_eligible_outcome_date", "last_eligible_outcome_date",
    "tolerance_note",
]

FINDINGS_COLUMNS = [
    "run_id", "check_id", "file", "status", "n_affected", "record_refs", "details",
]

NA = "n/a"


def cap(values):
    return format_refs(values)


def integrity_row(res, file_label, extra=None):
    row = {
        "run_id": RUN_ID,
        "file": file_label,
        "total_csv_records": res["total_csv_records"],
        "header_records": res["header_records"],
        "metadata_records": res["metadata_records"],
        "data_records": res["data_records"],
        "assessable": res["assessable"],
        "malformed_rows": res["malformed_rows"],
        "invalid_date_rows": res["invalid_date_rows"],
        "missing_date_cells": res["missing_date_cells"],
        "duplicate_date_count": len(res["duplicate_dates"]),
        "duplicate_date_values_capped": cap(res["duplicate_dates"]),
        "file_order_chronological": res["chrono"],
        "min_parsed_date": res["min_date"],
        "max_parsed_date": res["max_date"],
        "missing_value_cells": res["missing_value_cells"],
        "missing_value_rows": len(res["missing_value_rowset"]),
        "invalid_numeric_cells": res["invalid_numeric_cells"],
        "invalid_numeric_rows": len(res["invalid_numeric_rowset"]),
        "non_finite_cells": res["non_finite_cells"],
        "non_finite_rows": len(res["non_finite_rowset"]),
        "rows_after_2020_12_31": res["rows_after_cutoff"],
        "pre_2000_rows": res["pre_2000_rows"],
        "tolerance_note": TOLERANCE_NOTE,
    }
    for k in INTEGRITY_COLUMNS:
        row.setdefault(k, NA)
    if extra:
        row.update(extra)
    return row


def write_outputs(integrity_rows):
    # Both paths checked before anything is written.
    for path in (OUTPUT_INTEGRITY, OUTPUT_FINDINGS):
        if os.path.exists(path):
            sys.exit("ABORT: output file already exists: %s\n"
                     "Nothing was written. Output files are never overwritten." % path)
    os.makedirs(os.path.dirname(OUTPUT_INTEGRITY), exist_ok=True)
    try:
        with open(OUTPUT_INTEGRITY, "x", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=INTEGRITY_COLUMNS)
            writer.writeheader()
            writer.writerows(integrity_rows)
        with open(OUTPUT_FINDINGS, "x", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=FINDINGS_COLUMNS)
            writer.writeheader()
            writer.writerows(findings)
    except FileExistsError:
        sys.exit("ABORT: an output file was created concurrently; nothing overwritten.")
    return OUTPUT_INTEGRITY, OUTPUT_FINDINGS


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def main():
    for path in (SP500_PATH, VIX_PATH, TV_PATH):
        if not os.path.exists(path):
            sys.exit("ABORT: input file not found: %s\nNothing was written." % path)

    print("Step 2 data-integrity audit - Run ID: %s" % RUN_ID)
    print("Tolerances: %s" % TOLERANCE_NOTE)
    print()

    sp = audit_sp500(SP500_PATH)
    vix = audit_vix(VIX_PATH)
    tv = audit_tv(TV_PATH)

    emit_file_findings(sp, "sp500_history_to_2020")
    emit_file_findings(vix, "vix_history_to_2020", is_vix=True)
    emit_file_findings(tv, "train_validation", is_tv=True)

    next_session_status = next_session_check(sp, tv)

    recon, recon_status, extremes = reconstruct_common_sample(sp, vix)
    comparison = compare_with_train_validation(recon, recon_status, tv, extremes)

    row_sp = integrity_row(sp, "sp500_history_to_2020")
    row_vix = integrity_row(vix, "vix_history_to_2020")
    row_tv = integrity_row(tv, "train_validation", extra={
        "unique_feature_dates": len(set(tv["feature_dates"])),
        "duplicate_feature_date_values_capped": cap(tv["duplicate_feature_dates"]),
        "unique_outcome_dates": len(set(tv["outcome_dates"])),
        "duplicate_outcome_date_values_capped": cap(tv["duplicate_outcome_dates"]),
        "feature_lt_outcome_violations": len(tv["feature_lt_outcome_violations"]),
        "outcome_not_next_session_violations":
            next_session_status if next_session_status else NA,
        "partition_labels_found": ";".join("%s:%d" % (k, v) for k, v in sorted(tv["partition_counter"].items())),
        "unexpected_partition_rows": len(tv["unexpected_partition_rows"]),
        "train_rows_out_of_range": len(tv["train_out_of_range"]),
        "validation_rows_out_of_range": len(tv["validation_out_of_range"]),
        "invalid_y_true_rows": len(tv["invalid_y_true_rows"]),
    })
    row_cmp = integrity_row(
        {"total_csv_records": "", "header_records": "", "metadata_records": "",
         "data_records": "", "assessable": "", "malformed_rows": "",
         "invalid_date_rows": "", "missing_date_cells": "", "duplicate_dates": [],
         "chrono": "", "min_date": "", "max_date": "", "missing_value_cells": "",
         "missing_value_rowset": set(), "invalid_numeric_cells": "",
         "invalid_numeric_rowset": set(), "non_finite_cells": "",
         "non_finite_rowset": set(), "rows_after_cutoff": "", "pre_2000_rows": ""},
        "common_sample_comparison",
        extra={
            "reconstruction_status": comparison["reconstruction_status"],
            "reconstructed_eligible_outcomes": comparison["reconstructed_eligible_outcomes"],
            "matched_pairs": comparison["matched_pairs"],
            "missing_pairs": comparison["missing_pairs"],
            "extra_pairs": comparison["extra_pairs"],
            "feature_mismatch_pairs": comparison["feature_mismatch_pairs"],
            "target_mismatch_pairs": comparison["target_mismatch_pairs"],
            "max_abs_discrepancy_overall": comparison["max_abs_discrepancy_overall"],
            "first_eligible_feature_date": comparison["first_eligible_feature_date"],
            "last_eligible_feature_date": comparison["last_eligible_feature_date"],
            "first_eligible_outcome_date": comparison["first_eligible_outcome_date"],
            "last_eligible_outcome_date": comparison["last_eligible_outcome_date"],
        })

    p1, p2 = write_outputs([row_sp, row_vix, row_tv, row_cmp])

    print()
    print("Step 2 data-integrity audit complete.")
    print("Integrity summary saved to: %s" % p1)
    print("Findings ledger saved to:   %s" % p2)
    print("Findings recorded: %d (check ledger C2.01..C2.21)" % len(findings))
    anomalous = [f_ for f_ in findings if f_["status"] == "ANOMALY"]
    not_assessable = [f_ for f_ in findings if f_["status"] == "NOT ASSESSABLE"]
    print("ANOMALY findings: %d | NOT ASSESSABLE findings: %d" % (len(anomalous), len(not_assessable)))
    for f_ in anomalous:
        print("  ANOMALY %s %s: n=%s %s" % (f_["check_id"], f_["file"], f_["n_affected"], f_["details"][:120]))
    for f_ in not_assessable:
        print("  NOT ASSESSABLE %s %s: %s" % (f_["check_id"], f_["file"], f_["details"][:120]))


if __name__ == "__main__":
    main()
