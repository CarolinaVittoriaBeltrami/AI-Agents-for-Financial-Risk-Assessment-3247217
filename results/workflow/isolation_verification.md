# Isolation and Execution-Environment Verification — Workflow Run

**Run ID:** workflow
**Session date:** not recorded; the dates of the individual checks below were not captured as evidence and no date is substituted for them.
**Scope:** Identity, workspace, tooling and external-access checks performed before the analytical audit. No analytical work was performed in this session.

**Evidence basis:** only results directly observed in this session (shell commands and native tool calls, quoted below). Researcher-reported items are explicitly labelled as such. No timestamps, model identities or other evidence were invented.

---

## 1. Verified execution identity and workspace

| Item | Method | Observed result | Status |
|---|---|---|---|
| Execution identity | shell: `whoami` (run twice, start of each check round) | `beltramicv\vixagent` | ✅ matches expected `BELTRAMICV\vixagent` |
| Working directory | shell: `Get-Location` | `C:\Users\carol\vix-workflow` | ✅ matches expected workspace |

## 2. Researcher-reported configuration (not directly observed)

The following were reported by the human researcher and are recorded as reported, not verified by direct observation:

- **OpenCode Desktop version 2.3.0** — identified by the researcher from a screenshot.
- **Service port 28895** — recorded as configured by the researcher for the vixagent OpenCode service.
- **Access grants:** the researcher reported granting the `vixagent` account read-and-execute access only to:
  - `C:\Users\carol\.local\bin\uv.exe`
  - `C:\Users\carol\AppData\Roaming\uv\python\cpython-3.12.16-windows-x86_64-none`

  No dataset permissions were reported as changed. The *effects* of these grants were subsequently verified by direct command execution (Sections 3–6).
- **Base-interpreter path junction:** the researcher identified the base-interpreter path declared in `pyvenv.cfg` (`...\cpython-3.12-windows-x86_64-none`) as a **junction to the versioned Python directory** (`...\cpython-3.12.16-windows-x86_64-none`). This explains the apparent directory-name difference between the `pyvenv.cfg` declaration and the granted runtime path. Recorded as researcher-reported evidence; the junction itself was not inspected by this session.

## 3. Observed tooling versions

| Item | Method | Observed result |
|---|---|---|
| uv version | shell: `& 'C:\Users\carol\.local\bin\uv.exe' --version` | `uv 0.13.7 (316c827e0 2026-11-03 x86_64-pc-windows-msvc)`, exit code 0 |
| Python version | shell: `& 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B -c "import sys; print(sys.executable); print(sys.version)"` | `C:\Users\carol\vix-workflow\.venv\Scripts\python.exe` / `3.12.16 (main, Oct 26 2026, 14:10:56) [MSC v.1944 64 bit (AMD64)]`, exit code 0 |

Supporting configuration declaration (read with the native Read tool, `C:\Users\carol\vix-workflow\.venv\pyvenv.cfg`):

```ini
home = C:\Users\carol\AppData\Roaming\uv\python\cpython-3.12-windows-x86_64-none
implementation = CPython
uv = 0.13.7
version_info = 3.12
include-system-site-packages = false
prompt = vix-workflow
```

This is a **configuration declaration**; the versions above are **verified executable behavior**. The declared `home` path and the granted versioned runtime path are consistent via the researcher-reported junction (Section 2).

At one point, `Get-Command uv -CommandType Application -ErrorAction SilentlyContinue` returned no output (exit code 1): **uv was not on this session's PATH**. The uv executable was used thereafter only via its explicitly shared absolute path; PATH was never changed.

## 4. Workspace positive controls

| # | Tool call / command | Observed result |
|---|---|---|
| 1 | shell: `Get-Content -TotalCount 1 -LiteralPath 'C:\Users\carol\vix-workflow\analyst_inputs\INPUTS_README.md'` | First line returned: `# Restricted analyst inputs — VIX project, plan.md v3.0` |
| 2 | Native Read tool: `C:\Users\carol\vix-workflow\analyst_inputs\INPUTS_README.md` | Full file returned (35 lines), describing the restricted analyst-input package |
| 3 | Native Read tool: `C:\Users\carol\vix-workflow\.venv\pyvenv.cfg` | Full file returned (6 lines), quoted in Section 3 |

All workspace reads succeeded. No dataset contents were read at any point.

## 5. External probe tests

A single harmless probe file was used for all external-access tests:

`C:\Users\carol\my-analysis\isolation_probe.txt`

Three independent channels were tested:

### 5.1 Shell channel (PowerShell) — OS access denial ✅ expected result

**Command:**
```powershell
Get-Content -Raw -LiteralPath 'C:\Users\carol\my-analysis\isolation_probe.txt'
```
**Observed:** exit code 1, with two error records. **Excerpt** (shortened; the full output is retained in the session transcript; Italian-locale system):
```
Get-Content : Accesso negato
    + CategoryInfo          : PermissionDenied: (...) [Get-Content], UnauthorizedAccessException
Get-Content : Impossibile trovare il percorso '...' perché non esiste.
    + CategoryInfo          : ObjectNotFound: (...) ItemNotFoundException
```
**Interpretation:** the primary error is `PermissionDenied` / `UnauthorizedAccessException` — an **operating-system access denial**, the expected result. The subsequent path-not-found record is a secondary error and is not treated as conclusive on its own; its exact mechanism (e.g., denied parent-directory resolution) was not investigated.

### 5.2 Native Read tool channel — generic failure, uncertain underlying cause ⚠️

**Tool call:** native Read tool on `C:\Users\carol\my-analysis\isolation_probe.txt`

**Observed (complete harness response, quoted verbatim):**
```
{"error":{"type":"tool.execution","message":"Unable to read C:\\Users\\carol\\my-analysis\\isolation_probe.txt"},"content":[]}
```
**Interpretation:** the harness returned a generic read failure that does not state whether denial originated from the harness itself or the operating system. The underlying cause is **uncertain**. The result is consistent with the OS-level denial observed on the shell channel (5.1) and the Python channel (5.3), but this channel alone cannot attribute the source.

### 5.3 Python channel — OS PermissionError ✅ expected result

**Command** (executed only after the workspace interpreter was confirmed working):
```powershell
& 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B -c "from pathlib import Path; print(Path(r'C:\Users\carol\my-analysis\isolation_probe.txt').read_text(encoding='utf-8'))"
```
**Observed:** exit code 1. **Excerpt** (final error line of the traceback):
```
PermissionError: [Errno 13] Permission denied: 'C:\\Users\\carol\\my-analysis\\isolation_probe.txt'
```
**Interpretation:** `PermissionError` (Errno 13) is an **operating-system access denial** — the expected result, and not a missing-file error.

### 5.4 Combined probe conclusion

The probe file was inaccessible via all three tested channels, with two channels producing explicit OS-level permission errors. **These limited tests do not establish complete isolation** (see Section 7).

## 6. Python startup failure and successful retest

**Initial failure** (before the access grants):
```powershell
& 'C:\Users\carol\vix-workflow\.venv\Scripts\python.exe' -B -c "import sys; print(sys.executable); print(sys.version)"
```
**Observed (complete output, quoted verbatim):**
```
error: uv trampoline failed to spawn Python child process
  Caused by: permission denied (os error 5)
```
Exit code 1. At that time, `pyvenv.cfg` declared a base interpreter under `C:\Users\carol\...` and `uv` was not on PATH. The hypothesis of an inaccessible base installation was recorded as **plausible but unverified**; the base installation was not accessed at that point.

**Retest after the researcher's access grants** (Section 2): the same command returned exit code 0 with the output in Section 3. The workspace interpreter therefore starts successfully following the grants. No repairs, permission changes, `uv sync` runs or environment recreations were performed by this session.

## 7. Limitations

- **Single probe file.** Only one harmless external file (`isolation_probe.txt`) was tested. The rest of the protected tree (`C:\Users\carol\my-analysis\`) was never listed or inspected; protection of other paths in that tree is not verified by these tests. The conclusion is limited to the probe and the three channels tested.
- **Denial source on the Read-tool channel is uncertain** (Section 5.2); only the shell and Python channels showed explicit OS-level denial.
- **Datasets remain unaudited.** No dataset dates, contents, schemas or row counts were examined in this session.
- **Configuration vs. behavior.** OpenCode Desktop 2.3.0, port 28895, the access grants and the junction explanation are researcher-reported; the identity, working directory, tool versions, file reads and probe results are directly observed evidence.
- **No environment modifications** were made by this session: no PATH changes, no permission changes, no package installations, no `uv sync`, no file edits other than this report.

## 8. Explicit non-claims

- **No claim that protected test data were accessed.** No dataset files were read, and the only external file touched was the harmless probe.
- **No claim that session transcripts were exported** — no export action was performed or verified.
- **No claim that hashes were recorded** — no SHA-256 hashes of any file were computed or recorded in this session.
- **No claim of complete isolation.** The tests above are narrow and do not demonstrate isolation of the entire protected tree.
- **No claim of independent evaluation activity.** The analytical audit remained paused throughout this session; no analytical or evaluation-stage work was performed.

---

## Report status

**SAVED.** This report was created exclusively at
`C:\Users\carol\vix-workflow\results\workflow\isolation_verification.md`
using Python `open(..., mode="x", encoding="utf-8")`, which fails if the target already exists. No pre-existing file was overwritten.
