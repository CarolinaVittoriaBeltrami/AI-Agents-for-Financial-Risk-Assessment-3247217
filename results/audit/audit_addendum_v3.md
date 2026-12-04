# audit_addendum_v3.md — reporting-only correction of S1 (2026-11-28)

**Audit ID:** `S1_supplement_20261127_124513` · **Document version:** v3.0
(supersedes the affected parts of `audit_addendum_v2.md` and
`methodological_comparison_v2.md`; both preserved). Ordered by the
researcher's instruction of 2026-11-28 (DEC-S1-005). **Reporting-only:** no
retraining, no bootstrap rerun, no prediction change, no audit restart.

## What was verified and corrected

A single consolidated table was built from the **63 existing saved comparison
rows** (9 run-threshold datasets × 7 comparisons), reading each run's original
`confirmatory_tests.csv` and `metrics.csv`
(`outputs/b05_saved_comparisons_table.csv`,
`scripts/b05_saved_comparisons_table.py`). Every row was cross-checked against
Agent C's prior recomputation (`a09_comparison_map.csv`): **63/63 verified,
0 conflicts** — the saved sources and the recomputation agree; the errors were
in Agent C's v2.0 narrative (§8/§10), not in any saved source.

**Corrected facts (all from saved sources):**

1. **Saved PASS totals:** workflow **6/7, 5/7, 3/7**; Agent A **4/7, 4/7,
   0/7**; Agent B **1/7, 0/7, 0/7** for −2%, −1.5%, −3%. These counts do not
   replace the pre-specified H1 rule (whose ordered outcomes remain: workflow
   PASS/PASS/FAIL; Agent A PASS/PASS/FAIL; Agent B 0/3 — all verified in the
   original audit).
2. Workflow −1.5%: **S&P-only vs expanding = FAIL** (Δ +0.0011255, CI
   [−0.0001459, +0.0021928]) → 5/7, not 6/7.
3. Workflow −3%: **three comparisons PASS** — Model 1 vs fixed, Model 1 vs
   expanding, S&P-only vs fixed (v2.0's "no comparison passes in any run" was
   wrong for the workflow).
4. Agent A −2% and −1.5%: **S&P-only vs fixed and vs expanding = FAIL**
   (point estimates positive; CIs cross zero) → 4/7 each, not 6/7.
5. Agent B primary test **Model 3 Brier = 0.030499679270367466** (v2.0's
   "0.0299+" was wrong).
6. Agent C's prior recomputation shows **no conflict with any saved source**;
   all discrepancies were transcription errors in the v2.0 narrative.

## Status of affected conclusions

- The pre-specified H1 outcomes are **unchanged** (they were verified from the
  same saved files in the original audit).
- The methodological-comparison statements affected are the test-partition
  pass-pattern descriptions in v2.0 §8/§10; corrected in
  `methodological_comparison_v3.md` §8/§10.
- Agent A's S&P-only control failing its frequency comparisons at −2%/−1.5%
  while Model 3 passes them is a saved-source fact relevant to the §7 fairness
  discussion; it is now stated from the saved table without causal inference.

## Remaining limitations (unchanged)

As recorded in `audit_addendum_v2.md` and the receipts: sklearn reproduction
infeasible (policy-blocked interpreter); B04/B11/B12/B13 non valutabili;
V26/V27/V31/V35 unchanged; C's B09 `Sospetto` pending human review; no causal
attribution; no winner; researcher approval is not independent human numerical
verification.

## Completeness conclusions (unchanged in substance)

A. Technical audit: complete within scope. B. Methodological comparison:
complete in v3.0. C. Taxonomy application: complete for the historical record
(v2 matrix; references corrected for traceability).
