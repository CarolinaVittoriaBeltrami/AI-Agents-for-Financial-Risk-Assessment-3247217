# Independent Evaluation — Commands, Settings and Verification Record (Agent A)

Evaluation directory: `C:\Users\carol\my-analysis\results\verification\agent_a_evaluation_20261117_182907`
Executed by `beltramicv\carol` on `BELTRAMICV` (researcher support session). Protocol: plan.md v3.0.

## 1. Evaluator and validator actually used (archived in `archive\`)

| Script | Role | SHA-256 |
|---|---|---|
| `src\verification\evaluate.py` | independent evaluation engine (loaded UNMODIFIED) | `253cac6975fa9da9fada93e782a717229d4e14b9def1d7f78cae2887ff93380a` |
| `src\verification\validate_predictions.py` | independent CSV validator (loaded UNMODIFIED) | `b13d98e7079ce8a9c313618360a9776c3c8ec92fc1ff7606e2935f0ee7ce7e32` |
| `evaluate_workflow_frozen.py` | workflow wrapper — reference pattern only (workflow-specific; NOT runnable for Agent A) | `b9a2b35726569d531e97e058ab7b13adcf1197bd6e69e717e0f3ff7b1776288b` |
| `evaluate_agent_a_frozen.py` | new Agent-A wrapper (this evaluation) | see `evaluation_execution_record.json` → `wrapper_sha256` |

Engine and validator are byte-identical to the hash-verified scripts used for the completed
supervised-workflow evaluation (`evaluate_workflow_frozen.py` constants `EVALUATOR_HASH` /
`VALIDATOR_HASH` — both matched). **Capability gap:** `evaluate.py` hard-codes the −2% primary
labels and the workflow wrapper is hard-coded to the workflow's records; no pre-written Agent-A
entry point existed. **Resolution:** the new wrapper loads the unmodified engine/validator and
applies the workflow's sanctioned pattern (relabel independently reconstructed returns at each
pre-specified threshold; verify engine-computed validation edges against frozen cut points).
No validator was modified to make any file pass; no analytical choice was changed.

## 2. Exact commands

```powershell
# blocked by application-control policy (os error 4551); recorded for transparency:
uv run python results\verification\agent_a_evaluation_20261117_182907\evaluate_agent_a_frozen.py
& "C:\Users\carol\my-analysis\.venv\Scripts\python.exe" -B "...\evaluate_agent_a_frozen.py"   # blocked (os error 4551)
# actually executed (exit code 0):
& "C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe" -B "C:\Users\carol\my-analysis\results\verification\agent_a_evaluation_20261117_182907\evaluate_agent_a_frozen.py"
# headline-Brier verification (exit code 0):
& "C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe" -B "...\verify_headline_briers.py"
```

The evaluator was invoked internally once per case with `--run-id agent_a`, `--frozen <bundle
predictions_frozen.csv>`, `--sha256 <pre-evaluation digest>`, `--sp500 data\raw\sp500.xls`,
`--vix data\raw\VIX_History.csv`, `--output <case dir>`, `--validation-predictions <bundle
validation predictions>`; per-case console output in each case's `console_log.txt`.

Interpreter note: the researcher workspace interpreter (my-analysis `.venv`) and `uv` were blocked
by an application-control policy (os error 4551). The existing verified interpreter used for the
frozen scoring was used instead. The evaluator computes metrics and the bootstrap with the standard
library only (matplotlib only renders figures), so the substitution cannot affect results.
Runtime versions recorded in `evaluation_execution_record.json`.

## 3. Evaluation settings (as frozen in plan.md and enforced/verified at runtime)

- Engine constants verified: `BLOCK=20`, `RESAMPLES=2000`, `SEED=20595`; 95% two-sided percentile
  CI, paired overlapping moving-block bootstrap on per-date squared-error differences.
- Risk bins: five bins per probability column; cut points at the 20/40/60/80 percentiles of each
  column's frozen VALIDATION predicted probabilities; assignment right-on-ties (`bisect_right`);
  upper edge closed. Engine-computed validation quantiles were verified EQUAL to the bundle's
  frozen per-model cut points (`risk_bin_cut_points_validation_percentiles_20_40_60_80` in each
  threshold's `selected_config.json`); frozen values were used as authoritative. No cut point was
  recomputed from test data.
- Alert thresholds: pre-frozen validation-selected values (F1-maximizing on validation, frozen in
  `selected_config.json` → `alert_thresholds_validation_selected`); test precision/recall computed
  at `p >= threshold`, the same rule as the frozen `model_lib.select_alert_threshold`. No new
  threshold selection.
- Fixed benchmark verified per threshold: independently reconstructed training prevalence equals
  the frozen `p_fixed_train_frequency` and the frozen predictions' constant `p_fixed` (engine
  enforces |difference| ≤ 1e-10; wrapper additionally compares with the frozen configuration).
- Expanding benchmark: computed by the engine exclusively from its independent common-sample
  labels, updated only after each outcome date (values observable by each feature_date).

## 4. Independent outcome reconstruction and reconciliation (all passed)

- Raw sources identical to preparation metadata: `sp500.xls` = `cdf569ff…958`,
  `VIX_History.csv` = `89d2c4f6…0b7` (both match `data_access_manifest.json`).
- Common eligible sample reconstructed independently: **6,518 rows** (= preparation manifest);
  partitions by outcome_date: training 4,004 / validation 1,259 / test 1,255 (all equal).
- Next-session correspondence: outcome_date is the actual next S&P session after feature_date
  (engine construction + validator calendar check on both frozen and evaluated CSVs); targets are
  inclusive next-session losses (return ≤ −0.02 / −0.015 / −0.03).
- One-to-one correspondence with frozen predictions: every test row matched one frozen prediction
  row (exact outcome-date set; n=1,255 per target); no rows dropped, filled or replaced.
- Frozen prediction digests re-verified before and after evaluation; all 53 original bundle files
  and the original `hash_manifest.csv` digest (`8985973f…67cdb`) unchanged after evaluation.
- CSV validator: PASS for every evaluated file (schema, dates, calendar, ranges, y_true ∈ {0,1}).

## 5. Independent headline-Brier recalculation (separate simple script)

`verify_headline_briers.py` recomputed every BS, ΔBS and BSS point estimate directly from the
evaluated CSVs (`headline_brier_verification.log`): **all values match** (`BRIER_RECALCULATION_MATCHES: True`).

## 6. Verification results summary

| Check | Result |
|---|---|
| Pre-evaluation integrity (manifest digest, 53 files, 3 prediction digests) | PASS |
| Engine/validator identity vs workflow-verified hashes | PASS |
| Eligibility/partition reconciliation vs preparation metadata | PASS (6,518 / 4,004 / 1,259 / 1,255) |
| Frozen p_fixed vs independent reconstruction (all 3 thresholds) | PASS |
| Frozen risk-bin edges vs engine-computed validation quantiles | PASS (all models, all thresholds) |
| Frozen alert thresholds reused (no new selection) | PASS |
| Per-case CSV validator | PASS ×3 |
| Calibration figures produced | PASS (5 per case) |
| Headline-Brier independent recalculation | PASS |
| Post-evaluation integrity (53 originals + 3 predictions + manifest) | PASS |
| Wrapper exit code | 0 |

## 7. Notes and limitations

- `p_fixed` test bins are degenerate (constant prediction → all rows in bin 5); reported as
  diagnostic only. Empty test bins documented per case in `threshold_context.json`
  (`empty_test_bins`); ties at validation cut points were documented by Agent A in the bundle
  (`risk_bin_ties.csv`) and are respected by the right-on-ties assignment.
- Baseline bin edges derive from the frozen validation predictions (p_fixed degenerate constant;
  p_expanding as recorded in the frozen validation file); the engine independently computes the
  TEST p_expanding used in the confirmatory comparisons. Baseline bins are diagnostics only and do
  not enter the decision rule.
- Block-length sensitivity (10/40) is optional/exploratory per plan.md and was not run.
- Hashes demonstrate the frozen state but cannot alone prove the analyst was denied test outcomes
  (AGENTS.md §9.5); assurance rests on the independent data-access arrangement.
- Evaluation outputs are kept in the researcher project, outside all analyst workspaces; no
  point-in-time bundle document was modified; no commit or push was made.
