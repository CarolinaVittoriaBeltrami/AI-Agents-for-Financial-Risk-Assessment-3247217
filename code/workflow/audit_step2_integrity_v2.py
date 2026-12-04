"""Step 2 (v2) — Read-only data-integrity audit of the three restricted
analyst inputs.

Run ID: workflow (supervised session).

v2 replaces src/workflow/audit_step2_integrity.py after static review
identified defects (see results/workflow/decisions.md, DEC-004). The
original v1 script and all Step 1 artifacts are preserved untouched.
Authorized scope and checks C2.01..C2.21 are unchanged; the corrections
are:

1. audit_tv() supplies and correctly calculates every field consumed by
   emit_file_findings() and integrity_row(); chronology and chronological
   extremes are checked separately for feature_date and outcome_date.
   No dummy values are inserted.
2. Histories are never compressed across missing or invalid required
   data. Session positions are preserved: a return uses ADJACENT
   original sessions only; a rolling window must contain all required
   valid observations in their original positions. If malformed rows or
   unparseable/missing dates prevent reliable session reconstruction,
   dependent checks are marked NOT ASSESSABLE. Next-session checks use
   the FULL observed-date calendar (positions preserved), never a
   calendar shortened by dropping sessions with invalid closes.
3. The VIX rolling mean explicitly requires j >= 19 AND a complete
   valid window of 20 original VIX observations ending at t.
4. Malformed-row handling is safe throughout, including the cutoff
   scan; empty records are reported without IndexError.
5. Empty y_true and partition cells are counted in field-level
   missing-value findings as well as their constraint checks; both
   train_validation date columns are checked against the cutoff.
6. No misleading PASS: empty histories, empty reconstructions and zero
   matched pairs are NOT ASSESSABLE, not PASS. Feature-value mismatch
   counts and distinct affected date pairs are reported as separate
   quantities.
7. Every excluded reconstruction candidate date is recorded with its
   reason in the findings output (warm-up exclusions, absent same-date
   VIX observations, unavailable next-session outcomes, invalid-close
   windows, cutoff), with before/after console counts preserved.

Read-only; Python 3.12 standard library only (csv, math, os, sys,
datetime, statistics, collections). Inputs are never sorted,
deduplicated, repaired or modified. Outputs (exclusive creation, both
paths checked before any write, never overwritten):
    results/workflow/audit_step2_integrity.csv
    results/workflow/audit_step2_findings.csv

Implementation tolerances (documented): numeric feature comparisons use
math.isclose(rel_tol=1e-8, abs_tol=1e-10) with maximum absolute
discrepancies reported; date, partition, y_true and
(feature_date, outcome_date) comparisons are exact.

Record references are 1-based CSV record numbers (header = record 1;
S&P metadata records = 2 and 3). Step 1 verified lines == records for
these files; if that ceases to hold, a note is emitted.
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

MAX_REFS = 25
FEATURE_IDX = {0: "feature_date", 1: "outcome_date", 2: "vix_close_t",
               3: "vix_change_t", 4: "vix_relative20_t", 5: "sp500_return_t",
               6: "sp500_realized_vol20_t", 7: "y_true", 8: "partition"}

findings = []


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------
def log_rows(action, before, after, reason):
    print("ROWS | %-66s | before=%d after=%d removed=%d | %s"
          % (action, before, after, before - after, reason))


def format_refs(refs):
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
    """num/den - 1; None if not computable as a finite number."""
    if den == 0:
        return None
    v = num / den - 1
    return v if math.isfinite(v) else None


def verify_header(raw_fields, expected, file_label):
    actual = [f.strip() for f in raw_fields]
    if actual == expected:
        return True
    add_finding("C2.00", file_label, "ANOMALY", 1, [1],
                "header does not match the documented names/order; raw: %r"
                % (raw_fields,))
    return False


def chrono_status(dates):
    """ASCENDING / NOT ASCENDING / NOT ASSESSABLE (no parseable dates)."""
    if not dates:
        return "NOT ASSESSABLE"
    if all(dates[i] < dates[i + 1] for i in range(len(dates) - 1)):
        return "ASCENDING"
    return "NOT ASCENDING"


def new_result(file_label):
    return {
        "file": file_label,
        "assessable": True, "lines_eq_records": True, "notes": [],
        "total_csv_records": 0, "header_records": 0, "metadata_records": 0,
        "data_records": 0,
        "malformed_rows": 0, "malformed_refs": [],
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
        "feature_lt_outcome_violations": [],
        "partition_counter": Counter(),
        "unexpected_partition_rows": [],
        "train_out_of_range": [],
        "validation_out_of_range": [],
        "invalid_y_true_rows": [],
        # Downstream-consumed fields with conservative defaults, so that
        # early returns (empty file, failed header/metadata verification)
        # still supply a complete schema. "chrono" defaults to NOT
        # ASSESSABLE: unknown structure must never fabricate a PASS.
        "sessions": [],
        "dates_all": [],
        "duplicate_dates": [],
        "chrono": "NOT ASSESSABLE",
        "min_date": "",
        "max_date": "",
        "session_structure_ok": False,
    }


def structure_ok(res):
    """True when session positions are reliably known: no malformed rows
    and no unparseable/missing dates among well-formed rows."""
    return (res["malformed_rows"] == 0
            and res["invalid_date_rows"] == 0
            and res["missing_date_cells"] == 0)


# --------------------------------------------------------------------------
# Per-file audits (positions preserved; no compression, no dropping of
# well-formed rows)
# --------------------------------------------------------------------------
def audit_sp500(path):
    res = new_result("sp500_history_to_2020")
    res["sessions"] = []
    lines, records = read_file_records(path)
    res["total_csv_records"] = len(records)
    if len(lines) != len(records):
        res["lines_eq_records"] = False
        note = ("physical lines (%d) and CSV records (%d) differ; references "
                "state 'record N' (1-based CSV record)" % (len(lines), len(records)))
        res["notes"].append(note)
        add_finding("C2.00", res["file"], "INFO", 0, [], note)
    if not records or not verify_header(records[0], SP500_EXPECTED_HEADER, res["file"]):
        res["assessable"] = False
        add_finding("C2.01", res["file"], "NOT ASSESSABLE", "", [],
                    "header verification failed; per-file checks skipped (conservative)")
        return res
    res["header_records"] = 1

    ok_meta = False
    if len(records) >= 3:
        row2, row3 = records[1], records[2]
        ok2 = row2 and row2[0].strip() == "Ticker"
        ok3 = row3 and row3[0].strip() == "Date" and all(f.strip() == "" for f in row3[1:])
        ok_meta = bool(ok2 and ok3)
    if not ok_meta:
        res["assessable"] = False
        add_finding("C2.00", res["file"], "NOT ASSESSABLE", "", [],
                    "metadata rows 2-3 do not match the documented pattern; "
                    "no record treated as data (conservative)")
        return res
    res["metadata_records"] = 2

    data = [(i, rec) for i, rec in enumerate(records[3:], start=4)]
    log_rows("S&P: exclude header + 2 metadata records", len(records), len(data),
             "documented structure: record 1 header, records 2-3 metadata")
    res["data_records"] = len(data)

    well_formed = []
    for rec_no, rec in data:
        if len(rec) != 7 or all(f.strip() == "" for f in rec):
            res["malformed_rows"] += 1
            res["malformed_refs"].append(rec_no)
        else:
            well_formed.append((rec_no, rec))
    log_rows("S&P: drop malformed rows", len(data), len(well_formed),
             "field count != 7 or blank record; refs preserved in C2.06; "
             "any malformed row makes session reconstruction NOT ASSESSABLE")

    for rec_no, rec in well_formed:
        d, dkind = parse_date(rec[0], "%Y-%m-%d")
        if dkind == "missing":
            res["missing_date_cells"] += 1
            res["missing_date_refs"].append(rec_no)
            res["missing_value_cells"] += 1
            res["missing_value_rowset"].add(rec_no)
            res["missing_value_refs"].append((rec_no, "Price(date)"))
        elif dkind == "invalid":
            res["invalid_date_rows"] += 1
            res["invalid_date_refs"].append((rec_no, rec[0]))
        close, ckind = parse_float(rec[2])
        for idx in range(1, 7):
            v, kind = parse_float(rec[idx])
            if kind == "missing":
                res["missing_value_cells"] += 1
                res["missing_value_rowset"].add(rec_no)
                res["missing_value_refs"].append((rec_no, SP500_EXPECTED_HEADER[idx]))
            elif kind == "invalid":
                res["invalid_numeric_cells"] += 1
                res["invalid_numeric_rowset"].add(rec_no)
                res["invalid_numeric_refs"].append((rec_no, SP500_EXPECTED_HEADER[idx], rec[idx]))
            elif kind == "non-finite":
                res["non_finite_cells"] += 1
                res["non_finite_rowset"].add(rec_no)
                res["non_finite_refs"].append((rec_no, SP500_EXPECTED_HEADER[idx], rec[idx]))
        if d is not None:
            res.setdefault("dates_all", []).append(d)
            if d > CUTOFF:
                res["rows_after_cutoff"] += 1
                res["rows_after_cutoff_refs"].append((rec_no, d.isoformat()))
        # Position preserved regardless of close validity.
        res["sessions"].append({
            "rec_no": rec_no, "date": d,
            "close": close if ckind == "ok" else None,
            "close_valid": ckind == "ok",
        })

    log_rows("S&P: retain all well-formed rows (session positions preserved)",
             len(well_formed), len(res["sessions"]),
             "no rows dropped; invalid required values are flagged per row and "
             "exclude only the specific features that need them")

    dates_all = res.get("dates_all", [])
    res["duplicate_dates"] = sorted(d for d, n in Counter(dates_all).items() if n > 1)
    res["chrono"] = chrono_status(dates_all)
    if dates_all:
        res["min_date"] = min(dates_all).isoformat()
        res["max_date"] = max(dates_all).isoformat()
    else:
        res["min_date"] = ""
        res["max_date"] = ""
    res["session_structure_ok"] = structure_ok(res)
    return res


def audit_vix(path):
    res = new_result("vix_history_to_2020")
    res["sessions"] = []
    lines, records = read_file_records(path)
    res["total_csv_records"] = len(records)
    if len(lines) != len(records):
        res["lines_eq_records"] = False
        note = ("physical lines (%d) and CSV records (%d) differ; references "
                "state 'record N'" % (len(lines), len(records)))
        res["notes"].append(note)
        add_finding("C2.00", res["file"], "INFO", 0, [], note)
    if not records or not verify_header(records[0], VIX_EXPECTED_HEADER, res["file"]):
        res["assessable"] = False
        add_finding("C2.01", res["file"], "NOT ASSESSABLE", "", [],
                    "header verification failed; per-file checks skipped (conservative)")
        return res
    res["header_records"] = 1

    data = [(i, rec) for i, rec in enumerate(records[1:], start=2)]
    log_rows("VIX: exclude header record", len(records), len(data),
             "documented structure: record 1 header, no metadata rows")
    res["data_records"] = len(data)

    well_formed = []
    for rec_no, rec in data:
        if len(rec) != 5 or all(f.strip() == "" for f in rec):
            res["malformed_rows"] += 1
            res["malformed_refs"].append(rec_no)
        else:
            well_formed.append((rec_no, rec))
    log_rows("VIX: drop malformed rows", len(data), len(well_formed),
             "field count != 5 or blank record; refs preserved in C2.06; "
             "any malformed row makes session reconstruction NOT ASSESSABLE")

    for rec_no, rec in well_formed:
        d, dkind = parse_date(rec[0], "%m/%d/%Y")
        if dkind == "missing":
            res["missing_date_cells"] += 1
            res["missing_date_refs"].append(rec_no)
            res["missing_value_cells"] += 1
            res["missing_value_rowset"].add(rec_no)
            res["missing_value_refs"].append((rec_no, "DATE"))
        elif dkind == "invalid":
            res["invalid_date_rows"] += 1
            res["invalid_date_refs"].append((rec_no, rec[0]))
        close, ckind = parse_float(rec[4])
        for idx in range(1, 5):
            v, kind = parse_float(rec[idx])
            if kind == "missing":
                res["missing_value_cells"] += 1
                res["missing_value_rowset"].add(rec_no)
                res["missing_value_refs"].append((rec_no, VIX_EXPECTED_HEADER[idx]))
            elif kind == "invalid":
                res["invalid_numeric_cells"] += 1
                res["invalid_numeric_rowset"].add(rec_no)
                res["invalid_numeric_refs"].append((rec_no, VIX_EXPECTED_HEADER[idx], rec[idx]))
            elif kind == "non-finite":
                res["non_finite_cells"] += 1
                res["non_finite_rowset"].add(rec_no)
                res["non_finite_refs"].append((rec_no, VIX_EXPECTED_HEADER[idx], rec[idx]))
        if d is not None:
            res.setdefault("dates_all", []).append(d)
            if d < PRE2000:
                res["pre_2000_rows"] = (0 if not isinstance(res["pre_2000_rows"], int)
                                        else res["pre_2000_rows"]) + 1
            if d > CUTOFF:
                res["rows_after_cutoff"] += 1
                res["rows_after_cutoff_refs"].append((rec_no, d.isoformat()))
        res["sessions"].append({
            "rec_no": rec_no, "date": d,
            "close": close if ckind == "ok" else None,
            "close_valid": ckind == "ok",
        })

    log_rows("VIX: retain all well-formed rows (session positions preserved)",
             len(well_formed), len(res["sessions"]),
             "no rows dropped; invalid required values are flagged per row and "
             "exclude only the specific features that need them")

    dates_all = res.get("dates_all", [])
    res["duplicate_dates"] = sorted(d for d, n in Counter(dates_all).items() if n > 1)
    res["chrono"] = chrono_status(dates_all)
    if dates_all:
        res["min_date"] = min(dates_all).isoformat()
        res["max_date"] = max(dates_all).isoformat()
    else:
        res["min_date"] = ""
        res["max_date"] = ""
    res["session_structure_ok"] = structure_ok(res)
    return res


def audit_tv(path):
    res = new_result("train_validation")
    # TV-specific defaults so that early returns (empty file, failed
    # header verification) still supply every field consumed downstream
    # (next_session_check, compare_with_train_validation, integrity_row,
    # emit_file_findings). Chronology defaults to NOT ASSESSABLE.
    res["rows"] = []
    res["feature_dates"] = []
    res["outcome_dates"] = []
    res["feature_chrono"] = "NOT ASSESSABLE"
    res["outcome_chrono"] = "NOT ASSESSABLE"
    res["feature_min"] = ""
    res["feature_max"] = ""
    res["outcome_min"] = ""
    res["outcome_max"] = ""
    res["duplicate_feature_dates"] = []
    res["duplicate_outcome_dates"] = []
    res["duplicate_pairs"] = []
    res["pair_map"] = {}
    res["parseable_pairs"] = 0
    lines, records = read_file_records(path)
    res["total_csv_records"] = len(records)
    if len(lines) != len(records):
        res["lines_eq_records"] = False
        note = ("physical lines (%d) and CSV records (%d) differ; references "
                "state 'record N'" % (len(lines), len(records)))
        res["notes"].append(note)
        add_finding("C2.00", res["file"], "INFO", 0, [], note)
    if not records or not verify_header(records[0], TV_EXPECTED_HEADER, res["file"]):
        res["assessable"] = False
        add_finding("C2.01", res["file"], "NOT ASSESSABLE", "", [],
                    "header verification failed; per-file checks skipped (conservative)")
        return res
    res["header_records"] = 1

    data = [(i, rec) for i, rec in enumerate(records[1:], start=2)]
    log_rows("TV: exclude header record", len(records), len(data),
             "documented structure: record 1 header, no metadata rows")
    res["data_records"] = len(data)

    well_formed = []
    for rec_no, rec in data:
        if len(rec) != 9 or all(f.strip() == "" for f in rec):
            res["malformed_rows"] += 1
            res["malformed_refs"].append(rec_no)
        else:
            well_formed.append((rec_no, rec))
    log_rows("TV: drop malformed rows", len(data), len(well_formed),
             "field count != 9 or blank record; refs preserved in C2.06")

    res["rows"] = []
    for rec_no, rec in well_formed:
        fd, fdkind = parse_date(rec[0], "%Y-%m-%d")
        od, odkind = parse_date(rec[1], "%Y-%m-%d")
        for col_i, (dt, dkind) in enumerate(((fd, fdkind), (od, odkind))):
            cname = FEATURE_IDX[col_i]
            if dkind == "missing":
                res["missing_date_cells"] += 1
                res["missing_date_refs"].append(rec_no)
                res["missing_value_cells"] += 1
                res["missing_value_rowset"].add(rec_no)
                res["missing_value_refs"].append((rec_no, cname))
            elif dkind == "invalid":
                res["invalid_date_rows"] += 1
                res["invalid_date_refs"].append((rec_no, cname, rec[col_i]))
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

        y_raw = rec[7].strip()
        part_raw = rec[8].strip()
        if y_raw == "":
            res["missing_value_cells"] += 1
            res["missing_value_rowset"].add(rec_no)
            res["missing_value_refs"].append((rec_no, "y_true"))
        if part_raw == "":
            res["missing_value_cells"] += 1
            res["missing_value_rowset"].add(rec_no)
            res["missing_value_refs"].append((rec_no, "partition"))
        res["partition_counter"][part_raw if part_raw else "<missing>"] += 1
        if part_raw not in ("train", "validation"):
            res["unexpected_partition_rows"].append((rec_no, part_raw if part_raw else "<missing>"))
        if y_raw not in ("0", "1"):
            res["invalid_y_true_rows"].append((rec_no, y_raw if y_raw else "<missing>"))

        if fd is not None:
            res.setdefault("feature_dates", []).append(fd)
            if fd > CUTOFF:
                res["rows_after_cutoff"] += 1
                res["rows_after_cutoff_refs"].append((rec_no, "feature_date", fd.isoformat()))
        if od is not None:
            res.setdefault("outcome_dates", []).append(od)
            if od > CUTOFF:
                res["rows_after_cutoff"] += 1
                res["rows_after_cutoff_refs"].append((rec_no, "outcome_date", od.isoformat()))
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

    log_rows("TV: retain all well-formed rows (anomalies preserved)", len(well_formed),
             len(res["rows"]), "no rows dropped")

    fd_list = res.get("feature_dates", [])
    od_list = res.get("outcome_dates", [])
    res["feature_chrono"] = chrono_status(fd_list)
    res["outcome_chrono"] = chrono_status(od_list)
    res["feature_min"] = min(fd_list).isoformat() if fd_list else ""
    res["feature_max"] = max(fd_list).isoformat() if fd_list else ""
    res["outcome_min"] = min(od_list).isoformat() if od_list else ""
    res["outcome_max"] = max(od_list).isoformat() if od_list else ""
    res["duplicate_feature_dates"] = sorted(d for d, n in Counter(fd_list).items() if n > 1)
    res["duplicate_outcome_dates"] = sorted(d for d, n in Counter(od_list).items() if n > 1)
    pair_counts = Counter((r["fd"], r["od"]) for r in res["rows"] if r["fd"] and r["od"])
    res["duplicate_pairs"] = sorted(k for k, n in pair_counts.items() if n > 1)

    # Combined values for the generic integrity-row columns (computed from
    # the per-column results; no dummy values).
    both = fd_list + od_list
    res["dates_all"] = both
    res["chrono"] = "feature_date: %s; outcome_date: %s" % (res["feature_chrono"], res["outcome_chrono"])
    res["min_date"] = min(both).isoformat() if both else ""
    res["max_date"] = max(both).isoformat() if both else ""
    res["duplicate_dates"] = sorted(set(res["duplicate_feature_dates"]) | set(res["duplicate_outcome_dates"]))

    res["pair_map"] = {}
    for r in res["rows"]:
        if r["fd"] is not None and r["od"] is not None:
            res["pair_map"].setdefault((r["fd"], r["od"]), r)
    res["parseable_pairs"] = len(res["pair_map"])
    return res


# --------------------------------------------------------------------------
# Cross-checks and reconstruction (v2: positions preserved, no compression)
# --------------------------------------------------------------------------
def next_session_check(sp, tv):
    """C2.13 — outcome_date must be the immediate next observed S&P session.
    Uses the FULL parseable-date calendar (invalid closes do NOT shorten
    the calendar)."""
    gate = (sp["assessable"] and sp.get("session_structure_ok")
            and sp["chrono"] == "ASCENDING" and not sp["duplicate_dates"])
    if not gate:
        add_finding("C2.13", "train_validation", "NOT ASSESSABLE", "", [],
                    "requires the S&P history to be free of malformed rows and "
                    "unparseable/missing dates, chronologically ascending with "
                    "unique parsed dates; condition failed")
        return "NOT ASSESSABLE"
    if not tv["assessable"]:
        add_finding("C2.13", "train_validation", "NOT ASSESSABLE", "", [],
                    "train_validation header verification failed; next-session "
                    "check skipped (conservative)")
        return "NOT ASSESSABLE"
    if tv.get("parseable_pairs", 0) == 0:
        add_finding("C2.13", "train_validation", "NOT ASSESSABLE", "", [],
                    "no parseable (feature_date, outcome_date) pairs in train_validation")
        return "NOT ASSESSABLE"

    calendar = [s["date"] for s in sp["sessions"]]   # all well-formed rows, in file order
    index_of = {d: i for i, d in enumerate(calendar)}
    n = len(calendar)
    violations = []
    for r in tv["rows"]:
        fd, od = r["fd"], r["od"]
        if fd is None or od is None:
            continue
        if fd not in index_of:
            violations.append((r["rec_no"], fd.isoformat(),
                               "feature_date is not an observed S&P session date"))
            continue
        i = index_of[fd]
        if i + 1 >= n:
            violations.append((r["rec_no"], fd.isoformat(),
                               "no next S&P session exists in the restricted history"))
        elif calendar[i + 1] != od:
            violations.append((r["rec_no"], fd.isoformat(),
                               "outcome_date %s != next observed S&P session %s"
                               % (od.isoformat(), calendar[i + 1].isoformat())))
    status = "ANOMALY" if violations else "PASS"
    add_finding("C2.13", "train_validation", status, len(violations), violations,
                "outcome_date must equal the immediate next observed S&P session "
                "after feature_date (exact date join; full observed calendar, "
                "invalid closes do not shorten it)")
    return "ok" if not violations else "violations=%d" % len(violations)


def reconstruct_common_sample(sp, vix):
    """C2.16 — rebuild the eligible common sample (outcome dates <=
    2020-12-31) from the restricted histories WITHOUT compressing across
    invalid data. Every excluded candidate date is recorded with its
    reason."""
    name = "common_sample_reconstruction"
    failures = []
    if not sp["assessable"]:
        failures.append("S&P header/structure verification failed")
    if not vix["assessable"]:
        failures.append("VIX header/structure verification failed")
    if not sp.get("session_structure_ok"):
        failures.append("S&P history contains malformed rows or unparseable/missing dates")
    if not vix.get("session_structure_ok"):
        failures.append("VIX history contains malformed rows or unparseable/missing dates")
    if sp["chrono"] != "ASCENDING":
        failures.append("S&P file order is not chronologically ascending")
    if vix["chrono"] != "ASCENDING":
        failures.append("VIX file order is not chronologically ascending")
    if sp["duplicate_dates"]:
        failures.append("S&P history has duplicate parsed dates")
    if vix["duplicate_dates"]:
        failures.append("VIX history has duplicate parsed dates")
    if sp["data_records"] == 0:
        failures.append("S&P history has no data records")
    if vix["data_records"] == 0:
        failures.append("VIX history has no data records")
    if failures:
        add_finding("C2.16", name, "NOT ASSESSABLE", "", [],
                    "reconstruction requires reliable session structure; failed: " + "; ".join(failures))
        return {}, "NOT ASSESSABLE", None

    sessions = sp["sessions"]                 # all well-formed rows, file order
    vix_rows = vix["sessions"]
    n = len(sessions)
    closes = [s["close"] for s in sessions]   # None where invalid/missing
    dates = [s["date"] for s in sessions]

    # Returns between ADJACENT original sessions only (no compression).
    ret = [None] * n
    for i in range(1, n):
        if closes[i - 1] is not None and closes[i] is not None:
            ret[i] = ratio(closes[i], closes[i - 1])

    vix_pos = {s["date"]: j for j, s in enumerate(vix_rows)}
    vix_close = [s["close"] for s in vix_rows]
    vix_valid = [s["close_valid"] for s in vix_rows]

    excluded = {}   # reason -> list of (feature_date, sp_rec_no)

    def exclude(i, reason):
        excluded.setdefault(reason, []).append((dates[i], sessions[i]["rec_no"]))

    # Stage A: observable next-session outcome. The return is computed
    # BEFORE the candidate is accepted; an uncomputable ratio (e.g. a
    # zero S&P Close at t) excludes the candidate with a recorded reason.
    # A None ratio is never compared with -0.02 and never converted into
    # y_true = 0.
    cand = []
    target_returns = {}
    for i in range(n):
        if i + 1 >= n:
            exclude(i, "no next S&P session exists (last observed session)")
        elif closes[i] is None or closes[i + 1] is None:
            exclude(i, "next-session outcome unavailable (invalid/missing S&P close at t or t+1)")
        else:
            tr = ratio(closes[i + 1], closes[i])
            if tr is None:
                exclude(i, "next-session outcome not computable (zero or non-computable S&P close ratio at t/t+1)")
            else:
                cand.append(i)
                target_returns[i] = tr
    log_rows("Reconstruction: require observable next-session outcome", n, len(cand),
             "next original session must exist with valid finite closes (target)")

    # Stage B: sp500_return_t from the ADJACENT previous session.
    nxt = []
    for i in cand:
        if i < 1:
            exclude(i, "sp500_return_t unavailable: no previous S&P session (warm-up)")
        elif ret[i] is None:
            exclude(i, "sp500_return_t unavailable: adjacent original session has invalid/missing close")
        else:
            nxt.append(i)
    log_rows("Reconstruction: require sp500_return_t (adjacent original sessions)",
             len(cand), len(nxt), "previous ORIGINAL session must have a valid finite close")

    # Stage C: realized vol needs 20 valid ADJACENT returns ending at t.
    cand3 = []
    for i in nxt:
        if i < 20:
            exclude(i, "sp500_realized_vol20_t window incomplete: fewer than 20 returns ending at t (warm-up)")
        elif any(ret[j] is None for j in range(i - 19, i + 1)):
            exclude(i, "sp500_realized_vol20_t window incomplete: invalid/missing close among the 21 original sessions ending at t")
        else:
            cand3.append(i)
    log_rows("Reconstruction: require sp500_realized_vol20_t (full window, original positions)",
             len(nxt), len(cand3),
             "20 consecutive valid adjacent returns ending at t (21 original sessions)")

    # Stage D: same-date VIX observation must exist.
    with_j = []
    for i in cand3:
        j = vix_pos.get(dates[i])
        if j is None:
            exclude(i, "no same-date VIX observation for the feature date")
        else:
            with_j.append((i, j))
    log_rows("Reconstruction: require vix_close_t (same-date VIX observation)",
             len(cand3), len(with_j),
             "VIX observation on the feature date itself; no filling/alignment")

    # Stage D2: the same-date VIX CLOSE must be valid.
    with_j2 = []
    for i, j in with_j:
        if not vix_valid[j]:
            exclude(i, "vix_close_t unavailable: invalid/missing CLOSE on the feature date")
        else:
            with_j2.append((i, j))
    log_rows("Reconstruction: require valid vix_close_t", len(with_j), len(with_j2),
             "same-date VIX CLOSE must be a valid finite number")

    # Stage E: vix_change_t needs the previous ORIGINAL VIX session.
    with_chg = []
    for i, j in with_j2:
        if j < 1:
            exclude(i, "vix_change_t unavailable: no previous VIX session (warm-up)")
        elif not (vix_valid[j] and vix_valid[j - 1]) or ratio(vix_close[j], vix_close[j - 1]) is None:
            exclude(i, "vix_change_t unavailable: previous original VIX session CLOSE invalid/missing or change not computable")
        else:
            with_chg.append((i, j))
    log_rows("Reconstruction: require vix_change_t (previous original VIX session)",
             len(with_j2), len(with_chg),
             "previous ORIGINAL VIX observation must have a valid finite CLOSE")

    # Stage F: vix_relative20_t needs j >= 19 AND a complete valid window
    # of 20 original VIX observations ending at t.
    with_rel = []
    for i, j in with_chg:
        if j < 19:
            exclude(i, "vix_relative20_t window incomplete: fewer than 20 original VIX observations ending at t (warm-up)")
        elif not all(vix_valid[k] for k in range(j - 19, j + 1)):
            exclude(i, "vix_relative20_t window incomplete: invalid/missing CLOSE within the 20 original VIX observations ending at t")
        elif ratio(vix_close[j], mean(vix_close[j - 19:j + 1])) is None:
            exclude(i, "vix_relative20_t not computable (non-finite result)")
        else:
            with_rel.append((i, j))
    log_rows("Reconstruction: require vix_relative20_t (j>=19 and complete 20-observation window)",
             len(with_chg), len(with_rel),
             "explicit j >= 19 plus all 20 original VIX observations valid")

    # Stage G: restricted-history cutoff on the outcome date.
    recon = {}
    for i, j in with_rel:
        od = dates[i + 1]
        if od > CUTOFF:
            exclude(i, "outcome_date after restricted-history cutoff (2020-12-31)")
            continue
        fd = dates[i]
        feats = (
            vix_close[j],
            ratio(vix_close[j], vix_close[j - 1]),
            ratio(vix_close[j], mean(vix_close[j - 19:j + 1])),
            ret[i],
            stdev(ret[i - 19:i + 1]),  # sample SD, ddof=1
        )
        y = 1 if target_returns[i] <= -0.02 else 0
        recon[(fd, od)] = feats + (y,)
    log_rows("Reconstruction: restrict outcome_date <= 2020-12-31", len(with_rel), len(recon),
             "restricted-history cutoff (permitted pre-2000 VIX history preserved)")

    # Record EVERY excluded candidate date with its reason. One finding
    # per candidate: grouped findings would truncate references through
    # MAX_REFS, losing excluded dates in the findings CSV.
    structural = {
        "no next S&P session exists (last observed session)",
        "outcome_date after restricted-history cutoff (2020-12-31)",
    }
    warmup = {r for r in excluded if "(warm-up)" in r}
    for reason in sorted(excluded):
        items = excluded[reason]
        if reason in structural or reason in warmup:
            status = "INFO"
        else:
            status = "ANOMALY"
        for d, rn in items:
            add_finding("C2.16", name, status, 1, [d.isoformat(), rn],
                        "excluded candidate feature date - reason: %s" % reason)

    if recon:
        status = "COMPLETED"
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
        add_finding("C2.16", name, "INFO", 0, [],
                    "reconstruction completed: %d eligible outcome dates" % len(recon))
    else:
        status = "COMPLETED_EMPTY"
        extremes = None
        add_finding("C2.16", name, "INFO", 0, [],
                    "reconstruction completed with an EMPTY common sample "
                    "(0 eligible outcome dates); dependent comparisons are NOT ASSESSABLE")
        add_finding("C2.21", name, "NOT ASSESSABLE", "", [],
                    "reconstruction produced an empty common sample")
    return recon, status, extremes


def compare_with_train_validation(recon, recon_status, tv, extremes):
    """C2.17..C2.20 — comparison of the reconstruction with train_validation.
    Empty reconstructions and zero matched pairs are NOT ASSESSABLE, never
    PASS. Feature-value mismatch counts and distinct affected date pairs
    are reported as separate quantities."""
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
    }

    def not_assessable(reason):
        for cid in ("C2.17", "C2.18", "C2.19", "C2.20"):
            add_finding(cid, name, "NOT ASSESSABLE", "", [], reason)
        return summary

    if recon_status == "NOT ASSESSABLE":
        return not_assessable("upstream reconstruction is NOT ASSESSABLE")
    if recon_status == "COMPLETED_EMPTY" or not recon:
        return not_assessable("reconstructed common sample is EMPTY (0 eligible outcome dates)")
    if not tv["assessable"]:
        return not_assessable("train_validation header verification failed; "
                              "comparison skipped (conservative)")
    if tv.get("duplicate_pairs"):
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
                ["feature=%s outcome=%s (record %s)"
                 % (fd.isoformat(), od.isoformat(), tv["pair_map"][(fd, od)]["rec_no"])
                 for fd, od in extra],
                "pairs present in train_validation but absent from the reconstruction (extra pairs)")

    # Feature comparison: value-level mismatch counts AND distinct affected
    # date pairs are tracked separately.
    feature_mismatches = []          # (rec_no, feature, detail) per mismatched VALUE
    affected_pairs = set()           # distinct date pairs with any mismatch
    feature_stats = {f: {"compared": 0, "mismatched": 0, "max_abs": None}
                     for f in FEATURE_NAMES}
    overall_max = None
    target_mismatches = []
    y_compared = 0

    for key in matched:
        row = tv["pair_map"][key]
        feats_recon = recon[key]
        pair_has_feature_mismatch = False
        for k, fname in enumerate(FEATURE_NAMES):
            v_file, kind = parse_float(row["features_raw"][k])
            v_rec = feats_recon[k]
            if kind != "ok":
                feature_stats[fname]["mismatched"] += 1
                feature_mismatches.append((row["rec_no"], fname,
                                           "file value not a valid finite number: %r"
                                           % row["features_raw"][k]))
                pair_has_feature_mismatch = True
                continue
            feature_stats[fname]["compared"] += 1
            diff = abs(v_file - v_rec)
            st = feature_stats[fname]
            st["max_abs"] = diff if st["max_abs"] is None else max(st["max_abs"], diff)
            overall_max = diff if overall_max is None else max(overall_max, diff)
            if not math.isclose(v_file, v_rec, rel_tol=REL_TOL, abs_tol=ABS_TOL):
                st["mismatched"] += 1
                feature_mismatches.append((row["rec_no"], fname,
                                           "file=%.17g reconstructed=%.17g |diff|=%.3g"
                                           % (v_file, v_rec, diff)))
                pair_has_feature_mismatch = True
        if pair_has_feature_mismatch:
            affected_pairs.add(key)

        y_file_ok = row["y_raw"] in ("0", "1")
        y_compared += 1
        if not y_file_ok or int(row["y_raw"]) != feats_recon[5]:
            target_mismatches.append((row["rec_no"], key[0].isoformat(), key[1].isoformat(),
                                      "file y_true=%r reconstructed=%d"
                                      % (row["y_raw"], feats_recon[5])))

    zero_compared = [f for f in FEATURE_NAMES if feature_stats[f]["compared"] == 0]
    if not matched:
        add_finding("C2.19", name, "NOT ASSESSABLE", "", [],
                    "zero matched pairs; feature verification is NOT ASSESSABLE")
        add_finding("C2.20", name, "NOT ASSESSABLE", "", [],
                    "zero matched pairs; target verification is NOT ASSESSABLE")
    elif y_compared == 0:
        add_finding("C2.19", name, "NOT ASSESSABLE", "", [],
                    "no comparable matched rows")
        add_finding("C2.20", name, "NOT ASSESSABLE", "", [],
                    "no comparable matched rows")
    else:
        if zero_compared:
            add_finding("C2.19", name, "NOT ASSESSABLE", "", [],
                        "features with zero comparable matched values: %s; "
                        "feature verification is incomplete" % ", ".join(zero_compared))
        elif feature_mismatches:
            add_finding("C2.19", name, "ANOMALY", len(feature_mismatches), feature_mismatches,
                        "mismatched feature VALUES (distinct affected date pairs: %d); "
                        "tolerance %s; max |diff| per feature: %s"
                        % (len(affected_pairs), TOLERANCE_NOTE,
                           "; ".join("%s=%s (compared=%d)"
                                     % (f, ("%.17g" % feature_stats[f]["max_abs"])
                                        if feature_stats[f]["max_abs"] is not None else "n/a",
                                        feature_stats[f]["compared"])
                                     for f in FEATURE_NAMES)))
        else:
            add_finding("C2.19", name, "PASS", 0, [],
                        "all matched feature values within tolerance %s; "
                        "compared values per feature: %s; "
                        "max |diff| per feature: %s"
                        % (TOLERANCE_NOTE,
                           "; ".join("%s=%d" % (f, feature_stats[f]["compared"])
                                     for f in FEATURE_NAMES),
                           "; ".join("%s=%s" % (f, ("%.17g" % feature_stats[f]["max_abs"])
                                                if feature_stats[f]["max_abs"] is not None
                                                else "n/a")
                                     for f in FEATURE_NAMES)))
        add_finding("C2.20", name, "ANOMALY" if target_mismatches else "PASS",
                    len(target_mismatches), target_mismatches,
                    "exact y_true comparison of matched pairs "
                    "(inclusive -2%% target; compared=%d)" % y_compared)

    summary["matched_pairs"] = len(matched)
    summary["missing_pairs"] = len(missing)
    summary["extra_pairs"] = len(extra)
    summary["feature_mismatch_pairs"] = len(affected_pairs)
    summary["target_mismatch_pairs"] = len(target_mismatches)
    summary["max_abs_discrepancy_overall"] = ("%.17g" % overall_max
                                              if overall_max is not None else "NOT ASSESSABLE")
    return summary


# --------------------------------------------------------------------------
# Findings emission for the per-file checks
# --------------------------------------------------------------------------
def emit_file_findings(res, is_vix=False, is_tv=False):
    f = res["file"]
    if not res["assessable"]:
        return

    if is_tv:
        # Date parsing: both columns (refs carry the column name).
        add_finding("C2.01", f,
                    "ANOMALY" if (res["invalid_date_rows"] or res["missing_date_cells"]) else "PASS",
                    res["invalid_date_rows"] + res["missing_date_cells"],
                    res["invalid_date_refs"] + [(r, "missing date cell") for r in res["missing_date_refs"]],
                    "strict YYYY-MM-DD parsing of feature_date and outcome_date; "
                    "missing date cells also counted under C2.05")
        # Chronology, per column.
        for cname, cstatus, cmin, cmax, lst in (
                ("feature_date", res["feature_chrono"], res["feature_min"], res["feature_max"],
                 res.get("feature_dates", [])),
                ("outcome_date", res["outcome_chrono"], res["outcome_min"], res["outcome_max"],
                 res.get("outcome_dates", []))):
            add_finding("C2.02", f,
                        "ANOMALY" if cstatus == "NOT ASCENDING" else
                        ("NOT ASSESSABLE" if cstatus == "NOT ASSESSABLE" else "PASS"),
                        0, [], "%s file-order chronology on parsed dates: %s" % (cname, cstatus))
            add_finding("C2.04", f,
                        "INFO" if cstatus != "NOT ASSESSABLE" else "NOT ASSESSABLE",
                        0, [],
                        "%s parsed chronological min=%s max=%s (from %d parseable dates)"
                        % (cname, cmin or "none", cmax or "none", len(lst)))
            dup = (res["duplicate_feature_dates"] if cname == "feature_date"
                   else res["duplicate_outcome_dates"])
            add_finding("C2.03", f,
                        "ANOMALY" if dup else
                        ("NOT ASSESSABLE" if cstatus == "NOT ASSESSABLE" else "PASS"),
                        len(dup), dup, "%s duplicate parsed dates (distinct values)" % cname)
    else:
        dates = res.get("dates_all", [])
        empty = (res["data_records"] == 0 and not dates)
        add_finding("C2.01", f,
                    "ANOMALY" if (res["invalid_date_rows"] or res["missing_date_cells"]) else "PASS",
                    res["invalid_date_rows"] + res["missing_date_cells"],
                    res["invalid_date_refs"] + [(r, "missing date cell") for r in res["missing_date_refs"]],
                    "strict parsing with the documented format; missing date cells "
                    "also counted under C2.05")
        add_finding("C2.02", f,
                    "ANOMALY" if res["chrono"] == "NOT ASCENDING" else
                    ("NOT ASSESSABLE" if res["chrono"] == "NOT ASSESSABLE" else "PASS"),
                    0, [], "file-order chronology on parsed dates: %s" % res["chrono"])
        add_finding("C2.03", f,
                    "ANOMALY" if res["duplicate_dates"] else
                    ("NOT ASSESSABLE" if res["chrono"] == "NOT ASSESSABLE" else "PASS"),
                    len(res["duplicate_dates"]), res["duplicate_dates"],
                    "duplicate parsed dates (distinct values)")
        add_finding("C2.04", f,
                    "INFO" if dates else "NOT ASSESSABLE", 0, [],
                    "parsed chronological min=%s max=%s (from %d parseable dates)"
                    % (res["min_date"] or "none", res["max_date"] or "none", len(dates)))

    add_finding("C2.05", f, "ANOMALY" if res["missing_value_cells"] else "PASS",
                res["missing_value_cells"], res["missing_value_refs"],
                "missing (empty) cells, including empty y_true/partition cells; "
                "%d row(s) affected" % len(res["missing_value_rowset"]))
    add_finding("C2.06", f, "ANOMALY" if res["malformed_rows"] else "PASS",
                res["malformed_rows"], res["malformed_refs"],
                "malformed rows (unexpected field count or blank record)")
    add_finding("C2.07", f, "ANOMALY" if res["invalid_numeric_cells"] else "PASS",
                res["invalid_numeric_cells"], res["invalid_numeric_refs"],
                "invalid numeric values (non-empty, unparsable as float); "
                "%d row(s) affected" % len(res["invalid_numeric_rowset"]))
    add_finding("C2.08", f, "ANOMALY" if res["non_finite_cells"] else "PASS",
                res["non_finite_cells"], res["non_finite_refs"],
                "non-finite numbers (NaN/inf); %d row(s) affected"
                % len(res["non_finite_rowset"]))
    if res["data_records"] == 0:
        add_finding("C2.09", f, "INFO", 0, [],
                    "no data records; cutoff check vacuously satisfied")
    else:
        add_finding("C2.09", f, "ANOMALY" if res["rows_after_cutoff"] else "PASS",
                    res["rows_after_cutoff"], res["rows_after_cutoff_refs"],
                    "observations dated after 2020-12-31 (restricted-history cutoff; "
                    "both train_validation date columns are checked)")
    if is_vix:
        add_finding("C2.09", f, "INFO", res["pre_2000_rows"], [],
                    "pre-2000 VIX observations preserved (permitted historical inputs)")
    if is_tv:
        rows = res["rows"]
        add_finding("C2.10", f,
                    "ANOMALY" if res["duplicate_feature_dates"] else
                    ("NOT ASSESSABLE" if not res.get("feature_dates", []) else "PASS"),
                    len(res["duplicate_feature_dates"]), res["duplicate_feature_dates"],
                    "unique feature dates (%d parseable)" % len(res.get("feature_dates", [])))
        add_finding("C2.11", f,
                    "ANOMALY" if (res["duplicate_outcome_dates"] or res["duplicate_pairs"]) else
                    ("NOT ASSESSABLE" if not res.get("outcome_dates", []) else "PASS"),
                    len(res["duplicate_outcome_dates"]) + len(res["duplicate_pairs"]),
                    res["duplicate_outcome_dates"] + res["duplicate_pairs"],
                    "unique outcome dates and unique (feature,outcome) pairs "
                    "(%d parseable)" % len(res.get("outcome_dates", [])))
        add_finding("C2.12", f,
                    "ANOMALY" if res["feature_lt_outcome_violations"] else
                    ("NOT ASSESSABLE" if res["parseable_pairs"] == 0 else "PASS"),
                    len(res["feature_lt_outcome_violations"]),
                    res["feature_lt_outcome_violations"],
                    "feature_date < outcome_date must hold (exact date comparison)")
        add_finding("C2.14", f,
                    "ANOMALY" if (res["unexpected_partition_rows"] or res["train_out_of_range"]
                                  or res["validation_out_of_range"]) else
                    ("NOT ASSESSABLE" if not rows else "PASS"),
                    len(res["unexpected_partition_rows"]) + len(res["train_out_of_range"])
                    + len(res["validation_out_of_range"]),
                    res["unexpected_partition_rows"] + res["train_out_of_range"]
                    + res["validation_out_of_range"],
                    "partition labels found: %s; train outcomes must lie in %s..%s, "
                    "validation in %s..%s (by outcome_date; rows with missing/unexpected "
                    "labels are not range-checked)"
                    % (dict(res["partition_counter"]), TRAIN_START.isoformat(),
                       TRAIN_END.isoformat(), VALID_START.isoformat(), CUTOFF.isoformat()))
        add_finding("C2.15", f,
                    "ANOMALY" if res["invalid_y_true_rows"] else
                    ("NOT ASSESSABLE" if not rows else "PASS"),
                    len(res["invalid_y_true_rows"]), res["invalid_y_true_rows"],
                    "y_true must be exactly '0' or '1' (empty cells are also "
                    "counted under C2.05)")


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

    print("Step 2 data-integrity audit (v2) - Run ID: %s" % RUN_ID)
    print("Tolerances: %s" % TOLERANCE_NOTE)
    print()

    sp = audit_sp500(SP500_PATH)
    vix = audit_vix(VIX_PATH)
    tv = audit_tv(TV_PATH)

    emit_file_findings(sp)
    emit_file_findings(vix, is_vix=True)
    emit_file_findings(tv, is_tv=True)

    next_session_status = next_session_check(sp, tv)

    recon, recon_status, extremes = reconstruct_common_sample(sp, vix)
    comparison = compare_with_train_validation(recon, recon_status, tv, extremes)

    row_sp = integrity_row(sp, "sp500_history_to_2020")
    row_vix = integrity_row(vix, "vix_history_to_2020")
    row_tv = integrity_row(tv, "train_validation", extra={
        "unique_feature_dates": len(set(tv.get("feature_dates", []))),
        "duplicate_feature_date_values_capped": cap(tv.get("duplicate_feature_dates", [])),
        "unique_outcome_dates": len(set(tv.get("outcome_dates", []))),
        "duplicate_outcome_date_values_capped": cap(tv.get("duplicate_outcome_dates", [])),
        "feature_lt_outcome_violations": len(tv.get("feature_lt_outcome_violations", [])),
        "outcome_not_next_session_violations": next_session_status,
        "partition_labels_found": ";".join("%s:%d" % (k, v)
                                           for k, v in sorted(tv.get("partition_counter", {}).items())),
        "unexpected_partition_rows": len(tv.get("unexpected_partition_rows", [])),
        "train_rows_out_of_range": len(tv.get("train_out_of_range", [])),
        "validation_rows_out_of_range": len(tv.get("validation_out_of_range", [])),
        "invalid_y_true_rows": len(tv.get("invalid_y_true_rows", [])),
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
    print("Step 2 data-integrity audit (v2) complete.")
    print("Integrity summary saved to: %s" % p1)
    print("Findings ledger saved to:   %s" % p2)
    print("Findings recorded: %d (check ledger C2.00..C2.21)" % len(findings))
    anomalous = [x for x in findings if x["status"] == "ANOMALY"]
    not_assessable = [x for x in findings if x["status"] == "NOT ASSESSABLE"]
    print("ANOMALY findings: %d | NOT ASSESSABLE findings: %d"
          % (len(anomalous), len(not_assessable)))
    for x in anomalous:
        print("  ANOMALY %s %s: n=%s %s" % (x["check_id"], x["file"], x["n_affected"], x["details"][:120]))
    for x in not_assessable:
        print("  NOT ASSESSABLE %s %s: %s" % (x["check_id"], x["file"], x["details"][:120]))


if __name__ == "__main__":
    main()
