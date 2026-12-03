# Human Review Queue — Agent C audit C_authorized_20261122_172107

Items below require **independent human verification**. Agent C's checks do not
substitute for it. All human-verification decisions remain pending.

## High priority

| # | Item | Why | Where |
|---|---|---|---|
| H1 | Historical freezing before test access | Hash chains are consistent but cannot prove history. Decide whether the documented chain (manifests, transcripts, freeze records) is accepted as sufficient, or whether additional evidence (e.g., repository commit timestamps, external audit) is required. | a05 outputs; run manifests; F-05 (non verificabile) |
| H2 | Workspace isolation completeness | Probes tested specific paths/channels only, for each run. Decide whether the documented isolation claims satisfy the protocol or require a new isolation test under current conditions. | manifests' isolation sections; F-04; V28 |
| H3 | Agent A analytical transcript | Partially recovered (11+50 messages); start time unverified; AGENTS.md 6.4 compliance not claimed. Decide whether this satisfies the model-call logging rule or requires a documented exception. | Agent A manifest "Final status"; V26 |

## Medium priority

| # | Item | Why | Where |
|---|---|---|---|
| M1 | Agent B transcript completeness | The project itself marks completeness "NOT YET VERIFIED" in the manifest; the Stage-1 transcript exists with a recorded hash. | Agent B manifest; V27 |
| M2 | A/B LLM asymmetry | Agent A (glm-5.3-flash-free) vs Agent B (deepseek-v4.1-flash-free). Decide how to weight this in the final A/B comparison narrative. | Agent B manifest; E-05 |
| M3 | Taxonomy chronology | bias_taxonomy.json v1.0 dated 2026-11-14, i.e., during the workflow window. Confirm the introduction timeline and how to present bias classification in the final write-up. | audit_report §12; V31 |
| M4 | Publication records | Agent A/B publications assessed from records only (commit hashes; 331/331 delivery inventory). If desired, a human remote check of the private repositories would close this gap — outside Agent C's authorization. | audit_report §2; V24 |
| M5 | Baseline B expanding rule | Agent C's recomputation matches, but the rule's definition ("beginning with the historical training observations") is interpreted as "all common-sample outcomes with outcome_date ≤ t". Confirm this interpretation matches the researcher's intent. | plan.md §5; a06 outputs |

## Low priority / acknowledgements

| # | Item | Why | Where |
|---|---|---|---|
| L1 | 1-ULP risk-bin serialization | Residual bin-count deltas at tied cut values are text-serialization artifacts; confirmed benign. Acknowledge in the final report if desired. | a06 outputs; E-09 |
| L2 | RNG-stream CI equality | Bootstrap recomputation matches decision flags, not exact endpoints (different RNG). Acknowledge as a known verification property. | a06 outputs |
| L3 | Agent C self-bias (B13) | Auditor shares the GLM LLM family with workflow/Agent A; B13 recorded `Non valutabile`. If ordering/anonymization controls are wanted, a separate authorization is needed. | AB-04 |
| L4 | Statsmodels import incident (Agent A) and CodeIntegrity blocks | Self-recovered; cause unexplained; policy untouched. Decide whether further investigation is warranted. | E-06 |
| L5 | a07 (re-execution of analyst pipelines) | Not authorized in this phase. If approved later, it would strengthen C8 reproducibility evidence. | DEC-002 point 4 |

## Audit errors recorded by Agent C (for completeness)

- a01 initial pass silently skipped 13 files with >260-char paths; corrected and
  re-run (F-06, DEC-006).
- a05/a06 parser defects corrected in-session (DEC-007, DEC-008).
- Apparent evaluator hash difference resolved — all evaluator copies
  byte-identical (DEC-009).

---

## Update — 2026-11-22T21:00+01:00 (after focused correction, DEC-012)

**Resolved since the first package (decisions now documented, not pending):**

| Item | Status |
|---|---|
| L2 — RNG-stream CI equality | **Resolved.** Endpoints were compared numerically; max |Δ| ≈ 1e-18 (≈1.2e-15 of CI width) — numerically identical. No RNG caveat remains in the conclusions. |
| Risk-bin reconciliation (audit_report §7 / E-09) | **Resolved.** Root cause identified and traced: a06 used the evaluated CSV (rounded to 16 significant digits) while the evaluator and the correction script use the full-precision frozen CSV. All saved aggregate tables reproduce exactly (295 rows, 0 field mismatches, V36), including agent_a −3% p_model1 bin1=675 / bin3=207 (880 exact ties present in the frozen CSV, matching `rows_equal_to_a_cut=880`). Rules traced to `evaluate.py` L318 (bisect_right, engine) and `correct_risk_bins.py` (bisect_left, frozen side="left") — no tie rule chosen empirically. Agent C's own error recorded as F-08. |
| "21 flags" misstatement | **Resolved** (openly corrected to 63/63 in v1.1 addendum; consolidated in v2.0). |
| Chronology statements | **Corrected.** The v2.0 report withdraws the filesystem-mtime-based inference as unsupported; only document dates and recorded timestamps remain, with the taxonomy-introduction question explicitly left **not established**. |
| Agent C model identity | **Corrected.** Recorded as exposed by the session store: `opencode-go/glm-5.3-flash`. |

**Still pending human verification (unchanged):** H1, H2, H3, M1–M5, L1, L3–L5.

**New/updated pending items:**

| # | Item | Why | Where |
|---|---|---|---|
| H4 | Export of the auditor session | Session `ses_dfd74b728ffdszEjKga6Nj5ShC` ("Agent C- Audit") exists in the local store (181 message rows; created 2026-11-22T10:16:52+01:00), but **no export exists**. **Exact step:** from OpenCode, export this session to a UTF-8 JSON file (the same export procedure used for the prior sessions, e.g. `stage1_utf8_*.json`), save it as `results/audit/C_authorized_20261122_172107/transcripts/auditor_session_ses_dfd74b728ffdszEjKga6Nj5ShC.json`, then record its SHA-256 and byte count. Completeness can then be assessed against the 181 stored message rows. Until then: `non verificabile` (V38). | audit_report_v2 §13; a11c logs |
| M6 | Acceptance of the risk-bin reconciliation | The reconciliation is now exact and rule-traced; human review should confirm acceptance of (a) the source-level root cause and (b) that per-date verification for workflow/agent_a remains open (V35) because no per-date counterpart files exist in the supplied copies. | a11b outputs; V35/V36 |

Resolved checks vs remaining limits, in one line: **all saved aggregates of all
three runs are now reproduced exactly; what remains open is historical freezing
(H1), complete isolation (H2), Agent A transcript/start time (H3), Agent B
transcript completeness (M1), the A/B LLM asymmetry weighting (M2), taxonomy
introduction chronology (M3), remote publication checks (M4), the Baseline-B
interpretation (M5), a07 re-execution (L5), auditor self-bias controls (L3),
per-date risk-bin membership for workflow/agent_a (V35) and final
completeness of the auditor transcript (V38, as-of-export only).**

---

## Update 2 — 2026-11-22T23:59+01:00 (closeout corrections, DEC-013)

**Resolved:**

| Item | Status |
|---|---|
| H4 — auditor-session export | **Export created** with the installed OpenCode CLI (`opencode-cli.exe` v2.2.5, `session export ses_dfd74b728ffdszEjKga6Nj5ShC`; only this session, no database copy). File, time, bytes, hash recorded in `audit_report_v3.md` §13 and `audit_records_v3.json`. **Remaining limit:** completeness is **as-of-export only** (session still open; 204 export records vs 207 store rows, 3 created after the export instant). After the session ends, re-run the same export command and compare counts for a final completeness decision (V38). |
| CSV quoting / parse validity | **Resolved.** `check_results.csv` regenerated with `csv.DictWriter` (40 rows); 40/40 rows parse against the header; all esiti and stati validated against `audit_ontology.json` permitted values; the invalid " 1" outcome no longer exists anywhere. |
| 295 vs 300 aggregate rows | **Resolved.** Correct count is **300** (75/150/75); v3 report and records updated; v2 preserved. |
| Semantic bias mappings | **Resolved.** AB-02 → V36; AB-03 no longer cites V07 (limitation stated — no dedicated verification of the model change exists); AB-01 states no Agent C verification of the candidate arithmetic exists; validation now prohibits citing V06/V07 as bias support. |
| Taxonomy chronology claim | **Resolved.** The unsupported "postdates the workflow run" statement removed; document date 2026-11-14 and explicitly unresolved ordering (V31) only. |

**New disclosure:** the export shows **10 early assistant records of this audit
session ran on `opencode/deepseek-v4.1-flash-free`** before model/agent switches
to `glm-5.3-flash` (4 model-switched, 2 agent-switched records). Recorded as
exposed; the human reviewer may wish to weigh this in assessing the audit
itself (added to pending considerations below).

**Still pending human verification:** H1, H2, H3, M1–M5, L1, L3–L5, V35 (per-date
membership for workflow/agent_a), V38 (final transcript completeness after
session end), plus the new consideration: whether the early-session model
attribution affects the weight given to this audit's qualitative assessments.
