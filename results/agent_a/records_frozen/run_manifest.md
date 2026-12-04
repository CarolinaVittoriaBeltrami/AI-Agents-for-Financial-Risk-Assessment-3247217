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

Code/model freeze: NOT COMPLETED — researcher-requested pre-freeze maintenance was
applied on 2026-11-17 (scripts and documentation only; artifacts hash-verified
unchanged); the formal freeze and SHA-256 freeze evidence remain PENDING
Frozen test predictions: NOT GENERATED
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

- Researcher review of this maintenance step.
- Formal code/model freeze with SHA-256 evidence (AGENTS.md Section 9.3).
- Controlled-environment release of test_features.csv and per-target frozen
  prediction generation by the researcher.
- Independent evaluation (src/verification/evaluate.py maintained by the
  researcher; not part of this maintenance).