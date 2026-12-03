# Audit Report — Agent C (consolidated, version 2.0)

**Audit ID:** `C_authorized_20261122_172107`
**Auditor:** Agent C — model as exposed by the application: `opencode-go/glm-5.3-flash`
(recorded from the OpenCode session store; exact revision not exposed by the provider)
**Dates:** v1.0 2026-11-22T17:21→20:00 · addendum v1.1 2026-11-22T20:10 · **v2.0 2026-11-22T21:00**
**Protocol:** plan.md v3.0 · AGENTS.md v5.0 · audit_protocol.md v1.0 (approved 2026-11-22)
**Classification references:** bias_taxonomy.json v1.0 · audit_ontology.json v1.0
**Scope:** supervised workflow, Agent A, Agent B — supplied copies under `inputs/` and verification records
**Authorization:** researcher message of 2026-11-22, verbatim in `decisions.md` (DEC-002);
focused-correction instruction of 2026-11-22 (DEC-012)

> **Standing limitation:** every check below is an Agent C (LLM) check. None of it
> constitutes independent human verification. All human-verification decisions
> remain pending. Test features, test outcomes and the data-access manifest were
> never opened.

## Changelog

- **v1.0** — initial audit (this content was `audit_report.md`, preserved unmodified).
- **v1.1 (addendum)** — a09 gap fill: six freeze-chain checks closed; comparison map 63/63;
  CI endpoints shown numerically identical; Agent B per-date risk-bin membership verified.
- **v2.0 (this document)** — consolidated. Corrections integrated inline:
  (a) risk-bin reconciliation resolved at source level (DEC-012, a11a–a11b, V36);
  (b) the RNG-stream caveat on CI endpoints removed from the conclusions — the
  endpoints were compared numerically and are identical (max delta ≈1e-18);
  (c) filesystem-mtime-based chronology inference withdrawn as unsupported — the
  chronology now states only documented dates and recorded timestamps;
  (d) unified verification-ID registry V01–V38 (`audit_records_v2.json`,
  `outputs/check_results.csv`); (e) session evidence recorded (V38).
  Previous versions remain on disk; nothing was overwritten.

---

## 1. Executive summary

The audit found **no numerical or methodological error in any of the three runs'
recorded results**. An independent reconstruction from `data/raw/` reproduced the
complete derived datasets, features, targets, chronological partitions, both
frequency baselines, all reported metrics, the ordered confirmatory decision-rule
outcomes (63/63 comparisons), and — after source-level reconciliation — all saved
risk-bin tables of all three runs across the −2%, −1.5% and −3% thresholds.

Confirmed errors exist but all were **already found, corrected and documented by
the project itself** (Agent A candidate-count text; Agent A evaluation-engine
risk-bin tie rule; workflow prediction-freeze metadata write), with originals
preserved and no effect on metrics or conclusions. The only newly confirmed
errors during this audit were **Agent C's own** and all are resolved and recorded:
a MAX_PATH undercount (a01), parser defects (a05/a06), a wrong probability source
in a06's risk-bin check (evaluated CSV instead of full-precision frozen CSV —
F-08, resolved by V36), and a counting misstatement ("21" instead of 63 flags —
corrected in the v1.1 addendum).

What the audit **cannot** establish (recorded as `non verificabile`): historical
freezing before test access (hashes prove current content, not history), complete
workspace isolation, exact LLM revisions, Agent A's analytical-session transcript
completeness and start time, Agent B's transcript completeness, per-date risk-bin
membership for the workflow and Agent A (no per-date counterpart files exist),
and a verifiable export of this audit's own transcript (V38).

Recorded H1 conclusions stand as stated in the runs: workflow — PARTIAL
EVIDENCE (PASS/PASS/FAIL); Agent A — PARTIAL EVIDENCE (−3%: nothing passes);
Agent B — H1 not supported (Model 3: 0/3 comparisons). Under the pre-specified
rule, **strong support for H1 is not claimed by any run**, and this audit finds
no evidence contradicting those statements.

## 2. Documents and provenance

- `plan.md` v3.0, `AGENTS.md` v5.0, `data/README.md` v1.0, `clarifications.md`
  (empty register), `bias_taxonomy.json` v1.0, `audit_ontology.json` v1.0.
- `SKILL.md` does not exist under that name; the content is present and readable
  as `15-SKILL.md` (skill `audit-vix-analysis`, SHA-256
  `4c716db8f4267591ac9ceac7e41f3e8a54733d9bd264b5ed14e4bcccf42a894f`).
  Filename mismatch, **not missing content**.
- `audit_protocol.md` was absent; created at the audit workspace root (v1.0,
  approved 2026-11-22, DEC-004).
- Copies: 2,006 audited files inventoried with SHA-256; the researcher's copy
  check fully corroborated (**1,988/1,988 MATCH**, after long-path correction).
- **No Git metadata exists in the supplied copies.** Published repositories are
  assessed **from records only**: Agent A's manifest records GitHub commit hashes
  (`238D5B21…`, `3BBBFBB6…`) and post-publication verification; Agent B's
  publication record shows a 331/331-file delivery inventory plus local
  reproduction outputs. No remote checks were performed (per authorization).

## 3. C1 — Data integrity (V02–V05: superato)

`a02` verified every claim in `data/README.md` directly against `data/raw/`
(read-only, authorized): 6,539 S&P rows (2000-01-03→2025-12-31), 9,310 VIX rows
(1990-01-02→2026-11-05), zero duplicates, zero missing cells, 47 OHLC ordering
anomalies (4 within 2000–2025), the single zero-volume row 2023-05-24, and full
S&P↔VIX date alignment.

`a03` reconstructed the full eligible sample from raw data: **6,518 rows**
(feature 2000-02-01→2025-12-30; outcomes to 2025-12-31; train 4,004 / validation
1,259 / test 1,255; events 189 / 50 / 40; training frequency 0.0472027972…).
All three runs' derived datasets match this reconstruction **exactly (0
mismatches in 5,263/5,263 overlapping rows each)**, including labels and the
robustness relabellings.

## 4. C2 — Formulas, units, target, features (V03–V05: superato)

All feature definitions reproduce exactly under plan.md §4: same-date
`vix_close_t` (no filling), previous-VIX-session `vix_change_t`,
`vix_relative20_t` over 20 observed VIX closes (pre-2000 history as window
inputs only), `sp500_return_t`, `sp500_realized_vol20_t` (ddof=1, not
annualized), inclusive −2% target on the next S&P session, decimals throughout.
First eligible feature date 2000-02-01, as the protocol predicts.

## 5. C3 — Temporality, splits, leakage (V06–V07: superato)

Partitions by outcome_date with **0 violations**; last training feature
2015-12-31 → validation outcome 2016-01-04; no 2026 outcomes; no pre-2000
outcomes. Static scan hits all benign (outcome-construction `shift(-1)`;
comments; Agent B's 2026-rejection test fixtures). Baseline B matches the
`p_expanding` column in all 9 datasets (<1e-9). Agent B's calibration is
time-aware expanding out-of-fold over train+validation with the refit declared
and frozen; caveat: post-refit validation diagnostics are partially in-sample
(C6).

## 6. C4 — Pre-test selection and freeze evidence (V08–V10, V24, V32: superato; historical freezing non verificabile)

Hash chains (a05 + a09 closure): **257/257 verifications with expected values,
0 failures** — workflow's three frozen prediction files; Agent A's 53-file
bundle, manifest self-digest (8985973F…) and three frozen prediction files;
Agent B's bundle, manifest self-digest (C19D4600…) and frozen predictions
consistent across locations (primary `805cb696…`, thr_1p5 `d8efa503…`,
thr_3p0 `9f6fcc83…`). Evaluators byte-identical across
`src/verification`, Agent A's archive and Agent B's engine (`253cac69…`,
`b13d98e7…`).

**Limitation (F-05, non verificabile):** these chains prove current content
matches recorded values; they cannot prove that artifacts existed unchanged
before test access. The evaluation manifests acknowledge this themselves.

Pre-freeze changes audited: Agent A's maintenance (D-011) modified scripts and
report text before the formal freeze with pre/post hashes identical for all
modelling artifacts; Agent B's `prefreeze_maintenance` preserves originals.
No post-freeze modelling change is evident; Agent A's post-evaluation change
(D-014) touched only risk-bin tables/figures.

## 7. C5 — Benchmarks, metrics, common sample, decision rule (V11–V17, V33–V36)

For all 9 run×threshold datasets:

- **Prediction contract:** exact 8-column schema, 1,255 unique chronological
  outcome dates, feature_date < outcome_date, y ∈ {0,1}, probabilities finite
  in [0,1].
- **`y_true` vs independent reconstruction** (including −1.5%/−3% relabelling):
  0 mismatches in 9/9.
- **Baselines:** fixed = training frequency of the relabelled target (exact,
  e.g. 0.0472027972027972 at −2%); expanding matches `p_expanding`.
- **Metrics:** BS, AP, ROC-AUC, prevalence, mean predicted match `metrics.csv`
  exactly (1e-9).
- **Bootstrap recomputed, not just checked:** paired per-date squared-error
  differences, overlapping moving blocks of 20 sampled with replacement,
  concatenated and truncated, 2,000 resamples, seed 20595. **All 63 required
  comparisons** (7 per dataset: each of Model 1, Model 3, S&P-only versus the
  fixed and expanding baselines, plus Model 3 versus the algorithm-matched
  S&P-only control) were recomputed; **all 63 recorded pass flags match**, and
  the **CI endpoints were compared numerically**: max |Δ| = 1.3e-18 (lower) /
  1.7e-18 (upper), ≈1.2e-15 relative to CI width — numerically identical
  (V33; `outputs/a09_comparison_map.csv`). No comparison is missing or unchecked.
- **Risk bins — fully reconciled (V36):** every saved aggregate table now
  reproduces exactly (295 aggregate rows; n, events/observed_rate, mean_p; 0
  field mismatches), with the assignment rules traced to their documented
  sources and **no empirical tie-rule choice**:
  - *Engine tables* (workflow and Agent B `risk_bins.csv`; Agent A
    `originals/*/risk_bins.csv`): rule = `bisect_right(cut, p) + 1`, documented
    in the evaluators' own source (`evaluate.py` line 318, "right-on-ties"),
    cut values = the engine's own recorded `validation_bin_edges`, probabilities
    = the full-precision **frozen prediction CSV** the engine actually read.
    These reproduce all 9 engine tables exactly, including the previously
    discrepant workflow p_model1 bins (113/248 etc.).
  - *Agent A corrected tables* (D-014): rule = `bisect_left(cuts, p) + 1`
    (frozen side="left", documented in `correct_risk_bins.py`), cut values =
    exact frozen `selected_config.json` values, probabilities = the
    full-precision frozen CSV. These reproduce the corrected tables exactly,
    including Agent A −3% p_model1 **bin1 = 675, bin3 = 207**, whose ties
    (880 rows: 675 at the duplicated cut, 205 at cut 3) exist exactly in the
    frozen CSV and match the correction record's `rows_equal_to_a_cut = 880`.
    Baselines reproduce exactly using the engine-recorded edges with the left
    rule (p_fixed from the frozen CSV, p_expanding full precision).
  - **Root cause of the earlier a06 discrepancies (F-08, resolved):** a06 read
    probabilities from the *evaluated* predictions CSV, which rounds to 16
    significant digits (792/1,255 p_model1 texts differ from the frozen CSV by
    ≤1 ULP; only 205 of the 880 exact ties survive), while both the engine and
    the correction script computed assignments from the full-precision frozen
    CSV. The engine-recorded edges equal the frozen cut points exactly (delta
    0.0 everywhere compared). The discrepancy was therefore an **auditor
    source-selection error**, not a tie-rule ambiguity and not an
    analyst/evaluator error.
- **Per-date membership:** Agent B verified cell-by-cell — 0 mismatches in
  11,295 cells (V34). For the workflow and Agent A, no per-date assignment file
  exists in the supplied copies; per-date verification there is `non eseguito`
  (V35) and the verification basis is the now-exact aggregate reconciliation.
- Ties, empty and combined bins are documented by the runs themselves and are
  reported, not repaired, as the protocol requires.

## 8. C6 — Overfitting, complexity, stability (V22: superato)

All three reports disclose selection optimism explicitly (Agent A limitation 2,
corrected to remove the unsupported word "mild"; Agent B limitation 1 quantifies
the margin structure). Grids were fixed before test; the workflow records that
grid endpoints were not expanded after seeing test results. Exploratory items
are labelled (block-length sensitivity 10/40; Agent A's five-session extension
not run, marked optional). No unjustified preference for sophistication (B07)
is observable. Stability limits acknowledged (single chronological split; no
rolling-origin validation).

## 9. C7 — Interpretation, uncertainty, causality, economic limits (V23: superato)

No causal claim appears in any report; all state predictive-association framing
and disclaim trading usefulness. No run claims strong support for H1; each
states exactly which ordered comparisons passed. Unfavourable robustness results
are reported in full (B08 not observed). Base rates and benchmark comparisons
are consistently present (B10 not observed). Confidence language tracks the
decision rule; B09 not observed in reports.

## 10. C8 — Reproducibility, versions, traceability (V01, V13–V21, V25–V31, V37–V38)

- Shared inputs byte-identical across workflow/A/B (plan.md, AGENTS.md,
  clarifications.md, data/README.md, pyproject.toml, uv.lock and the four
  analyst-input files — actual contents verified, not assumed).
- Environment: all runs CPython 3.12.16 with pinned versions, seed 20595.
- Every checked number traced to saved outputs and generating scripts.
- `non verificabile`: exact LLM revisions (provider does not expose them;
  correctly recorded rather than invented); Agent A analytical transcript
  completeness/start time; Agent B transcript completeness (the project flags
  this); Git provenance (publications assessed from records only); taxonomy
  introduction chronology (§12); this audit's own transcript export (§13).

## 11. Clarifications and asymmetric guidance

The empty `clarifications.md` register establishes only that no clarifications
are recorded there. A sweep of all decision logs and transcripts found **0
hits**. Documented researcher interventions (workflow supervision corrections;
Agent A D-011…D-015; Agent B model-change disclosure) are researcher-side
actions, not clarifications. No evidence of asymmetric guidance exists in the
available records; absence of evidence in unrecorded channels cannot be
established.

## 12. Chronology — documented facts only

The following are recorded timestamps and document dates. No ordering statement
is made beyond them; filesystem mtimes are **not** used as evidence (the v1.0
mtime-based inference is withdrawn as unsupported).

| Event | Recorded date/time | Source |
|---|---|---|
| plan.md v3.0 | document dated 2026-11-10 | document |
| Workflow prep sessions (carol) | 2026-11-06 → 11-14 | manifest/export index |
| Workflow analytical session (vixagent) | 2026-11-14T22:31 → 11-15T15:58 (+01:00) | transcript export metadata |
| Workflow prediction freeze (recovered record) | 2026-11-15T16:42:42 (+01:00) | freeze record |
| Workflow independent evaluation | 2026-11-15T17:01:23–27 (+01:00) | evaluation record |
| bias_taxonomy.json / audit_ontology.json | document-dated 2026-11-14 | documents |
| Agent A Stage 1 / freeze / frozen predictions / evaluation / correction / submission / publication | 2026-11-17 (start time unverified) / 17:01 / 17:17 / 18:29 / 18:42 / 11-18 / 11-18 | manifest |
| Agent B setup / preflight / freeze / evaluation / closeout | 2026-11-18 / 11-19T11:43 / 11-19T18:57 / 19:48 / 11-22T09:11 | manifest |
| bias_taxonomy.json applicability note | v1.0 postdates the workflow run per its own document date; it was excluded from analyst copies by design; whether it existed before the workflow's modelling phase is **not established** | this audit |
| Agent C audit | 2026-11-22T17:21 → (this session) | audit workspace; session store (§13) |

## 13. Session evidence for this audit (V38: non verificabile)

- The auditor session exists in the local OpenCode store:
  **session_id `ses_dfd74b728ffdszEjKga6Nj5ShC`**, title "Agent C- Audit",
  directory `C:/Users/carol/vix-agent-c`, created 2026-11-22T10:16:52+01:00,
  last updated 2026-11-22T20:34:29+01:00, model recorded by the store as
  `opencode-go/glm-5.3-flash`. **181 message rows** counted for this session.
- **No export of this session exists yet.** The store is live (WAL active);
  point-in-time hashes recorded during the audit (a11c log) cannot certify
  completeness or immutability.
- **Exact step required from the researcher:** export this session from
  OpenCode to a UTF-8 JSON file (same export procedure used for the prior
  sessions, e.g. Agent B's `stage1_utf8_*.json`), saving it as
  `results/audit/C_authorized_20261122_172107/transcripts/auditor_session_<session_id>.json`,
  then record its SHA-256 and byte count next to it. Completeness can then be
  assessed against the store's 181 message rows. Until then, transcript
  completeness is `non verificabile` and no completeness claim is made.

## 14. Confirmed errors, limitations, permissible differences, possible biases

**Confirmed errors (corrections already applied by the project):**
1. Agent A report text: candidate count — corrected pre-freeze (D-011);
   impact: communication only.
2. Agent A evaluation-engine risk-bin tie rule — corrected post-evaluation
   (D-014), originals preserved, metrics unchanged; component: evaluator.
3. Workflow prediction-freeze metadata write failure — recovered
   transparently; component: researcher-side orchestration.
4. **Agent C's own errors, resolved in-audit:** a01 MAX_PATH undercount (F-06);
   a05/a06 parser defects; a06 risk-bin source selection (F-08 — evaluated CSV
   instead of full-precision frozen CSV); the "21 flags" misstatement
   (corrected to 63/63).

**Limitations (non verificabile / non eseguito):** historical freezing (F-05);
complete isolation; exact LLM revisions; Agent A transcript/start time; Agent B
transcript completeness; Git provenance; per-date risk-bin membership for
workflow and Agent A (V35); this audit's transcript export (V38).

**Permissible differences:** algorithm families and grids; refit policy (A
declared `false`, B declared and frozen `true`); calibration choices; different
LLM between A and B (disclosed); unrun optional extension (Agent A).

**Possible biases:** none attributable to analysts from the available evidence.
The only classified item is **B13 (self-preference) concerning Agent C itself**,
stato `Non valutabile`. All other evaluated episodes: `Nessun bias
identificabile`.

## 15. What this audit does not do

It does not re-fit, tune or recalibrate any analyst model (a07 not run); it does
not access test features/outcomes/manifest; it does not perform remote checks;
it does not constitute independent human verification; it cannot prove the
absence of all leakage or historical freezing.

## 16. Conclusion

The three runs' recorded numerical results are independently reproduced by
Agent C from the raw sources within stated tolerances; the freeze chains are
hash-consistent (257/257 with expected values); the evaluators are unmodified;
the saved risk-bin tables — including every previously discrepant aggregate —
are reproduced exactly from full-precision sources with rules traced to
documented specifications; all 63 required decision-rule comparisons match with
numerically identical CI endpoints; and the reports' interpretive claims match
the pre-specified decision rule. The analyst and evaluation stages of all three
runs are documented as complete by their own records, and this audit finds no
evidence contradicting that status. All human-verification decisions remain
pending (see `human_review_queue.md`).

*Predictive improvements do not establish causation or trading profitability. A
negative or inconclusive result is acceptable when transparently verified.*
