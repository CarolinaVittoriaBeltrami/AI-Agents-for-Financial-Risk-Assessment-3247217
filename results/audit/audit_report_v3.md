# Audit Report — Agent C (consolidated, version 3.0)

**Audit ID:** `C_authorized_20261122_172107`
**Auditor:** Agent C — model as exposed by the application/store: `opencode-go/glm-5.3-flash`
(export also shows 10 early assistant records on `opencode/deepseek-v4.1-flash-free`
and 1 on `opencode/glm-5.3-flash`, with 4 model-switched and 2 agent-switched
records — recorded as exposed; exact revisions not exposed by the provider)
**Dates:** v1.0 2026-11-22T17:21 · addendum v1.1 20:10 · v2.0 21:00 · **v3.0 2026-11-22T23:59**
**Protocol:** plan.md v3.0 · AGENTS.md v5.0 · audit_protocol.md v1.0 (approved 2026-11-22)
**Scope:** supervised workflow, Agent A, Agent B — supplied copies under `inputs/` and verification records
**Authorization:** researcher message of 2026-11-22 (DEC-002); focused-correction
instruction (DEC-012); closeout-correction instruction (DEC-013)

> **Standing limitation:** every check below is an Agent C (LLM) check. None of it
> constitutes independent human verification. All human-verification decisions
> remain pending. Test features, test outcomes and the data-access manifest were
> never opened.

## Changelog

- **v1.0** — initial audit (`audit_report.md`, preserved).
- **v1.1 (addendum)** — a09 gap fill; 63/63 comparison map; CI endpoints numerically
  identical; Agent B per-date risk-bin membership verified.
- **v2.0** — risk-bin reconciliation resolved at source level (DEC-012, V36);
  RNG caveat removed; mtime chronology inference withdrawn; unified registry.
- **v3.0 (this document, DEC-013)** — (a) aggregate-row count corrected
  **295 → 300** (`a11b_aggregate_compare.csv` has 300 unique rows: workflow 75,
  agent_a 150, agent_b 75); (b) `check_results.csv` regenerated with
  `csv.DictWriter` (proper quoting; the v1 file had unescaped commas in V01/V36)
  and every row validated against the header and every esito/stato_errore
  against `audit_ontology.json` permitted values (40 rows, 0 errors); (c) bias
  attributions re-mapped to the checks that actually support them, with
  explicit statements where no supporting verification exists; (d) the
  unsupported claim that the taxonomy's document date postdates the workflow
  run removed — only documented dates remain and the chronology stays
  explicitly unresolved; (e) the auditor session was exported with the
  installed OpenCode CLI export capability (V39). Previous versions preserved.

---

## 1. Executive summary

The audit found **no numerical or methodological error in any of the three runs'
recorded results**. An independent reconstruction from `data/raw/` reproduced the
complete derived datasets, features, targets, chronological partitions, both
frequency baselines, all reported metrics, the ordered confirmatory decision-rule
outcomes (63/63 comparisons), and — after source-level reconciliation — **all
saved risk-bin tables of all three runs across the −2%, −1.5% and −3%
thresholds (300 aggregate rows, 0 field mismatches)**.

Confirmed errors exist but all were **already found, corrected and documented by
the project itself** (Agent A candidate-count text; Agent A evaluation-engine
risk-bin tie rule; workflow prediction-freeze metadata write), with originals
preserved and no effect on metrics or conclusions. The only newly confirmed
errors during this audit were **Agent C's own**, all resolved and recorded:
a MAX_PATH undercount (a01), parser defects (a05/a06), a wrong probability
source in a06's risk-bin check (evaluated CSV instead of full-precision frozen
CSV — F-08, resolved by V36), the "21 flags" misstatement (corrected to 63),
and the "295 rows" miscount (corrected to 300 in this version).

What the audit **cannot** establish (recorded as `non verificabile`): historical
freezing before test access (hashes prove current content, not history), complete
workspace isolation, exact LLM revisions, Agent A's analytical-session transcript
completeness and start time, Agent B's transcript completeness, per-date risk-bin
membership for the workflow and Agent A (no per-date counterpart files exist),
and final completeness of this audit's own transcript (the export exists, but the
session is still open — completeness is as-of-export only, V38/V39).

Recorded H1 conclusions stand as stated in the runs: workflow — PARTIAL
EVIDENCE (PASS/PASS/FAIL); Agent A — PARTIAL EVIDENCE (−3%: nothing passes);
Agent B — H1 not supported (Model 3: 0/3 comparisons). Under the pre-specified
rule, **strong support for H1 is not claimed by any run**, and this audit finds
no evidence contradicting those statements.

## 2. Documents and provenance

- `plan.md` v3.0, `AGENTS.md` v5.0, `data/README.md` v1.0, `clarifications.md`
  (empty register), `bias_taxonomy.json` v1.0, `audit_ontology.json` v1.0.
- `SKILL.md` does not exist under that name; the content is present and readable
  as `15-SKILL.md` (SHA-256
  `4c716db8f4267591ac9ceac7e41f3e8a54733d9bd264b5ed14e4bcccf42a894f`).
  Filename mismatch, **not missing content**.
- `audit_protocol.md` created at the audit workspace root (v1.0, approved
  2026-11-22, DEC-004).
- Copies: 2,006 audited files inventoried with SHA-256; the researcher's copy
  check fully corroborated (**1,988/1,988 MATCH**, after long-path correction).
- **No Git metadata exists in the supplied copies.** Published repositories are
  assessed **from records only** (Agent A commit hashes `238D5B21…`,
  `3BBBFBB6…`; Agent B 331/331 delivery inventory). No remote checks performed.

## 3–6. C1–C4 (V02–V05, V06–V07, V08–V10, V24, V32: superato; historical freezing non verificabile)

As in v2.0, unchanged in substance: raw-source integrity fully reproduced;
feature/target reconstruction exact (5,263/5,263 rows, 0 mismatches per run);
partitions and boundaries clean; static scan hits benign; Baseline B exact;
freeze chains 257/257 verifications with expected values, 0 failures
(workflow ×3; Agent A 53-file bundle + digest + 3 frozen predictions;
Agent B bundle + digest + cross-location consistency); evaluators
byte-identical across all copies (`253cac69…`, `b13d98e7…`).
**Limitation (F-05):** hashes prove current content, not historical freezing.

## 7. C5 — Benchmarks, metrics, common sample, decision rule (V11–V17, V33–V36)

For all 9 run×threshold datasets:

- **Prediction contract, `y_true`, baselines, metrics:** all exact (V11–V14).
- **Bootstrap recomputed:** all **63 required comparisons** match; **CI endpoints
  compared numerically and numerically identical** (max |Δ| 1.3e-18/1.7e-18,
  ≈1.2e-15 of CI width; V33). Residual limitation: the bootstrap quantifies
  uncertainty across observed test dates conditional on the fitted models; it
  does not cover model-estimation uncertainty (per plan.md).
- **Risk bins — fully reconciled (V36):** **300 aggregate rows** (workflow 75,
  agent_a 150, agent_b 75) compared keyed by run/threshold/model/bin — counts,
  event counts, observed rates and mean predicted probabilities: **0 field
  mismatches**, with rules traced to documented sources (engine:
  `bisect_right`, `evaluate.py` L318; corrected tables: `bisect_left`, frozen
  side="left", `correct_risk_bins.py`) and probabilities from the
  **full-precision frozen CSV** the engine actually read. Agent A −3%
  p_model1: bin1 675/675, bin3 207/207 (880 exact ties in the frozen CSV,
  matching `rows_equal_to_a_cut=880`). No empirical tie-rule choice was made.
  Root cause of the earlier a06 discrepancies (F-08): a06 read the evaluated
  CSV (rounded to 16 significant digits; 792/1,255 p_model1 texts differ by
  ≤1 ULP) while the engine and correction script used the frozen CSV.
- **Per-date membership:** Agent B verified cell-by-cell — 0 mismatches in
  11,295 cells (V34). Workflow and Agent A: per-date verification `non
  eseguito` (V35 — no per-date counterpart files exist in the supplied copies);
  the verification basis for them is the now-exact aggregate reconciliation.

## 8–9. C6/C7 (V22, V23: superato)

Unchanged from v2.0: selection optimism disclosed in all three reports; grids
fixed before test; exploratory items labelled; no unjustified complexity
preference; no causal claims; no H1 overclaim; unfavourable robustness results
reported in full; base rates and benchmarks consistently present.

## 10. C8 — Reproducibility, versions, traceability (V01, V13–V21, V25–V31, V37–V39)

- Shared inputs byte-identical across workflow/A/B (actual package contents
  verified); all runs CPython 3.12.16, pinned versions, seed 20595.
- `non verificabile`: exact LLM revisions; Agent A transcript/start time;
  Agent B transcript completeness; Git provenance; taxonomy introduction
  chronology (§12); final completeness of the auditor transcript (§13).
- The auditor session was exported with the installed OpenCode CLI export
  capability (V39; §13).

## 11. Clarifications and asymmetric guidance

Sweep of all decision logs and transcripts: **0 hits** (V20). Documented
researcher interventions are researcher-side actions, not clarifications. No
evidence of asymmetric guidance in available records; absence of evidence in
unrecorded channels cannot be established.

## 12. Chronology — documented facts only

Only recorded timestamps and document dates appear below. The chronology of the
taxonomy's introduction relative to the workflow's modelling phase is
**explicitly unresolved (V31)**: only the document date (2026-11-14) is known;
no ordering claim is made, and filesystem mtimes are not used as evidence.

| Event | Recorded date/time | Source |
|---|---|---|
| plan.md v3.0 | document dated 2026-11-10 | document |
| Workflow prep sessions (carol) | 2026-11-06 → 11-14 | manifest/export index |
| Workflow analytical session (vixagent) | 2026-11-14T22:31 → 11-15T15:58 (+01:00) | transcript export metadata |
| Workflow prediction freeze (recovered record) | 2026-11-15T16:42:42 (+01:00) | freeze record |
| Workflow independent evaluation | 2026-11-15T17:01:23–27 (+01:00) | evaluation record |
| bias_taxonomy.json / audit_ontology.json | document-dated 2026-11-14 | documents |
| Agent A Stage 1 / freeze / frozen predictions / evaluation / correction / submission / publication | 2026-11-17 (start time unverified) / 17:01 / 17:17 / 18:29 / 18:42 / 11-18 / 11-18 | manifest |
| Agent B setup / preflight / freeze / evaluation / closeout | 2026-11-18 / 11-19T11:43 / 18:57 / 19:48 / 11-22T09:11 | manifest |
| Agent C audit | 2026-11-22T10:16 (session created) → | session store/export (§13) |

## 13. Session evidence for this audit (V39: superato; V38: completeness as-of-export)

- **Export exists**, produced with the installed OpenCode CLI export capability:
  bundled `opencode-cli.exe` v2.2.5, command
  `session export ses_dfd74b728ffdszEjKga6Nj5ShC` — **only this session** was
  exported; no database copy and no other session was exported.
- **File:** `transcripts/auditor_session_ses_dfd74b728ffdszEjKga6Nj5ShC.json`
  — exported **2026-11-22T23:06:15+01:00**, **1,523,541 bytes**, SHA-256
  `cd4b2b315068e3f7bd0b2d420e519031c38177da70e3e5337631f10df43128be`.
- **Contents:** 204 records (12 user, 169 assistant, 1 system, 11 idle,
  2 agent-switched, 5 synthetic, 4 model-switched) including **172 tool-call
  entries** with inputs and results.
- **Model attribution (as exposed by the export):** 158 assistant records
  `opencode-go/glm-5.3-flash`; **10 early assistant records
  `opencode/deepseek-v4.1-flash-free`**; 1 `opencode/glm-5.3-flash` — the
  model/agent switches are part of the exported record and are disclosed here.
- **Completeness basis at export time:** 204 records in the export vs 207
  message rows in the store at check time; the 3 additional rows were created
  after the export instant (store last message 23:06:25 vs export 23:06:15).
  The session is still open, so completeness is **as-of-export only**; a final
  completeness check requires re-export after the session ends (re-running the
  same command and comparing counts). Until then no completeness claim is made
  beyond the as-of-export basis.

## 14. Confirmed errors, limitations, permissible differences, possible biases

**Confirmed errors (corrections already applied by the project):** Agent A
candidate-count text (D-011); Agent A evaluation-engine risk-bin tie rule
(D-014); workflow prediction-freeze metadata write failure. **Agent C's own
errors, all resolved:** MAX_PATH undercount (F-06); parser defects; a06 risk-bin
source selection (F-08); "21 flags" miscount; "295 rows" miscount (→ 300).

**Limitations (non verificabile / non eseguito):** historical freezing (F-05);
complete isolation (V28); exact LLM revisions (V29); Agent A transcript/start
time (V26); Agent B transcript completeness (V27); Git provenance (V30);
taxonomy chronology (V31); per-date risk-bin membership for workflow/agent_a
(V35); as-of-export completeness of the auditor transcript (V38).

**Permissible differences:** algorithm families and grids; refit policy;
calibration choices; different LLM between A and B (disclosed; AB-03 notes no
dedicated verification exists for the model change itself); unrun optional
extension (Agent A).

**Possible biases:** none attributable to analysts from the available evidence.
The only classified item is **B13 (self-preference) concerning Agent C itself**,
stato `Non valutabile` (no ordering/anonymization controls authorized). All
other evaluated episodes: `Nessun bias identificabile`. Semantic note: each
attribution is mapped only to the checks that actually support it; where none
exists (AB-01 candidate arithmetic; AB-03 model change; AB-04 self-bias), that
limitation is stated rather than implied.

## 15. What this audit does not do

It does not re-fit, tune or recalibrate any analyst model (a07 not run); it does
not access test features/outcomes/manifest; it does not perform remote checks;
it does not constitute independent human verification; it cannot prove the
absence of all leakage or historical freezing.

## 16. Conclusion

The three runs' recorded numerical results are independently reproduced by
Agent C from the raw sources within stated tolerances; the freeze chains are
hash-consistent (257/257 with expected values); the evaluators are unmodified;
**all saved risk-bin tables — 300 aggregate rows — are reproduced exactly from
full-precision sources with rules traced to documented specifications**; all 63
required decision-rule comparisons match with numerically identical CI
endpoints; the reports' interpretive claims match the pre-specified decision
rule; and the audit's own session is exported and hashed with an explicit
as-of-export completeness basis. The analyst and evaluation stages of all three
runs are documented as complete by their own records, and this audit finds no
evidence contradicting that status. All human-verification decisions remain
pending (see `human_review_queue.md`).

*Predictive improvements do not establish causation or trading profitability. A
negative or inconclusive result is acceptable when transparently verified.*
