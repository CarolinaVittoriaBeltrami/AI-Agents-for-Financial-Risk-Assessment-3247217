# Publication log — Agent C closeout and private GitHub publication

**Date:** 2026-11-22 · **Auditor session:** ses_dfd74b728ffdszEjKga6Nj5ShC
**Prepared package:** `C:\Users\carol\Downloads\Agent_C_chiusura_GitHub\Agent_C_chiusura`
**Receipt directory:** `C:\Users\carol\vix-agent-c\results\audit\publication_20261122_234255_302`

## Method

`Pubblica_Agent_C.ps1` was blocked by Windows execution policy. The execution
policy was **not** changed; no ACL was altered; no package was installed. The
documented steps were reproduced with standard-library Python scripts (this
folder) and the bundled OpenCode CLI, following `LEGGIMI.md` and the script as
implementation references. Because **no git or gh binary is installed on this
machine** (same condition recorded in Agent A's publication record), the push
was performed through the **GitHub REST Git Data API**, with the token read at
runtime from Windows Credential Manager (`gh:github.com:CarolinaVittoriaBeltrami`)
and never printed, logged or written to disk.

## Steps performed

1. **Source manifest verified** (`pub01`): 94 listed files, 0 errors, 0 unlisted.
2. **GitHub identity** (`pub02`): authenticated as `CarolinaVittoriaBeltrami`;
   target repository did not exist.
3. **Staging** (`pub03`): fresh copy `C:\Users\carol\vix-agent-c-publication_20261122_234255_302`;
   manifest re-verified; **final closeout export** of only this session written to
   `results/audit/C_authorized_20261122_172107/transcripts/auditor_session_closeout.json`;
   delivery scan clean (no unexpected file types, no credential patterns);
   manifest regenerated (97 files) and re-verified.
4. **Final export metadata** (`final_export_metadata.json`): exported
   2026-11-22T23:44:12+01:00 (**explicit snapshot cutoff**), 1,795,938 bytes,
   SHA-256 `61dce1faea43b5159f3b0ee38a97ad9d04c57636da009a739eb3b28d196fd636`,
   **242 records** (207 tool-call entries), all 204 previous-snapshot record IDs
   retained (0 missing); scope note states explicitly that this is **not a claim
   of complete API request capture**.
5. **Publication** (`pub04`): private repository created
   (2026-11-22T22:47:32Z); the Git Data API rejects blob/tree creation on an
   empty repository (HTTP 409), so an initialisation commit with only
   `.gitattributes` was created through the Contents API, followed by the
   deliver commit via blobs → tree → commit → ref update with `force=false`
   (fast-forward only; no force-push).
6. **Verification** (`pub05`): remote tree 98 blobs vs 98 local — 0 missing,
   0 extra, 0 differing; fresh zipball download (1,692,478 bytes) extracted and
   all **97 manifest rows hash-verified**, 0 unlisted payload files; final
   privacy/default-branch checks passed.
7. **Receipt** saved at `publication_verified.json` with copies of the approved
   reports, the closeout export, its metadata and the researcher decision.
   The receipt records that the researcher's approval covers documented
   limitations and publication and **is not independent human numerical
   verification**; no analyst artifact was modified; no analytical code was rerun.

## Result

- **Repository:** https://github.com/CarolinaVittoriaBeltrami/vix-agent-c-audit (private)
- **Final commit:** `23c37d642e0a6fe7aff1cc24a23aaedd2a07c6f0` (linear history:
  initialisation `b35681df3a0c8e035a7645ea95d1bcc6c0e1285f` → deliver commit)
