# Provenance, chain of custody and verification record

This document records where every published artefact came from, which hashes
link the stages, and what this publication actually verified. It distinguishes
**demonstrated** facts from **not demonstrated** ones.

## 1. Stages and links

```
Agent B autonomous development (analyst workspace)
        │  report.md, decisions.md, models, validation outputs
        ▼
FREEZE  2026-11-19 18:57:25   freeze_manifest.json        190 files
        │  SHA-256 C19D4600…41E7D8   (test_features_released = false)
        ▼
RELEASE 2026-11-19 19:27:01   release_record.json
        │  test_features.csv  SHA-256 CBBAEE76…ACE9BFE   (outcomes_included = false)
        ▼
FROZEN PREDICTION            prediction_run_record.json
        │  primary   805CB696…9951E5
        │  thr_1p5   D8EFA503…0E0356
        │  thr_3p0   9F6FCC83…E84412
        ▼
EVALUATION 2026-11-19 19:48:51   evaluation_run_record.json
        │  SHA-256 213FE26C…F0D9   (87 files, 190 frozen artefacts unchanged)
        ▼
CLOSEOUT 2026-11-22 09:11:05   closeout_receipt.json
        │  archive SHA-256 29989ACA…1C176   331 files in inventory
        ▼
PUBLICATION (this repository)
```

## 2. Hash chain verified in this publication

| Artefact | SHA-256 | Verified |
|---|---|---|
| Closeout archive `agent_b_delivery_20261122_091105_245.zip` | `29989ACA386F649C29AF5E69FE6173128116F4D69938A6535BC682187C81C176` | recomputed, matches receipt |
| `frozen/freeze_manifest.json` | `C19D4600298B4FE3ED80CC3582A4A0EFC4009D70D649D2CF4D477F739441E7D8` | matches `freeze_manifest.sha256.txt` and `evaluation/provenance/` copy |
| `frozen/frozen_predictions/prediction_run_record.json` | `01C702F20FD9DAADA3E6BE4BA393E8592F77E09EF3166995B5D6B4028EAFA30B` | matches `.sha256.txt` and `evaluation/provenance/` copy |
| `frozen/controlled_test_inputs/release_record.json` | `6FC689590BDF780926190E791556610815F1212C9FF6A29E532EF44F7368231F` | matches `evaluation/provenance/` copy |
| `frozen/controlled_test_inputs/test_features.csv` | `CBBAEE761BF390AC869E231904D363AC981A8036BB49E47040E84FA5EACE9BFE` | matches release record |
| `frozen/frozen_predictions/primary/predictions_frozen.csv` | `805CB69636E927E40C41811B620511E9BA3F6E7C1644A7FEA73A4A2D329951E5` | matches evaluation record |
| `frozen/frozen_predictions/thr_1p5/predictions_frozen.csv` | `D8EFA503D5AA047EF1CB453B88F4F73912714A057504DB11F4959F6DB90E0356` | matches evaluation record |
| `frozen/frozen_predictions/thr_3p0/predictions_frozen.csv` | `9F6FCC83A0B9795A96E9C56DDB94AC4DCC5002268AB1536EDEE127F44DE84412` | matches evaluation record |
| `evaluation/evaluation_run_record.json` | `213FE26C1ADA1C4364843919B1478299D4421CF6B8A688E2F23215524EEBF0D9` | matches `.sha256.txt` |
| `researcher_raw/sp500.xls` | `CDF569FF50B57F31A5EA15EB14C0447452953D63C9BD4C21B215D652E5F58958` | matches evaluation `original_input_hashes` |
| `researcher_raw/VIX_History.csv` | `89D2C4F6015903FA1C86F0ACE7D37393D2EB9FD037183688EB35BDEB25B2F0B7` | matches evaluation `original_input_hashes` |
| `researcher_records/run_manifest_before_closeout.md` | `BE7118150B120CD38DC6AE2CC8C9919A80A1E4D570B1BBD6363B35B880CE504C` | matches staging record |
| `researcher_records/run_manifest_after_closeout.md` | `81FCBE21E26A38934FD738513A9BDCF2FF97ED58CEE1C811DC6ACA23DB090136` | matches receipt |

The chain is consistent: the freeze record hash is identical in the freeze
folder and in the evaluation provenance; the released test features hash is the
same in the release record, the frozen prediction record and the evaluation
inputs; each frozen prediction file hash is the one the evaluation record lists.

### 2.1 Manifest byte-prefix check

`run_manifest_after_closeout.md` is 6,420 bytes and
`run_manifest_before_closeout.md` is 5,019 bytes. The first 5,019 bytes are
**byte-identical**; exactly 1,401 bytes were appended, beginning with
`## Researcher closeout 2026-11-22T09:11:06…` and the marker
`[AGENT_B_RESEARCHER_CLOSEOUT_V1]`. No historical text was replaced.
`scripts/verify_delivery.py` re-checks this on every run.

## 3. What this publication verified

Run from a fresh checkout, `scripts/verify_delivery.py`,
`scripts/reproduce_evaluation.py` and `scripts/apply_frozen_models.py` confirmed:

1. **Inventory:** 331/331 files match `delivery_inventory.csv` by SHA-256 and
   byte size; no missing, mismatched or extra file.
2. **Sample:** the common sample rebuilt from the raw files is
   train 4,004 / validation 1,259 / test 1,255 for every threshold, with 40
   events at −2%, 82 at −1.5% and 11 at −3%.
3. **Probabilities:** the evaluated prediction table matches the reconstruction
   with a maximum absolute deviation of `5.6e-17`.
4. **Metrics:** Brier, average precision, ROC-AUC, prevalence and mean predicted
   probability match to `1.4e-17`.
5. **Bootstrap:** the block-20 intervals and the exploratory blocks 10 and 40
   match to `2.8e-17`; the `passed` flags match exactly.
6. **Alert diagnostics:** confusion counts, precision, recall and F1 at the frozen
   validation thresholds match exactly.
7. **Risk bins:** validation cut points match to `1.4e-17`; all 3,765 frozen
   per-row model bin assignments match exactly; aggregate test bins match to
   `2.8e-17`.
8. **Saved models:** re-applying the six joblib artefacts to the released
   features reproduces the frozen probabilities to `2.6e-15` worst case (isotonic
   Model 3 at −2%), with no fitting.
9. **H1 decision:** recomputing the rule reproduces "Model 3 passes 0/3" at every
   threshold, consistent with the delivered manifests.

## 4. What is **not** demonstrated

These limits are stated explicitly and are not softened anywhere in this
repository.

1. **No proof of blinding.** A SHA-256 hash proves a file did not change after
   freezing. It does not prove that the analyst never saw test outcomes. The
   separation relied on withholding `test_features.csv` and the test outcomes
   from the analyst workspace; the frozen prediction record shows
   `test_features_released = false` at freeze time, but the physical isolation
   was an access arrangement, not a formally proven sandbox.
2. **No complete provider-call transcript guarantee.** The session transcripts
   in `delivery/frozen/bundle/results/agent_b/transcripts/` are preserved as
   delivered, but their completeness with respect to every internal model-provider
   call has not been independently demonstrated.
3. **No re-selection or re-fitting was performed, by design.** Model selection,
   hyperparameter search and calibration selection are not re-executed here; only
   the frozen artefacts are applied. Their correctness therefore rests on the
   freeze record, not on this reproduction.
4. **Numerical, not byte, identity for re-applied models.** See
   `REPRODUCIBILITY.md` §4: `RandomForest.predict_proba` is not bit-stable across
   calls, and isotonic interpolation amplifies last-bit differences.
5. **Calibration figures are not regenerated.** The delivered PNGs are evidence
   from the original evaluation; matplotlib rendering is not bit-stable.
6. **`plan.md` formatting defects are preserved.** The frozen `plan.md` contains
   literal escape characters and mojibake dashes. They are left untouched to keep
   the frozen bytes intact.
7. **The −3% result is sparse.** Eleven test events cannot support a stable
   conclusion about VIX information in either direction.

## 5. Handling of secrets and excluded material

* No credentials, tokens, authentication configuration, virtual environments or
  caches are published. `.gitignore` excludes `.venv/`, `__pycache__/` and
  `verification_output/`.
* The delivered documentation was scanned for secret-like content; none was
  found. If one is later identified, the original must be retained outside the
  repository and a redacted copy documented here without printing the secret.
* Files belonging to the supervised workflow or Agent A were not accessed or
  copied to build this package.

## 6. Document roles

| Document | Role |
|---|---|
| `delivery/documentation/Report_Agent_B_procedimento_risultati.docx` | **Historical** analyst report, preserved unchanged |
| `delivery/frozen/bundle/results/agent_b/report.md` | Agent B stage-1 report (development and validation) |
| `delivery/frozen/bundle/results/agent_b/decisions.md` | Agent B decision log D-001 … D-017 |
| `docs/PUBLICATION_UPDATE.md` / `.docx` | **New**, later publication and verification note |
| `README.md`, `REPRODUCIBILITY.md`, `PROVENANCE.md` | New repository documentation |
