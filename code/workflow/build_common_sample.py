"""Common-sample builder for the supervised workflow (run_id: workflow).

Builds the date-level modelling sample from the two already-audited
restricted inputs:

- analyst_inputs/train_validation.csv  (audited feature matrix; the five
  required feature columns are taken as-is, parsed to float)
- analyst_inputs/sp500_history_to_2020.csv (approved restricted S&P
  history; used ONLY to derive r_next = P_outcome / P_feature - 1 from
  ADJACENT original sessions joined by exact dates)

The builder preserves the audited common sample: it does NOT repeat the
full feature audit (audit_step2_integrity_v2.py) and does not recompute,
repair or filter any feature value. It performs only the checks strictly
needed to derive and verify the target safely:

1. S&P join integrity: header/metadata structure (metadata records must
   be non-empty), strictly ascending unique dates, and strictly positive
   Close values (a nonpositive Close would make the ratio defining
   r_next undefined or meaningless; the next-session join is unreliable
   without ascending dates) -> otherwise abort.
2. For every train_validation row: feature_date and outcome_date must be
   observed S&P sessions and outcome_date must be the IMMEDIATE next S&P
   session after feature_date (r_next is only defined for adjacent
   sessions); otherwise abort.
3. Primary target verification: y_20 = 1 if r_next <= -0.02 must equal
   the file's y_true; any mismatch aborts with record references.
4. Partition labels must be exactly 'train'/'validation' with outcome
   dates in the protocol ranges (train 2000-01-01..2015-12-31,
   validation 2016-01-01..2020-12-31); violations abort.
5. All five features and r_next must be finite floats; violations abort.
6. Row counts must equal the audited expectations (train 4004,
   validation 1259, total 5263); deviation aborts.

Robustness labels are derived from the same verified r_next:
    y_15 = 1 if r_next <= -0.015 ; y_30 = 1 if r_next <= -0.03
(inclusive thresholds, decimals).

Output (exclusive creation, never overwritten):
    data/derived/workflow/common_sample.csv
Columns:
    feature_date, outcome_date, partition,
    vix_close_t, vix_change_t, vix_relative20_t,
    sp500_return_t, sp500_realized_vol20_t,
    r_next, y_20, y_15, y_30, y_true_file,
    sp_rec_feature, sp_rec_outcome

Floats are written with repr() for exact round-trip. Row counts are
logged (before/after/reason) for every operation. Python 3.12 standard
library only; run with the workspace interpreter (-B).
"""

import csv
import math
import os
import sys
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))

SP500_PATH = os.path.join(PROJECT_ROOT, "analyst_inputs", "sp500_history_to_2020.csv")
TV_PATH = os.path.join(PROJECT_ROOT, "analyst_inputs", "train_validation.csv")

OUTPUT_DIR = os.path.join(PROJECT_ROOT, "data", "derived", "workflow")
OUTPUT_SAMPLE = os.path.join(OUTPUT_DIR, "common_sample.csv")

RUN_ID = "workflow"
SEED = 20595  # fixed protocol seed (no stochastic step in this script)

SP500_EXPECTED_HEADER = ["Price", "Adj Close", "Close", "High", "Low", "Open", "Volume"]
TV_EXPECTED_HEADER = [
    "feature_date", "outcome_date", "vix_close_t", "vix_change_t",
    "vix_relative20_t", "sp500_return_t", "sp500_realized_vol20_t",
    "y_true", "partition",
]
FEATURE_NAMES = ["vix_close_t", "vix_change_t", "vix_relative20_t",
                 "sp500_return_t", "sp500_realized_vol20_t"]

THRESHOLDS = (("20", -0.02), ("15", -0.015), ("30", -0.03))

TRAIN_START = datetime.strptime("2000-01-01", "%Y-%m-%d").date()
TRAIN_END = datetime.strptime("2015-12-31", "%Y-%m-%d").date()
VALID_START = datetime.strptime("2016-01-01", "%Y-%m-%d").date()
VALID_END = datetime.strptime("2020-12-31", "%Y-%m-%d").date()

# Audited expectations (results/workflow/audit_step2_integrity.csv,
# DEC-007). Deviation aborts.
EXPECTED_TOTAL_ROWS = 5263
EXPECTED_TRAIN_ROWS = 4004
EXPECTED_VALID_ROWS = 1259

SAMPLE_COLUMNS = ["feature_date", "outcome_date", "partition"] + FEATURE_NAMES + [
    "r_next", "y_20", "y_15", "y_30", "y_true_file",
    "sp_rec_feature", "sp_rec_outcome",
]


def log_rows(action, before, after, reason):
    print("ROWS | %-64s | before=%d after=%d removed=%d | %s"
          % (action, before, after, before - after, reason))


def parse_date_strict(raw):
    s = raw.strip()
    if s == "":
        return None
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        return None


def parse_finite(raw):
    """float or None (missing/invalid/non-finite)."""
    s = raw.strip()
    if s == "":
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def abort(msg):
    sys.exit("ABORT: %s\nNothing was written." % msg)


def read_file_records(path):
    with open(path, "r", newline="", encoding="utf-8-sig") as fh:
        lines = fh.readlines()
    return list(csv.reader(lines))


def load_sp500(path):
    """Return (dates_in_file_order, date -> (rec_no, close))."""
    records = read_file_records(path)
    if not records or [f.strip() for f in records[0]] != SP500_EXPECTED_HEADER:
        abort("S&P header does not match the documented names/order")
    if len(records) < 3:
        abort("S&P file lacks the documented metadata rows")
    for idx, label in ((1, "record 2 (metadata)"), (2, "record 3 (metadata)")):
        rec_meta = records[idx]
        if len(rec_meta) == 0 or all(not f.strip() for f in rec_meta):
            abort("S&P %s is empty; the documented metadata structure cannot "
                  "be verified" % label)
    if records[1][0].strip() != "Ticker":
        abort("S&P record 2 (metadata) does not start with 'Ticker'")
    if records[2][0].strip() != "Date" or any(f.strip() for f in records[2][1:]):
        abort("S&P record 3 (metadata) does not match the documented pattern")

    data = records[3:]
    log_rows("S&P: exclude header + 2 metadata records", len(records), len(data),
             "documented structure: record 1 header, records 2-3 metadata")

    dates = []
    close_map = {}
    for i, rec in enumerate(data, start=4):
        if len(rec) != 7:
            abort("S&P record %d has %d fields (expected 7); join integrity "
                  "cannot be guaranteed" % (i, len(rec)))
        d = parse_date_strict(rec[0])
        if d is None:
            abort("S&P record %d has an unparseable or missing date" % i)
        c = parse_finite(rec[2])
        if c is None:
            abort("S&P record %d has a missing/invalid/non-finite Close" % i)
        if c <= 0:
            abort("S&P record %d has a nonpositive Close (%s); the ratio "
                  "P_outcome / P_feature defining r_next would be undefined "
                  "or meaningless, so no division is attempted" % (i, rec[2]))
        if d in close_map:
            abort("S&P duplicate date %s (records %d and %d); next-session "
                  "join is unreliable" % (d.isoformat(), close_map[d][0], i))
        dates.append(d)
        close_map[d] = (i, c)
    if any(dates[k] >= dates[k + 1] for k in range(len(dates) - 1)):
        abort("S&P file order is not strictly ascending by date; "
              "next-session join is unreliable")
    log_rows("S&P: retain all data records for the exact-date join",
             len(data), len(dates), "no rows dropped; ascending unique dates verified")
    return dates, close_map


def next_session_map(dates):
    """date -> immediately following S&P session date (file order)."""
    nxt = {}
    for k in range(len(dates) - 1):
        nxt[dates[k]] = dates[k + 1]
    return nxt


def build_row(rec_no, rec, close_map, next_of):
    """Validate one train_validation record and return its sample row.

    Returns (row_dict, feature_date) or calls abort() on any violation.
    """
    if len(rec) != 9:
        abort("train_validation record %d has %d fields (expected 9)"
              % (rec_no, len(rec)))
    fd = parse_date_strict(rec[0])
    od = parse_date_strict(rec[1])
    if fd is None:
        abort("train_validation record %d: feature_date missing/invalid" % rec_no)
    if od is None:
        abort("train_validation record %d: outcome_date missing/invalid" % rec_no)
    if fd not in close_map:
        abort("train_validation record %d: feature_date %s is not an observed "
              "S&P session in the restricted history" % (rec_no, rec[0]))
    if od not in close_map:
        abort("train_validation record %d: outcome_date %s is not an observed "
              "S&P session in the restricted history" % (rec_no, rec[1]))
    if next_of.get(fd) != od:
        abort("train_validation record %d: outcome_date %s is not the immediate "
              "next S&P session after feature_date %s; r_next undefined"
              % (rec_no, od.isoformat(), fd.isoformat()))
    feats = []
    for j, name in enumerate(FEATURE_NAMES, start=2):
        v = parse_finite(rec[j])
        if v is None:
            abort("train_validation record %d: %s is missing/invalid/non-finite"
                  % (rec_no, name))
        feats.append(v)
    y_file = rec[7].strip()
    if y_file not in ("0", "1"):
        abort("train_validation record %d: y_true is not exactly '0' or '1'"
              % rec_no)
    partition = rec[8].strip()
    if partition not in ("train", "validation"):
        abort("train_validation record %d: partition is not 'train'/'validation'"
              % rec_no)
    _, p_fd = close_map[fd]
    _, p_od = close_map[od]
    r_next = p_od / p_fd - 1
    if not math.isfinite(r_next):
        abort("train_validation record %d: r_next is not finite" % rec_no)
    ys = {lbl: (1 if r_next <= thr else 0) for lbl, thr in THRESHOLDS}
    if ys["20"] != int(y_file):
        abort("primary target verification FAILED at record %d "
              "(feature %s, outcome %s): file y_true=%s but r_next=%.17g "
              "implies y_20=%d" % (rec_no, fd.isoformat(), od.isoformat(),
                                   y_file, r_next, ys["20"]))
    if partition == "train" and not (TRAIN_START <= od <= TRAIN_END):
        abort("train_validation record %d: partition 'train' but outcome_date "
              "%s outside 2000-01-01..2015-12-31" % (rec_no, od.isoformat()))
    if partition == "validation" and not (VALID_START <= od <= VALID_END):
        abort("train_validation record %d: partition 'validation' but "
              "outcome_date %s outside 2016-01-01..2020-12-31"
              % (rec_no, od.isoformat()))
    row = {
        "feature_date": fd.isoformat(),
        "outcome_date": od.isoformat(),
        "partition": partition,
        "vix_close_t": feats[0],
        "vix_change_t": feats[1],
        "vix_relative20_t": feats[2],
        "sp500_return_t": feats[3],
        "sp500_realized_vol20_t": feats[4],
        "r_next": r_next,
        "y_20": ys["20"],
        "y_15": ys["15"],
        "y_30": ys["30"],
        "y_true_file": int(y_file),
        "sp_rec_feature": close_map[fd][0],
        "sp_rec_outcome": close_map[od][0],
    }
    return row, fd


def main():
    for path in (SP500_PATH, TV_PATH):
        if not os.path.exists(path):
            abort("input file not found: %s" % path)
    if os.path.exists(OUTPUT_SAMPLE):
        abort("output file already exists: %s" % OUTPUT_SAMPLE)

    print("Common-sample builder - Run ID: %s (seed %d, no stochastic step)"
          % (RUN_ID, SEED))
    print()

    sp_dates, close_map = load_sp500(SP500_PATH)
    next_of = next_session_map(sp_dates)
    print("S&P sessions available for the join: %d (%s .. %s)"
          % (len(sp_dates), sp_dates[0].isoformat(), sp_dates[-1].isoformat()))
    print()

    records = read_file_records(TV_PATH)
    if not records or [f.strip() for f in records[0]] != TV_EXPECTED_HEADER:
        abort("train_validation header does not match the documented names/order")
    data = records[1:]
    log_rows("TV: exclude header record", len(records), len(data),
             "documented structure: record 1 header")

    rows = []
    for rec_no, rec in enumerate(data, start=2):
        row, _fd = build_row(rec_no, rec, close_map, next_of)
        rows.append(row)
    log_rows("TV: verify and retain all data records (no filtering)",
             len(data), len(rows), "every record verified; anomalies abort")

    n_train = sum(1 for r in rows if r["partition"] == "train")
    n_valid = sum(1 for r in rows if r["partition"] == "validation")
    log_rows("Partition assignment by outcome_date (labels as audited)",
             len(rows), len(rows),
             "train=%d validation=%d (expected %d/%d)"
             % (n_train, n_valid, EXPECTED_TRAIN_ROWS, EXPECTED_VALID_ROWS))
    if len(rows) != EXPECTED_TOTAL_ROWS:
        abort("total rows %d != audited expectation %d"
              % (len(rows), EXPECTED_TOTAL_ROWS))
    if n_train != EXPECTED_TRAIN_ROWS:
        abort("train rows %d != audited expectation %d"
              % (n_train, EXPECTED_TRAIN_ROWS))
    if n_valid != EXPECTED_VALID_ROWS:
        abort("validation rows %d != audited expectation %d"
              % (n_valid, EXPECTED_VALID_ROWS))

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(OUTPUT_SAMPLE, "x", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=SAMPLE_COLUMNS)
        writer.writeheader()
        for r in rows:
            out = dict(r)
            for name in FEATURE_NAMES + ["r_next"]:
                out[name] = repr(out[name])
            writer.writerow(out)

    print()
    print("Common-sample builder complete.")
    print("Sample saved to: %s" % OUTPUT_SAMPLE)
    print("Rows written: %d (train=%d, validation=%d)" % (len(rows), n_train, n_valid))
    print("Primary target verified: y_true == (r_next <= -0.02) for all %d rows."
          % len(rows))
    for lbl, thr in THRESHOLDS:
        print("Train event count (y_%s, threshold %.3f): %d of %d"
              % (lbl, thr, sum(r["y_" + lbl] for r in rows if r["partition"] == "train"),
                 n_train))
    print("NOTE: this builder verifies the target and preserves the audited "
          "sample; it does not repeat the full feature audit.")


if __name__ == "__main__":
    main()
