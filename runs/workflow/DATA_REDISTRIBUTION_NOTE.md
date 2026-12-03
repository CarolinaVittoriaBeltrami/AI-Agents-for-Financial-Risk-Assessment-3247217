# Data Sources and Redistribution Note

**Created:** 2026-11-17 (submission documentation; see `ARCHIVE_NOTES.md`)

## Data provenance (from the approved data dictionary, `data/README.md` v1.0)

| Dataset | File | Original source | Instrument | Period in dictionary |
|---|---|---|---|---|
| A — S&P 500 | `data/raw/sp500.xls` | Yahoo Finance, downloaded using yfinance (ticker `^GSPC`) | S&P 500 Index | 2000-01-03 – 2025-12-31, 6,539 daily observations |
| B — VIX | `data/raw/VIX_History.csv` | Cboe historical data | Cboe Volatility Index (VIX) | 1990-01-02 – 2026-11-05, 9,310 daily observations |

The two restricted development extracts used by the analysts
(`analyst_inputs/sp500_history_to_2020.csv`, `analyst_inputs/vix_history_to_2020.csv`)
are derived from these originals by the researcher-controlled
`src/verification/prepare_data_access.py`; the derived common sample is
`data/derived/workflow/common_sample.csv` (generator
`src/workflow/build_common_sample.py`).

## Redistribution status

- **No open-data or software license is claimed or attached** to this
  repository. The source projects contain no license file, and none was
  invented during archival.
- `data/raw/sp500.xls` and `data/raw/VIX_History.csv` are **third-party
  market data** (Yahoo Finance; Cboe). Their redistribution terms are governed
  by the providers' own terms of service, which were not available as files
  in the project. **This is a concrete, unresolved redistribution
  uncertainty**, flagged here rather than resolved by assumption.
- The repository is maintained **private**, for academic review of the
  research workflow. The market-data files are included so that reviewers can
  verify the analytical chain end-to-end; they are not presented as
  openly redistributable data.
- Anyone reusing the market data beyond this private review context should
  obtain it from the original providers (Yahoo Finance via yfinance; Cboe)
  and comply with the applicable terms.
- The researcher-authored files (protocol, code, documentation, reports) are
  © the researcher; no reuse license is granted by this submission.
