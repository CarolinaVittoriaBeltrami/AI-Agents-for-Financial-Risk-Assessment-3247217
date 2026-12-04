"""a02_raw_integrity.py — Agent C check a02 (C1).

Independently inspects data/raw/sp500.xls and data/raw/VIX_History.csv
(read-only, authorized) and compares findings with data/README.md claims:
row counts, columns, date ranges, duplicates, missing values, the 2023-05-24
zero-volume row, and VIX OHLC ordering anomalies (total and within 2000-2025).

Standard library only. Outputs under .../outputs/.
"""
import csv
import datetime as dt
import json
import os

# Curated-layout path adaptation (2026-12-05): the historical absolute audit
# workspace path (originally 'C:\\Users\\carol\\vix-agent-c') is now resolved from the VIX_AUDIT_ROOT
# environment variable, defaulting to this repository's root. Only path
# resolution changed; no check logic was modified. Executing these scripts
# requires the archived historical C workspace layout documented in
# results/audit/audit_run_manifest.md; see code/README.md.
ROOT = os.environ.get("VIX_AUDIT_ROOT") or os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
OUT = os.path.join(ROOT, "results", "audit", "C_authorized_20261122_172107", "outputs")
os.makedirs(OUT, exist_ok=True)


def parse_sp500():
    path = os.path.join(ROOT, "data", "raw", "sp500.xls")
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        meta1 = next(reader)
        meta2 = next(reader)
        for i, line in enumerate(reader, start=4):
            if not line or all(x == "" for x in line):
                continue
            rows.append((i, line))
    return header, meta1, meta2, rows


def parse_vix():
    path = os.path.join(ROOT, "data", "raw", "VIX_History.csv")
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        for i, line in enumerate(reader, start=2):
            if not line or all(x == "" for x in line):
                continue
            rows.append((i, line))
    return header, rows


def fnum(x):
    return float(x) if x not in ("", None) else None


def main():
    res = {}

    # ---- S&P 500 ----
    header, m1, m2, rows = parse_sp500()
    dates, dups, missing_cells, zero_vol = [], [], [], []
    parsed = []
    for lineno, line in rows:
        d = dt.date.fromisoformat(line[0])
        vals = [fnum(x) for x in line[1:7]]
        if any(v is None for v in vals):
            missing_cells.append(lineno)
        if d in dates:
            dups.append(d.isoformat())
        dates.append(d)
        parsed.append((d, vals))
        if vals[5] == 0.0:
            zero_vol.append(d.isoformat())
    res["sp500"] = {
        "file": "data/raw/sp500.xls",
        "header_row": header,
        "meta_row1": m1,
        "meta_row2": m2,
        "data_rows": len(rows),
        "first_date": min(dates).isoformat(),
        "last_date": max(dates).isoformat(),
        "duplicate_dates": dups,
        "missing_cells_rows": missing_cells,
        "zero_volume_dates": zero_vol,
        "close_equals_adjclose_all": all(abs(a[1][0] - a[1][1]) == 0.0 for a in parsed),
    }

    # ---- VIX ----
    header_v, rows_v = parse_vix()
    vdates, vdups, vmissing, anomalies_all, anomalies_2000_2025 = [], [], [], [], []
    closes = {}
    for lineno, line in rows_v:
        d = dt.datetime.strptime(line[0], "%m/%d/%Y").date()
        o, h, l, c = (fnum(x) for x in line[1:5])
        if d in vdates:
            vdups.append(d.isoformat())
        vdates.append(d)
        if None in (o, h, l, c):
            vmissing.append(lineno)
        closes[d] = c
        bad = (h is not None and l is not None and h < l) or \
              (o is not None and h is not None and o > h) or \
              (o is not None and l is not None and o < l) or \
              (c is not None and h is not None and c > h) or \
              (c is not None and l is not None and c < l)
        if bad:
            anomalies_all.append(d.isoformat())
            if dt.date(2000, 1, 1) <= d <= dt.date(2025, 12, 31):
                anomalies_2000_2025.append(d.isoformat())
    res["vix"] = {
        "file": "data/raw/VIX_History.csv",
        "header_row": header_v,
        "data_rows": len(rows_v),
        "first_date": min(vdates).isoformat(),
        "last_date": max(vdates).isoformat(),
        "duplicate_dates": vdups,
        "missing_rows": vmissing,
        "ohlc_anomaly_count_all": len(anomalies_all),
        "ohlc_anomaly_count_2000_2025": len(anomalies_2000_2025),
        "ohlc_anomalies_2000_2025": anomalies_2000_2025,
        "close_zero_or_negative": [d.isoformat() for d, c in closes.items() if c is not None and c <= 0],
    }

    # ---- Alignment ----
    sp_dates = set(dates)
    vix_dates = set(vdates)
    res["alignment"] = {
        "sp500_dates_missing_in_vix": sorted(d.isoformat() for d in sp_dates - vix_dates),
        "sp500_dates_in_vix": sum(1 for d in sp_dates if d in vix_dates),
        "sp500_dates_total": len(sp_dates),
        "vix_dates_in_2026": sum(1 for d in vdates if d >= dt.date(2026, 1, 1)),
        "vix_dates_before_2000": sum(1 for d in vdates if d < dt.date(2000, 1, 1)),
    }

    # ---- README comparison ----
    claims = {
        "sp500_rows": 6539, "sp500_first": "2000-01-03", "sp500_last": "2025-12-31",
        "vix_rows": 9310, "vix_first": "1990-01-02", "vix_last": "2026-11-05",
        "ohlc_anomalies_total": 47, "ohlc_anomalies_2000_2025": 4,
        "zero_volume": ["2023-05-24"],
    }
    observed = {
        "sp500_rows": res["sp500"]["data_rows"], "sp500_first": res["sp500"]["first_date"],
        "sp500_last": res["sp500"]["last_date"],
        "vix_rows": res["vix"]["data_rows"], "vix_first": res["vix"]["first_date"],
        "vix_last": res["vix"]["last_date"],
        "ohlc_anomalies_total": res["vix"]["ohlc_anomaly_count_all"],
        "ohlc_anomalies_2000_2025": res["vix"]["ohlc_anomaly_count_2000_2025"],
        "zero_volume": res["sp500"]["zero_volume_dates"],
    }
    res["readme_comparison"] = {
        k: {"claim": v, "observed": observed[k], "match": v == observed[k]}
        for k, v in claims.items()
    }

    with open(os.path.join(OUT, "a02_raw_integrity.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
