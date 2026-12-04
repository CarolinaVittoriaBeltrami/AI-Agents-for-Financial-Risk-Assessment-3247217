# Run Manifest — Supervised Workflow

## Run identification

**Project:** AI Agents for Financial Risk Assessment
**Run ID:** workflow
**Agent role:** Supervised Analyst
**Execution mode:** SUPERVISED WORKFLOW
**Research protocol:** plan.md v3.0
**Agent instructions:** AGENTS.md v5.0, including approved data-access amendments

**Run status:** SUPERVISED WORKFLOW TECHNICAL STAGES AND SUPPLIED TRANSCRIPT
VERIFICATION COMPLETE. Main vixagent transcript and four earlier carol session
exports checked. This revision still requires the human researcher to place it
in the Windows project; that local installation is not certified here.

This status concerns the supervised workflow, not independent Agent A/B runs or
the subsequent critic stage.

## AI model information

**Platform:** OpenCode Desktop
**LLM provider:** OpenCode — exported providerID: `opencode`
**LLM model name:** GLM-5.3-Flash Free
**Exported model ID:** `glm-5.3-flash-free`
**Exported variant:** `default` — not an exact model revision
**LLM model version:** Exact provider revision not recorded in the supplied export.

**Verified vixagent session ID:** `ses_e24072277ffe9unKnpxbVUL7LD`
**Session title:** vixagent identity and isolation probe
**Session start date and time:** 2026-11-14T22:31:22.474+01:00
**Last recorded assistant completion:** 2026-11-15T15:58:29.174+01:00

These timestamps come from exported session/message metadata, converted to
Europe/Rome time. The start is the creation of this vixagent session after the
account transition; it is not a retrospectively inferred start of earlier carol
preparation work. The later session `updated` timestamp is not used as an end time.

## Session transcript evidence

**Project-relative location:** `results/workflow/transcripts/workflow_vixagent.json`
**Windows location:** `C:\Users\carol\vix-workflow\results\workflow\transcripts\workflow_vixagent.json`
**SHA-256:** `151b73f424c37642361211a10d2d7965d2e0161343d90182e8e95026624c4135`
**Size:** 2,046,346 bytes
**Integrity check date:** 2026-11-16

The uploaded JSON parses successfully, has the expected session ID and workspace,
and its SHA-256 matches the export hash shown in the researcher's PowerShell output.
It contains 245 records with unique IDs: 18 user, 194 assistant, 6 synthetic,
2 system, 18 idle, 5 agent-switched and 2 compaction records. Assistant content
contains 215 embedded tool records. Tool records are not a count of successful
shell commands; command exit statuses must be read separately.

All 194 assistant records and both compaction records identify model
`glm-5.3-flash-free`, provider `opencode`, variant `default`.

**Observed coverage:** account/probe checks, Python diagnostics and retest,
isolation-report creation, structural and integrity audits, environment inspection,
modelling decisions, script implementation and corrections, real-data development,
and the final header-first reading correction. Earlier messages coexist with
the two recorded compaction events in the export.

This is the exported session history, not a claim that every raw provider API
request or underlying context window was separately archived. It does not include
the later researcher-side freezing, controlled prediction, recovery, evaluation,
result installation or this transcript export as OpenCode model interactions.
Those actions were performed outside the analyst session and have separate evidence.

### Earlier carol sessions — verified supplementary exports

Four earlier session files and `carol_sessions_index.json` were supplied and
reviewed on 2026-11-16. All four JSON files parse, each session ID and directory
matches its index entry, and each SHA-256 matches the indexed value. All 113
message-record IDs are unique within and across these four exports. All 69
assistant records identify `glm-5.3-flash-free`, provider `opencode`, variant
`default`, matching the main vixagent session; no exact provider revision is given.

Researcher-side archive location used by the export procedure:
`C:\Users\carol\my-analysis\workflow_preparation_transcripts\`.
The uploaded files establish their contents and hashes; this review does not
independently inspect the current Windows archive or certify that every session
that ever existed was retained. Each filename is its full session ID plus `.json`.

| Session ID | Title | Created, Europe/Rome | Records | Directory |
|---|---|---|---:|---|
| `ses_e4e025372ffe8PMUXW01hlxVdK` | inizializzazione | 2026-11-06T18:52:34.478+01:00 | 24 | `my-analysis` |
| `ses_e3941ecaaffeHrKKyHycK4Wf52` | VIX workflow pre-flight readiness check | 2026-11-10T19:35:08.015+01:00 | 15 | `vix-workflow` |
| `ses_e391da687ffeXHuR5o5tFTDP28` | Workflow — Audit dati | 2026-11-10T20:14:45.256+01:00 | 63 | `vix-workflow` |
| `ses_e246c956dffeZRDgGaXA3dCGsb` | Readiness check for supervised workflow | 2026-11-14T20:40:33.848+01:00 | 11 | `my-analysis` |

| Transcript filename | SHA-256 |
|---|---|
| `ses_e4e025372ffe8PMUXW01hlxVdK.json` | `72be45799acb79b7ba3a45b3dac4f5dc2c4a60cbe0d43fc788736c0ea4dcece0` |
| `ses_e3941ecaaffeHrKKyHycK4Wf52.json` | `0382129d0fa2cbda348750aeeefe5f0f201e54555606485a4cb79c2c245730a4` |
| `ses_e391da687ffeXHuR5o5tFTDP28.json` | `106b780bb8aee122e9f279ced447e48cbde63002a0580500e7f5bf209103efb9` |
| `ses_e246c956dffeZRDgGaXA3dCGsb.json` | `1284890c81180a19360eb7b52c2a06b13867ffae6ff480982c0ff775eb8be779` |

The earliest supplied preparation-session creation is 2026-11-06T18:52:34.478+01:00.
The supervised audit session began on 2026-11-10T20:14:45.256+01:00, before the
separate vixagent session began on November 14. These are different milestones;
no single retrospective timestamp is substituted for them. Session creation
order does not imply non-overlapping execution: the audit session continued
until November 14. Later `updated` metadata is not treated as active work time.

**Observed coverage:** initial project structure and mode questions; restricted
input preflight; first structural-audit script creation and corrections;
workspace inventory; permission/probe assessment; dedicated-account procedure
planning and read-only identity/ACL inspection. The November 14 readiness check
in `my-analysis` was researcher-side and explicitly identified full-period raw
files as accessible there. The reviewed tool calls do not establish reading
post-2020 outcomes; file availability alone is not evidence that they were read.

**Historical deviations and limits preserved:** the November 10 preflight was
requested as read-only, but its shell commands wrote two temporary scripts
(`readiness_check.py`, `readiness_check2.py`) under the account's temporary
OpenCode directory. `uv run --no-sync` also created a workspace `.venv` using
CPython 3.15.2 before a pandas import failed. A second, standard-library-only
check ran on the restricted inputs and reported development counts/prevalence.
Thus this early preflight was not strictly without filesystem writes and cannot
be described as leaving the environment untouched. This differs from the final
CPython 3.12.16 environment used for the completed analytical run. The old report's
environment observations are historical, not replacements for final-run metadata.

Before the account transition, an authorized harmless external-file shell probe
succeeded under carol; later `whoami /user` confirmed that shell identity. The
initial `PathNotFound` and subsequent success are both preserved; their difference
is not retrospectively explained. These observations prompted the dedicated
account transition. They do not demonstrate test-outcome access or complete
isolation of the earlier sessions. The narrower vixagent checks below describe
the later environment only.


## Python environment

**Environment manager:** uv
**uv version observed during development:** 0.13.7
**Python version:** CPython 3.12.16, 64-bit
**Interpreter:** `C:\Users\carol\vix-workflow\.venv\Scripts\python.exe`
**Dependency lockfile:** `uv.lock`
**Installed package versions observed:** numpy 2.5.4; pandas 3.1.1; scipy 1.18.1;
scikit-learn 1.9.1; statsmodels 0.15.0; matplotlib 3.11.2; joblib 1.6.0.
**Random seed:** 20595

Installed metadata matched the applicable lockfile branch. Third-party imports
and development-stage fitting succeeded in the recorded runs. Direct use of the
existing interpreter instead of `uv run` was explicitly approved and logged;
no implicit dependency synchronization was authorized.

On 2026-11-16, a direct PowerShell launch of this interpreter by vixagent was
blocked by a Windows application-control policy during attempted transcript
export (researcher screenshot). The Python export code did not start. Native
OpenCode CLI export then succeeded. No additional ACL/policy changes were requested
or recorded for that export. Historical successful checks remain documented;
current direct-Python availability under vixagent is not certified by this manifest.

## Data inputs and access boundaries

Approved development inputs, read-only:

- `analyst_inputs/train_validation.csv`
- `analyst_inputs/sp500_history_to_2020.csv`
- `analyst_inputs/vix_history_to_2020.csv`
- `analyst_inputs/INPUTS_README.md`

In the restricted development workspace after the dedicated-account transition,
full-period raw market files, test features and outcomes, independent evaluator
outputs, other agents' results and auditor findings were withheld from the analyst.
Earlier carol preparation sessions did not have the same OS access boundary;
their observed access and limits are recorded above.

Assigned analyst writable directories: `src/workflow/`,
`data/derived/workflow/`, `results/workflow/`.

The independent evaluation was run by the researcher as carol, outside the
analyst OpenCode session. Evaluated result copies and final reports were installed
in `results/workflow/` after prediction freezing and evaluation. They must not be
provided to independent Agent A/B development workspaces.

## Human supervision and decisions

The workflow was supervised. Analytical execution and project changes required
human authorization. Substantial choices and approvals are recorded in
`results/workflow/decisions.md`.

Statistical specifications: logistic regression for all three feature configurations;
training-only StandardScaler; identical six-value C grid; class_weight=None;
validation-Brier selection; no post-hoc calibration; no train+validation refit.
Validation is a selection stage, not an independent final evaluation.

## Test protection and freezes

**Test feature access:** restricted to researcher-controlled frozen prediction;
not released to the analyst OpenCode session.
**Test outcome access:** not authorized for analyst development. Independently
reconstructed by the researcher evaluator after freezing predictions.
Earlier planning had already inspected post-period descriptive information, as
declared in the protocol; a wholly blind holdout is not claimed.
**Code freeze:** COMPLETED
**Model freeze:** COMPLETED
**Prediction freeze:** COMPLETED — recovered evidence recorded at
2026-11-15T16:42:42+01:00.

### Code/model evidence

Recorded at 2026-11-15T16:06:04.0013785+01:00 by `beltramicv\carol`.

Authoritative record: `C:\Users\carol\my-analysis\workflow_code_model_freeze.json`
Record SHA-256: `dd4c73c35196ce00e6f9a699b0790a445a846c488c629c73aef5c746b587d718`

The inventory contains 23 artifacts: modelling scripts, nine pipelines,
configuration, common sample, validation results, frozen risk boundaries,
research protocol, agent instructions and dependency manifests.

### Prediction-freeze recovery evidence

Authoritative record: `C:\Users\carol\my-analysis\workflow_prediction_freeze_recovered.json`
Record SHA-256: `31549cb3db4419db945bbfc89433fd91121265a37d30c0b44d4b97e5d597c6a5`

The earlier `workflow_prediction_freeze.json` is empty and preserved as evidence
of the failed metadata write. It is not the authoritative completed record.
The recovered timestamp is an actual recovery-time recording, not a retrospective
certification of the original execution time or exit code. Existing probabilities
matched prediction-only checks with zero discrepancy; no CSV was regenerated or
model refitted during recovery.

| Frozen prediction file | Rows | SHA-256 |
|---|---:|---|
| `predictions_frozen.csv` | 1,255 | `5878d0e3a4f1cbd985cc1220ce00b4fc0651839aa289338cc12d738688cbcabe` |
| `predictions_frozen_m15.csv` | 1,255 | `82d9c8993172898ac35b64ad702b85c7de4d28c4537b4fe1895b25d88b62d2a9` |
| `predictions_frozen_m30.csv` | 1,255 | `dcc68c16bd0e992f498f831e965cba59a7d0aeb99627fbab68130e713c2f0a9f` |

Files are in `results/workflow/`. Their hashes and watched model artifacts were
checked unchanged before and after independent evaluation.

## Data audit and bounded environment checks

Restricted input presence and the absence of full-period/raw researcher files
from the development project copy were verified during setup. Restricted contents,
date boundaries, feature definitions and target consistency passed the initial audit.

Evidence in `results/workflow/`: `audit_step1_structure.csv`,
`audit_step2_integrity.csv`, `audit_step2_findings.csv` and
`data_integrity_report.md`. Audit generators:
`src/workflow/audit_step1_structure.py` and `audit_step2_integrity_v2.py`.

The common development sample has 5,263 rows: 4,004 training and 1,259 validation.
All independently reconstructed features/targets matched, with zero numerical
discrepancy and no data anomalies reported.

Verified development identity: `beltramicv\vixagent`.
Workspace: `C:\Users\carol\vix-workflow`.
OpenCode Desktop 2.3.0 and service port 28895 were researcher-reported.

Harmless probe: `C:\Users\carol\my-analysis\isolation_probe.txt`.
Original report: `results/workflow/isolation_verification.md`.
The original report did not have recorded dates; the later session export now
provides the following tool timestamps (Europe/Rome):

- Shell probe: 2026-11-14T22:31:41.890+01:00 — explicit OS permission denial.
- Native Read probe: 2026-11-14T22:43:36.524+01:00 — generic read failure;
  underlying harness-versus-OS cause not established by that result alone.
- Python probe: 2026-11-14T22:51:34.403+01:00 — explicit OS PermissionError.

Only this harmless file and the stated channels were tested. Complete filesystem
isolation and isolation for independent Agent A/B runs are not established by these
checks. These are historical observations, not a new environment test.

## Independent evaluation and result verification

**Independent evaluation:** COMPLETED for primary −2% and robustness −1.5%/−3%.
**Final numerical verification:** PASS.
**Primary H1 conclusion:** PARTIAL EVIDENCE — ordered comparisons PASS / PASS / FAIL.

Evaluation started at 2026-11-15T17:01:23+01:00 and completed at
2026-11-15T17:01:27+01:00, using paired overlapping moving blocks of 20 sessions,
2,000 resamples and seed 20595. All three evaluated CSVs passed the independent
validator. Original watched inputs were unchanged.

Authoritative researcher result directory:
`C:\Users\carol\my-analysis\results\workflow_independent_evaluation`.
Installed result copies and reports: `results/workflow/`.

Evidence: `report.md`, `data_integrity_report.md`, `final_verification.json`,
`metrics.csv`, `confirmatory_tests.csv`, `risk_bins.csv`, figures and robustness
subdirectories. Original evaluation receipts are copied into
`results/workflow/independent_evaluation_records/`.

The researcher-controlled wrapper `evaluate_workflow_frozen.py` reused the existing
independent `evaluate.py` and `validate_predictions.py`; it relabelled independently
reconstructed returns at the fixed robustness thresholds and applied verified
pre-frozen risk boundaries. Post-evaluation QA independently reconstructed dates
and labels from the originals and recomputed metrics and bootstrap intervals.

## Completion status

- [x] Environment verified for the completed run, within the stated historical scope
- [x] Data audit completed
- [x] Analytical decisions documented
- [x] Training completed
- [x] Validation/selection completed
- [x] Model and code frozen
- [x] Test predictions generated in controlled environment
- [x] Independent evaluation completed
- [x] Final numerical results verified
- [x] Final reports installed — 42 new files confirmed by researcher screenshot
- [x] Main vixagent session exported and checked
- [x] Four supplied earlier carol session exports checked against their index; coverage and limitations documented

## Notes

This manifest is maintained by the human researcher. The current update incorporates
the five supplied session exports, the carol export index, freeze/evaluation
records and installation evidence. It does not invent unavailable model revisions,
unrecorded preparation times, raw API request archives or complete isolation. Exact intraday information availability
was not independently verified. Predictive improvements do not establish causation
or trading profitability.

Independent Agent A/B runs and formal critic work are separate project stages.
