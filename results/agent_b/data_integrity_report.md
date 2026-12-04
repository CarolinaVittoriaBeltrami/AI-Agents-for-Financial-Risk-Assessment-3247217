# Data Integrity Report — Agent B

Run ID: `agent_b`
Role: Independent Analyst B
Protocol: `plan.md` v3.0
Stage: 1 (development and validation). No test data was read or created.
Reports derived from: `src/agent_b/01_data_audit.py` and `src/agent_b/02_build_dataset.py`.

Every figure below is produced by those scripts and stored in
`results/agent_b/audit/` (`audit_summary.csv`, `audit_exclusions.csv`,
`audit_feature_comparison.csv`, `audit_threshold_event_counts.csv`,
`audit_vix_ohlc_anomalies.csv`) or `results/agent_b/partition_counts.csv`.

Inputs audited (restricted analyst package only):

| File | Role |
|---|---|
| `analyst_inputs/sp500_history_to_2020.csv` | S&P 500 sessions, 2000-01-03 … 2020-12-31 |
| `analyst_inputs/vix_history_to_2020.csv` | VIX observations, 1990-01-02 … 2020-12-31 |
| `analyst_inputs/train_validation.csv` | Supplied eligible feature/target package |

`data/raw/` was never opened: the full-period raw files are not present in this
workspace. `analyst_inputs/*` was opened read-only.

---

## 1. Required audit items (data/README.md section 9)

### 1.1 Row and column counts, and actual formats

- `sp500_history_to_2020.csv`: 5,287 lines. Line 1 is the header
  (`Price,Adj Close,Close,High,Low,Open,Volume`), line 2 the ticker row
  (`Ticker,^GSPC,...`), line 3 a repeated header stub (`Date,,,,,,`). Both
  metadata lines are skipped, leaving **5,284 observations × 7 columns**.
  The file is CSV text despite the `.xls` extension, exactly as documented.
- `vix_history_to_2020.csv`: 7,810 lines including the header, leaving
  **7,809 observations × 5 columns** (`DATE,OPEN,HIGH,LOW,CLOSE`), dates in
  `MM/DD/YYYY`.

The two sources therefore use different date formats and were parsed
separately (`%Y-%m-%d` and `%m/%d/%Y`) before any merge.

### 1.2 Units and column meanings

- `Close` is the S&P 500 closing index level in index points and is the only
  price field used. `Adj Close` equals `Close` for all 5,284 restricted
  observations (verified by exact comparison), so no adjustment decision can
  affect any result.
- `CLOSE` (renamed `vix_close_t`) is the VIX close in annualised volatility
  percentage points, e.g. 20 means 20% annualised implied volatility. It is
  never treated as a probability.
- Returns, VIX changes and realised volatility are stored as decimals.
  `sp500_realized_vol20_t` is a daily standard deviation, not annualised.

### 1.3 Earliest and latest dates

| Series | First | Last |
|---|---|---|
| S&P 500 (restricted) | 2000-01-03 | 2020-12-31 |
| VIX (restricted) | 1990-01-02 | 2020-12-31 |

The VIX copy includes 2,524 pre-2000 observations, which are used only to
initialise VIX change and the 20-session VIX mean. They generate no outcome.

### 1.4 Duplicate dates and ordering

- S&P 500: 0 duplicate dates; strictly increasing after sorting.
- VIX: 0 duplicate dates; strictly increasing after sorting.
- Merge is exact-date (`validate="one_to_one"`), never row-order or
  nearest-date, and adds no rows: 5,284 S&P sessions in, 5,284 rows out.

### 1.5 Explicit missing values

- S&P 500: 0 missing cells across all 7 columns.
- VIX: 0 missing cells in `OPEN, HIGH, LOW, CLOSE`.

No filling, interpolation or forward-fill is applied anywhere. Derived missing
values are handled by exclusion, never imputation.

### 1.6 Suspicious or unusual values

- VIX OHLC ordering violations (any of `HIGH < LOW`, `HIGH < max(OPEN,CLOSE)`,
  `LOW > min(OPEN,CLOSE)`): **47 in the restricted window, 4 within
  2000–2020**. None of them has a missing VIX close. They are documented in
  `audit/audit_vix_ohlc_anomalies.csv` and are **not repaired or deleted**,
  consistent with the data dictionary, because the models use the close only.
- Zero-volume observations: **0** in the restricted S&P window. (The data
  dictionary notes one zero-volume day, 2023-05-24, which lies outside the
  restricted copy and is therefore not relevant to Stage 1.)
- Non-positive index levels: **0** for the S&P 500 (minimum close 676.53) and
  **0** for the VIX (minimum close 9.14). No zero or negative price is used in
  any return calculation.

### 1.7 Date alignment between the sources

- S&P 500 sessions with no same-date VIX close: **0**.
- VIX observations with no matching S&P session: **2,525**, of which **2,524**
  are pre-2000 VIX history and 1 is a VIX-only session. These are expected and
  are not dropped from the VIX series, because VIX rolling windows are defined
  on ordered VIX sessions, not on the S&P calendar.

### 1.8 Observation counts through the eligibility pipeline

| Step | Rows before | Rows after | Removed | Reason |
|---|---|---|---|---|
| All restricted S&P sessions | 5,284 | 5,283 | 1 | No previous S&P close for the first session (2000-01-03) |
| 20-return realised-volatility window | 5,283 | 5,264 | 19 | Trailing 20-return window incomplete; no partial windows |
| VIX level, change and relative-20 present | 5,264 | 5,264 | 0 | All remaining dates have same-date VIX and full VIX history |
| Next-session outcome observable | 5,264 | 5,263 | 1 | Final restricted session (2020-12-31) has no later session |
| Outcome inside 2000-01-01 … 2025-12-31 | 5,263 | 5,263 | 0 | No violation in the restricted window |

Eligible common sample: **5,263** rows.

### 1.9 First and last eligible dates

- First eligible feature date: **2000-02-01**; first eligible outcome date:
  **2000-02-02**. This is the first date with 21 consecutive S&P closes, i.e.
  20 complete returns. VIX windows are not binding because pre-2000 VIX data
  exist.
- Last eligible feature date in the restricted window: **2020-12-30**;
  last eligible outcome date: **2020-12-31**.

### 1.10 Next-session verification

Every row's `outcome_date` was compared with the immediately following S&P
session in the ordered calendar: **all 5,263 match**. No calendar-day
arithmetic, holiday assumption or gap-skipping was used.

### 1.11 Partition counts (assigned by `outcome_date`)

| Partition | Outcome dates | Rows |
|---|---|---|
| Train | 2000-01-01 … 2015-12-31 | 4,004 |
| Validation | 2016-01-01 … 2020-12-31 | 1,259 |

Zero rows have an unassigned partition. The first validation outcome
(2016-01-04) belongs to the forecast made on the last 2015 session, which is
correctly excluded from training.

### 1.12 Exclusions and their reasons

The five exclusion steps above account for all 21 dropped sessions
(1 + 19 + 1). No observation was removed for being an outlier, a crisis period
or an extreme return. Eligible rows are retained in every stress year checked:
2008 (253 rows), 2011 (252), 2018 (251) and 2020 (253). No row was dropped for
having missing VIX data, because none did.

---

## 2. Independent reconstruction of the feature set

All five Model 3 features, the next-session return and the binary target were
rebuilt from the two history files and compared row-by-row with
`analyst_inputs/train_validation.csv` (tolerance 1e-9 absolute).

| Feature | Rows compared | Max absolute difference | Mismatches > 1e-9 |
|---|---|---|---|
| `vix_close_t` | 5,263 | 0.0 | 0 |
| `vix_change_t` | 5,263 | 0.0 | 0 |
| `vix_relative20_t` | 5,263 | 4.44e-16 | 0 |
| `sp500_return_t` | 5,263 | 0.0 | 0 |
| `sp500_realized_vol20_t` | 5,263 | 1.28e-16 | 0 |

- Date pairs present only in the package: **0**.
- Date pairs present only in the reconstruction: **0**.
- Target mismatches against the recomputed return: **0**.
- Partition-label mismatches: **0**.

Differences at the 1e-16 level are floating-point associativity, not
definitional. The supplied package reproduces the protocol definitions.

---

## 3. Target, thresholds and event counts

`y_(t+1) = 1` if `P_(t+1) / P_t - 1 <= threshold`, with the comparison
inclusive and the return stored as a decimal.

| Threshold | All rows | Train | Validation | Train rate | Validation rate |
|---|---|---|---|---|---|
| -2.0% (primary) | 239 | 189 | 50 | 0.047203 | 0.039714 |
| -1.5% (robustness) | 417 | 338 | 79 | 0.084416 | 0.062748 |
| -3.0% (robustness) | 86 | 64 | 22 | 0.015984 | 0.017474 |

Source: `audit/audit_threshold_event_counts.csv` and
`results/agent_b/partition_counts.csv`.

The -2% validation rate (3.97%) is lower than the training rate (4.72%);
the -1.5% validation rate is markedly lower (6.27% vs 8.44%); the -3% rate is
slightly higher in validation (1.75% vs 1.60%) on only 22 events. These
differences are reported as diagnostics; they were not used to tune anything.

---

## 4. Leakage protections applied

- Every feature at date `t` uses only observations dated `<= t`; rolling
  windows are backward-looking and end at `t`.
- The target and `next_day_return` are never predictors; the modelling dataset
  keeps them only for scoring.
- Splits are assigned by `outcome_date`. The last 2015 forecast (outcome
  2016-01-04) is validation, not training.
- No 2026 VIX observation exists in the restricted copy, and no row with an
  outcome after 2025-12-31 is retained.
- Preprocessing (standardisation) is fitted inside each training fold; no
  scaler or imputer sees validation data before it is scored.
- Calibration maps are fitted on chronological out-of-fold predictions from
  training folds only, never on the validation rows used to score them.
- The frozen test-prediction stage refuses any input file containing outcome
  columns.

## 5. Limitations of this audit

1. The audit covers the restricted window only (through 2020-12-31). Test-period
   integrity (2021–2025) cannot be verified from inside this workspace and is
   the researcher's and evaluator's responsibility.
2. The claim that test outcomes were inaccessible is supported by the manifest's
   isolation checks and by the absence of any test file, not by a formal
   sandbox proof.
3. Feature reproduction was verified against the supplied package, which is
   itself a derived artefact. Agreement to 1e-16 makes a shared definitional
   error unlikely but does not rule one out; the definitions were therefore also
   checked directly against `plan.md` section 4 wording.
4. The four VIX OHLC anomalies inside 2000–2020 involve `OPEN`, `HIGH` and `LOW`
   only; the close is present in all four. No result depends on the anomalous
   fields, but the anomalies are recorded rather than assumed harmless.
