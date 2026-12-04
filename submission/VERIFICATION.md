# Verification

This file records the checks **actually executed during the assembly of this
repository** (3 December 2026), their results and the limits that remain. It
distinguishes what each check establishes. The supplied files
`DOCUMENT_*.json`, `DOCUMENT_REVIEW.md` and `check_c_table_against_archives.py`
are earlier document-preparation checks, retained as historical review
evidence; they are not re-labeling of these assembly checks, and this file is
not a re-labeling of theirs.

## 1. Saved-results verifier (metric recomputation)

The committed output for the **4 December 2026 update** is
`replay/update_check_20261204/` (command:
`python submission/verify_saved_results.py --repo-root . --output-dir replay/update_check_20261204`).
The directory `replay/final_saved_results_check/` is the corresponding
historical assembly-time output of the previous commit (3 December 2026);
both are retained as evidence and neither can be reused as an output
directory.

Result: **passed** (4 December 2026 update run; the 3 December 2026
assembly run passed with the same values). The committed outputs include
`verification_summary.json` and `verified_comparisons.csv`.

| Quantity | Result |
|---|---|
| Datasets verified | 9 (3 runs × 3 thresholds) |
| Brier Scores recomputed | 45 |
| Comparison rows reconciled | 63 (including C's consolidated table, 441 numeric fields) |
| Max absolute Brier difference | 6.94e-18 |
| Max absolute comparison difference | 2.29e-16 |
| Tolerance | 1e-12 |
| Python | 3.14.6 (standard library only) |

Recomputed decision patterns (from the committed summary):
- Primary −2%: workflow 6/7 PASS with Model 3 PASS/PASS/FAIL; A 4/7 with
  PASS/PASS/FAIL; B 1/7 with FAIL/FAIL/FAIL.
- −1.5%: workflow 5/7, A 4/7, B 0/7.
- −3%: workflow 3/7 (its three non-Model-3 passing comparisons), A 0/7,
  B 0/7; all three runs' Model 3 comparisons fail at −3%.

Scope: recomputation of saved predictions' Brier Scores and reconciliation of
saved comparison rows. Not performed: bootstrap rerun, label reconstruction
from raw prices, model refitting, model loading/reapplication, or any
isolation/leakage certification.

## 2. Archive extraction and evidence placement

- `results.zip` (2,259 members) extracted so `results/…` → `evidence/results/…`;
  `audit.zip` (203 members) extracted so `audit/…` → `evidence/audit/…`, as
  required by the verifier (which then located all nine prediction, metrics
  and confirmatory-tests file sets and the consolidated table).
- Every archive path cited in `ERROR_ANALYSIS.md` Appendix A was checked to
  exist under `evidence/` (24 locators; all present, including the
  `agent_a_diagnostic_correction_20261117_184237` summaries, B's closeout
  `decisions.md`, the three `assignment_comparison_summary.csv` tables and
  S1's `b01/b02/b05` outputs).

## 3. Numerical cross-checks of the supplied English documents

Checked directly against the saved sources without modifying them; all agreed:

- B's primary Model 3 Brier equals `0.03049967927036747` in the saved table.
- Fixed/expanding benchmark Briers equal `0.03109167077594069` /
  `0.03101002599493387`.
- All seven-comparison PASS totals per threshold (6/4/1, 5/4/0, 3/0/0) match.
- Primary H1 patterns match (workflow and A PASS/PASS/FAIL; B FAIL/FAIL/FAIL).
- A's diagnostic-correction changed-assignment counts match the saved
  summaries: Model 1 264/163/880 and S&P-only 0/1/32 at −2%/−1.5%/−3%;
  Model 3 unchanged.
- The README's G5 calibration table matches the packaged risk-group data
  (workflow 299 / 25 events; A 279 / 26; B 174 / 17), which was itself
  regenerated from the saved evidence (A rows from its corrected diagnostic
  table; Model 3 assignments unchanged by that correction).
- The REFLECTION PDF is exactly one page and its text matches the Markdown
  (body within the stated 400–450-word range).

**Historical human supervision is separate from these checks.** The checks in
this file are assembly-time, script-based checks of this repository. They are
distinct from (a) the documented human procedural oversight of the supervised
workflow (decision log and closure record — see `HUMAN_OVERSIGHT.md`) and
(b) AI-assisted recomputation such as the document-review checks. No
independently and personally performed numerical recomputation by the
researcher is claimed here or anywhere in this repository.

## 4. README links, images and internal references

All 21 relative links in `README.md` (including the three figure paths under
`assets/figures/`, the packaged CSVs, `ERROR_ANALYSIS.md`,
`RESULTS_SUMMARY.md`, `REFLECTION.md`/`REFLECTION.pdf`, run directories and
`submission/` documents) resolve to existing files in this repository.

## 5. Credential and sensitivity scan

Every text file (`.md`, `.py`, `.txt`, `.csv`, `.json`, `.toml`, `.lock`, …)
in the tree was scanned for GitHub/OpenAI/Anthropic/Slack token patterns,
private-key blocks and password assignments before the first public push.
All matches were inspected individually: they are prose occurrences of the
word "password" inside historical audit transcripts and a credential-*reading*
helper that contains no credential value. No `.env` file, token, private key
or unrelated sensitive file exists in the repository. The researcher-only
data-preparation directory was excluded by design (see `PROVENANCE.md`).

## 6. Size and packaging checks

- No file exceeds 50 MB (GitHub's hard per-file limit is 100 MB).
- No Git LFS pointers, submodules, or symlinks were introduced; required
  artifacts are real bytes in the tree.
- The Blackboard ZIP is generated from the exact published commit and stored
  outside the archived tree; its SHA-256 and a fresh-download comparison are
  recorded in the publication receipt returned to the researcher (outside
  this repository, so no manifest hashes itself). Because some historical
  evidence paths exceed 260 characters, ZIP extraction compatibility depends
  on the extraction location and tool support on Windows; no universal
  Windows extraction compatibility is claimed.

## 6a. Corrections applied at the 4 December 2026 update (with evidence)

- **Snapshot `.gitignore` restoration.** The first assembly omitted the four
  snapshot-root `.gitignore` files (workflow, A, B, C) when copying the
  pinned-commit working trees. Agent A's `submission_manifest.csv` integrity
  checks therefore passed on hashes but its snapshot completeness flagged the
  missing entry. The exact bytes were restored from the pinned source commits
  (verified byte-identical) for all four snapshots; the historical manifests
  were not modified. This is Git metadata only — no model, prediction,
  evaluation output or log was affected.
- **Reporting-copy encoding fix.** `assets/data/saved_comparisons.csv` is now
  a true byte-preserving copy of
  `evidence/audit/S1_supplement_20261127_124513/outputs/
  b05_saved_comparisons_table.csv` (13,286 bytes, UTF-8 BOM retained;
  SHA-256 equal to the source). The earlier copy (13,283 bytes) had stripped
  the BOM while preserving all field values. The generator and
  `assets/data/README.md` were corrected so regeneration keeps the
  byte-preserving behaviour.
- **Robustness-figure label fix.** The robustness figure's y-axis previously
  read "Model 3 − S&P-only"; the plotted quantity is
  `Delta_BS = BS(S&P-only) − BS(Model 3)`. The axis label now states the
  explicit formula with the ×1,000 display scale. No numerical value,
  interval or decision changed; the README prose was aligned with the
  vertical-interval layout of the primary figure.
- **Portable Agent B inventory wrapper.** New
  `submission/verify_agent_b_delivery_portable.py` (clearly labelled
  assembly-time tool, frozen verifier unchanged) performs Agent B's 331-row
  delivery inventory check with cross-platform path normalization.
  Assembly-time run from the repository root: **331/331 rows matched, 0
  missing, 0 hash or size mismatches, passed**
  (`_work` output referenced in the publication receipt; the frozen
  verifier's own Windows execution remains documented in the snapshot).
- **Fresh reviewer-facing verifier command.** `REPRODUCTION.md` now documents
  `replay/reviewer_check` as the example destination; the committed
  `replay/final_saved_results_check/` is retained as historical
  assembly-time evidence for the previous commit.
- **Manifest regeneration.** `SOURCE_MAP.csv`, `FILE_INVENTORY.csv` and
  `SHA256SUMS.txt` were regenerated in a defined dependency order with one
  record per path, no stale hashes, and explicit textual exclusions for the
  self-referential manifest entries (see `PROVENANCE.md`). The final
  manifest's own SHA-256 is recorded in the external publication receipt.

## 7. Unresolved limits (kept visible, not repaired)

- The bootstrap was not rerun and labels were not reconstructed from raw
  prices; agreement is recomputation-level.
- Historical isolation, freeze timing, complete transcripts and the a07 full
  fitting rerun remain unestablished, as documented in `ERROR_ANALYSIS.md`
  and in each run snapshot's own records.
- Cross-platform reproducibility of the historical pipelines was not tested;
  only this repository's standard-library verifier and the Matplotlib figure
  script were executed during assembly (Windows).
- Missing historical A/B transcripts cannot be recreated as originals.
- `DOCUMENT_*` checks remain evidence of document preparation, not of this
  repository's remote state; the remote-state checks are the fresh-download
  verification recorded in the publication receipt.
