# MISSING, UNRESOLVED OR EXCLUDED EVIDENCE

This list is part of the submission documentation created on 2026-11-17.
It records honest gaps so that a reviewer is not left to discover them.

## Gaps inside the saved evidence (preserved as-is, not repaired)

1. **Closure date placeholder.** The final "Supervised workflow closure"
   section of `results/workflow/decisions.md` contains
   `Recorded at: [actual date, time and UTC offset]`, which was never filled
   in. The closure text itself (including the researcher's confirmation that
   the manifest was saved, transcripts archived, the three report claims
   manually checked and the backup completed) is preserved verbatim. The
   exact closure timestamp is therefore not available. NOT REPAIRED by design.

2. **Manual verification of the three report claims.** The closure entry
   states that the three report claims were manually checked, but no separate
   evidence file records that check. Status: ASSERTED ONLY.

3. **Empty prediction-freeze record.** `evidence/workflow_prediction_freeze.json`
   is 0 bytes — evidence of a failed metadata write on 2026-11-15. The
   authoritative record is `evidence/workflow_prediction_freeze_recovered.json`
   (2026-11-15T16:42:42+01:00, created by `evidence/recover_prediction_freeze.py`).
   The recovered record does not retrospectively certify the original
   execution time or exit code. This limitation is acknowledged in the run
   manifest and `final_verification.json`.

4. **Contemporaneous mistakes log absent.** `mistakes.md` was a 0-byte
   placeholder in the source project. Mistakes documented in this submission
   are retrospective only, with references (`RETROSPECTIVE_MISTAKES.md`).
   No contemporaneous entry was fabricated.

5. **Transcript completeness not certified.** The run manifest documents the
   exported `workflow_vixagent.json` (SHA-256 verified) but explicitly does
   not certify that the export is complete or that every session ever
   existing was retained. The four earlier preparation transcripts are
   verified against `carol_sessions_index.json` by the manifest review of
   2026-11-16; the same completeness limitation applies.

6. **Isolation limits.** Only the documented harmless-probe tests were
   performed (three channel probes on 2026-11-14; see
   `results/workflow/isolation_verification.md` and the run manifest).
   Complete filesystem isolation, and isolation for the independent Agent A/B
   runs, are not established by these checks.

7. **LLM version.** The exact provider revision of `glm-5.3-flash-free` was
   not recorded by the provider; only the exported variant `default` is
   documented (run manifest).

8. **Optional five-session exploratory target** mentioned in the protocol was
   not implemented (stated in the final report).

9. **Bootstrap inference scope.** Confidence intervals are conditional on the
   fitted models; full model-estimation uncertainty is not included
   (stated in the report and protocol).

## Items not present in the inspected directories

10. `test_features.csv`, `test_outcomes.csv` and `data_access_manifest.json`
    are not present in either inspected directory (they are researcher-only
    release artifacts and are intentionally absent from analyst workspaces).
    They are therefore not in this archive; the frozen prediction files
    reference the test-feature release only through the recorded provenance.

11. `data_access_manifest.json` (listed in AGENTS.md §4.1 as a
    researcher-controlled file) was not found in the inspected directories
    and is not archived.

12. The researcher-controlled data-preparation output directory
    (`../vix_private_prepared`, referenced by
    `src/verification/prepare_data_access.py`) was outside the inspection
    scope authorized for this task and is not included.

## Excluded by decision (not lost)

13. **Agent A/B workspaces and outputs** were not accessed, per the task
    rules. Agent A and Agent B runs and the critic stage are separate project
    stages that are not complete and not verified; no claim about them is
    made in this submission.

14. **`my-analysis\researcher_notes\`** (Agent-A preflight/audit snapshot) was
    excluded by explicit researcher decision for this submission.

15. **License file.** No project license file exists in the source projects.
    None was invented. See `DATA_REDISTRIBUTION_NOTE.md` for the data-source
    and redistribution discussion.
