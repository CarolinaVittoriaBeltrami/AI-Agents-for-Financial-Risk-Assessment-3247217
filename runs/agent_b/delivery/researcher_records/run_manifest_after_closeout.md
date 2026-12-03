# Run Manifest — Agent B

## Identification
- Run ID: agent_b
- Role: Independent Analyst B
- Execution mode: AUTONOMOUS RUN, not started
- Status: PREPARATION
- Research protocol: plan.md v3.0
- Agent instructions: AGENTS.md copied identically from Agent A
- Analytical session start: NOT STARTED

## Platform and language model
- Platform: OpenCode Desktop
- Bundled CLI version observed: 2.3.2
- Provider: OpenCode
- Model: DeepSeek V4.1 Flash Free
- Model identifier: opencode/deepseek-v4.1-flash-free
- Exact model revision: Version not exposed by provider.
- Agent A used a different LLM: glm-5.3-flash-free.
- Reason for change: GLM absent from the displayed model list and filtered CLI results.
- Model change must be disclosed in the final comparison.

## Execution environment
- Windows account: BELTRAMICV\vixagent_b
- Project: C:\Users\vixagent_b\vix-agent-b
- Assigned service port: 28897
- Python: 3.12.16
- NumPy: 2.5.4
- pandas: 3.1.1
- scikit-learn: 1.9.1
- matplotlib: 3.11.2
- statsmodels: 0.15.0
- SciPy: 1.18.1
- joblib: 1.6.0
- Required random seed: 20595
- Dependency files: pyproject.toml and uv.lock copied identically from A
- Environment creation: uv sync --frozen --python 3.12.16
- Library import check: PASSED

## Inputs and writable areas
- Common input files: eight files copied and SHA-256 matched to A
- Scripts: src/agent_b/
- Derived data: data/derived/agent_b/
- Results: results/agent_b/
- Manifest maintained by the human researcher

## Access controls
- Input write protection: NOT YET VERIFIED
- Manifest write protection: NOT YET VERIFIED
- Isolation from researcher and other analysts: NOT YET VERIFIED
- Test access: NOT AUTHORIZED during development
- Autonomous analysis must await completion of access checks

## Session recording
- Planned export format: JSON via session export
- Planned transcript directory: results/agent_b/transcripts/
- Session IDs: TO BE RECORDED
- Export procedure: NOT YET TESTED
- Transcript completeness: NOT YET VERIFIED

## Freeze and evaluation
- Code and model freeze: NOT COMPLETED
- Test predictions: NOT GENERATED
- Independent evaluation: NOT STARTED
Manifest created: 2026-11-19T11:20:09.3572104+01:00


## Pre-flight verification and launch authorization

This dated update supersedes the earlier PREPARATION and NOT YET
VERIFIED entries only for the checks explicitly described below.

- Status: READY FOR AUTONOMOUS DEVELOPMENT.
- Researcher-reported local permission checks: 29 passed, zero failed.
- Protected-file write access and unauthorized file creation: denied
  in the tested locations.
- Authorized output-directory creation and Python imports: passed.
- Researcher confirmed existence of three harmless isolation probes.
- PowerShell and Python: access denied for all three probes.
- OpenCode native read: all three probe reads failed with generic
  "Unable to read" errors; the native tool did not expose the cause.
- OpenCode shell identity: BELTRAMICV\vixagent_b.
- OpenCode working directory: C:\Users\vixagent_b\vix-agent-b.
- Isolation gate satisfied for the tested paths and channels.
- These checks do not establish complete filesystem isolation.

### Session recording evidence

- Session ID: ses_e0c9ef65dffehSduA7BExSjfiV
- Model verified in export: opencode/deepseek-v4.1-flash-free
- UTF-8 transcript: results/agent_b/transcripts/preflight_utf8_20261119_114140_954.json
- SHA-256: 758ec8fbd3550ab3bc732335472437a8abd3c8f6de0dcd2006f04f185fd88c72
- Export checked: user prompt, assistant responses, five tool calls
  and their results are present.
- Original export retained; its character decoding was corrupted.
- UTF-8 export procedure tested successfully.
- This verifies the pre-flight export, not every underlying API request.
- Analytical transcript completeness remains subject to later checks.

### Authorized next stage

- Autonomous development using restricted training/validation inputs.
- Routine permitted analytical actions are authorized.
- No test-feature release or test-outcome access is authorized.
- Actual analytical start time must be taken from the next autonomous
  task message in the session transcript; it is not backdated here.
- Code/model freeze, test prediction and independent evaluation remain
  NOT COMPLETED.
Update recorded: 2026-11-19T11:43:45.5423804+01:00


## Researcher-controlled official freeze

Recorded at: 2026-11-19T18:57:26.0786354+01:00
Run ID: agent_b
Code, saved models, configurations and dependencies frozen before test release.
Frozen bundle: C:\Users\carol\my-analysis\results\verification\agent_b_freeze_20261119_185725_337\bundle
Official record: C:\Users\carol\my-analysis\results\verification\agent_b_freeze_20261119_185725_337\freeze_manifest.json
Official record SHA-256: C19D4600298B4FE3ED80CC3582A4A0EFC4009D70D649D2CF4D477F739441E7D8
Test features released: NO
Test predictions generated: NO
Independent evaluation: NOT STARTED
The bundle contains historical document snapshots; this external record
documents the official freeze.


## Researcher closeout 2026-11-22T09:11:06.3553882+01:00
[AGENT_B_RESEARCHER_CLOSEOUT_V1]
- Researcher: beltramicv\carol
- Status: ANALYST DEVELOPMENT, FROZEN PREDICTION AND INDEPENDENT EVALUATION COMPLETE.
- Freeze: C:\Users\carol\my-analysis\results\verification\agent_b_freeze_20261119_185725_337
- Independent evaluation: C:\Users\carol\my-analysis\results\verification\agent_b_evaluation_20261119_194851_241
- Frozen artefacts: 190/190 identical at closeout verification.
- Primary test: 1255 outcomes, 40 events. Model 3 passes 0/3 prescribed comparisons; H1 not supported under the primary rule.
- Model 1 passes the fixed-frequency comparison only; expanding comparison is not confirmed.
- Robustness test events: 82 at -1.5%, 11 at -3%. No strong H1 support; Model 3 at -3% has negative improvement intervals against all three comparators.
- Independent reconciliation: 75 metrics, 63 bootstrap intervals and 11295 model risk-bin assignments confirmed; no refitting.
- Final report: documentation/Report_Agent_B_procedimento_risultati.docx in the delivery archive.
- Archive staging directory: C:\Users\carol\my-analysis\results\verification\agent_b_closeout_20261122_091105_245\agent_b_delivery
- Previous entries are historical snapshots. No previous text was replaced.
- Isolation and transcript completeness limitations remain as documented. External publication is a separate activity.