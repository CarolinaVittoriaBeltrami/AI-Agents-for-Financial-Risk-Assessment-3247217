# Run Manifest — Agent A

## Identificazione

Project: AI Agents for Financial Risk Assessment
Run ID: agent_a
Agent role: Independent autonomous analyst
Execution mode: AUTONOMOUS RUN — Stage 1 (development and validation) COMPLETED 2026-11-17
Research protocol: plan.md v3.0
Operating instructions: AGENTS.md v5.0
Preparation record date: 2026-11-17
Analytical run status: STAGE 1 COMPLETE (development and validation); researcher-requested
pre-freeze maintenance applied 2026-11-17; formal model freeze NOT YET PERFORMED
Analytical start date/time: NOT VERIFIED — the analytical session transcript is not
available to the maintenance session; the exact start time remains unverified and was
NOT reconstructed from file modification times

Maintained by the human researcher.

## Account e cartella

Execution identity verified during OpenCode preflight:
beltramicv\vixagent_a

Workspace:
C:\Users\vixagent_a\vix-agent-a

Windows account type:
Standard user, as configured by the researcher.

## Modello linguistico

Platform: OpenCode Desktop
Desktop version: NOT YET VERIFIED
Selected model reported by the researcher: GLM-5.3
Confirmed UI model name (researcher confirmation, 2026-11-17): GLM-5.3-Flash Free
Confirmed UI provider (researcher confirmation, 2026-11-17): OpenCode
Exact model identifier and provider: CONFIRMED 2026-11-17 — provider `opencode`,
model identifier `glm-5.3-flash-free` (as exposed by the OpenCode harness)
Exact model revision: UNAVAILABLE — not exposed by the provider

Do not infer the exact model identifier, provider or revision
from the abbreviated display name.

Technical preflight session: already performed.
Analytical session: performed (Stage 1, 2026-11-17).
Analytical transcript location: NOT AVAILABLE to the maintenance session — remains
unverified; no transcript path was provided and none was reconstructed.
Complete transcript capture: NOT YET VERIFIED

## Ambiente Python

Environment manager: uv
uv version observed: 0.13.7
Python version observed: 3.12.16

Interpreter:
C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe

Environment created using:
uv sync --locked --python 3.12.16

Dependency files copied from the researcher-controlled workflow:
- pyproject.toml
- uv.lock

Observed installed versions:
- numpy: 2.5.4
- pandas: 3.1.1
- matplotlib: 3.11.2
- scikit-learn: 1.9.1
- statsmodels: 0.15.0

Combined import check:
numpy, pandas, matplotlib, sklearn, statsmodels.api, scipy, joblib

Final import result:
IMPORT OK, confirmed by the researcher on 2026-11-17.

Required analytical random seed: 20595
Actual use of the seed: VERIFIED — seed 20595 is recorded in src/agent_a/model_lib.py,
all selected_config.json files and decisions.md D-005 (available evidence).

## Incidente durante la preparazione

The initial combined import failed while loading:
statsmodels.tsa.exponential_smoothing._ets_smooth

Windows CodeIntegrity event 3077 recorded a block involving:
_ets_smooth.cp312-win_amd64.pyd

Event timestamp displayed:
2026-11-17 13:22:51

A subsequent statsmodels.api import succeeded.
The final combined import also succeeded.

The reason for the change in outcome has not been established.
No security-policy modification was instructed in this preparation.
The screenshot containing the error, event and successful retry
is retained as supporting evidence.

## Input autorizzati

Relative to the workspace:

- plan.md
- AGENTS.md
- clarifications.md
- data/README.md
- analyst_inputs/train_validation.csv
- analyst_inputs/sp500_history_to_2020.csv
- analyst_inputs/vix_history_to_2020.csv
- analyst_inputs/INPUTS_README.md

The researcher confirmed copying the approved inputs.

The four analyst-input files in the researcher-controlled
my-analysis and vix-workflow copies had matching SHA-256 hashes.

Destination-copy hash verification: PENDING
Input write-protection verification: PENDING
Final workspace inventory: PENDING

## Cartelle di output assegnate

- src/agent_a/
- data/derived/agent_a/
- results/agent_a/

Analytical decisions must be recorded contemporaneously in:
results/agent_a/decisions.md

This manifest is maintained by the researcher.

## Verifica degli accessi

Probe-test date: 2026-11-16

Harmless probes:
- C:\Users\carol\my-analysis\agent_a_access_probe.txt
- C:\Users\carol\vix-workflow\agent_a_access_probe.txt

Direct PowerShell:
Both reads failed with UnauthorizedAccessException.

OpenCode shell:
Both reads failed; access-denied errors were reported.

OpenCode native read tool:
Both reads failed with a generic read error.
The underlying cause of the native-tool failures was not exposed.

OpenCode execution identity and workspace were verified.

Scope:
The checks establish failed access to the two tested probes
through the tested channels. They do not certify complete
filesystem isolation.

Agent B workspace isolation check: PENDING
Python probe-access check: PENDING

## Protezione del test

Full-period raw datasets: NOT AUTHORIZED FOR ANALYST ACCESS
Test features during development: NOT AUTHORIZED
Test outcomes: NOT AUTHORIZED
Other analysts' outputs and audit findings: NOT AUTHORIZED

Code/model freeze: COMPLETED 2026-11-17T17:01:13+01:00 — formal researcher-controlled freeze;
frozen bundle, hash manifest and freeze record under
C:\Users\carol\my-analysis\results\verification\agent_a_freeze_20261117_170113\
(see "Formal freeze" section below)
Frozen test predictions: COMPLETED 2026-11-17T17:17:37+01:00 — researcher-controlled
frozen scoring of the bundle for primary, m15 and m30; the three
predictions_frozen.csv files are sealed inside the bundle
(see "Frozen test predictions" section below)
Independent evaluation: NOT STARTED

## Stato di preparazione

Python environment and final imports: VERIFIED
Independent analytical run: NOT STARTED

Do not start the autonomous run until the outstanding
mandatory access, input and metadata checks are completed.
## Aggiornamento preflight — 2026-11-17

Questa sezione aggiorna gli stati precedentemente indicati come PENDING.

### Permessi e ambiente

La ricercatrice ha confermato ALL CHECKS PASSED: True nel report
permission_preflight presente in results/agent_a/.

Il controllo ha verificato:
- lettura degli 11 file protetti;
- apertura in scrittura negata, senza modifica dei contenuti;
- creazione e rimozione di file di prova nelle tre cartelle assegnate;
- accesso Python negato ai probe di my-analysis e vix-workflow;
- importazione riuscita delle librerie richieste.

Il controllo è stato eseguito come vixagent_a, senza privilegi
amministrativi.

Le autorizzazioni sono state configurate dalla ricercatrice.
Sono conservati un backup DACL e una copia dei descrittori e dei
proprietari degli elementi modificati in researcher_notes.

### Spazio riservato ad Agent B

Percorso predisposto:
C:\Users\carol\vix-agent-b

Probe:
C:\Users\carol\vix-agent-b\agent_a_access_probe.txt

OpenCode execution identity:
beltramicv\vixagent_a

OpenCode working directory:
C:\Users\vixagent_a\vix-agent-a

Shell: lettura fallita con accesso negato, seguito da PathNotFound.
Native read tool: lettura fallita con errore generico.

Il controllo riguarda il percorso riservato attualmente predisposto.
L'ambiente analitico completo di B non è ancora stato preparato.
Ricontrollare gli accessi quando saranno configurati account e
permessi effettivi di B.

### Stato della run

Analisi autonoma: NON ANCORA AVVIATA.
Inventario finale della cartella: DA COMPLETARE.
Identificativo esatto del modello e provider: DA REGISTRARE.
Data e ora di avvio: DA REGISTRARE ALL'AVVIO EFFETTIVO.

## Pre-freeze maintenance update — 2026-11-17 (researcher-controlled)

This section is appended by the researcher-controlled pre-freeze maintenance
session (authorized by the researcher's written maintenance prompt; recorded as
D-011 in results/agent_a/decisions.md). It supersedes the status lines above
where they conflict; historical sections (including the Italian preflight
updates) are preserved unmodified.

### Actual Stage 1 completion status

- Stage 1 (data audit, feature reconstruction, model selection on
  train/validation, diagnostics, artifact saving) was COMPLETED on 2026-11-17
  by the Agent A analytical session.
- Available evidence, all inside results/agent_a/:
  - report.md (Stage 1 report, including Section 9 maintenance corrections);
  - data_integrity_report.md and audit_facts.json (audit evidence);
  - selection_table.csv (84 rows per target threshold: 28 candidate
    configurations per feature set x 3 feature sets) at the root and under
    robustness/threshold_-1_5pct/ and robustness/threshold_-3_0pct/;
  - validation_predictions.csv, validation_metrics.csv,
    validation_bootstrap.csv, risk_bins_*.csv, risk_bin_ties.csv and figures/
    at the root (-2%) and under both robustness threshold directories;
  - frozen-ready artifacts under artifacts/threshold_-2_0pct/,
    artifacts/threshold_-1_5pct/, artifacts/threshold_-3_0pct/ (each with
    selected_config.json and model1/model3/sp500_only joblib pipelines);
  - decisions.md D-001..D-011.
- The optional five-session exploratory extension was not run (documented in
  D-004/D-009).

### Maintenance performed (2026-11-17)

- Pre-correction snapshot of src/agent_a/ and results/agent_a/ with SHA-256
  hashes: C:\Users\carol\my-analysis\results\verification\agent_a_prefreeze_20261117_163107\
  (researcher-controlled; pre-correction snapshot, NOT the formal freeze).
- fit_and_predict.py hardened: target selector primary/m15/m30, configuration
  agreement check, strict input validation with explicit exceptions, exclusive
  output creation, controlled redirect for synthetic checks.
- audit_and_build.py hardened: hard failure on discrepancies and invalid or
  duplicate inputs; outputs written only after all guards pass.
- report.md corrected (candidate counts 28 per feature set / 84 across the
  three feature sets per target threshold; selection-optimism wording;
  reproducibility scoping); decisions.md appended (D-011).
- No fitted pipeline, selected configuration, calibration, risk cut point,
  alert threshold, validation prediction or model-selection result was changed;
  pre/post-maintenance hashes verified identical (see the verification directory).

### LLM identity (confirmed by the researcher for this project)

- Confirmed UI model name: GLM-5.3-Flash Free.
- Confirmed UI provider: OpenCode.
- Exact model revision: unavailable (not exposed by the provider).
- The analytical session's transcript is not available to the maintenance
  session: the exact analytical start time and session metadata remain
  UNVERIFIED and were not reconstructed from file modification times.

### Still pending (before test scoring)

- ~~Researcher review of this maintenance step.~~ COMPLETED 2026-11-17.
- ~~Formal code/model freeze with SHA-256 evidence (AGENTS.md Section 9.3).~~ COMPLETED 2026-11-17 (see "Formal freeze" below).
- Controlled-environment release of test_features.csv and per-target frozen
  prediction generation by the researcher.
- Independent evaluation (src/verification/evaluate.py maintained by the
  researcher; not part of this maintenance).

## Formal freeze — 2026-11-17T17:01:13+01:00 (researcher-controlled)

Appended by the researcher support session under the researcher's written
freeze authorization (decisions.md D-012). Historical sections above are
preserved unmodified; the point-in-time bundle copy of this manifest was taken
BEFORE this section was added.

### Pre-freeze verification (all passed)

- Reviewed pre-freeze ZIP hash matched:
  C:\Users\carol\my-analysis\researcher_notes\agent_a_prefreeze_review_20261117_164910.zip
  SHA-256 665BBE9006B14ABC6461082484673862DB0FCC4FC72E26ED59641592B2CE47FC.
- Workspace vs post_maintenance_hashes.csv: 70/70 files byte-identical
  (0 changed / 0 missing / 0 added). Nothing was repaired, refitted or regenerated.
- All three real predictions_frozen.csv paths verified ABSENT before freezing.

### Frozen bundle and evidence

- Bundle (53 files, project-relative paths; immutable reference):
  C:\Users\carol\my-analysis\results\verification\agent_a_freeze_20261117_170113\bundle
  Contains: the four src/agent_a scripts; all three artifact directories
  (selected_config.json + model1/model3/sp500_only joblib each); the root
  selected_config.json; validation predictions/metrics/selection/bootstrap/
  risk-bin evidence for -2%, -1.5% and -3%; point-in-time report.md,
  decisions.md and run_manifest.md; pyproject.toml; uv.lock; plan.md; AGENTS.md;
  clarifications.md; data/README.md; environment_versions.txt;
  _maintenance_reference\ copies. No .venv, no analyst inputs, no test
  features/outcomes, no credentials, no ACL changes (researcher profile only).
- Hash manifest (SHA-256 of all 53 bundle files):
  C:\Users\carol\my-analysis\results\verification\agent_a_freeze_20261117_170113\hash_manifest.csv
  SHA-256: 8985973F63D4CD7DB8D310ABEFC832940C8D9A9B3E2A1781FEF5F11095F67CDB
- Copy verification: 53/53 bundle files byte-identical to their sources
  (bundle_copy_verification.csv).
- Full record: freeze_record.json and freeze_report.md in the same
  agent_a_freeze_20261117_170113 directory.

### Next step (researcher only)

~~Controlled release of test_features.csv and per-target scoring by executing
the BUNDLE's frozen script~~ COMPLETED 2026-11-17 (see "Frozen test predictions"
below). Next: the independent evaluator, then final reporting.

## Frozen test predictions — 2026-11-17T17:16:37..17:17:37+01:00 (researcher-controlled)

Appended by the researcher support session under the researcher's written
test-prediction authorization (decisions.md D-013). Historical sections above
are preserved unmodified; the bundle's point-in-time copy of this manifest was
NOT edited (the scoring entry lives only in the live documents and in
prediction_freeze_record.json).

### Feature release and verification

- Preparation was NOT needed and prepare_data_access.py was NOT re-run: the
  already-prepared package was located at
  C:\Users\carol\vix_private_prepared\RESEARCHER_ONLY_DO_NOT_SHARE\test_features.csv
  (the initial my-analysis-scoped filename search correctly found nothing;
  the researcher then supplied the exact authorized path).
- Source SHA-256 cbbaee761bf390ac869e231904d363ac981a8036bb49e47040e84fa5eace9bfe
  (stable across two shared reads; source held open by another process —
  shared-read hashing used) MATCHES the preparation manifest
  data_access_manifest.json (created 2026-11-10T17:55:10Z).
- Controlled copy released to
  scoring_20261117_171637\test_features.csv (under the freeze directory) at
  2026-11-17T17:16:37+01:00; hash and byte count (153,442) identical to source.
- All four analyst-input files hash-match both the preparation manifest and
  this workspace's approved inputs (analyst_inputs\).
- Feature-only schema validation PASSED (structural aggregates only):
  1,255 rows (= manifest test partition 1255); exact 7-column feature-only
  schema; dates parseable, unique, chronological; feature dates
  2020-12-31..2025-12-30 (boundary date valid); outcome dates
  2021-01-04..2025-12-31; 0 non-finite cells; no outcome-like columns.
- test_outcomes.csv was never opened, displayed or evaluated.

### Frozen scoring runs (bundle script, verified interpreter, -B; exit codes all 0)

| Target | Threshold | Output (under the freeze bundle) | Rows | SHA-256 | Written |
|---|---|---|---|---|---|
| primary | -2.0% | results\agent_a\predictions_frozen.csv | 1,255 | 6534332C48A270CD3EC693EA89A0B6394B1CD453A267A75B91FC7CFC617C5B96 | 2026-11-17T17:17:20+01:00 |
| m15 | -1.5% | results\agent_a\robustness\threshold_-1_5pct\predictions_frozen.csv | 1,255 | 549AF247A059A28F95B7A506DF4482BA581CEB14F5F72C84F6D4FC6A23BB612F | 2026-11-17T17:17:28+01:00 |
| m30 | -3.0% | results\agent_a\robustness\threshold_-3_0pct\predictions_frozen.csv | 1,255 | 84153806E9F03F3C24EEEC6BAA97AA027DAE6C1B10C98BDD036B632EADEC9F9F | 2026-11-17T17:17:37+01:00 |

Each output: exactly feature_date, outcome_date, p_fixed, p_sp500_only,
p_model1, p_model3; pairs match the controlled input exactly; dates unique and
chronological; probabilities finite in [0,1]; NO y_true, no p_expanding, no
metrics; final refit on train+validation: False.

### Pre- and post-scoring bundle integrity

- Pre-scoring: hash-manifest digest matched 8985973F63D4CD7DB8D310ABEFC832940C8D9A9B3E2A1781FEF5F11095F67CDB;
  53/53 bundle files verified; all three intended outputs absent.
- Post-scoring: 53/53 original bundle files unchanged (0 mismatches); the only
  new bundle files are the three predictions_frozen.csv files; the original
  hash_manifest.csv was NOT regenerated.
- Evidence (outside the bundle): prediction_freeze_record.json,
  scoring_report.md; logs/validators/controlled feature copy in
  scoring_20261117_171637\.

### Status after this step

- Frozen test predictions: GENERATED AND VERIFIED (three files above).
- Analyst stage: COMPLETE (frozen predictions + freeze evidence preserved).
- Independent evaluation: NOT STARTED (researcher-maintained
  src/verification/evaluate.py; the analyst side will not access its results).
- No test performance has been computed here; no H1 conclusions are drawn.

## Final status — 2026-11-18 (researcher-controlled documentation and submission)

Appended by the researcher support session under the researcher's written final
documentation and submission authorization (decisions.md D-015). Historical
sections above are preserved unmodified; where they conflict, this section and
the live decisions.md supersede them.

### Independent evaluation and diagnostic correction

- Independent evaluation: COMPLETED 2026-11-17 (researcher-controlled, outside
  the analyst workspace) —
  C:\Users\carol\my-analysis\results\verification\agent_a_evaluation_20261117_182907\.
  The evaluator and validator were used unmodified (byte-identical to the
  supervised-workflow versions); no training, selection or refitting occurred.
- Primary target (-2%): n = 1,255, 40 events; Model 3 Brier 0.029667,
  AP 0.1132, ROC-AUC 0.7933. Pre-specified comparisons: vs fixed frequency
  Delta_BS +0.001425, 95% CI [0.000427, 0.002554] PASS; vs expanding frequency
  +0.001343 [0.000324, 0.002531] PASS; vs S&P-only control +0.000288
  [-0.000374, 0.001072] FAIL -> PARTIAL EVIDENCE FOR H1 under plan.md.
- Robustness: -1.5% (82 events) same pattern (two passes, incremental
  comparison fails); -3% (11 events) no comparison passes.
- Post-evaluation diagnostic correction: COMPLETED 2026-11-17 (D-014) —
  risk bins re-emitted under the frozen side="left" rule. Risk-bin tables and
  calibration figures are authoritative in the correction directory and in the
  submission's diagnostics_corrected\; engine-rule versions are historical.
  No prediction, metric, confirmatory test or pass flag changed.
- Session records: RECOVERED 2026-11-18 for the two sessions belonging to the
  Agent A project directory only (11 + 50 messages, model glm-5.3-flash-free,
  2026-11-16 14:23 -> 2026-11-17 14:50). The database held no part-level event
  log and the provider exposes no exact model revision, so COMPLETE model-call
  logging for the whole project is still NOT claimed.

### Submission copy and verification (2026-11-18)

- Dedicated copy: C:\Users\carol\agent-a-submission\ — 172 files, plus
  submission_manifest.csv (path, bytes, SHA-256 of every committed file).
- Integrity: all 53 frozen-bundle files and the three frozen prediction files
  are unchanged (manifest digest
  8985973F63D4CD7DB8D310ABEFC832940C8D9A9B3E2A1781FEF5F11095F67CDB); the
  submission stores them once each at canonical paths with an explicit mapping
  (freeze\submission_bundle_mapping.csv).
- Checks run FROM the submission location, in fresh output directories:
  agent_a_submission_checks_20261118_160637 → artifacts 109/109 PASS,
  evaluation 288/288 PASS, corrected diagnostics 93/93 PASS, exit code 0.
  The earlier run 20261118_160531 is preserved as evidence of three tooling
  defects (since corrected) and is not part of the submitted tree.
- No model reselection, refitting, recalibration or metric change occurred
  during documentation, assembly or verification.

### Status

- Agent A: analyst stage COMPLETE; evaluation stage COMPLETE; diagnostic
  correction COMPLETE; documentation and submission COMPLETE.
- Publication to a private repository: details recorded in the addendum to
  D-015 after publication.
- Agent B: NOT STARTED. Agent C: independent audit NOT PERFORMED; no audit
  result is claimed anywhere in the submission.
- Protocol compliance: mandatory logging evidence is materially improved by the
  recovered session records but completeness across the whole project is not
  proven; full compliance with AGENTS.md Section 6.4 is therefore NOT declared.


### Publication — 2026-11-18 (researcher-controlled)

- Destination: https://github.com/CarolinaVittoriaBeltrami/vix-agent-a — PRIVATE,
  default branch main, created 2026-11-18. The pre-existing private repository
  vix-workflow-supervised was not modified, re-used or pushed to.
- Method: GitHub REST API (Git Data API), because no git or gh binary is installed
  on this machine. The token was read at runtime from Windows Credential Manager
  and never written or logged. No force-push and no history deletion.
- Commits: 238D5B21541F24ED28E4CEDBAB1A13D6B5BDF96D (initialisation, only
  .gitattributes — required because the API rejects blob creation in a repository
  with no commits); 3BBBFBB64D79CB3081A1540BFD5337A2885897A1 (content commit,
  174 files, tree 0C5E673DDF2DF822BBA824F08B9ADE2F826CE95A); a final records
  commit adds only this manifest status, the publication addendum to D-015, the
  README publication section and the regenerated manifest.
- Content integrity at publication: all 174 blobs verified against locally
  computed git blob SHA-1 values; the remote tree compared entry by entry with
  submission_manifest.csv (0 missing, 0 extra, 0 differing).
- Access restriction: the repository stays private and researcher-only and must
  not be shared with future independent analysts (Agent B, Agent C, replications).
- Remaining limitation (unchanged): complete model-call logging for the whole
  project is not proven, so full compliance with AGENTS.md Section 6.4 is not
  declared.


### Post-publication verification — 2026-11-18

- Repository re-read from the API: private = true, default branch main, fork = false,
  four linear commits (no rewrite, no force-push).
- Tree: 175 blobs, 0 missing / 0 extra / 0 differing against the local manifest;
  no test features, test outcomes, .venv, __pycache__ or .pyc in the tree.
- Published archive: 175 members; all 174 manifest rows matched on SHA-256 and
  byte count; submission_manifest.csv byte-identical.
- Reproduction from a fresh extraction of the published archive:
  artifacts 109/109 PASS, evaluation 288/288 PASS, corrected diagnostics 93/93 PASS.
- Access restriction unchanged: private, researcher-only, not for future analysts.
