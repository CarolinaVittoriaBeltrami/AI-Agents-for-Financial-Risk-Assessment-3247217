"""Step 1 — Structural inspection of the three restricted analyst inputs.

Run ID: workflow (supervised session).

Purpose:
    Verify the ACTUAL structure of the three restricted input files against
    what the documentation declares, without transforming, filtering,
    sorting, merging, deleting or correcting any observation.

Constraints respected by this script:
    - Python standard library only.
    - Reads records with csv.reader directly from the file opened with
      newline="" and encoding="utf-8-sig" (strict decoding: an invalid byte
      aborts the run; no errors="replace", no partial results).
    - Physical lines and CSV records are counted SEPARATELY and are never
      assumed to coincide (quoted fields may contain embedded newlines).
    - Blank CSV records are classified and reported, never silently removed.
    - Headers are verified against the names expected from the documentation;
      actual names are shown, and missing, duplicate or extra columns are
      reported.
    - No min/max on date strings: first and last dates are reported in FILE
      ORDER as RAW (unstripped) values, explicitly NOT called chronological
      extremes. Historical dates are located by their documented column NAME
      ('Price' for S&P history, 'DATE' for VIX history), never by position.
      For train_validation.csv, feature_date and outcome_date are reported
      separately (each in file order).
    - For the S&P file, the distinction between one header row and two
      metadata rows is CHECKED, not assumed; if a check fails, remaining
      records are classified as "unclassified" and none is treated as data.
    - No expected/estimated counts appear anywhere in the code or output.
    - No analytical computation beyond structure counting.
    - Output CSV is created only at execution time, with exclusive creation
      (mode "x"): if the target file already exists, the script aborts
      without writing or overwriting anything.
    - No file other than the output CSV is created or modified.

Output:
    results/workflow/audit_step1_structure.csv
"""

import csv
import os
import sys
from collections import Counter

# --------------------------------------------------------------------------
# Paths (project root = two levels above this script: src/workflow/ -> root)
# --------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))

INPUT_FILES = [
    ("sp500_history_to_2020", os.path.join(PROJECT_ROOT, "analyst_inputs", "sp500_history_to_2020.csv")),
    ("vix_history_to_2020", os.path.join(PROJECT_ROOT, "analyst_inputs", "vix_history_to_2020.csv")),
    ("train_validation", os.path.join(PROJECT_ROOT, "analyst_inputs", "train_validation.csv")),
]

OUTPUT_PATH = os.path.join(PROJECT_ROOT, "results", "workflow", "audit_step1_structure.csv")

OUTPUT_COLUMNS = [
    "run_id",
    "file",
    "total_physical_lines",
    "total_csv_records",
    "blank_records",
    "header_records",
    "metadata_records",
    "data_records",
    "unclassified_records",
    "counting_method",
    "header_status",
    "columns_raw",
    "missing_columns",
    "duplicate_columns",
    "extra_columns",
    "field_count_distribution",
    "first_data_row_date_raw",
    "last_data_row_date_raw",
    "first_feature_date_raw",
    "last_feature_date_raw",
    "first_outcome_date_raw",
    "last_outcome_date_raw",
    "notes",
]

RUN_ID = "workflow"

# Headers expected from the documentation (data/README.md and
# analyst_inputs/INPUTS_README.md). Used ONLY for verification and
# discrepancy reporting; names are compared after stripping each field, but
# the raw values are always what gets written to the output.
SP500_EXPECTED_HEADER = ["Price", "Adj Close", "Close", "High", "Low", "Open", "Volume"]
VIX_EXPECTED_HEADER = ["DATE", "OPEN", "HIGH", "LOW", "CLOSE"]
TRAIN_VALIDATION_EXPECTED_HEADER = [
    "feature_date",
    "outcome_date",
    "vix_close_t",
    "vix_change_t",
    "vix_relative20_t",
    "sp500_return_t",
    "sp500_realized_vol20_t",
    "y_true",
    "partition",
]


# --------------------------------------------------------------------------
# Reading helpers
# --------------------------------------------------------------------------
def read_file_records(path):
    """Read the whole file ONCE with newline="" and encoding="utf-8-sig"
    (strict decoding by default: a UnicodeDecodeError propagates and aborts
    the run before any output is produced). Returns:
      - lines: the physical lines as returned by the file iterator (a quoted
        field containing an embedded newline contributes several lines);
      - records: the CSV records produced by csv.reader over those lines.
    The two counts are reported separately and never assumed equal."""
    with open(path, "r", newline="", encoding="utf-8-sig") as fh:
        lines = fh.readlines()
    records = list(csv.reader(lines))
    return lines, records


def is_blank_record(record):
    """A blank CSV record: no fields at all (empty line) or every field
    stripping to the empty string. Blank records are COUNTED and reported,
    never silently removed."""
    if not record:
        return True
    return all(f.strip() == "" for f in record)


def find_column_index(header_record, column_name):
    """Return the index of the field whose stripped value equals
    column_name, or None if absent. Columns are located by their documented
    NAME, never by position."""
    for i, field in enumerate(header_record):
        if field.strip() == column_name:
            return i
    return None


# --------------------------------------------------------------------------
# Header verification against the documented names
# --------------------------------------------------------------------------
def verify_header(raw_fields, expected):
    """Compare the actual header (fields stripped for comparison only) with
    the names expected from the documentation. Returns the header status and
    three discrepancy lists (missing / duplicate / extra)."""
    actual = [f.strip() for f in raw_fields]
    missing = [name for name in expected if name not in actual]
    duplicates = sorted({name for name in actual if actual.count(name) > 1})
    extra = [name for name in actual if name not in expected]

    if not missing and not duplicates and not extra and actual == expected:
        status = "MATCHES DOCUMENTED HEADER (same names, same order)"
    elif not missing and not duplicates and not extra and sorted(actual) == sorted(expected):
        status = "MATCHES DOCUMENTED HEADER (same names, different order)"
    else:
        status = "DIFFERS FROM DOCUMENTED HEADER"
    return status, missing, duplicates, extra


# --------------------------------------------------------------------------
# Structural classification (explicit checks on the first records)
# --------------------------------------------------------------------------
def classify_file(label, records):
    """Classify every CSV record into exactly one of:
    header / metadata / blank / data / unclassified. The five categories must
    reconcile the total number of CSV records (checked afterwards).

    For sp500_history_to_2020 the declared pattern is checked explicitly:
      record 1 = header ('Price,Adj Close,Close,High,Low,Open,Volume'),
      record 2 = metadata starting with 'Ticker',
      record 3 = metadata starting with 'Date' followed by empty fields.
    For the other two files the first record must be the documented header.
    If any check fails, the remaining non-blank records are classified as
    'unclassified' and NONE is treated as data (conservative mode).

    Strip is used ONLY inside the checks; raw values are what gets reported."""
    result = {
        "header_records": 0,
        "metadata_records": 0,
        "blank_records": 0,
        "data_records": 0,
        "unclassified_records": 0,
        "header_status": "NOT CHECKED",
        "columns_raw": "",
        "missing_columns": "",
        "duplicate_columns": "",
        "extra_columns": "",
        "notes": [],
        "data_field_lists": [],
    }

    if label == "sp500_history_to_2020":
        expected_header = SP500_EXPECTED_HEADER
        n_prefix = 3
    else:
        expected_header = (
            VIX_EXPECTED_HEADER if label == "vix_history_to_2020" else TRAIN_VALIDATION_EXPECTED_HEADER
        )
        n_prefix = 1

    if not records:
        result["header_status"] = "FAILED: file contains no CSV records"
        result["notes"].append("File is empty of CSV records.")
        return result

    # --- Header check on the actual first record -------------------------
    row1 = records[0]
    status, missing, duplicates, extra = verify_header(row1, expected_header)
    result["header_status"] = status
    result["columns_raw"] = "|".join(row1)  # raw field values, unstripped
    result["missing_columns"] = ";".join(missing) if missing else "none"
    result["duplicate_columns"] = ";".join(duplicates) if duplicates else "none"
    result["extra_columns"] = ";".join(extra) if extra else "none"

    header_ok = status.startswith("MATCHES") and not is_blank_record(row1)
    if not header_ok:
        result["notes"].append(
            "Conservative mode: header does not match the documented names; "
            "no record was classified as data."
        )
        # Every CSV record must belong to exactly one category, including
        # the non-matching first record: it is classified here as well
        # (blank or unclassified), so the categories always reconcile the
        # total even when a structural check fails.
        for rec in records:
            if is_blank_record(rec):
                result["blank_records"] += 1
            else:
                result["unclassified_records"] += 1
        return result

    result["header_records"] = 1
    idx = 1

    # --- Metadata checks (S&P only): records 2 and 3 ----------------------
    if label == "sp500_history_to_2020":
        if len(records) < n_prefix:
            result["notes"].append(
                "Conservative mode: fewer records than header + 2 metadata; "
                "no record was classified as data."
            )
            for rec in records[idx:]:
                if is_blank_record(rec):
                    result["blank_records"] += 1
                else:
                    result["unclassified_records"] += 1
            return result

        row2 = records[1]
        row3 = records[2]
        check2 = (not is_blank_record(row2)) and row2 and row2[0].strip() == "Ticker"
        check3 = (
            (not is_blank_record(row3))
            and row3
            and row3[0].strip() == "Date"
            and all(f.strip() == "" for f in row3[1:])
        )
        if not (check2 and check3):
            result["notes"].append(
                "FAILED metadata check: row2_ticker_ok=%s, row3_date_ok=%s; "
                "row 2 raw record: %r; row 3 raw record: %r" % (check2, check3, row2, row3)
            )
            result["notes"].append(
                "Conservative mode: metadata pattern not confirmed; no record "
                "was classified as data."
            )
            for rec in records[idx:]:
                if is_blank_record(rec):
                    result["blank_records"] += 1
                else:
                    result["unclassified_records"] += 1
            return result

        result["metadata_records"] = 2
        idx = 3

    # --- Remaining records: blank vs data (in file order) -----------------
    for rec in records[idx:]:
        if is_blank_record(rec):
            result["blank_records"] += 1
        else:
            result["data_records"] += 1
            result["data_field_lists"].append(rec)  # raw fields, unstripped

    return result


# --------------------------------------------------------------------------
# Inspection of one file
# --------------------------------------------------------------------------
def inspect_file(label, path):
    """Counting method, applied identically to every file and stated in the
    output:
      - total_physical_lines: lines yielded by the file iterator (newline="").
      - total_csv_records: records produced by csv.reader over those lines;
        the two counts are never assumed to coincide.
      - blank_records: CSV records whose fields all strip to empty (counted
        and reported, never removed).
      - header_records / metadata_records: consumed only after explicit
        checks against the documented names/structure.
      - data_records: remaining non-blank records.
      - unclassified_records: non-blank records when a check fails.
    No record is filtered, sorted, merged, deleted or corrected."""
    lines, records = read_file_records(path)

    cls = classify_file(label, records)

    notes = list(cls["notes"])
    if len(lines) != len(records):
        notes.append(
            "physical lines (%d) and CSV records (%d) differ by %d "
            "(embedded newlines in quoted fields or trailing blank lines); "
            "counts are reported separately, never assumed equal"
            % (len(lines), len(records), len(lines) - len(records))
        )

    # Field-count distribution over the classified data records (counting
    # only; records with unexpected counts are NOT filtered).
    field_counts = Counter(len(r) for r in cls["data_field_lists"])
    field_count_distribution = (
        ";".join("%d_fields:%d_records" % (k, field_counts[k]) for k in sorted(field_counts))
        if field_counts
        else "none"
    )

    # First/last data-record dates in FILE ORDER (raw, unstripped; NOT
    # chronological extremes: no min/max is applied to date strings).
    first_date = last_date = ""
    first_feature = last_feature = ""
    first_outcome = last_outcome = ""

    data_rows = cls["data_field_lists"]
    if data_rows:
        if label in ("sp500_history_to_2020", "vix_history_to_2020"):
            # The date column is located by its documented NAME
            # ('Price' for the S&P history, 'DATE' for the VIX history),
            # not by position, so a documented-but-reordered header is
            # handled correctly.
            date_name = "Price" if label == "sp500_history_to_2020" else "DATE"
            date_idx = find_column_index(records[0], date_name)
            if date_idx is None:
                notes.append(
                    "WARNING: date column %r not found in header; "
                    "first/last data-record dates were not extracted." % date_name
                )
            else:
                first_date = data_rows[0][date_idx] if len(data_rows[0]) > date_idx else ""
                last_date = data_rows[-1][date_idx] if len(data_rows[-1]) > date_idx else ""

        if label == "train_validation":
            feat_idx = find_column_index(records[0], "feature_date")
            out_idx = find_column_index(records[0], "outcome_date")
            if feat_idx is None or out_idx is None:
                notes.append(
                    "WARNING: columns feature_date/outcome_date not found in "
                    "header; actual header columns (raw): " + cls["columns_raw"]
                )
            else:
                first_feature = data_rows[0][feat_idx] if len(data_rows[0]) > feat_idx else ""
                last_feature = data_rows[-1][feat_idx] if len(data_rows[-1]) > feat_idx else ""
                first_outcome = data_rows[0][out_idx] if len(data_rows[0]) > out_idx else ""
                last_outcome = data_rows[-1][out_idx] if len(data_rows[-1]) > out_idx else ""
            # The generic single-date columns stay empty for this file;
            # feature_date and outcome_date are reported separately.

    counting_method = (
        "total_physical_lines=file iterator lines (newline=''); "
        "total_csv_records=csv.reader over those lines (never assumed equal); "
        "blank_records=records with all fields empty/whitespace, counted and "
        "reported, never removed; header/metadata consumed only after explicit "
        "checks against documented names; data_records=remaining non-blank "
        "records; unclassified_records=non-blank records when a check fails; "
        "the five categories must sum to total_csv_records"
    )

    return {
        "run_id": RUN_ID,
        "file": label,
        "total_physical_lines": len(lines),
        "total_csv_records": len(records),
        "blank_records": cls["blank_records"],
        "header_records": cls["header_records"],
        "metadata_records": cls["metadata_records"],
        "data_records": cls["data_records"],
        "unclassified_records": cls["unclassified_records"],
        "counting_method": counting_method,
        "header_status": cls["header_status"],
        "columns_raw": cls["columns_raw"],
        "missing_columns": cls["missing_columns"],
        "duplicate_columns": cls["duplicate_columns"],
        "extra_columns": cls["extra_columns"],
        "field_count_distribution": field_count_distribution,
        "first_data_row_date_raw": first_date,
        "last_data_row_date_raw": last_date,
        "first_feature_date_raw": first_feature,
        "last_feature_date_raw": last_feature,
        "first_outcome_date_raw": first_outcome,
        "last_outcome_date_raw": last_outcome,
        "notes": " | ".join(notes) if notes else "",
    }


# --------------------------------------------------------------------------
# Output with overwrite protection
# --------------------------------------------------------------------------
def write_output(records):
    """Exclusive creation: mode 'x' raises FileExistsError if the target
    already exists, so nothing can be overwritten. The output file is created
    only when this script is executed, never when it is written."""
    if os.path.exists(OUTPUT_PATH):
        sys.exit(
            "ABORT: output file already exists: %s\n"
            "Nothing was written. The results file is protected against overwriting."
            % OUTPUT_PATH
        )
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    try:
        with open(OUTPUT_PATH, "x", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=OUTPUT_COLUMNS)
            writer.writeheader()
            writer.writerows(records)
    except FileExistsError:
        sys.exit("ABORT: output file was created concurrently; nothing overwritten.")
    return OUTPUT_PATH


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def main():
    records = []
    for label, path in INPUT_FILES:
        if not os.path.exists(path):
            sys.exit("ABORT: input file not found: %s\nNothing was written." % path)
        try:
            records.append(inspect_file(label, path))
        except UnicodeDecodeError as exc:
            sys.exit(
                "ABORT: invalid encoding while reading %s (%s): %s\n"
                "Strict decoding is enforced; no partial results were produced."
                % (path, exc.__class__.__name__, exc)
            )

    # Reconciliation check: for every file, the five record categories must
    # sum to the total number of CSV records. A mismatch is an audit failure:
    # abort before writing the output instead of merely adding a warning.
    for rec in records:
        total = rec["total_csv_records"]
        classified = (
            rec["header_records"]
            + rec["metadata_records"]
            + rec["blank_records"]
            + rec["data_records"]
            + rec["unclassified_records"]
        )
        if classified != total:
            sys.exit(
                "ABORT: reconciliation failed for %s: category sum %d != "
                "total_csv_records %d. No output was written."
                % (rec["file"], classified, total)
            )

    out_path = write_output(records)

    # Human-readable console report.
    print("Step 1 structural inspection - Run ID: %s" % RUN_ID)
    print("Input files read (read-only): %d" % len(INPUT_FILES))
    print("Output saved to: %s" % out_path)
    print()
    for rec in records:
        print("--- %s ---" % rec["file"])
        print("  total_physical_lines:      %d" % rec["total_physical_lines"])
        print("  total_csv_records:         %d" % rec["total_csv_records"])
        print("  blank_records:             %d" % rec["blank_records"])
        print("  header_records:            %d" % rec["header_records"])
        print("  metadata_records:          %d" % rec["metadata_records"])
        print("  data_records:              %d" % rec["data_records"])
        print("  unclassified_records:      %d" % rec["unclassified_records"])
        print("  header_status:             %s" % rec["header_status"])
        print("  columns_raw:               %s" % rec["columns_raw"])
        print("  missing_columns:           %s" % rec["missing_columns"])
        print("  duplicate_columns:         %s" % rec["duplicate_columns"])
        print("  extra_columns:             %s" % rec["extra_columns"])
        print("  field_count_distribution:  %s" % rec["field_count_distribution"])
        print("  first_data_row_date_raw:   %s (file order, raw)" % rec["first_data_row_date_raw"])
        print("  last_data_row_date_raw:    %s (file order, raw)" % rec["last_data_row_date_raw"])
        if rec["file"] == "train_validation":
            print("  first_feature_date_raw:    %s (file order, raw)" % rec["first_feature_date_raw"])
            print("  last_feature_date_raw:     %s (file order, raw)" % rec["last_feature_date_raw"])
            print("  first_outcome_date_raw:    %s (file order, raw)" % rec["first_outcome_date_raw"])
            print("  last_outcome_date_raw:     %s (file order, raw)" % rec["last_outcome_date_raw"])
        if rec["notes"]:
            print("  notes:                     %s" % rec["notes"])
        print()


if __name__ == "__main__":
    main()
