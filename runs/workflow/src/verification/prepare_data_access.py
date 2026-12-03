#!/usr/bin/env python3
"""Prepare restricted, auditable VIX/S&P inputs for plan.md v3.0.

Run only from the researcher's controlled project, where the unchanged original
raw files reside. Never execute this in an analyst's isolated copy.

The analyst package contains pre-2021 historical data and labelled train/
validation rows. The 2021-2025 test feature matrix and labels are in a separate
researcher-only directory, NOT inside the analyst zip. Analyst pipelines must be
frozen before the researcher runs them with test_features.csv.

This is a packaging control, NOT an operating-system access control. The human
must place A/B in separate workspaces WITHOUT the original full-period raw files
or the researcher-only outputs, and verify access restrictions independently.

Usage from the controlled project root:
    uv run python src/verification/prepare_data_access.py \
       --sp500 data/raw/sp500.xls --vix data/raw/VIX_History.csv \
       --output ../vix_private_prepared

Only Python standard-library modules are used. No original file is modified.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import statistics
import sys
import zipfile
from datetime import date, datetime, timezone
from pathlib import Path

FEATURES = (
    "vix_close_t",
    "vix_change_t",
    "vix_relative20_t",
    "sp500_return_t",
    "sp500_realized_vol20_t",
)
KEYS = ("feature_date", "outcome_date")
TEST_START = date(2021, 1, 1)
TEST_END = date(2025, 12, 31)
VALIDATION_START = date(2016, 1, 1)
PROJECT_START = date(2000, 1, 1)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def as_float(value: str, context: str) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid number at {context}: {value!r}") from exc
    if not math.isfinite(result) or result <= 0:
        raise ValueError(f"Expected finite positive level at {context}: {value!r}")
    return result


def read_sp500(path: Path):
    """Preserve the raw CSV header and lines while parsing dates/Close."""
    rows = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if not header or header[0] not in ("Price", "Date") or "Close" not in header:
            raise ValueError("Unexpected S&P file header; expected yfinance text CSV")
        close_col = header.index("Close")
        metadata = []
        for lineno, row in enumerate(reader, start=2):
            if not row or not row[0]:
                raise ValueError(f"Blank S&P row at line {lineno}")
            if row[0] in ("Ticker", "Date"):
                metadata.append(row)
                continue
            if len(row) != len(header):
                raise ValueError(f"S&P row {lineno} has {len(row)} columns; expected {len(header)}")
            try:
                dt = date.fromisoformat(row[0])
            except ValueError as exc:
                raise ValueError(f"Invalid S&P date at line {lineno}: {row[0]!r}") from exc
            if row[0] != dt.isoformat():
                raise ValueError(f"Noncanonical S&P date at line {lineno}")
            rows.append((dt, as_float(row[close_col], f"S&P date {dt}"), row))
    if len(metadata) != 2 or [r[0] for r in metadata] != ["Ticker", "Date"]:
        raise ValueError("Expected exactly the two yfinance metadata rows")
    dates = [x[0] for x in rows]
    if len(dates) != len(set(dates)):
        raise ValueError("Duplicate S&P dates")
    if dates != sorted(dates):
        raise ValueError("S&P source dates are not in chronological order")
    return header, metadata, rows


def read_vix(path: Path):
    rows = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        expected = ["DATE", "OPEN", "HIGH", "LOW", "CLOSE"]
        if reader.fieldnames != expected:
            raise ValueError(f"Unexpected VIX columns: {reader.fieldnames!r}")
        for lineno, row in enumerate(reader, start=2):
            if None in row or any(row.get(x) in (None, "") for x in expected):
                raise ValueError(f"Missing/malformed VIX observation on line {lineno}")
            try:
                dt = datetime.strptime(row["DATE"], "%m/%d/%Y").date()
            except ValueError as exc:
                raise ValueError(f"Invalid VIX date on line {lineno}") from exc
            rows.append((dt, as_float(row["CLOSE"], f"VIX date {dt}"), row))
    dates = [x[0] for x in rows]
    if len(dates) != len(set(dates)):
        raise ValueError("Duplicate VIX dates")
    if dates != sorted(dates):
        raise ValueError("VIX source dates are not in chronological order")
    return rows


def construct_rows(sp500, vix):
    """Use the same common eligibility mask as independent evaluator v3.0."""
    v_ix = {row[0]: j for j, row in enumerate(vix)}
    output = []
    reasons = {"insufficient_sp500_history": 0,
               "missing_vix_date": 0, "insufficient_vix_history": 0,
               "outcome_outside_period": 0}
    for i, (t, p, _) in enumerate(sp500):
        if i < 20:
            reasons["insufficient_sp500_history"] += 1
            continue
        if i + 1 >= len(sp500):
            reasons["outcome_outside_period"] += 1
            continue
        future, p_next, _ = sp500[i + 1]
        if not PROJECT_START <= future <= TEST_END:
            reasons["outcome_outside_period"] += 1
            continue
        j = v_ix.get(t)
        if j is None:
            reasons["missing_vix_date"] += 1
            continue
        if j < 19:
            reasons["insufficient_vix_history"] += 1
            continue
        past_prices = [sp500[k][1] for k in range(i - 20, i + 1)]
        returns = [past_prices[k] / past_prices[k - 1] - 1 for k in range(1, 21)]
        vix_levels = [vix[k][1] for k in range(j - 19, j + 1)]
        value = {
            "feature_date": t.isoformat(),
            "outcome_date": future.isoformat(),
            "vix_close_t": vix[j][1],
            "vix_change_t": vix[j][1] / vix[j - 1][1] - 1,
            "vix_relative20_t": vix[j][1] / statistics.mean(vix_levels) - 1,
            "sp500_return_t": returns[-1],
            "sp500_realized_vol20_t": statistics.stdev(returns),
            "y_true": int((p_next / p - 1) <= -0.02),
        }
        output.append(value)
    if not output:
        raise ValueError("No eligible observations")
    dates = [row["outcome_date"] for row in output]
    if dates != sorted(set(dates)):
        raise ValueError("Eligible outcomes not unique and sorted")
    return output, reasons


def write_csv(path: Path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for row in rows:
            formatted = {k: format(row[k], ".17g") if isinstance(row[k], float) else row[k]
                         for k in fields}
            w.writerow(formatted)


def write_limited_sp500(path: Path, header, metadata, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(metadata)
        for dt, _close, raw in rows:
            if dt.year <= 2020:
                w.writerow(raw)


def write_limited_vix(path: Path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["DATE", "OPEN", "HIGH", "LOW", "CLOSE"],
                           lineterminator="\n")
        w.writeheader()
        for dt, _close, raw in rows:
            if dt.year <= 2020:
                w.writerow(raw)


ANALYST_NOTES = """# Restricted analyst inputs — VIX project, plan.md v3.0

These are DERIVED inputs, NOT the original raw files.

- `train_validation.csv`: one row per eligible outcome in 2000-2020, with five
  exact Model 3 features, target `y_true`, and `partition` (`train` or `validation`).
  Split is assigned by `outcome_date` (train <= 2015; validation 2016-2020).
- `sp500_history_to_2020.csv`: restricted copy of source observations THROUGH
  2020-12-31, including yfinance metadata rows. Available for independent
  pre-test data audit / feature checks, not a replacement for the full raw file.
- `vix_history_to_2020.csv`: restricted copy of VIX observations THROUGH
  2020-12-31, including pre-2000 VIX observations for historical windows.

All three files must be identical for Workflow, Agent A, and Agent B. The
2021-2025 test features and future outcomes are NOT included in this package.

Expected future input to `fit_and_predict.py` (supplied by the independent
researcher only AFTER the agent's code and modelling choices are frozen):
`test_features.csv` with columns:
feature_date, outcome_date, vix_close_t, vix_change_t,
vix_relative20_t, sp500_return_t, sp500_realized_vol20_t.
It contains no outcome labels. Code must output frozen predictions with:
feature_date, outcome_date, p_fixed, p_sp500_only, p_model1, p_model3.
Optionally include p_expanding only if it is computed correctly from known
outcomes. Prefer the independent evaluator's expanding-window baseline.

IMPORTANT: an entire future feature table can reveal earlier test-day outcomes
because `sp500_return_t` is observed at t. Do NOT expose `test_features.csv` to
analysts while they are choosing models. Freeze and review executable code,
model settings and validation results first, then have the HUMAN researcher
run the pipeline against test features in a controlled environment. This
packaging step alone does not provide sandbox isolation or guarantee blinding.

The independent evaluator reconstructs labels from full original S&P prices.
Nothing here modifies the original data/raw/ files.
"""


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sp500", type=Path, required=True)
    p.add_argument("--vix", type=Path, required=True)
    p.add_argument("--output", type=Path, default=Path("../vix_private_prepared"))
    a = p.parse_args()
    if not a.sp500.is_file() or not a.vix.is_file():
        raise ValueError("Both original files must exist; check --sp500 and --vix paths")
    root = a.output.resolve()
    rawpaths = [a.sp500.resolve(), a.vix.resolve()]
    if any(root == src or root in src.parents for src in rawpaths):
        raise ValueError("Refusing output that would contain/overwrite a raw input path")
    if any(src == root or src in root.parents for src in rawpaths):
        raise ValueError("Refusing output inside an original raw file path")
    raw_dirs = [src.parent for src in rawpaths if src.parent.name.lower() == "raw"]
    if any(raw_dir == root or raw_dir in root.parents for raw_dir in raw_dirs):
        raise ValueError("Refusing output inside a raw data directory")
    # A normal my-analysis/data/raw layout must not place the protected holdout
    # in the OpenCode project itself. Keep researcher-only inputs outside it.
    for src in rawpaths:
        if src.parent.name.lower() == "raw" and src.parent.parent.name.lower() == "data":
            project_root = src.parent.parent.parent
            if root == project_root or project_root in root.parents:
                raise ValueError("Refusing protected output inside the OpenCode project; "
                                 "choose --output ../vix_private_prepared")
    if root.exists() and any(root.iterdir()):
        raise ValueError(f"Output folder must be absent/empty to protect earlier work: {root}")
    before = {path.name: sha256(path) for path in rawpaths}
    spheader, spmeta, sp = read_sp500(a.sp500)
    vix = read_vix(a.vix)
    eligible, reasons = construct_rows(sp, vix)
    trainval = [r for r in eligible if r["outcome_date"] < TEST_START.isoformat()]
    test = [r for r in eligible if TEST_START.isoformat() <= r["outcome_date"] <= TEST_END.isoformat()]
    if not trainval or not test:
        raise ValueError("Missing training/validation or test observations")
    analyst = root / "analyst_inputs"
    holdout = root / "RESEARCHER_ONLY_DO_NOT_SHARE"
    analyst.mkdir(parents=True, exist_ok=True)
    holdout.mkdir(parents=True, exist_ok=True)
    write_csv(analyst / "train_validation.csv", [*KEYS, *FEATURES, "y_true", "partition"],
              [dict(r, partition="train" if r["outcome_date"] < VALIDATION_START.isoformat()
                    else "validation") for r in trainval])
    write_limited_sp500(analyst / "sp500_history_to_2020.csv", spheader, spmeta, sp)
    write_limited_vix(analyst / "vix_history_to_2020.csv", vix)
    (analyst / "INPUTS_README.md").write_text(ANALYST_NOTES, encoding="utf-8")
    write_csv(holdout / "test_features.csv", [*KEYS, *FEATURES], test)
    write_csv(holdout / "test_outcomes.csv", [*KEYS, "y_true"], test)
    analyst_files = sorted(x for x in analyst.iterdir() if x.is_file())
    archive = root / "analyst_inputs.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for file in analyst_files:
            z.write(file, arcname=f"analyst_inputs/{file.name}")
    with zipfile.ZipFile(archive, "r") as z:
        names = z.namelist()
    if any("test_features" in x or "test_outcomes" in x for x in names):
        raise ValueError("CRITICAL: holdout data present in analyst archive")
    after = {path.name: sha256(path) for path in rawpaths}
    if before != after:
        raise RuntimeError("CRITICAL: raw input hash changed during preparation")
    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "research_protocol": "plan.md v3.0",
        "raw_source_hashes_sha256_before_and_after_identical": before,
        "source_rows": {"sp500": len(sp), "vix": len(vix)},
        "eligibility": {"rows": len(eligible), "exclusions_from_sp500_feature_dates": reasons},
        "partitions": {
            "train": sum(x["outcome_date"] < VALIDATION_START.isoformat() for x in trainval),
            "validation": sum(x["outcome_date"] >= VALIDATION_START.isoformat() for x in trainval),
            "test": len(test),
        },
        "first_last_outcome": [eligible[0]["outcome_date"], eligible[-1]["outcome_date"]],
        "outputs_sha256": {str(x.relative_to(root)): sha256(x) for x in
            [*analyst_files, holdout / "test_features.csv", holdout / "test_outcomes.csv", archive]},
        "analyst_zip_contents": names,
        "caution": "ZIP packaging does not enforce filesystem access restrictions. "
                   "Do not give analysts full-period raw S&P prices or full test features before code freeze."
    }
    (holdout / "data_access_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    print(f"PASS: original source SHA-256 hashes unchanged. S&P source rows={len(sp)}; VIX rows={len(vix)}")
    for name, count in manifest["partitions"].items():
        print(f"Eligible {name} rows: {count}")
    print("Excluded source feature rows by reason:")
    for name, number in reasons.items():
        print(f"  {name}: {number}")
    print(f"Analyst-safe bundle: {archive}")
    print(f"Researcher-only test features / labels: {holdout}")
    print("WARNING: Do not share researcher-only files or the full raw S&P file with autonomous analysts.")
    print("WARNING: A/B isolation and code freeze must still be verified at steps 8-9.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError, csv.Error) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        sys.exit(1)
