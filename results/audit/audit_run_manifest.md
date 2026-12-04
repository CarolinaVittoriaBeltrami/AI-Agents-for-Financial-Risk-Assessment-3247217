# Run Manifest — Agent C audit

## Run identification

- **Run ID:** C_authorized_20261122_172107
- **Agent role:** Agent C — critical auditor
- **Execution mode:** Supervised audit (human authorization 2026-11-22, recorded verbatim in `decisions.md` DEC-002)
- **Research protocol:** plan.md v3.0
- **Operating instructions:** AGENTS.md v5.0; auditor skill `audit-vix-analysis` (file `15-SKILL.md`); audit protocol `audit_protocol.md` v1.0 (approved 2026-11-22)
- **Start date and time:** 2026-11-22T17:21:07+01:00
- **Audited runs:** workflow, agent_a, agent_b (supplied copies under `inputs/`, verification records under `inputs/verification/`)

## AI model information

- **Platform:** OpenCode
- **LLM provider:** opencode (as exposed by the application)
- **LLM model:** GLM-5.3-Flash (exported model ID `opencode/glm-5.3-flash`; session harness may expose variant `free` — recorded as exposed, not inferred)
- **LLM model version:** Version not exposed by provider.
- Note: the auditor uses the same LLM family as the supervised workflow and Agent A (`glm-5.3-flash[-free]`); self-preference bias (B13) risk is acknowledged and recorded in the report.

## Python environment

- **Interpreter:** `C:\Users\carol\AppData\Roaming\uv\python\cpython-3.12.16-windows-x86_64-none\python.exe` — CPython 3.12.16, launched directly; **no `uv run`, no `.venv` creation, no package installation/synchronization** (DEC-003)
- **Libraries used:** Python standard library only (csv, json, hashlib, math, statistics, datetime, zipfile, re, os)
- **Random seed:** 20595 (per protocol; used in the bootstrap recomputation)
- **Known environment limitation:** `C:\Users\carol\.local\bin\python3.12.exe` is blocked by Windows application-control policy (os error 4551); not used, not altered.

## Assigned input and output directories

- **Inputs (read-only):** `plan.md`, `AGENTS.md`, `data/README.md`, `clarifications.md`, `bias_taxonomy.json`, `audit_ontology.json`, `15-SKILL.md`, `inputs/{workflow,agent_a,agent_b}/`, `inputs/verification/`, `data/raw/sp500.xls`, `data/raw/VIX_History.csv` (read-only, post-freeze audit authorization)
- **Outputs:** `results/audit/C_authorized_20261122_172107/` and `audit_protocol.md` (root; newly created)

## Isolation-test result

Not applicable: Agent C does not perform analyst development. Isolation is
audited as a documented claim, not re-tested.

## Prohibited actions (per authorization)

- No access to `test_features.csv`, `test_outcomes.csv`, `data_access_manifest.json`.
- No a07 (analyst pipeline re-execution), no refitting/tuning/recalibration.
- No modification of independent evaluators or original artifacts.
- No external or remote checks (repositories are assessed from records only).

## Status

Audit in progress; check scripts a01–a06, a08 authorized and pending execution.

---

## Update 1 — 2026-11-22T20:10+01:00 (review package v1)

Initial audit completed (a01–a06, a08, a09); review package
`review_package_C_authorized_20261122_172107.zip`
(SHA-256 `54D9B05DF3F34A03BC16FC209A7369CCD247BBA99548353A7F7DBECB4E701556`)
created. DEC-006…DEC-011 record all corrections made during execution,
including Agent C's own errors.

---

## Update 2 — 2026-11-22T21:00+01:00 (focused correction; DEC-012)

Applied per the researcher's focused-correction instruction:

- **Risk-bin reconciliation resolved** (a11a/a11b, V36): root cause = a06 read
  probabilities from the evaluated CSV (16 significant digits) while the
  evaluator and `correct_risk_bins.py` use the full-precision frozen CSV;
  agent_a −3% p_model1 bin1=675/bin3=207 and every other saved aggregate now
  reproduce exactly (295 rows, 0 mismatches), with rules traced to
  `evaluate.py` L318 (bisect_right) and `correct_risk_bins.py` (bisect_left,
  frozen side="left") — no empirical tie-rule choice.
- **Documentation:** consolidated `audit_report_v2.md` (v2.0) created;
  `audit_report.md` (v1.0 + addendum) preserved. Superseded RNG caveat removed
  from conclusions; mtime-based chronology inference withdrawn.
- **Structured records:** `audit_records_v2.json` with the unified registry
  V01–V38(+V01b) consistent with `outputs/check_results.csv`; reference
  resolution validated by a12 (0 errors).
- **Session evidence:** auditor session identified in the local OpenCode store
  — `ses_dfd74b728ffdszEjKga6Nj5ShC` ("Agent C- Audit"), created
  2026-11-22T10:16:52+01:00, 181 message rows, model as exposed by the store:
  **`opencode-go/glm-5.3-flash`** (this corrects the earlier "opencode /
  GLM-5.3-Flash" wording in the header above; the store value is recorded as
  exposed). No export exists; completeness `non verificabile` until the
  researcher exports the session (step documented in `human_review_queue.md`).
- **New package:** `review_package_v2_C_authorized_20261122_172107.zip`
  (SHA-256 printed in `outputs/a13_log.txt`); the v1 ZIP is preserved.

All human-verification decisions remain pending.

---

## Update 3 — 2026-11-22T23:59+01:00 (closeout corrections; DEC-013)

Applied per the researcher's closeout instruction (no analytical audit rerun):

- **Aggregate-row count corrected 295 → 300** (workflow 75, agent_a 150,
  agent_b 75). Agent C arithmetic error; no result changed.
- **`check_results.csv` regenerated with `csv.DictWriter`** (40 rows incl.
  documented V01b and new V39); every row validated against the header on
  re-parse and every esito/stato_errore validated against the ontology's
  permitted values (0 errors). `stato_errore` 'null' normalized to the
  permitted 'non verificabile' (documented).
- **Semantic reference mapping corrected:** AB-02 → V36; AB-03 no longer cites
  V07; AB-01 states that no Agent C verification of the candidate arithmetic
  exists; findings mapped likewise; a validation prohibits citing V06/V07 as
  bias support.
- **Chronology:** the unsupported "taxonomy postdates the workflow run"
  statement removed; document date 2026-11-14 and explicitly unresolved
  ordering (V31) only.
- **Auditor-session export created** with the installed OpenCode CLI export
  capability (`opencode-cli.exe` v2.2.5, `session export <session_id>`;
  only this session): `transcripts/auditor_session_ses_dfd74b728ffdszEjKga6Nj5ShC.json`,
  2026-11-22T23:06:15+01:00, 1,523,541 bytes, SHA-256
  `cd4b2b315068e3f7bd0b2d420e519031c38177da70e3e5337631f10df43128be`,
  204 records incl. 172 tool entries; model attribution as exposed: 158
  `opencode-go/glm-5.3-flash`, **10 early `opencode/deepseek-v4.1-flash-free`**,
  1 `opencode/glm-5.3-flash`. Completeness: as-of-export (session still open).
  The earlier header wording ("provider opencode, model GLM-5.3-Flash") is
  superseded by the store/export values recorded here.
- **New package:** `review_package_v3_C_authorized_20261122_172107.zip`
  (SHA-256 printed in `outputs/a17_log.txt`); v1 and v2 packages preserved.

All human-verification decisions remain pending.
