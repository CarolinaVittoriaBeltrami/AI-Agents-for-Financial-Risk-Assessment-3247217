# Archive Notes — How this submission was assembled

**Archival session identity:** This documentation was written on **17 November 2026**
by the researcher's dedicated archival OpenCode session (working directory
`C:\Users\carol\vix-workflow`; LLM: OpenCode / GLM-5.3-Flash Free). It is a
separate, later session from every historical analytical session documented in
the evidence. All historical dates, authors and model identities in the copied
evidence are preserved exactly as recorded; nothing in this archive attributes
archival actions to the historical sessions.

**Scope:** archival and delivery only. No analysis was rerun, no model was
refitted, no frozen file was edited, and no historical evidence was repaired
or rewritten. Originals in `C:\Users\carol\vix-workflow` and
`C:\Users\carol\my-analysis` were left untouched.

## What was done

1. Both project directories were inspected; a complete inventory was compiled.
2. All 195 evidence files were copied into this repository by the explicit
   source→destination mapping in `submission_tooling/build_archive.ps1`.
   **Every copied file was verified by SHA-256 equality between source and
   destination** at copy time; the run aborts on any mismatch. No conflict
   occurred and no file was guessed or silently overwritten.
3. Submission documentation was newly created (listed below) using values read
   directly from the saved result files at documentation time.
4. A first copy attempt contained an archival-session scripting bug that placed
   directory-entry files flat at the repository root (with SHA-256 verification
   performed against the wrong destination). It was caught by comparing the
   on-disk tree against the copy log, the tree was discarded, and the copy was
   redone with the corrected script, which now also verifies every file at its
   intended archive path and confirms there are no unexpected files. This bug
   affected only the archival session's own staging copy, never the original
   evidence.
5. Spot checks were additionally performed against values recorded in
   historical evidence: `report.md`, `metrics.csv`, `predictions_frozen.csv`,
   `evaluation_completed.json`, `delivery_manifest.json`,
   `workflow_code_model_freeze.json` and
   `workflow_prediction_freeze_recovered.json` all match their recorded hashes.
6. A Git repository was initialized in this archival copy and published as a
   **private** GitHub repository (see final delivery record below).

## Final delivery record (2026-11-17)

- **Repository:** `https://github.com/CarolinaVittoriaBeltrami/vix-workflow-supervised` (PRIVATE)
- **Branch:** `main`; initial archival commit `9f253c2ee14bf4e32ebfa04abb993bda229c372b`
- **Publication verification performed:** remote `main` points at the expected
  commit; the remote Git tree contains all 205 blobs; every remote blob SHA
  equals the locally computed blob hash (byte-identity end-to-end); key
  deliverables (README, protocol, raw data, code, report, metrics,
  confirmatory tests, frozen predictions for all three thresholds, freeze
  records, figures, transcripts, inventory) are present in the remote tree.
- **Authentication:** GitHub CLI device flow completed by the researcher in a
  separate console window; no credentials were exposed in any session
  transcript.

## Source-to-archive mapping

| Source (original location) | Archive path |
|---|---|
| `vix-workflow\{plan,AGENTS,clarifications}.md`, `pyproject.toml`, `uv.lock`, `data\README.md`, `agent_a_access_probe.txt` | repository root / `evidence\agent_a_access_probe.txt` |
| `vix-workflow\analyst_inputs\*` | `analyst_inputs/` |
| `vix-workflow\data\derived\workflow\*` | `data/derived/workflow/` |
| `vix-workflow\src\workflow\*` | `src/workflow/` |
| `vix-workflow\results\workflow\**` | `results/workflow/**` (complete tree, including transcripts) |
| `my-analysis\data\raw\*` | `data/raw/` |
| `my-analysis\src\verification\*`, `src\my_analysis\*` | `src/verification/`, `src/my_analysis/` |
| `my-analysis\results\workflow_independent_evaluation\**` | `results/workflow_independent_evaluation/**` |
| `my-analysis\workflow_final_package\**` | `workflow_final_package/**` |
| `my-analysis\{evaluate_workflow_frozen,recover_prediction_freeze}.py`, freeze JSONs, `{bias_taxonomy.md,.json}`, `audit_ontology.json`, `isolation_probe.txt` | `evidence/` |
| `my-analysis\{.python-version,pyproject.toml,uv.lock}` | `evidence/researcher_tools_env/` (historical) |
| `my-analysis\workflow_preparation_transcripts{,.zip}` | `workflow_preparation_transcripts/` + `workflow_preparation_transcripts.zip` |

## Duplicate-copy policy

Some results exist in multiple byte-identical copies (e.g., evaluated results
in `results/workflow/` installed from the independent evaluator's originals in
`results/workflow_independent_evaluation/`, and again in
`workflow_final_package/results/workflow/`). All copies were preserved as-is
because each copy belongs to a distinct evidence chain (independent evaluator
output, installed copy, final package). Spot checks confirmed byte-identity
against the recorded hashes in `workflow_final_package/delivery_manifest.json`.

## Newly created files (documentation only)

- `README.md` — submission readme (English), with values read from saved files.
- `SUBMISSION_CHECKLIST.md` — requirement → path → status mapping.
- `ARCHIVE_NOTES.md` — this file.
- `SUBMISSION_INVENTORY.csv` — file inventory (excludes itself from checksums).
- `RETROSPECTIVE_MISTAKES.md` — clearly labelled retrospective summary.
- `MISSING_ITEMS.md` — missing/unresolved evidence.
- `DATA_REDISTRIBUTION_NOTE.md` — data-source and redistribution note.
- `submission_tooling/build_archive.ps1` — the archival copy/verification script.
- `submission_tooling/copy_log.csv` — raw copy log of the archival session.
- `.gitignore` — narrow ignore list (environment/OS artifacts only).

Everything else in this repository is copied unchanged evidence.

## Exclusions (with reasons)

| Excluded | Reason |
|---|---|
| `.venv/` directories (both source projects) | Environment directories; not evidence. Locked dependencies remain available via `uv.lock`. |
| Cache/temporary files | Not evidence; none found in the inspected trees besides `.venv`. |
| `my-analysis\README.md`, `my-analysis\mistakes.md` | 0-byte placeholders; superseded by the new README and the clearly-labelled `RETROSPECTIVE_MISTAKES.md`. The 0-byte `mistakes.md` itself is documented in `MISSING_ITEMS.md`. |
| `my-analysis\researcher_notes\**` (Agent-A audit snapshot) | Excluded by explicit researcher decision for this submission; Agent A/B stages are not part of the verified workflow evidence. |
| `my-analysis\agent_a_access_probe.txt` | Duplicate of the identical `vix-workflow` copy (retained once under `evidence/`). |

## Absolute-path note

Freeze records, manifests, the decision log and transcripts contain absolute
Windows paths from the original machine. These are part of the frozen evidence
and were intentionally **not** rewritten. `evidence/researcher_tools_env/` and
this documentation record where the scripts were originally executed. No frozen
script was modified to make paths portable (see `README.md` §7).

## Known gap noticed during archival (not repaired)

The closure section of `results/workflow/decisions.md` contains the
placeholder `Recorded at: [actual date, time and UTC offset]`, which was never
filled. Per the no-rewrite rule it is preserved as-is and listed in
`MISSING_ITEMS.md`.
