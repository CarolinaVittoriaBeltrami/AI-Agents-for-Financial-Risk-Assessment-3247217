# Scoring Report — Agent A, Researcher-Controlled Frozen Test Predictions

**Freeze directory:** `C:\Users\carol\my-analysis\results\verification\agent_a_freeze_20261117_170113\`
**Scoring-evidence directory:** `...\agent_a_freeze_20261117_170113\scoring_20261117_171637\`
**Executed by:** `beltramicv\carol` on `BELTRAMICV` — researcher support session (not the analyst account, not an analytical run).
**Protocol:** plan.md v3.0 · **Run ID:** agent_a
**Machine-readable record:** `prediction_freeze_record.json` (same directory)

---

## 1. Feature provenance and release

- **Preparation was NOT needed.** The already-prepared researcher package was located and verified; `prepare_data_access.py` was **not** re-run.
- **Source:** `C:\Users\carol\vix_private_prepared\RESEARCHER_ONLY_DO_NOT_SHARE\test_features.csv`
  (found via the exact authorized candidate path; the earlier in-`my-analysis` search was scoped per instruction and correctly found nothing).
- **Release verification chain:**
  1. Preparation manifest `...\RESEARCHER_ONLY_DO_NOT_SHARE\data_access_manifest.json` (created 2026-11-10T17:55:10Z) records the feature SHA-256 `cbbaee761bf3…e9bfe`.
  2. Source file hashed twice via .NET shared read (the file was held open by another process): both reads gave `cbbaee76…e9bfe` — **matches the preparation manifest exactly**.
  3. Controlled copy written to the scoring-evidence directory; copy SHA-256 and byte count (153,442) **identical** to the source.
  4. All four analyst-input files (`train_validation.csv`, `sp500_history_to_2020.csv`, `vix_history_to_2020.csv`, `INPUTS_README.md`) hash-match **both** the preparation manifest **and** Agent A's approved workspace inputs (`C:\Users\vixagent_a\vix-agent-a\analyst_inputs\`).
- **Release timestamp:** 2026-11-17T17:16:37+01:00.
- **Containment:** features live only under the researcher profile (`C:\Users\carol\…`); no ACL changes; nothing copied into the live Agent A workspace. `test_outcomes.csv` was never opened, displayed or evaluated (its recorded hash in the manifest was not even used for verification — the file stays sealed).
- **Schema validation** (`validate_features_schema.py`, structural aggregates only): **PASSED** — 1,255 rows (= preparation manifest test partition); exact 7-column feature-only schema; 0 date-parse failures; feature dates 2020-12-31…2025-12-30 (boundary 2020-12-31 valid per frozen rule); outcome dates 2021-01-04…2025-12-31 (frozen test window); dates unique and chronological; pairs unique; 0 non-finite numeric cells; no outcome-like columns. No feature values were printed.

## 2. Pre-scoring verification

- `hash_manifest.csv` SHA-256 matched `8985973F63D4CD7DB8D310ABEFC832940C8D9A9B3E2A1781FEF5F11095F67CDB`.
- All **53/53** bundle files re-verified against the manifest (0 mismatches) immediately before scoring.
- All three intended bundle output paths confirmed **absent** before scoring (exclusive creation — nothing could be overwritten).

## 3. Frozen scoring execution (three runs, no development)

Interpreter: `C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe` with `-B`; script: **the bundle's own** `src\agent_a\fit_and_predict.py` (loads the bundle's frozen pipelines/configs; default outputs inside the bundle; no `--output-redirect`; nothing installed/changed).

| Target | Threshold | Start | End | Exit | Log |
|---|---|---|---|---|---|
| primary | −2.0% | 17:17:18+01:00 | 17:17:20+01:00 | **0** | `run_primary.log` |
| m15 | −1.5% | 17:17:26+01:00 | 17:17:29+01:00 | **0** | `run_m15.log` |
| m30 | −3.0% | 17:17:34+01:00 | 17:17:37+01:00 | **0** | `run_m30.log` |

Each run loaded its frozen configuration and pipelines from the bundle, reported `1255/1255` rows (none added/removed, sorted by outcome_date), explicitly wrote **no `y_true`, no `p_expanding`, no metrics**, and confirmed `final refit on train+validation: False`.

## 4. Frozen-prediction outputs (verified and frozen)

| Target | Path (under `bundle\`) | Rows | Bytes | SHA-256 | Written |
|---|---|---|---|---|---|
| primary | `results\agent_a\predictions_frozen.csv` | 1,255 | 128,858 | `6534332C48A270CD3EC693EA89A0B6394B1CD453A267A75B91FC7CFC617C5B96` | 2026-11-17T17:17:20+01:00 |
| m15 | `results\agent_a\robustness\threshold_-1_5pct\predictions_frozen.csv` | 1,255 | 128,497 | `549AF247A059A28F95B7A506DF4482BA581CEB14F5F72C84F6D4FC6A23BB612F` | 2026-11-17T17:17:28+01:00 |
| m30 | `results\agent_a\robustness\threshold_-3_0pct\predictions_frozen.csv` | 1,255 | 134,550 | `84153806E9F03F3C24EEEC6BAA97AA027DAE6C1B10C98BDD036B632EADEC9F9F` | 2026-11-17T17:17:37+01:00 |

Output verification (`verify_frozen_outputs.py`, log `output_verification.log`) — **ALL_OUTPUTS_VERIFIED: True** for each file:
exactly the 6 columns `feature_date, outcome_date, p_fixed, p_sp500_only, p_model1, p_model3`; rows and (feature_date, outcome_date) pairs match the controlled input exactly; dates unique and chronological; outcome after feature in all rows; all probabilities finite and within [0,1]; no `y_true`/`p_expanding`/metric columns.

## 5. Post-scoring bundle integrity

- Original **53/53** bundle files re-verified against the untouched manifest: **0 mismatches**.
- New bundle files: **exactly the three** `predictions_frozen.csv` files listed above; nothing else added; no existing file modified.
- `hash_manifest.csv` **not** regenerated (its digest remains `8985973F…67CDB`); the three new CSVs are intentionally outside the original manifest.

## 6. Safeguards honoured

No development, fitting, refitting, recalibration, selection, installation or code repair. No test outcomes opened. Evaluator not run and not modified. No protected data in the live analyst workspace. No commit or push. Partial failures: none — all three runs succeeded on first attempt; no retries were needed.

## 7. Limitations

1. Agent A analytical-session transcript unavailable; exact start time/session metadata remain unverified.
2. Exact LLM revision not exposed by the provider.
3. File-hash evidence demonstrates the frozen state but cannot alone prove no test outcome was ever accessed (AGENTS.md §9.5 assurance rests on the independent data-access arrangement).
4. Exact next-trading-session correspondence of `outcome_date` is the independent evaluator's responsibility using its authoritative calendar (frozen script's own note).
5. The feature source was held open by another process during release; shared-read hashes were stable and matched the preparation manifest, so content identity is established; the locking process was not identified.
6. Bundle `decisions.md`/`run_manifest.md` are point-in-time freeze copies; the scoring entry (D-013) was appended only to the LIVE documents.

## 8. Next step (researcher only)

Independent evaluation via `src/verification/evaluate.py` against the three frozen prediction files, with the pre-specified SHA-256/hash evidence above. No H1 conclusions are drawn here.

TEST PREDICTIONS FROZEN — AWAITING INDEPENDENT EVALUATION.
