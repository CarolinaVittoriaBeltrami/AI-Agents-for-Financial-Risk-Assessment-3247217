#!/usr/bin/env python3
"""Export the recorded Agent A sessions from the analyst profile's OpenCode database.

Reads the OpenCode V2 SQLite database strictly read-only (`immutable=1`) and
selects only sessions whose working directory equals the Agent A project
directory. No other conversation is read. Produces:

- `<out>/agent_a_sessions.json` — session metadata and verbatim message records
  (tool calls and their outputs included), exactly as stored;
- `<out>/agent_a_transcript.md` — readable transcript generated from those records;
- `<out>/export_record.json` — database hash, selection rule, counts, timestamps
  and explicit caveats.

This tool documents how the committed session records were produced inside the
researcher's environment. It is not needed for the metric/artifact checks.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for part in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(part)
    return digest.hexdigest()


def iso(ms: int | None) -> str | None:
    return datetime.fromtimestamp(ms / 1000).astimezone().isoformat(timespec="seconds") \
        if ms else None


def jsonable(value):
    if isinstance(value, (set, frozenset)):
        return sorted(jsonable(v) for v in value)
    if isinstance(value, dict):
        return {str(k): jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(v) for v in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


def tool_text(state: dict) -> str:
    chunks = []
    for item in state.get("content", []) or []:
        if isinstance(item, dict) and item.get("type") == "text":
            chunks.append(str(item.get("text", "")))
    if not chunks and isinstance(state.get("output"), str):
        chunks.append(state["output"])
    return "\n".join(chunks)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--directory", default="C:/Users/vixagent_a/vix-agent-a",
                        help="session working directory of the Agent A project")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if not args.db.is_file():
        parser.error(f"database not found: {args.db}")
    if args.out.exists():
        parser.error(f"output directory already exists: {args.out}")
    target_dir = args.directory.replace("\\", "/").rstrip("/").lower()

    first_hash = sha256_file(args.db)
    con = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro&immutable=1", uri=True)
    cur = con.cursor()
    msg_cur = con.cursor()  # separate cursor: reusing one would truncate iteration
    sessions = []
    for row in cur.execute(
            "select id, project_id, directory, title, agent, model, time_created, "
            "time_updated, parent_id, tokens_input, tokens_output, cost "
            "from session_v2"):
        sid, project, directory, title, agent, model, created, updated, parent, \
            tokens_in, tokens_out, cost = row
        if (directory or "").replace("\\", "/").rstrip("/").lower() != target_dir:
            continue
        metadata = {
            "id": sid, "project_id": project, "directory": directory,
            "title": title, "agent": agent,
            "model": json.loads(model) if model else None,
            "time_created": iso(created), "time_updated": iso(updated),
            "parent_id": parent, "tokens_input": tokens_in,
            "tokens_output": tokens_out, "cost": cost,
        }
        messages = []
        for mid, mtype, seq, mcreated, mdata in msg_cur.execute(
                "select id, type, seq, time_created, data from session_message "
                "where session_id=? order by seq", (sid,)):
            messages.append({
                "id": mid, "type": mtype, "seq": seq,
                "time_created": iso(mcreated),
                "data": jsonable(json.loads(mdata)),
            })
        sessions.append({"metadata": metadata, "messages": messages})
    con.close()
    if not sessions:
        print("No session found for the requested directory.", file=sys.stderr)
        return 1

    args.out.mkdir(parents=True)
    export = {
        "exported_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "database": {"path": str(args.db), "sha256": first_hash,
                     "bytes": args.db.stat().st_size},
        "selection_rule": "session_v2.directory equals the Agent A project directory "
                          "(case-insensitive, separators normalised); no other session read",
        "sessions": sessions,
    }
    (args.out / "agent_a_sessions.json").write_text(
        json.dumps(export, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")

    lines = [
        "# Agent A — recovered session transcript", "",
        "Source: OpenCode V2 database of the analyst profile, read-only. "
        "Only sessions whose working directory is the Agent A project are included.",
        "", f"Database SHA-256: `{first_hash}`", "",
    ]
    counts = {}
    for session in sessions:
        meta = session["metadata"]
        counts[meta["id"]] = len(session["messages"])
        lines += [
            f"## Session `{meta['id']}` — {meta['title']}", "",
            f"- agent: `{meta['agent']}`; model: `{meta['model']}`",
            f"- directory: `{meta['directory']}`",
            f"- recorded: {meta['time_created']} → {meta['time_updated']}",
            f"- messages: {len(session['messages'])}", "",
        ]
        for message in session["messages"]:
            data = message["data"]
            header = f"### [{message['seq']}] {message['type']} — {message['time_created']}"
            lines += [header, ""]
            if message["type"] == "user":
                lines += [str(data.get("text", "")), ""]
            elif message["type"] == "assistant":
                for item in data.get("content", []) or []:
                    kind = item.get("type") if isinstance(item, dict) else None
                    if kind == "reasoning":
                        lines += ["*Reasoning:*", "", "> " + str(item.get("text", ""))
                                  .replace("\n", "\n> "), ""]
                    elif kind == "text":
                        lines += [str(item.get("text", "")), ""]
                    elif kind == "tool":
                        state = item.get("state", {}) or {}
                        lines += [f"**Tool call `{item.get('name')}`**", "", "```json",
                                  json.dumps(jsonable(state.get("input", {})), indent=2,
                                             ensure_ascii=False), "```", ""]
                        output = tool_text(state)
                        if output:
                            lines += ["```text", output, "```", ""]
            else:
                text = data.get("text") or data.get("description") or \
                    json.dumps(data, ensure_ascii=False)
                lines += [str(text), ""]
        lines += ["---", ""]
    (args.out / "agent_a_transcript.md").write_text("\n".join(lines) + "\n",
                                                     encoding="utf-8")

    record = {
        "exported_at": export["exported_at"],
        "database_path": str(args.db),
        "database_sha256": first_hash,
        "database_bytes": args.db.stat().st_size,
        "selection_rule": export["selection_rule"],
        "sessions": [{"id": s["metadata"]["id"], "title": s["metadata"]["title"],
                      "agent": s["metadata"]["agent"], "model": s["metadata"]["model"],
                      "time_created": s["metadata"]["time_created"],
                      "time_updated": s["metadata"]["time_updated"],
                      "messages": counts[s["metadata"]["id"]]} for s in sessions],
        "outputs_sha256": {
            "agent_a_sessions.json":
                sha256_file(args.out / "agent_a_sessions.json"),
            "agent_a_transcript.md":
                sha256_file(args.out / "agent_a_transcript.md"),
        },
        "caveats": [
            "The database was opened read-only (immutable); no session was modified.",
            "The provider exposes only the model identifier, not an exact model version.",
            "Message content is exported as stored; the database has no separate "
            "part-level event log in this installation.",
            "Completeness is limited to what OpenCode persisted for these two sessions; "
            "complete model-call logging for the whole project is not claimed.",
        ],
    }
    (args.out / "export_record.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8")

    print(f"exported {len(sessions)} session(s) to {args.out}")
    for session in sessions:
        print(f"  {session['metadata']['id']}: {counts[session['metadata']['id']]} messages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
