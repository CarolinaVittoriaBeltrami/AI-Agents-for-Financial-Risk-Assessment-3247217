# Review of the English Submission Documents

## Scope

This record concerns preparation of the English documents on 1 December 2026. It is not a receipt for a newly published GitHub repository. The complete repository must still be assembled and verified using the accompanying OpenCode prompt.

The review read the attached workflow, A, B and complete C process reports, together with the original evaluation members of `results.zip` and the final supplementary audit members of `audit.zip`. Primary numerical tables in the results summary were generated from the saved evaluation CSVs, rather than copied from older narrative reports.

## Checks completed

| Check | Result | Supporting file |
|---|---|---|
| Nine evaluated prediction datasets | Schema, finite probabilities, dates, counts and cross-run consistency checked | `DOCUMENT_NUMERICAL_CHECKS.json` |
| Brier recomputation | 45 scores agree; maximum absolute discrepancy approximately 6.94e-18 | `DOCUMENT_NUMERICAL_CHECKS.json` |
| Saved comparison consistency | 63 Delta_BS/BSS/decision comparisons agree within 1e-12; maximum discrepancy approximately 2.29e-16 | `DOCUMENT_NUMERICAL_CHECKS.json` |
| C consolidated table versus original saved CSVs | 63 rows, 441 numerical values, 63 decision flags and 315 integer metadata values; no conflicts; direct maximum discrepancy zero | `DOCUMENT_C_TABLE_CHECK.json` |
| Bias matrix | 52 rows: 38 no-identifiable, 13 not-assessable, one suspected; no supported attribution | Original `bias_coverage_v2.csv` in the audit evidence |
| Reflection structure | Five body paragraphs: 67, 108, 69, 105 and 72 words | `REFLECTION.md` |
| Reflection length and PDF | 421 body words, excluding title/metadata/references; exactly one A4 page; body matches Markdown; rendered page visually inspected | `REFLECTION.pdf` |
| Source authority | Main audit v3, methodological v2 sections retained by v3, corrected test v3 and bias matrix v2 distinguished | `ERROR_ANALYSIS.md` and `README.md` |

The primary results tables preserve full-precision sources and display rounded values. The 63-row verification CSV records source members for each comparison.

## Reproduce the numerical review

With the original attached archives:

```bash
python submission/verify_saved_results.py --source-zip results.zip --output-dir replay/document_archive_check
python submission/check_c_table_against_archives.py --results-zip results.zip --audit-zip audit.zip --output replay/document_c_table_check.json
```

For the completed repository, containing the prescribed evidence paths:

```bash
python submission/verify_saved_results.py --repo-root . --output-dir replay/document_repository_check
```

Each destination must be new. The source archives and frozen outputs are read-only inputs. The numerical checker was exercised against the ZIP and a canonical evidence-directory fixture. Both modes passed, and an existing destination was rejected without overwriting it.

## What these checks do not establish

They do not reconstruct outcome labels or the immediate-next-session market calendar from raw prices, rerun bootstrap draws, fit models, regenerate original predictions, establish historical freeze order or isolation, certify complete transcripts or provider API logs, or constitute independent human numerical verification. Original audit evidence supplies separate checks with its own stated scope.

The README describes the target layout for the consolidated repository. Links into the evidence, run snapshots and assembly-generated source map must be checked after assembly. A document-only package is not the complete repository ZIP required by Blackboard.

## Conceptual reading references

The reflection uses Anthropic's *Effective context engineering for AI agents* (29 September 2025) and Chip Huyen's *Agents* (7 January 2025) as conceptual connections. Their original webpages were checked. This does not certify that they are the exact items in a syllabus that was not supplied.
