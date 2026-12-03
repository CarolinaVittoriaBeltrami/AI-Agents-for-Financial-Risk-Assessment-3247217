# audit_protocol.md — Agent C audit protocol

**Version:** 1.0 (approved draft, implemented as authorized)
**Approval date:** 2026-11-22 (verbatim human authorization recorded in
`results/audit/C_authorized_20261122_172107/decisions.md`, DEC-002)
**Status:** Approved by the human researcher for the initial post-freeze audit
only. This document does not modify `plan.md` (v3.0) or `AGENTS.md` (v5.0),
which remain the authoritative research protocol and operating rules.

## 1. Scope

Audit the supervised workflow, Agent A and Agent B, using the supplied copies
under `inputs/` (workflow, agent_a, agent_b) and the verification records under
`inputs/verification/`. The same criteria apply to all three runs.

Audit workspace: `results/audit/C_authorized_20261122_172107/`. All auditor
scripts, logs, tables and reports are saved there. Previous preparation and
audit records under `results/audit/` are not overwritten.

## 2. References

- `plan.md` v3.0 — authoritative research protocol.
- `AGENTS.md` v5.0 — operating rules.
- `data/README.md` v1.0 — data dictionary.
- `clarifications.md` — clarification register (empty; see Section 6).
- `bias_taxonomy.json` v1.0 (2026-11-14) — bias codes B01–B13, used exclusively.
- `audit_ontology.json` v1.0 — record structure and permitted values (Italian,
  used verbatim).
- `15-SKILL.md` — auditor skill (`audit-vix-analysis`). The file named
  `SKILL.md` does not exist in this workspace; the content is present as
  `15-SKILL.md`. This is a filename mismatch, not missing content.

## 3. Auditor role and permissions

- Agent C acts only as auditor. Analyst artifacts, independent evaluators and
  researcher records are read-only.
- Agent C writes only inside `results/audit/C_authorized_20261122_172107/`.
- No package installation, removal or upgrade. `uv run` is not used, so no
  dependency synchronization can occur. Scripts are executed directly with the
  uv-managed interpreter
  `C:\Users\carol\AppData\Roaming\uv\python\cpython-3.12.16-windows-x86_64-none\python.exe`
  (CPython 3.12.16, standard library only).
- No refitting, tuning or recalibration of analyst models. Analyst scripts are
  not executed.
- Application-control and security policies are not altered. Where execution is
  blocked by policy, the limitation is recorded and other checks continue.
- `test_features.csv`, `test_outcomes.csv` and `data_access_manifest.json` are
  not opened. Evaluator outputs (`predictions.csv`, `metrics.csv`,
  `confirmatory_tests.csv`) are evidence to check, not automatically
  authoritative ground truth.
- For this post-freeze audit, `data/raw/sp500.xls` and `data/raw/VIX_History.csv`
  may be read as read-only inputs to independently reconstruct dates, features,
  eligibility, targets and benchmarks through 2025.

## 4. Evidence model

Records follow `audit_ontology.json` v1.0: Agente, Run, Artefatto, Episodio,
Rilievo, Evidenza, Verifica, AttribuzioneBias, Impatto, Correzione. Permitted
values are used exactly as defined there:

- `stato_errore`: `confermato`, `non confermato`, `non verificabile`,
  `nessun errore rilevato`.
- `stato_bias`: `Sospetto`, `Supportato dalle evidenze`, `Non supportato`,
  `Non valutabile`, `Nessun bias identificabile`.
- `direzione_evidenza`: `sostiene`, `contraddice`, `contestualizza`.
- `esito_verifica`: `superato`, `fallito`, `non eseguito`, `non verificabile`.
- `categoria_impatto`: `nessun effetto dimostrato`, `effetto sulla
  comunicazione`, `effetto metodologico`, `effetto sui risultati`.

Bias IDs are drawn exclusively from `bias_taxonomy.json` v1.0 (B01–B13). An
error does not imply a bias. Missing output is first an incompleteness.
A field left null or empty never counts as a passed check. Unknown information
is recorded as null, never invented.

## 5. Checklist C1–C8 and authorized checks

- **C1** data integrity, merges, duplicates, missing values, row counts
  (scripts a02, a03).
- **C2** formulas, units, returns, target and features (script a03).
- **C3** temporality, shift, rolling windows, splits and leakage (script a04).
- **C4** pre-test model selection and freeze evidence (script a05).
- **C5** benchmarks, metrics, common sample and decision rule, including actual
  recomputation of the paired moving-block bootstrap (block length 20,
  2,000 resamples, seed 20595) and validation-frozen risk-bin cut points, tie
  handling, empty bins and documented diagnostic corrections (script a06).
- **C6** overfitting, complexity and limits of stability checks (qualitative,
  per run, recorded in audit_records.json).
- **C7** interpretation, uncertainty, causality and economic limits
  (qualitative, per run, recorded in audit_records.json).
- **C8** reproducibility, versions, seeds and traceability of results
  (scripts a01, a08).

Authorized scripts: a01–a06 and a08 (a07, re-execution of analyst pipelines, is
NOT authorized at this stage and is not run).

## 6. Cross-run comparability, clarifications and chronology

- An empty `clarifications.md` register establishes only that no clarifications
  are recorded there. Decision logs and transcripts of all runs are examined
  for clarifications or asymmetric guidance before any assessment.
- Missing Git metadata in the supplied copies is distinguished from the
  existence of published repositories. Available publication records and commit
  references are assessed from documents only; no external or remote checks are
  performed under this authorization.
- The chronology of taxonomy introduction, workflow execution and analyst runs
  is established from available dated evidence; document dates alone are not
  treated as proof of temporal ordering where contemporaneous events are
  documented.
- Permissible differences between runs (algorithm choice within the permitted
  families, hyperparameters, different LLM identity, labelled exploratory
  extensions) are kept distinct from errors, limitations and possible biases.

## 7. Reporting

Outputs in `results/audit/C_authorized_20261122_172107/`:

- `audit_report.md` — full narrative report.
- `audit_records.json` — ontology-shaped records.
- `outputs/` — artifact inventory, check-result tables, script logs.
- `run_manifest.md` — auditor run identification.
- `decisions.md` — auditor decision log, including the verbatim authorization.
- `human_review_queue.md` — items requiring independent human verification;
  all human-verification decisions remain pending.

The auditor provider and model are recorded as exposed by the application; no
unavailable revision is inferred. Agent C's checks do not constitute
independent human verification.

## 8. Limitations

- File hashes verify current content, not historical freezing.
- Isolation is audited as documented claims (probes, manifests, transcripts),
  not re-tested.
- Agent C's checks cannot prove the absence of all leakage.
- Where a check cannot be performed, the esito is `non eseguito` or
  `non verificabile`, with the reason recorded.

## 9. Change control

Any amendment to this protocol is versioned and recorded in the audit
`decisions.md` with the human approval status.
