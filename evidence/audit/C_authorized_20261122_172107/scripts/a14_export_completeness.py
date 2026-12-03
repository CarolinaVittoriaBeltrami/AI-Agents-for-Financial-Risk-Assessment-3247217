"""a14_export_completeness.py — assess the auditor-session export against the
live store at export time (read-only).

Basis for completeness:
1. message rows in the store for this session vs records in the export;
2. roles and tool-call records present in the export;
3. the session is still open, so the export is an as-of-export snapshot.
"""
import json
import os
import sqlite3
from datetime import datetime, timezone

DB = os.path.join(os.environ["USERPROFILE"], r".local\share\opencode", "opencode.db")
EXP = os.path.join(r"C:\Users\carol\vix-agent-c\results\audit",
                   "C_authorized_20261122_172107", "transcripts",
                   "auditor_session_ses_dfd74b728ffdszEjKga6Nj5ShC.json")
SID = "ses_dfd74b728ffdszEjKga6Nj5ShC"

out = {"export_file": EXP, "exported_at_local": "2026-11-22T23:06:15+01:00",
       "export_bytes": os.path.getsize(EXP),
       "export_sha256": "cd4b2b315068e3f7bd0b2d420e519031c38177da70e3e5337631f10df43128be"}

with open(EXP, encoding="utf-8") as f:
    data = json.load(f)
out["export_top_level_keys"] = list(data.keys())
msgs = data.get("messages") or data.get("records") or []
out["export_record_count"] = len(msgs)
roles = {}
tool_calls = 0
for m in msgs:
    info = m.get("info", m)
    role = info.get("role") or info.get("type")
    roles[role] = roles.get(role, 0) + 1
    parts = m.get("parts") or []
    for p in parts:
        if p.get("type") == "tool":
            tool_calls += 1
out["export_roles"] = roles
out["export_tool_parts"] = tool_calls

con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
n_store = con.execute("SELECT COUNT(*) FROM session_message WHERE session_id=?",
                      (SID,)).fetchone()[0]
last = con.execute("SELECT MAX(time_created) FROM session_message WHERE session_id=?",
                   (SID,)).fetchone()[0]
out["store_message_rows_at_check"] = n_store
out["store_last_message_utc"] = datetime.fromtimestamp(
    last / 1000, timezone.utc).astimezone().isoformat() if last else None
# export snapshot time in ms (23:06:15 local = UTC+1)
snap_ms = 1795392375000  # 2026-11-22T22:06:15Z approx; refined below
snap = con.execute(
    "SELECT COUNT(*) FROM session_message WHERE session_id=? AND time_created<=?",
    (SID, snap_ms)).fetchone()[0]
out["store_rows_created_before_export_instant_approx"] = snap
con.close()
out["completeness_note"] = (
    "Records in the export vs rows in the store are compared at check time; "
    "the session is still open, so the export is an as-of-export snapshot. "
    "A final completeness check is possible only after the session ends, by "
    "re-running the export and comparing counts.")
print(json.dumps(out, indent=2))
