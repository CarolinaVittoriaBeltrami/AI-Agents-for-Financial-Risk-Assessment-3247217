#!/usr/bin/env python3
"""Independent format/date validator for VIX project prediction CSVs.

This script does NOT calculate model performance or verify absence of data leakage.
Run from the project root using uv run python src/verification/validate_predictions.py.
No third-party dependencies are required.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from datetime import date
from pathlib import Path

PROBABILITIES = (
    "p_fixed", "p_expanding", "p_sp500_only", "p_model1", "p_model3"
)
BASE = ("feature_date", "outcome_date")
TEST_START = date(2021, 1, 1)
TEST_END = date(2025, 12, 31)


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("CSV has no header")
        headers = list(reader.fieldnames)
        if any(not h for h in headers) or len(set(headers)) != len(headers):
            raise ValueError("Empty or duplicate column name")
        return headers, list(reader)


def iso_date(value: str, label: str) -> date:
    if not value or len(value) != 10:
        raise ValueError(f"{label} must use YYYY-MM-DD")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{label} is not a valid ISO date: {value!r}") from exc
    if parsed.isoformat() != value:
        raise ValueError(f"{label} must use canonical YYYY-MM-DD: {value!r}")
    return parsed


def market_calendar(sp500: Path) -> dict[date, date]:
    """Return mapping from each S&P market date to the following market date.

    Source file is CSV text despite .xls suffix; ignore its two metadata lines.
    """
    with sp500.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if not header or header[0] not in ("Price", "Date"):
            raise ValueError("Unexpected S&P 500 source header")
        # The original Yahoo/yfinance file has Ticker and Date metadata lines.
        # Never assume these lines are market observations.
        dates: list[date] = []
        for line_no, row in enumerate(reader, start=2):
            if not row or not row[0]:
                continue
            if row[0] in ("Ticker", "Date"):
                continue
            try:
                dates.append(iso_date(row[0], f"calendar row {line_no}"))
            except ValueError as exc:
                raise ValueError(f"Invalid market calendar: {exc}") from exc
    if len(dates) != len(set(dates)):
        raise ValueError("Duplicate dates in S&P 500 market calendar")
    days = sorted(dates)
    if len(days) < 2:
        raise ValueError("S&P 500 market calendar contains fewer than two dates")
    return dict(zip(days, days[1:]))


def expected_dates(path: Path) -> set[date]:
    headers, rows = read_csv(path)
    if "outcome_date" not in headers:
        raise ValueError("Expected-date file must contain outcome_date column")
    dates = [iso_date(row["outcome_date"], "expected outcome_date") for row in rows]
    if len(dates) != len(set(dates)):
        raise ValueError("Duplicate outcome_date in expected-date file")
    return set(dates)


def validate(
    path: Path,
    stage: str,
    calendar: dict[date, date] | None,
    expected: set[date] | None,
) -> list[str]:
    errors: list[str] = []
    headers, rows = read_csv(path)
    # The frozen file cannot contain observed test outcomes.
    if stage == "frozen":
        required = set(BASE) | (set(PROBABILITIES) - {"p_expanding"})
        allowed = set(BASE) | set(PROBABILITIES)
        if "y_true" in headers:
            errors.append("Frozen predictions must NOT include y_true")
    else:
        required = set(BASE) | set(PROBABILITIES) | {"y_true"}
        allowed = required
    missing = sorted(required - set(headers))
    extra = sorted(set(headers) - allowed)
    if missing:
        errors.append(f"Missing required columns: {', '.join(missing)}")
    if extra:
        errors.append(f"Unexpected columns: {', '.join(extra)}")
    if not rows:
        errors.append("No prediction rows")
        return errors

    seen_features: set[date] = set()
    seen_outcomes: set[date] = set()
    last_outcome: date | None = None
    for line_no, row in enumerate(rows, start=2):
        if None in row:
            errors.append(f"row {line_no}: more values than column headers")
            continue
        try:
            feature = iso_date(row.get("feature_date", ""), "feature_date")
            outcome = iso_date(row.get("outcome_date", ""), "outcome_date")
        except ValueError as exc:
            errors.append(f"row {line_no}: {exc}")
            continue
        if feature >= outcome:
            errors.append(f"row {line_no}: outcome_date must be later than feature_date")
        if not TEST_START <= outcome <= TEST_END:
            errors.append(f"row {line_no}: outcome_date outside 2021-2025 test period")
        if feature in seen_features:
            errors.append(f"row {line_no}: duplicate feature_date {feature}")
        if outcome in seen_outcomes:
            errors.append(f"row {line_no}: duplicate outcome_date {outcome}")
        seen_features.add(feature)
        seen_outcomes.add(outcome)
        if last_outcome is not None and outcome <= last_outcome:
            errors.append(f"row {line_no}: outcome_date not strictly increasing")
        last_outcome = outcome
        if calendar is not None:
            following = calendar.get(feature)
            if following is None:
                errors.append(f"row {line_no}: feature_date not in calendar or no following session")
            elif following != outcome:
                errors.append(f"row {line_no}: {outcome} is not next S&P session after {feature}; expected {following}")
        for column in PROBABILITIES:
            if column not in headers:
                continue
            raw = row.get(column, "")
            if raw is None or raw.strip() == "":
                errors.append(f"row {line_no}: missing {column}")
                continue
            try:
                p = float(raw)
            except ValueError:
                errors.append(f"row {line_no}: non-numeric {column}={raw!r}")
                continue
            if not math.isfinite(p) or not 0.0 <= p <= 1.0:
                errors.append(f"row {line_no}: {column} must be finite and in [0, 1]")
        if stage == "evaluated" and "y_true" in headers:
            value = row.get("y_true", "")
            if value not in ("0", "1"):
                errors.append(f"row {line_no}: y_true must be exactly 0 or 1")

    if expected is not None:
        missing_dates = expected - seen_outcomes
        excess_dates = seen_outcomes - expected
        if missing_dates:
            examples = ", ".join(str(d) for d in sorted(missing_dates)[:5])
            errors.append(f"Missing {len(missing_dates)} expected outcome dates; examples: {examples}")
        if excess_dates:
            examples = ", ".join(str(d) for d in sorted(excess_dates)[:5])
            errors.append(f"Unexpected {len(excess_dates)} outcome dates; examples: {examples}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="Predictions CSV to validate")
    parser.add_argument(
        "--stage", choices=("frozen", "evaluated"), default="evaluated",
        help="frozen: analyst CSV without y_true; evaluated: final CSV with y_true",
    )
    parser.add_argument(
        "--sp500", type=Path, default=None,
        help="S&P 500 source file for exact next-trading-session check; evaluator-side only",
    )
    parser.add_argument(
        "--expected-dates", type=Path, default=None,
        help="Independent CSV with outcome_date column for complete sample check; evaluator-side only",
    )
    args = parser.parse_args()
    if not args.input.is_file():
        print(f"FAIL: Input file does not exist: {args.input}")
        return 1
    try:
        cal = market_calendar(args.sp500) if args.sp500 else None
        expected = expected_dates(args.expected_dates) if args.expected_dates else None
        errors = validate(args.input, args.stage, cal, expected)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"FAIL: {exc}")
        return 1
    if errors:
        print(f"FAIL: {len(errors)} validation issue(s) in {args.input}")
        for issue in errors[:50]:
            print(f" - {issue}")
        if len(errors) > 50:
            print(f" ... and {len(errors) - 50} more issues")
        return 1
    print(f"PASS: {args.input} ({args.stage} schema)")
    if cal is None:
        print("NOTE: Exact next-trading-session check NOT performed (supply --sp500).")
    if expected is None:
        print("NOTE: Complete common-sample coverage NOT checked (supply --expected-dates).")
    print("NOTE: This checks CSV consistency, NOT forecasting accuracy or data leakage.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
