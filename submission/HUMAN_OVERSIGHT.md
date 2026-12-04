# Human Oversight — What the Project Records

This short summary describes the human oversight that the project evidence
already documents. It does not create new evidence and does not upgrade any
recorded confirmation into an independently recomputed numerical result.
Historical originals are quoted or linked, never modified.

## 1. The supervised workflow ran step by step under human supervision

The workflow component was deliberately conducted stage by stage with the
researcher reviewing, deciding and authorizing. The workflow's decision log
(`runs/workflow/results/workflow/decisions.md`, entries DEC-001 through
DEC-013 plus the closure section) records each stage with an explicit
"Human approval required" field and, where approval was needed, the
researcher's authorization (recorded as summarized verbatim text). Examples:

- **DEC-001/DEC-002** — authorization of the first data-audit script
  execution, with its exact scope, permitted writes and prohibition of
  repairs or retries.
- **DEC-003–DEC-005** — authorizations for creating, correcting and
  synthetically verifying the integrity-audit script, with real inputs
  explicitly withheld until a separate execution approval (DEC-006/DEC-007).
- **DEC-008** — the researcher approved the modelling plan with final
  substantive choices (logistic models, C grid, no post-hoc calibration,
  training-only final fits, validation used for selection only, seed 20595)
  and removed claims the evidence did not support.
- **Closure section** — "The researcher confirms that the updated manifest
  was saved, manually checked, and the final backup was completed."
  (`Recorded at:` placeholder was never filled; see `MISSING_ITEMS.md`.)

The workflow snapshot's own records state the same role:
`SUBMISSION_CHECKLIST.md` (item 32) and `MISSING_ITEMS.md` (gap 2), and the
preparation report `evidence/reports/Report_workflow_VIX_italiano.docx`.

## 2. Autonomous agents under authorized boundaries

Agents A and B worked autonomously by design inside dedicated accounts,
workspaces and access restrictions. The researcher's human role there is
documented as arranging the controlled test-feature release and independent
evaluations, requesting maintenance and corrections (for example A's
prefreeze review D-011 and B's benchmark and serialization repairs), and
approving or withholding deliveries. This is oversight of arrangement and
acceptance, not step-by-step authorization of each analytical action.

## 3. Three verification activities, kept distinct

| Activity | Status in the recorded evidence |
|---|---|
| **A. Human procedural oversight and approval** | Documented for the workflow (decision log, closure) and for researcher-arranged evaluation, maintenance and delivery stages of A and B. |
| **B. Numerical checks executed through scripts or AI-assisted tools** | The workflow's synthetic audit checks (e.g. 144/144 assertions in DEC-005) and pipeline verification; the independent evaluator's numerical verification (`final_verification.json`, PASS, 37 generated files, max metric difference 1.1e-16); Agent C's audit recomputation; the later document checks (`DOCUMENT_*.json`, `verify_saved_results.py`). All script- or AI-assisted. |
| **C. A separate numerical recomputation personally performed by the researcher** | The closure section records the researcher's confirmation that "the three report claims were manually checked". `SUBMISSION_CHECKLIST.md` item 32 marks this **ASSERTED — no separate evidence file** records that check (see `MISSING_ITEMS.md` gap 2). Beyond this confirmation, no evidence documents a personally performed recomputation of the headline results. |

## 4. The precise remaining gap

The project's limitation is narrow and specific: the absence of **separately
evidenced numerical verification personally performed by the researcher**
(activity C). It is *not* the absence of human control — activity A is
documented as described above. Conversely, activity A and the closure's
manual-check confirmation must not be presented as evidence that a headline
Brier Score was independently recomputed by hand; no record supports that
stronger claim, and none is made here.

## 5. Where to verify

- Workflow decision log and closure: `runs/workflow/results/workflow/decisions.md`
- Checklist and gap statements: `runs/workflow/SUBMISSION_CHECKLIST.md` (item 32),
  `runs/workflow/MISSING_ITEMS.md` (gaps 1–2)
- Run manifest and transcript verification:
  `runs/workflow/results/workflow/run_manifest.md`
- Independent evaluator verification:
  `runs/workflow/results/workflow/final_verification.json`
- Assembly-time checks of this consolidated repository:
  `submission/VERIFICATION.md` (distinct from the historical supervision above)
