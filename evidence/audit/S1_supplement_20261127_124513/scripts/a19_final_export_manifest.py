"""a19_final_export_manifest.py — S1 closeout:

1. final export of session ses_dfd74b728ffdszEjKga6Nj5ShC via the installed
   OpenCode CLI (only this session; raw UTF-8 stdout -> file), validated
   against the previous (23:44) snapshot IDs;
2. export metadata with explicit snapshot cutoff and the no-complete-API-logging
   note;
3. versioned delivery inventory + SHA-256 manifest of the complete supplement
   directory (manifest excludes itself).
"""
import datetime
import hashlib
import json
import os
import subprocess

AUD = r"C:\Users\carol\vix-agent-c\results\audit\S1_supplement_20261127_124513"
AUDIT_ROOT = r"C:\Users\carol\vix-agent-c"
SESSION = "ses_dfd74b728ffdszEjKga6Nj5ShC"
OPENCODE = os.path.join(os.environ["APPDATA"], r"ai.opencode.desktop\cli\2.2.5-x64\opencode-cli.exe")
PREV_EXPORT = (r"C:\Users\carol\vix-agent-c\results\audit"
               r"\publication_20261122_234255_302\auditor_session_closeout.json")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    os.makedirs(os.path.join(AUD, "transcripts"), exist_ok=True)
    export = os.path.join(AUD, "transcripts", "auditor_session_closeout_s1.json")
    exported_at = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    errf = os.path.join(AUD, "outputs", "a19_export_stderr.txt")
    with open(export, "wb") as outf, open(errf, "wb") as ef:
        proc = subprocess.run([OPENCODE, "session", "export", SESSION],
                              cwd=AUDIT_ROOT, stdout=outf, stderr=ef)
    if proc.returncode != 0:
        raise SystemExit(f"export failed: {proc.returncode}")
    data = json.loads(open(export, encoding="utf-8").read())
    if data["info"]["id"] != SESSION:
        raise SystemExit("session identity mismatch")
    records = data["messages"]
    prev = json.load(open(PREV_EXPORT, encoding="utf-8"))["messages"]
    prev_ids = [m["id"] for m in prev if m.get("id")]
    cur_ids = {m["id"] for m in records if m.get("id")}
    missing = [i for i in prev_ids if i not in cur_ids]
    if missing:
        raise SystemExit(f"{len(missing)} previous IDs missing from the new export")
    tool_entries = sum(1 for m in records for c in (m.get("content") or [])
                       if isinstance(c, dict) and c.get("type") == "tool")
    models = {}
    for m in records:
        if m.get("type") == "assistant":
            mm = m.get("model") or {}
            key = f"{mm.get('providerID')}/{mm.get('id')}"
            models[key] = models.get(key, 0) + 1
    meta = {
        "session_id": SESSION,
        "exported_at": exported_at,
        "snapshot_cutoff": exported_at,
        "cli": OPENCODE,
        "bytes": os.path.getsize(export),
        "sha256": sha256(export),
        "records": len(records),
        "tool_entries": tool_entries,
        "assistant_model_attribution": models,
        "previous_snapshot_records": len(prev_ids),
        "missing_previous_ids": 0,
        "scope": ("Closeout export of the supplementary-audit session; every record ID "
                  "from the previous published snapshot is retained. The snapshot cutoff "
                  "is the exported_at instant; messages produced after it (e.g. the "
                  "final delivery report) are not included. This export is not a claim "
                  "of complete API request capture."),
    }
    with open(os.path.join(AUD, "transcripts", "final_export_metadata_s1.json"), "w",
              encoding="utf-8", newline="") as f:
        json.dump(meta, f, indent=2)

    # delivery inventory + manifest
    files = []
    for dp, dn, fn in os.walk(AUD):
        for name in sorted(fn):
            full = os.path.join(dp, name)
            rel = os.path.relpath(full, AUD).replace(os.sep, "/")
            if rel == "delivery_manifest.sha256":
                continue
            files.append((rel, sha256(full), os.path.getsize(full)))
    files.sort()
    inventory = {"delivery_id": f"S1_supplement_20261127_124513",
                 "manifest_version": 1,
                 "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                 "files": [{"path": r, "bytes": b, "sha256": s} for r, s, b in files],
                 "file_count": len(files)}
    with open(os.path.join(AUD, "delivery_inventory.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(inventory, f, indent=2)
    with open(os.path.join(AUD, "delivery_manifest.sha256"), "w", encoding="utf-8", newline="") as f:
        f.write("".join(f"{s}  {r}\n" for r, s, b in files))
    print(json.dumps({"export": {k: meta[k] for k in
                                 ("exported_at", "bytes", "sha256", "records",
                                  "tool_entries", "assistant_model_attribution",
                                  "missing_previous_ids")},
                      "delivery_files": len(files)}, indent=2))


if __name__ == "__main__":
    main()
