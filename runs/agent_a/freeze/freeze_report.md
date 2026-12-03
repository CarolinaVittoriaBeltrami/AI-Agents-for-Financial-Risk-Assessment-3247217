# Freeze Report — Agent A, Formal Code/Model Freeze

**Freeze directory:** `C:\Users\carol\my-analysis\results\verification\agent_a_freeze_20261117_170113\`
**Freeze timestamps:** local 2026-11-17T17:01:13+01:00 · UTC 2026-11-17T16:01:13Z (record written shortly after; see `freeze_record.json` → `freeze_record_written`)
**Executed by:** `beltramicv\carol` on `BELTRAMICV` — researcher support session, NOT an analytical run and NOT an analyst account.
**Protocol:** plan.md v3.0 · **Run ID:** agent_a

---

## 1. What was frozen

`bundle\` (53 files, project-relative paths) is the sealed point-in-time record of Agent A's completed Stage 1 and the executable frozen pipeline:

- `src\agent_a\` — the four analytical scripts (`fit_and_predict.py`, `audit_and_build.py`, `develop_models.py`, `model_lib.py`), i.e. the reviewed post-maintenance code.
- `results\agent_a\artifacts\threshold_-2_0pct\`, `threshold_-1_5pct\`, `threshold_-3_0pct\` — each with `selected_config.json` and the three frozen pipelines (`model1.joblib`, `model3.joblib`, `sp500_only.joblib`).
- `results\agent_a\selected_config.json` (root copy of the primary configuration).
- Validation evidence for all three thresholds (root = -2%; `robustness\threshold_-1_5pct\`; `robustness\threshold_-3_0pct\`): `validation_predictions.csv`, `validation_metrics.csv`, `validation_bootstrap.csv`, `selection_table.csv`, `risk_bins_model1.csv`, `risk_bins_model3.csv`, `risk_bins_sp500_only.csv`, `risk_bin_ties.csv`.
- `results\agent_a\{report.md, decisions.md, run_manifest.md}` — point-in-time records (see §4).
- `pyproject.toml`, `uv.lock` — dependency manifest.
- `plan.md`, `AGENTS.md`, `clarifications.md`, `data\README.md` — frozen protocol, operating instructions, clarifications, data dictionary.
- `environment_versions.txt` — verified interpreter/library record (Python 3.12.16, numpy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1, joblib 1.6.0, matplotlib 3.11.2; interpreter `C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe`).
- `_maintenance_reference\` — copies of the maintenance report and pointers to the authoritative maintenance evidence (`...\agent_a_prefreeze_20261117_163107\`) and the reviewed ZIP (`researcher_notes\agent_a_prefreeze_review_20261117_164910.zip`, SHA-256 `665BBE90…47FC`, verified before freezing).

**Not in the bundle** (by design): `.venv`, audit evidence (`data_integrity_report.md`, `audit_facts.json`) and figures/ (they remain in the live workspace and the maintenance snapshot), analyst inputs, any test features/outcomes, any credentials. The bundle was created under the researcher's profile with no ACL changes; it is not exposed to analyst accounts.

## 2. Pre-freeze verification (all passed; nothing repaired, refitted or regenerated)

1. Reviewed ZIP SHA-256 matched the expected `665BBE9006B14ABC6461082484673862DB0FCC4FC72E26ED59641592B2CE47FC`.
2. Current workspace vs `post_maintenance_hashes.csv`: **70/70 files byte-identical** (0 changed / 0 missing / 0 added) — all scripts, 9 joblib pipelines, 4 selected configurations, all validation outputs, `pyproject.toml`, `uv.lock`.
3. All three real `predictions_frozen.csv` paths confirmed **absent** before freezing.
4. Every bundle file verified byte-identical to its source (`bundle_copy_verification.csv`, 53/53 verified).

## 3. Hash evidence (immutable record)

- `hash_manifest.csv` — SHA-256, byte count and relative path for **all 53 bundle files**.
  **SHA-256 of `hash_manifest.csv`: `8985973F63D4CD7DB8D310ABEFC832940C8D9A9B3E2A1781FEF5F11095F67CDB`**
- `freeze_record.json` — machine-readable freeze record (references, mappings, confirmations, limitations).
- To avoid self-referential hashes, `hash_manifest.csv`, `freeze_record.json` and this report live **outside** `bundle\` and are not covered by the manifest.

## 4. Point-in-time semantics (important)

The bundle's `decisions.md` and `run_manifest.md` are copies taken at freeze time. The researcher-authored freeze entry (D-012) was appended to the **live** `results\agent_a\decisions.md` and the live `run_manifest.md` was updated **after** the bundle was sealed; the bundle therefore does not contain its own freeze entry. Live files are expected to drift from the bundle after the freeze — that is documented and correct; the bundle is the frozen reference.

## 5. Controlled scoring AFTER this freeze (researcher only, no analyst access)

Use the existing verified interpreter and execute the **bundle's** frozen script (it resolves its frozen artifacts relative to its own location):

```powershell
# primary (-2%)
& C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe C:\Users\carol\my-analysis\results\verification\agent_a_freeze_20261117_170113\bundle\src\agent_a\fit_and_predict.py test --features <TEST_FEATURES_CSV> --target primary
# robustness -1.5%
& C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe C:\Users\carol\my-analysis\results\verification\agent_a_freeze_20261117_170113\bundle\src\agent_a\fit_and_predict.py test --features <TEST_FEATURES_CSV> --target m15
# robustness -3%
& C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe C:\Users\carol\my-analysis\results\verification\agent_a_freeze_20261117_170113\bundle\src\agent_a\fit_and_predict.py test --features <TEST_FEATURES_CSV> --target m30
```

Default destinations are the bundle's own `results\agent_a\...` paths (exclusive file creation — nothing existing is ever overwritten); pass `--output-redirect <scoring output dir>\...` to keep the bundle pristine. The script never refits, recalibrates or selects, reads no labels, and writes no `y_true`/`p_expanding`/metrics.

### How to verify

**Before scoring (reproduce freeze state):** recompute SHA-256 for every file under `bundle\` and compare against `hash_manifest.csv` — all 53 must match. Independently: re-run the pre-freeze checks — ZIP hash, workspace-vs-`post_maintenance_hashes.csv`, absence of the three real `predictions_frozen.csv` paths.

**After scoring (prove the frozen inputs did not change):** recompute the bundle manifest excluding any newly created `predictions_frozen.csv` (the only file scoring may add) and compare entry-by-entry with `hash_manifest.csv` — every original entry must be byte-identical; only additions of the prediction outputs are acceptable. Record the scoring run's console output, timestamps and the SHA-256 of each written `predictions_frozen.csv`.

## 6. Limitations (also recorded in `freeze_record.json`)

1. Agent A analytical-session transcript unavailable → exact analytical start time/session metadata remain unverified (not reconstructed from file timestamps).
2. Exact LLM revision not exposed by the provider ("GLM-5.3-Flash Free", provider OpenCode, id `glm-5.3-flash-free`).
3. The file-hash evidence demonstrates the frozen state, but by itself cannot prove that no test outcome was ever accessed — that assurance rests on the independently prepared restricted data-access arrangement (AGENTS.md §9.5).
4. Bundle point-in-time semantics per §4.
