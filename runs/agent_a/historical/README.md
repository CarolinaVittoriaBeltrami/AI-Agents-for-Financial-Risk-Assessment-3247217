# Historical / superseded evidence

Everything in this directory is retained for traceability. **None of it is authoritative.**

## `superseded_diagnostics/`

Risk-bin tables (`risk_bins.csv`) and calibration figures produced by the independent
evaluation engine with `bisect_right` (values equal to a cut point assigned to the higher
bin). The frozen analyst rule is `searchsorted(cuts, p, side="left")` (equal values to the
lower bin). The engine-rule outputs were therefore superseded after review by the corrected
diagnostics in `diagnostics_corrected/` of the repository root.

What differs: only rows whose probability is **exactly** equal to a frozen cut point. In the
primary case, Model 1 has 264 such rows (Model 3 has none, so its engine-rule and corrected
tables are identical); at −1.5% Model 1 has 163 and the S&P-only control 1; at −3% Model 1
has 880 and the S&P-only control 32. Tied rows move to the lower bin — adjacent, or further
down when adjacent frozen cut points coincide (at −3% Model 1 c1 and c2 are identical, so 675
rows move from bin 3 to bin 1) — and are therefore redistributed across bins (e.g. primary
Model 1: 138 / 120 / 6 across bins 1, 3, 4); they do **not** all fall into bin 1. The −3%
corrected Model 1 bin 2 is empty as a result.

What does not differ: predictions, metrics, confirmatory tests, alert performance and the H1
decision — none of those depend on the bin assignment. The 44 evaluation outputs including
these files are hash-verified against `evaluation/evaluation_completed.json`.

## Italian summaries

`reports/historical/valutazione_indipendente.md` is the first Italian summary. It is kept
verbatim. Its alert-performance row was corrected before publication (the original draft
contained values not traceable to a saved output), and it describes the engine-rule
diagnostics. `reports/valutazione_indipendente_v2.md` documents the corrected rule, but one
sentence in it says Model 1's corrected bin 1 "absorbs the 264 tied rows"; that sentence is
imprecise and is superseded by `final_report.md` §7, which reports the actual redistribution.
