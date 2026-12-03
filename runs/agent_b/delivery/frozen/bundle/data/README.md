\# Data Dictionary — VIX and S\&P 500



\*\*Project:\*\* AI Agents for Financial Risk Assessment  

\*\*Course:\*\* 20595 Business Analytics  

\*\*Research protocol:\*\* `plan.md` v3.0  

\*\*Document version:\*\* 1.0  

\*\*Last updated:\*\* November 10, 2026



\## 1. Purpose



This document describes the two original financial datasets used in the project, their structure, variables, units, date conventions, known data-quality issues and permitted transformations.



The purpose is to ensure that all analysts interpret the data consistently.



The research investigates whether VIX-based information improves the prediction of significant next-day S\&P 500 losses.



The precise research questions, prediction target, feature configurations, chronological splits and evaluation methodology are defined in `plan.md`.



This document describes the data. It does not replace the research protocol.



All agents must treat the original datasets as read-only.



\---



\## 2. Original data sources



Two datasets are available.



\### Dataset A — S\&P 500 historical market data



\*\*File:\*\* `data/raw/sp500.xls`



\*\*Original source:\*\* Yahoo Finance, downloaded using yfinance.



\*\*Ticker:\*\* `^GSPC`



\*\*Financial instrument:\*\* S\&P 500 Index.



\*\*Data frequency:\*\* Daily market observations.



\*\*Observation unit:\*\* One S\&P 500 trading session.



\*\*Available period:\*\* January 3, 2000 – December 31, 2025.



\*\*Number of observations:\*\* 6,539.



\*\*Number of columns:\*\* 7.



\### Dataset B — VIX historical market data



\*\*File:\*\* `data/raw/VIX\_History.csv`



\*\*Original source:\*\* Cboe historical data.



\*\*Financial instrument:\*\* Cboe Volatility Index (VIX).



\*\*Data frequency:\*\* Daily market observations.



\*\*Observation unit:\*\* One VIX observation date.



\*\*Available period:\*\* January 2, 1990 – November 5, 2026.



\*\*Number of observations:\*\* 9,310.



\*\*Number of columns:\*\* 5.



Both files contain historical market observations rather than artificially generated records.



Their economic meanings and measurement units must be preserved throughout the analysis.



\---



\# 3. S\&P 500 Dataset



\## 3.1 Financial interpretation



The S\&P 500 is a market-capitalization-weighted index representing approximately 500 leading publicly traded US companies.



The index provides a widely used measure of large-cap US equity-market performance.



This project uses the historical S\&P 500 closing index level to calculate daily market returns.



The index level is not a monetary amount and does not represent the value of an individual investor's portfolio.



Returns calculated from the closing index level are price-index returns, not automatically total returns with reinvested dividends.



\## 3.2 File format



The supplied file has the extension `.xls`, but its contents are CSV-formatted text.



It must not be parsed as a binary Excel workbook.



The first three lines contain a combination of column headers and ticker metadata.



The structure is:



```text

Price,Adj Close,Close,High,Low,Open,Volume

Ticker,^GSPC,^GSPC,^GSPC,^GSPC,^GSPC,^GSPC

Date,,,,,,

2000-01-03,...

```



The first column contains dates.



The remaining six columns contain market variables.



When importing the file, retain the first line as the column-header row and skip the second and third metadata lines.



The first column is named `Price` in the raw file but contains dates.



It should be renamed `date` in derived datasets.



Verify this structure before performing any analysis.



\## 3.3 Original variables



| Original column | Meaning | Unit | Type |

|---|---|---|---|

| Price | Trading-session date | YYYY-MM-DD | Date |

| Adj Close | Adjusted closing index level | Index points | Numeric |

| Close | Closing index level | Index points | Numeric |

| High | Highest reported index level during the session | Index points | Numeric |

| Low | Lowest reported index level during the session | Index points | Numeric |

| Open | Opening index level | Index points | Numeric |

| Volume | Reported trading-volume field | Source-reported volume units | Numeric |



\### Variable 1 — Price



Despite its name, the first column represents the observation date.



Example:



`2000-01-03`



The format is:



`YYYY-MM-DD`



This column identifies the trading session and must be used to align S\&P 500 data with VIX observations.



It must not be interpreted as a financial price.



\### Variable 2 — Adj Close



The adjusted closing index level.



In the supplied file, `Adj Close` and `Close` contain identical values for all 6,539 observations.



This equality has been verified directly.



For the primary analysis, use `Close` as specified in `plan.md`.



Do not average `Adj Close` and `Close` or treat them as independent predictors.



\### Variable 3 — Close



The closing level of the S\&P 500 index.



Unit: index points.



Example:



`1455.219970703125`



This is the main S\&P 500 variable used in the project.



Daily returns are calculated from consecutive closing levels.



The original numerical precision should be preserved during calculations.



Rounding may be applied when presenting results, but not prematurely during feature engineering.



\### Variable 4 — High



The highest reported index level during the trading session.



Unit: index points.



This variable is not required in the primary predictive specifications.



\### Variable 5 — Low



The lowest reported index level during the trading session.



Unit: index points.



This variable is not required in the primary predictive specifications.



\### Variable 6 — Open



The opening index level for the trading session.



Unit: index points.



This variable is not required in the primary predictive specifications.



\### Variable 7 — Volume



The source-reported volume associated with the S\&P 500 observation.



This field must not automatically be interpreted as the number of shares traded in a single security.



Its exact construction should be verified against source documentation before making economic claims based on it.



The field is not required for the primary models.



One observation has a reported volume of zero:



\*\*May 24, 2023.\*\*



This value must not automatically be interpreted as proof of zero trading activity.



Do not delete the corresponding observation merely because the reported volume is zero.



\## 3.4 S\&P 500 data quality



The original file has:



\- 6,539 observations.

\- Seven columns.

\- No explicitly missing values.

\- No duplicate dates.

\- A valid date range from January 3, 2000 to December 31, 2025.



The raw file contains more decimal precision than is normally needed for reporting.



Preserve the original values during numerical calculations.



Do not modify the source file.



\---



\# 4. VIX Dataset



\## 4.1 Financial interpretation



The Cboe Volatility Index measures the market's implied expectation of approximately 30-day S\&P 500 volatility, derived from option prices.



It is commonly described as a market fear or uncertainty indicator.



However, the VIX should not be interpreted as:



\- A direct probability of a market crash.

\- The expected percentage loss of the S\&P 500.

\- A prediction of the direction of stock-market returns.

\- A measure of realized historical volatility.



The VIX is quoted in annualized volatility percentage points.



For example, a VIX level of 20 represents approximately 20% annualized implied volatility, not a 20% probability of a negative return.



This distinction must be preserved in all analyses and reports.



\## 4.2 File format



The VIX dataset is a standard CSV file.



Its original header is:



```text

DATE,OPEN,HIGH,LOW,CLOSE

```



Dates use the format:



`MM/DD/YYYY`



Example:



`01/02/1990`



This date format differs from the S\&P 500 file.



The two date columns must be parsed separately before merging.



\## 4.3 Original variables



| Original column | Meaning | Unit | Type |

|---|---|---|---|

| DATE | VIX observation date | MM/DD/YYYY | Date |

| OPEN | Opening VIX value | Annualized volatility percentage points | Numeric |

| HIGH | Highest reported VIX value | Annualized volatility percentage points | Numeric |

| LOW | Lowest reported VIX value | Annualized volatility percentage points | Numeric |

| CLOSE | Closing VIX value | Annualized volatility percentage points | Numeric |



\### Variable 1 — DATE



The date of the VIX observation.



Original format:



`MM/DD/YYYY`



Convert it to a proper datetime type.



Use the same normalized date representation as the S\&P 500 dataset before merging.



\### Variable 2 — OPEN



The reported opening VIX level.



Unit: annualized volatility percentage points.



Not required in the primary predictive models.



\### Variable 3 — HIGH



The reported highest VIX level during the session.



Unit: annualized volatility percentage points.



Not required in the primary predictive models.



\### Variable 4 — LOW



The reported lowest VIX level during the session.



Unit: annualized volatility percentage points.



Not required in the primary predictive models.



\### Variable 5 — CLOSE



The closing VIX level.



Unit: annualized volatility percentage points.



This is the main VIX variable used in the project.



It should be renamed:



`vix\_close`



in derived datasets.



The VIX level must be kept distinct from VIX percentage changes.



For example:



A VIX level of 20 is expressed as `20`, not `0.20`.



A daily VIX percentage increase of 5% is expressed as `0.05` when calculated as a decimal return.



\## 4.4 VIX data quality



The original file contains:



\- 9,310 observations.

\- Five columns.

\- No explicitly missing values.

\- No duplicate dates.

\- A valid date range from January 2, 1990 to November 5, 2026.



An additional consistency check identified 47 observations where the reported OHLC values violate at least one conventional high/low ordering relationship.



Four of these observations fall within the 2000–2025 analysis period.



These anomalies must be documented.



Do not automatically repair or delete them.



The primary models use the VIX closing level rather than the opening, high or low values.



Therefore, an inconsistency involving intraday OHLC relationships does not automatically make the closing value unusable.



If an anomaly affects a required closing value, investigate and document the possible consequences before deciding how to handle it.



\---



\# 5. Date alignment and merged dataset



\## 5.1 Different original date formats



The two files use different date representations.



S\&P 500:



`YYYY-MM-DD`



VIX:



`MM/DD/YYYY`



Both must be converted to proper dates.



Do not merge the raw date strings directly.



\## 5.2 Required merge



Use an exact date-based merge.



Each row in the merged dataset represents one S\&P 500 trading session for which a corresponding VIX observation is available.



Do not merge by row number.



Do not use nearest-date matching without explicit authorization.



Do not silently forward-fill missing VIX observations.



\## 5.3 Preliminary alignment verification



Direct inspection found:



\- 6,539 S\&P 500 observations.

\- 6,539 corresponding dates available in the VIX dataset.



Therefore, the original S\&P 500 dates have complete correspondence with the VIX observations in the selected historical sample.



This is a preliminary data-integrity result.



Each analytical run must verify it independently.



The number of merged price observations is not necessarily equal to the number of eligible modelling observations.



Returns, rolling windows and prediction targets require additional historical information.



\## 5.4 Historical observations before 2000



The VIX dataset begins in 1990.



Observations before January 2000 may be used to initialize historical VIX features at the beginning of the analysis period.



They must not be used to construct S\&P 500 outcomes before 2000.



The supplied S\&P 500 dataset does not provide pre-2000 prices.



Consequently, the S\&P 500 20-session realized-volatility feature requires sufficient observations from the available S\&P 500 history.



\## 5.5 Observations after 2025



The VIX dataset contains observations extending into 2026.



The primary research protocol ends with S\&P 500 outcomes dated December 31, 2025.



Do not extend the primary analysis into 2026.



Do not use 2026 data for model selection, feature construction or primary evaluation.



The final S\&P 500 trading date in 2025 cannot be assigned an artificial next-day outcome.



Any observation whose outcome would fall outside the permitted period must be excluded from the primary analysis.



\---



\# 6. Derived variables



The following variables are defined by the frozen research protocol.



All derived quantities must be calculated programmatically and saved outside `data/raw/`.



\## 6.1 S\&P 500 daily return



Variable:



`sp500\_return\_t`



Formula:



`P\_t / P\_(t-1) - 1`



Unit: decimal return.



Example:



`-0.015` represents a loss of 1.5%.



The previous observation must represent the previous S\&P 500 trading session.



Do not interpret the calculation as a calendar-day return.



\## 6.2 Next-day S\&P 500 return



Variable:



`next\_day\_return`



Formula:



`P\_(t+1) / P\_t - 1`



Unit: decimal return.



This variable is used exclusively to construct and verify the prediction target.



It must not be included among the predictors.



\## 6.3 Primary binary target



Variable:



`y\_true`



Definition:



`1` if `next\_day\_return <= -0.02`.



`0` otherwise.



Unit: binary indicator.



The threshold is inclusive.



The target describes a loss of at least 2% on the next S\&P 500 trading session.



It is not a measure of market volatility.



\## 6.4 VIX closing level



Variable:



`vix\_close\_t`



Definition:



VIX closing level observed on feature date t.



Unit: annualized implied-volatility percentage points.



This is the only required predictor in Model 1.



\## 6.5 VIX daily change



Variable:



`vix\_change\_t`



Formula:



`VIX\_t / VIX\_(previous VIX session) - 1`



Unit: decimal proportional change.



Do not confuse this measure with the difference in VIX index points.



For example, moving from VIX 20 to VIX 22 produces:



`22 / 20 - 1 = 0.10`



This represents a 10% proportional increase, not a two-percentage-point return.



\## 6.6 Relative VIX level



Variable:



`vix\_relative20\_t`



Formula:



`VIX\_t / MA20\_VIX\_t - 1`



where:



`MA20\_VIX\_t`



is the arithmetic mean of the latest 20 valid VIX closing observations, including t.



Unit: dimensionless decimal ratio.



A positive value indicates that the current VIX level is above its trailing 20-session average.



\## 6.7 S\&P 500 realized volatility



Variable:



`sp500\_realized\_vol20\_t`



Definition:



Sample standard deviation of the latest 20 daily S\&P 500 returns, including the return at t.



Use:



`ddof = 1`



Unit: daily decimal-return standard deviation.



This measure is not annualized.



Do not confuse it with the VIX, which represents annualized implied volatility.



\## 6.8 Required feature configurations



\### Model 1 — VIX-only



Required variable:



\- `vix\_close\_t`



\### Model 3 — Expanded



Required variables:



\- `vix\_close\_t`

\- `vix\_change\_t`

\- `vix\_relative20\_t`

\- `sp500\_return\_t`

\- `sp500\_realized\_vol20\_t`



\### S\&P 500-only benchmark



Required variables:



\- `sp500\_return\_t`

\- `sp500\_realized\_vol20\_t`



These are feature configurations, not fixed statistical algorithms.



The full modelling rules are defined in `plan.md`.



\---



\# 7. Missing values and exclusions



\## 7.1 Original missing values



Direct inspection found no explicitly missing values in either original dataset.



However, the absence of missing cells does not guarantee that every recorded value is economically or statistically valid.



\## 7.2 Derived missing values



Feature engineering may create missing values when:



\- A previous observation is unavailable.

\- A rolling window contains insufficient historical observations.

\- A required market date is missing.

\- A valid future outcome is unavailable.



Do not replace such missing values with zero.



Do not backfill using future observations.



\## 7.3 Common modelling sample



The primary analysis must use the common sample required by `plan.md`.



An observation is eligible only if:



\- A valid S\&P 500 next-session outcome is observable.

\- The VIX closing level is available.

\- VIX daily change is available.

\- Relative VIX level is available.

\- S\&P 500 daily return is available.

\- Trailing realized volatility is available.



All required models and benchmarks must be evaluated on the same eligible outcome dates.



Model 1 must not use additional earlier observations in the confirmatory comparison merely because it requires fewer predictors.



\## 7.4 Documentation



After every filter, merge or removal, report:



\- Number of observations before.

\- Number of observations after.

\- Number of observations removed.

\- Reason for removal.

\- Relevant dates, where applicable.



Do not remove observations solely because they represent periods of unusually high market volatility.



Financial crises and extreme returns are relevant to the research question.



\---



\# 8. Data-access and leakage precautions



The research distinguishes between information available at prediction time and information known only afterward.



At prediction date t, an analyst may use:



\- VIX values observed through t.

\- S\&P 500 closing prices through t.

\- Historical indicators derived exclusively from those observations.



The analyst must not use:



\- S\&P 500 returns after t.

\- The target event at t+1.

\- Future VIX values.

\- Future observations in rolling statistics.

\- Information from the test period to select the final predictive model.



\### Important operational limitation



The original S\&P 500 file contains historical closing prices through the end of 2025.



Consequently, an agent with unrestricted access to the full raw file can reconstruct test-period outcomes.



Instructions alone cannot prevent this.



Before autonomous analyst runs, a separate data-access arrangement must be implemented to prevent analysts from accessing information reserved for independent final evaluation.



The original datasets must remain intact in the controlled project archive.



Any restricted analyst inputs must be documented derived copies, not modifications of the original files.



Do not claim that test outcomes were fully hidden unless this has been technically verified.



\---



\# 9. Required initial data audit



Before modelling, each analytical run must independently confirm:



1\. Original row and column counts.

2\. Actual file formats.

3\. Column names and units.

4\. Earliest and latest observation dates.

5\. Duplicate dates.

6\. Explicit missing values.

7\. Invalid or suspicious values.

8\. Date alignment between the two datasets.

9\. Observation counts before and after merging.

10\. First and last eligible modelling dates.

11\. Observation counts in the chronological partitions.

12\. Number of excluded observations and reasons.



All findings must be saved in the run-specific data-integrity report.



If a verified result differs from this document, report the discrepancy rather than silently changing the source data.



\---



\# 10. Data handling and reproducibility



The following rules apply to every agent.



\### Original data



`data/raw/`



Read-only.



Never modified.



\### Derived data



`data/derived/<run\_id>/`



Contains transformed datasets and intermediate analytical files.



\### Scripts



`src/<run\_id>/`



Contains reproducible Python scripts.



\### Results



`results/<run\_id>/`



Contains data-integrity reports, prediction outputs, evaluation results and supporting documentation.



The permitted values of `<run\_id>` are defined in `AGENTS.md`.



Agent A and Agent B must use separate project workspaces.



All generated numerical results must be reproducible from the original inputs and saved code.



No analytical result should be considered verified merely because it was produced by an AI agent.



\---



\# 11. Data limitations



The datasets support a retrospective financial-risk prediction study.



They do not provide:



\- Transaction-level investor data.

\- Actual portfolio holdings.

\- Trading execution prices.

\- Transaction costs.

\- Portfolio-management decisions.

\- Observed trading-strategy profitability.

\- Direct causal evidence linking VIX movements to future stock-market losses.



The VIX reflects information embedded in option prices and is closely related to expectations of future market volatility.



However, elevated expected volatility does not imply that a negative return will necessarily occur.



Financial time series may exhibit:



\- Volatility clustering.

\- Serial dependence.

\- Structural changes.

\- Changing market regimes.

\- Rare extreme events.

\- Non-stationary relationships.



These limitations must be considered when interpreting predictive performance.



Better statistical forecasts do not automatically establish economic or trading usefulness.



\---



\# 12. Source documentation and verification status



\### Original sources



S\&P 500 historical data:



Yahoo Finance / yfinance, ticker `^GSPC`.



VIX historical data:



Cboe historical VIX dataset.



\### Course source



Abhinav Pandey, Individual AI Project Brief, Business Analytics 20595, November 5, 2026.



\### Research protocol



`plan.md`, version 3.0.



\### Verification status



The original files were inspected directly during project preparation.



The observations, date ranges, column structures and missing-value counts reported above refer to the supplied files.



These checks must be independently repeated during the OpenCode data-audit phase.



The financial predictive hypotheses have not yet been tested by the independent analyst agents.



No model-performance result should be described as validated before the agreed evaluation and verification procedures have been completed.

