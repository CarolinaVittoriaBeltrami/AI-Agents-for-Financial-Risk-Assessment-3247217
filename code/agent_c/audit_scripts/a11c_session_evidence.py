"""a11c_session_evidence.py — locate the auditor session in the local OpenCode
store (read-only) and record what evidence exists today; if no export exists,
state the limitation and the exact export step for the researcher.
"""
import json
import os
import sqlite3

DB = os.path.join(os.environ["USERPROFILE"], r".local\share\opencode\storage", "opencode.db")
DB2 = os.path.join(os.environ["USERPROFILE"], r".local\share\opencode", "opencode.db")
# Curated-layout path adaptation (2026-12-05): the historical absolute audit
# workspace path (originally 'C:\\Users\\carol\\vix-agent-c') is now resolved from the VIX_AUDIT_ROOT
# environment variable, defaulting to this repository's root. Only path
# resolution changed; no check logic was modified. Executing these scripts
# requires the archived historical C workspace layout documented in
# results/audit/audit_run_manifest.md; see code/README.md.
WORKSPACE = os.environ.get("VIX_AUDIT_ROOT") or os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))

for path in (DB, DB2):
    if os.path.isfile(path):
        DB = path
        break
else:
    DB = None

out = {"db_path": DB, "found": False}
if DB:
    con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    tables = [r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table'")]
    out["tables"] = tables
    if "session_v2" in tables:
        cols = [r[1] for r in con.execute("PRAGMA table_info(session_v2)")]
        out["session_columns"] = cols
        idcol = "id" if "id" in cols else cols[0]
        dircol = next((c for c in ("directory", "workspace", "cwd", "path", "project_directory")
                       if c in cols), None)
        q = f"SELECT * FROM session_v2 ORDER BY rowid DESC LIMIT 300"
        rows = [dict(r) for r in con.execute(q)]
        if dircol:
            matches = [r for r in rows
                       if WORKSPACE.lower() in str(r.get(dircol, "")).lower()]
        else:
            matches = []
        out["recent_sessions_in_workspace"] = [
            {k: r.get(k) for k in list(r.keys())[:8]} for r in matches[:5]]
        if matches:
            out["found"] = True
            sid = matches[0][idcol]
            out["session_id"] = sid
            for t in ("session_message", "session_part"):
                if t in tables:
                    mcols = [r[1] for r in con.execute(f"PRAGMA table_info({t})")]
                    sesscol = next((c for c in ("session_id", "sessionId", "session")
                                    if c in mcols), None)
                    if sesscol:
                        n = con.execute(f"SELECT COUNT(*) FROM {t} WHERE {sesscol}=?",
                                        (sid,)).fetchone()[0]
                        out[f"{t}_rows_for_session"] = n
    con.close()
print(json.dumps(out, indent=2, default=str))
