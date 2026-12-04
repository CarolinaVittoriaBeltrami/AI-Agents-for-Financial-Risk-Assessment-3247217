# Provenance

This file records where every substantive part of this repository comes from,
how it was copied, and which versions were selected. It was created on
3 December 2026 during the final assembly of this consolidated submission
repository. It is a new professor-facing document; it does not modify any
historical record.

## Source repositories and pinned commits

| Component | Repository | Selected commit | Committed (UTC) | Reason for selection |
|---|---|---|---|---|
| Workflow | `CarolinaVittoriaBeltrami/vix-workflow-supervised` | `f40693d2c69c9ed2b9a7cd375f9500b47c1c218c` | 2026-11-17T14:59:02Z | Reference commit named in the submission instructions; verified to be the current `main` tip ("Finalize archive notes with delivery record and refresh inventory"). No later commits exist. |
| Agent A | `CarolinaVittoriaBeltrami/vix-agent-a` | `718e63b8495716c9c57c09b54d41f097c34993c9` | 2026-11-18T15:13:29Z | Reference commit; verified as the `main` tip ("Records: post-publication verification of the published repository"). No later commits exist. |
| Agent B | `CarolinaVittoriaBeltrami/vix-agent-b-autonomous` | `30a97c7344ce2a75e931f88b807d14826004e46c` | 2026-11-22T09:08:08Z | Reference commit; verified as the `main` tip ("Document publication and remote verification of the Agent B package"). No later commits exist. |
| Agent C | `CarolinaVittoriaBeltrami/vix-agent-c-audit` | `3fbe2f4c540f56ac10f6595021eb3e4de6109cb0` | 2026-11-28T09:31:49Z | Reference commit; verified as the `main` tip (final S1 reporting correction). No later commits exist. |

All four commits were verified against the live remote during assembly using
authenticated GitHub API calls before cloning. Because each pinned commit is
also the repository's branch tip, no unreviewed newer version could displace
the reference; the "inspect later commits" rule was therefore satisfied
vacuously, and this is recorded here explicitly.

## Copy methods

1. **Runs (code and configuration snapshots).** Each source repository was
   cloned over HTTPS with Git (`git clone --depth 1`, `core.autocrlf=false`)
   after verifying the pinned commit was the remote branch tip. The working
   tree at that commit — without the `.git` directory — was copied into
   `runs/workflow/`, `runs/agent_a/`, `runs/agent_b/` and `runs/agent_c/`,
   preserving internal paths. These are **snapshots of the committed trees**;
   the Git history itself was not copied into this repository. The original
   repositories remain private and untouched; nothing in them was modified.
2. **Evidence archives.** The researcher-supplied `results.zip`
   (`C:\Users\carol\my-analysis\results.zip`, 2,259 members) was extracted so
   that every `results/...` member became `evidence/results/...`; the
   researcher-supplied `audit.zip`
   (`C:\Users\carol\vix-agent-c\results\audit.zip`, 203 members) was extracted
   so that every `audit/...` member became `evidence/audit/...`. Member paths
   were preserved verbatim, as required by
   `submission/verify_saved_results.py`. The archives themselves were not
   re-created or repacked.
3. **Process reports.** The seven original `.docx`/`.pdf` process reports were
   copied byte-for-byte from the researcher's supplied project folder into
   `evidence/reports/` under their supplied names (no renaming). The version
   suffixes used in `ERROR_ANALYSIS.md` Appendix A (for example
   `Report_workflow_VIX_italiano(3).docx`) refer to the same underlying
   report editions; the mapping is recorded in `submission/SOURCE_MAP.csv`.
4. **Protocol files.** Common files (`plan.md`, `AGENTS.md`,
   `clarifications.md`, `SKILL.md`, the data dictionary, `audit_ontology.json`,
   `bias_taxonomy.json`, `bias_taxonomy.md`, `audit_protocol.md`) were copied
   once into `protocol/`. Before copying, byte-identity across all available
   sources was verified with SHA-256 (for example, `plan.md` matched across
   the workflow repository, Agent A's protocol directory and Agent C's
   governance directory); identical originals are recorded once in
   `submission/SOURCE_MAP.csv` with all source locations.
5. **English submission documents.** `README.md`, `RESULTS_SUMMARY.md`,
   `ERROR_ANALYSIS.md`, `REFLECTION.md` and `REFLECTION.pdf` are the revised
   professor-facing documents supplied for this submission. Their numerical
   claims were re-checked against the saved evidence during assembly
   (see `submission/VERIFICATION.md`).
6. **README figures and data.** `assets/figures/`, `assets/data/`,
   `scripts/build_readme_figures.py` and `requirements-figures.txt` are new
   reporting assets generated during assembly from the saved evidence, as
   described in `assets/data/README.md` and `submission/REPRODUCTION.md`.
   No saved interval, threshold or decision was changed.
7. **Submission verification materials.** The supplied
   `submission/verify_saved_results.py`, `check_c_table_against_archives.py`,
   `DOCUMENT_*.json`, `DOCUMENT_REVIEW.md` and
   `DOCUMENT_VERIFIED_COMPARISONS.csv` are historical document-preparation
   checks; they are retained unchanged as review evidence and are not
   relabelled as verification of this new repository. New assembly-time
   documents (`SOURCE_MAP.csv`, `PROVENANCE.md`, `REPRODUCTION.md`,
   `VERIFICATION.md`, `FILE_INVENTORY.csv`, `SHA256SUMS.txt`) were added next
   to them.

## Snapshots versus retained Git history

The four `runs/` directories document the code, instructions, configurations,
frozen artifacts and run records exactly as committed in the corresponding
source repositories at the pinned commits. Git commit metadata (hash, date,
message) is recorded in the table above and in `submission/SOURCE_MAP.csv`;
per-file SHA-256 hashes are in `submission/SHA256SUMS.txt`. This repository
intentionally does not embed the source repositories as Git submodules or
attach their histories: the professor must be able to read everything
anonymously from one public place.

## Assembly repairs and policy (4 December 2026 update)

- **Snapshot `.gitignore` restoration.** The original assembly step skipped
  files named `.gitignore` while copying the pinned-commit working trees into
  `runs/`, so the four snapshot-root `.gitignore` files (workflow, A, B, C)
  were missing. Agent A's `submission_manifest.csv` lists its `.gitignore`,
  which made its snapshot completeness check flag exactly that entry. The
  exact bytes were restored from the pinned source clones
  (`vix-workflow-supervised@f40693d2…`, `vix-agent-a@718e63b8…`,
  `vix-agent-b-autonomous@30a97c7…`, `vix-agent-c-audit@3fbe2f4…`) and
  verified byte-identical. The historical manifests were left unchanged.
  This affects Git metadata only; no analytical artifact changed.
- **Byte-preserving reporting copy.** `assets/data/saved_comparisons.csv` is
  now a byte-identical copy (including UTF-8 BOM) of C's consolidated table;
  the earlier copy had stripped the BOM. The generator was corrected so
  regeneration preserves bytes.
- **Deliberate non-deletion.** The tree intentionally retains superseded
  versions, nested historical archives and duplicated evidence chains (for
  example, evaluated outputs inside both the extracted archives and the run
  snapshots, and review/fresh-download ZIPs inside historical publication
  records). Deleting them could break historical manifests, references and
  provenance, so instead of risky deletion the repository provides concise
  navigation from the root README ("Where to start reading") and the
  current-versus-superseded guidance there. No historical file was deleted
  in this update, and no new exclusion was introduced beyond those listed
  above.

## Intentional duplications (kept deliberately)

Some evaluated outputs exist both in `evidence/` (extracted from the supplied
archives, the verification-mandated location) and inside the `runs/`
snapshots (for example, Agent C's `results/audit/` trees, the workflow's
independent evaluation copies and the workflow final package). Each copy
belongs to a distinct evidence chain — an archive extraction whose members the
verification script locates by fixed paths, versus a committed repository
state — and was preserved as-is, mirroring the duplicate-copy policy of the
workflow archive. No copy was modified to match another.

## Intentional exclusions

| Excluded | Reason |
|---|---|
| `.git` directories of the four clones | Snapshots only; the original repositories remain the canonical history. |
| `.venv/` environment directories | Environments are reproducible from the committed `uv.lock`/`pyproject.toml` files; copying them would duplicate multi-GB caches. |
| `C:\Users\carol\vix_private_prepared\**` (researcher-only data preparation) | Researcher-controlled release artifacts, outside the analyst evidence chain; the frozen predictions reference the test-feature release through recorded provenance only. |
| Supplied ZIP downloads kept as ZIPs (`REPO-3247217.zip`, downloaded zipballs) | The documented packages were extracted; re-adding the outer ZIPs would duplicate content. Historical inner archives that are themselves evidence members (review zips, fresh-download zipballs inside `audit.zip`) are retained inside the extracted evidence because they are part of the historical records. |
| Historical originals' translations | Historical documents (including Italian reports and decision logs) are preserved in their original language; English companions live outside the frozen directories. No historical record was translated in place. |
| `my-analysis` 0-byte placeholders (`README.md`, `mistakes.md`, `workflow_prediction_freeze.json`) | The 0-byte freeze record is retained inside the workflow snapshot (`runs/workflow/evidence/`) as failed-write evidence, as documented in that snapshot's `MISSING_ITEMS.md`. The placeholders superseded by archival documentation are documented in the snapshot, not duplicated at this repository's root. |

## Credentials and sensitive material

Before the first public push, every text file was scanned for token,
API-key and private-key patterns, and archive members were excluded from the
`.env`-style content (none exist in the copied sources). The scan flagged only
prose/code matches — the literal word "password" inside audit transcripts and
a credential-*reading* helper (`audit/publication_scripts/pubgh.py`) that
contains no credential value. No `.env` files, tokens, passwords or unrelated
sensitive material are present. The researcher-only data-preparation directory
was excluded entirely (see the table above).
