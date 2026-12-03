# review_readme.md — Review package for human review

**Audit ID:** `C_authorized_20261122_172107` · Prepared 2026-11-22 · Auditor: Agent C
**Authorization:** researcher message of 2026-11-22 (verbatim in `decisions.md` DEC-002).
Gap-fill checks added for this package: DEC-011 (script `scripts/a09_review_gapfill.py`).
**All human-review decisions remain pending.** Nothing here is independent human
verification. Analyst artifacts were not modified; nothing was published.

This readme answers the four clarifications requested for review. It does not
revise prior results silently: every correction is dated and traceable
(DEC-011; `audit_report.md` addendum; `outputs/check_results.csv` rows V32–V35).

---

## 1. The six freeze-chain checks not verified in a05, their status, reason and implications

Of the 257 a05 checks, **251 were verified against expected values** and **6 were
recorded as `recorded_actual`** — i.e., the file's actual SHA-256 was computed
and stored, but a05 had no expected value to compare it against. These six are
the Agent B frozen-prediction files in two locations of the closeout record
(`agent_b_closeout_20261122_091105_245/agent_b_delivery/`):

| # | File (under agent_b_delivery) | Reason no expected value in a05 |
|---|---|---|
| 1 | `frozen/frozen_predictions/primary/predictions_frozen.csv` | a05 compared Agent B's *bundle* manifest (which, frozen before scoring, contains no prediction file) and had no recorded expectation for the closeout copies |
| 2 | `frozen/frozen_predictions/thr_1p5/predictions_frozen.csv` | same |
| 3 | `frozen/frozen_predictions/thr_3p0/predictions_frozen.csv` | same |
| 4 | `evaluation/inputs/primary/predictions_frozen.csv` | same |
| 5 | `evaluation/inputs/thr_1p5/predictions_frozen.csv` | same |
| 6 | `evaluation/inputs/thr_3p0/predictions_frozen.csv` | same |

**Status after the authorized gap-fill (a09, V32):** all six now **pass** —
each computed hash equals the `sha256_frozen` value recorded in the
per-threshold `evaluation_manifest.json`:
primary `805cb696…`, thr_1p5 `d8efa503…`, thr_3p0 `9f6fcc83…`.

**Implication:** the freeze-chain verification is now 257/257 with expected
values. What remains unchanged is the standing limitation: hash equality proves
current content matches recorded content; it does not prove *when* the content
existed (F-05, `non verificabile`, human-review queue item H1).

---

## 2. Coverage behind the "decision-rule flags" statement — full mapping

**Correction (open, DEC-011):** the audit report originally said "all 21
recorded decision-rule flags match". That was a **counting error**: the
population is **63 comparisons** (9 run×threshold datasets × 7 required
comparisons) and **all 63 match**. The statement was wrong in magnitude, not in
direction; no result changed. See the dated addendum in `audit_report.md`.

**Coverage:** every one of the seven comparisons required by plan.md §5 /
AGENTS.md §10 is present in each `confirmatory_tests.csv` and was recomputed:

| Comparison (per dataset) | In confirmatory_tests.csv? | Recomputed by Agent C? |
|---|---|---|
| Model 1 vs fixed baseline | yes | yes |
| Model 1 vs expanding baseline | yes | yes |
| Model 3 vs fixed baseline | yes | yes |
| Model 3 vs expanding baseline | yes | yes |
| S&P-only vs fixed baseline | yes | yes |
| S&P-only vs expanding baseline | yes | yes |
| Model 3 vs algorithm-matched S&P-only | yes | yes |

Datasets: {workflow, agent_a, agent_b} × {−2% primary, −1.5% robustness,
−3% robustness} = 9 → 9 × 7 = **63 comparisons; none missing, none unchecked**.
Per-comparison results (recorded flag, recomputed flag, CI deltas) are saved in
`outputs/a09_comparison_map.csv`; per-dataset summary in
`outputs/a06_summary.json` (`confirmatory_comparison` per dataset).

Recorded ordered outcomes (all reproduced): workflow PASS/PASS/FAIL;
Agent A PASS/PASS/FAIL (−3%: none pass); Agent B Model 3 0/3.

---

## 3. Were bootstrap CI endpoints compared numerically?

**Yes — numerically, not only by flag.** In a06, for every comparison Agent C
compared its recomputed 95% percentile endpoints with the recorded
`ci_lower`/`ci_upper` values, with tolerance |Δ| ≤ 20% of the recomputed CI
width (deliberately loose because a different RNG implementation was expected).

The gap-fill extracted the **actual** deltas (`outputs/a09_summary.json` →
`comparison_map`):

- max |Δ| lower endpoint = **1.3e-18**
- max |Δ| upper endpoint = **1.7e-18**
- max |Δ| relative to CI width ≈ **1.2e-15**

So the recomputed endpoints are **numerically identical** to the recorded ones
to floating-point noise, for all 63 comparisons across all three runs and all
three thresholds (same block length 20, 2,000 resamples, seed 20595). The
earlier caveat that endpoint equality "depends on the RNG stream" was a
precautionary statement and is superseded by this empirical result for the
supplied files. No discrepancy remains to explain; the pass/fail equality was
never the only comparison performed.

Limitation that still applies: the bootstrap quantifies uncertainty *across the
observed test dates conditional on the fitted models* (per plan.md); it is not
full model-estimation uncertainty, and Agent C's recomputation does not
constitute a second, independent evaluation stage — it verifies the recorded
one.

---

## 4. Was per-outcome-date risk-bin membership checked, or only aggregate counts?

**Honest answer: originally aggregate only; now per-date for Agent B; not
possible from the supplied copies for the workflow and Agent A.**

- **Agent B (new, a09/V34):** verified **cell by cell** against the frozen
  per-date assignment files (`evaluation/inputs/*/risk_bin_assignments_frozen.csv`):
  3 thresholds × 1,255 dates × 3 models = **11,295 cells, 0 mismatches** under
  the right-on-ties rule that a06 established for the Agent B evaluator. This
  also independently confirms the closeout's claim of "11295 model risk-bin
  assignments confirmed".
- **Agent A:** the supplied copies contain aggregate tables plus, for tie rows
  only, per-date records (`assignment_differences.csv`, documenting
  right-vs-left differences at cuts). A full per-date membership file does not
  exist in the copies, so per-date verification was **not performed**
  (`non eseguito`, V35). The verification basis remains the aggregate count
  multiset, which matches exactly under the corrected left rule at −2% and
  −1.5%.
- **Workflow:** no per-date assignment file exists in the copies; same basis
  (aggregate multiset match; e.g., −2% all five columns agree up to the
  1-ULP tie artifact).

**Remaining differences explained:** every residual bin-count delta across all
datasets was traced to (a) 1-ULP text serialization at tied cut values (e.g.,
cut written as `0.015984015984015984` vs prediction constant
`0.01598401598401598`), or (b) Agent A's documented engine→corrected tie-rule
change (D-014). Count multisets agree in all 9 datasets; no methodological
discrepancy is known to remain.

**Additional computation that would close V35** (identified, **not executed**):
either the project supplies per-date assignment files for the workflow and
Agent A, or approval is given for Agent C to reconstruct per-date assignments
from the frozen cut points and the evaluator prediction files **without a saved
counterpart to compare against** — the latter would only demonstrate internal
consistency of Agent C's own recomputation and would not verify any saved
artifact. Both fall within the existing read-only authorization *if* a saved
counterpart is provided; the second option needs explicit approval because it
verifies nothing external.

---

## Package contents

- `audit_report.md` (incl. dated addendum), `audit_records.json` (incl.
  `addendum_20261122`), `run_manifest.md`, `decisions.md` (DEC-001–011),
  `human_review_queue.md`, `review_readme.md` (this file)
- `audit_protocol.md` (copy of the approved v1.0 at the workspace root)
- `scripts/` a01–a06, a08, a09, a10 (auditor's own tools)
- `outputs/` all check outputs and execution logs, incl. `a09_comparison_map.csv`

**Excluded as instructed:** raw datasets (`data/raw/*` — never copied into the
audit workspace), serialized analyst models (`.joblib` — hashed by a05, never
copied), credentials (none present), the ZIP itself.

---

## Closeout update — 2026-11-22T23:59+01:00 (DEC-013; see audit_report_v3.md)

Corrections applied after the v2 review, with prior versions preserved:

1. **Aggregate-row count:** the correct figure is **300 unique rows** in
   `a11b_aggregate_compare.csv` (workflow 75, agent_a 150, agent_b 75) — not
   295. The earlier "295" was an Agent C arithmetic miscount; no result changed.
2. **`check_results.csv` regenerated** with `csv.DictWriter` (the v1 file had
   unescaped commas in V01 and V36; V01 parsed with an invalid outcome " 1").
   Now 40 rows (V01–V39 + documented V01b); 40/40 reparse against the header;
   all esiti and stati validated against `audit_ontology.json` permitted
   values (`stato_errore` "null" normalized to the permitted
   "non verificabile"). The v2 records' registry was rebuilt from the
   regenerated CSV in `audit_records_v3.json`.
3. **Semantic bias mappings:** AB-02 now cites V36 (risk-bin reconciliation)
   rather than V06; AB-03 no longer cites V07 — the limitation "no dedicated
   Agent C verification of the model change exists" is stated; AB-01 states no
   Agent C verification of the candidate arithmetic exists; the v3 validation
   prohibits citing V06/V07 as bias support.
4. **Taxonomy chronology:** the unsupported "postdates the workflow run"
   statement is removed from current conclusions; document date 2026-11-14 and
   explicitly unresolved ordering (V31) only.
5. **Auditor-session export (new, V39):** created with the installed OpenCode
   CLI export capability (`opencode-cli.exe` v2.2.5, `session export
   ses_dfd74b728ffdszEjKga6Nj5ShC`); **only this session**, no database copy.
   `transcripts/auditor_session_ses_dfd74b728ffdszEjKga6Nj5ShC.json` —
   2026-11-22T23:06:15+01:00, 1,523,541 bytes, SHA-256
   `cd4b2b315068e3f7bd0b2d420e519031c38177da70e3e5337631f10df43128be`,
   204 records incl. **172 tool-call entries**; model attribution as exposed:
   158 `opencode-go/glm-5.3-flash`, 10 early `opencode/deepseek-v4.1-flash-free`,
   1 `opencode/glm-5.3-flash`. **Completeness basis: as-of-export only**
   (session still open; 207 store rows at check time, 3 created after the
   export instant). Final completeness requires re-export after session end.

The three numbered answers above (sections 1–4 of this readme) remain valid in
substance; where they cite counts, the v3 figures (63 comparisons; 300 rows;
257/257 freeze checks) supersede any earlier figure.
