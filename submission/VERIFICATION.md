# Verification

This file records the checks **actually executed during the assembly of this
repository** (3 December 2026), their results and the limits that remain. It
distinguishes what each check establishes. The supplied files
`DOCUMENT_*.json`, `DOCUMENT_REVIEW.md` and `check_c_table_against_archives.py`
are earlier document-preparation checks, retained as historical review
evidence; they are not re-labeling of these assembly checks, and this file is
not a re-labeling of theirs.

## 1. Saved-results verifier (metric recomputation)

Command, run from the assembled repository root:

```
python submission/verify_saved_results.py --repo-root . --output-dir replay/final_saved_results_check
```

Result: **passed.** The committed outputs are
`replay/final_saved_results_check/verification_summary.json` and
`verified_comparisons.csv`.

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
- The REFLECTION PDF is exactly one page and its text matches the Markdown.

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
  this repository, so no manifest hashes itself).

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
