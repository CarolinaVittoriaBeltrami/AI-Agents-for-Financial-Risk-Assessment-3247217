"""pub03_staging_export.py — replicates Pubblica_Agent_C.ps1 stages up to the
final manifest:

1. fresh staging copy next to the audit workspace (unique name);
2. manifest verification of the staging copy;
3. FINAL export of only session ses_dfd74b728ffdszEjKga6Nj5ShC via the
   installed OpenCode CLI (raw stdout -> UTF-8 file; no database copy);
4. export validation: session identity, record count >= 204, every previous
   snapshot record ID retained;
5. final_export_metadata.json (exported_at = explicit snapshot cutoff; bytes;
   SHA-256; record counts; scope note with no complete-API-logging claim);
6. delivery scan (unexpected file types; credential patterns; no values
   printed);
7. manifest regeneration and re-verification.
"""
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pubgh  # noqa: E402

SOURCE = r"C:\Users\carol\Downloads\Agent_C_chiusura_GitHub\Agent_C_chiusura\repository"
STAMP = "20261122_234255_302"
STAGING = rf"C:\Users\carol\vix-agent-c-publication_{STAMP}"
AUDIT_ROOT = r"C:\Users\carol\vix-agent-c"
AUDIT_ID = "C_authorized_20261122_172107"
SESSION = "ses_dfd74b728ffdszEjKga6Nj5ShC"
OPENCODE = os.path.join(os.environ["APPDATA"], r"ai.opencode.desktop\cli\2.2.5-x64\opencode-cli.exe")
LINE = re.compile(r"^([a-f0-9]{64})  (.+)$")
CRED_PATTERNS = [
    r"gh[pousr]_[A-Za-z0-9]{20,}",
    r"github_pat_[A-Za-z0-9_]{20,}",
    r"sk-(?:proj-|ant-)?[A-Za-z0-9_-]{24,}",
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
]
BAD_EXT = {".joblib", ".pkl", ".pickle", ".db", ".sqlite", ".sqlite3", ".xls",
           ".xlsx", ".zip", ".pem", ".key"}
TEXT_EXT = {".json", ".md", ".py", ".txt", ".csv", ".toml"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def verify_manifest(root):
    errors, listed = [], set()
    with open(os.path.join(root, "MANIFEST.sha256"), encoding="utf-8") as f:
        for i, line in enumerate(f.read().splitlines(), 1):
            m = LINE.match(line)
            if not m:
                errors.append(f"line {i}: malformed")
                continue
            expected, rel = m.groups()
            if rel in listed:
                errors.append(f"duplicate path: {rel}")
            listed.add(rel)
            p = os.path.join(root, rel.replace("/", os.sep))
            if not os.path.isfile(p):
                errors.append(f"missing: {rel}")
                continue
            if sha256(p) != expected:
                errors.append(f"hash mismatch: {rel}")
    unlisted = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d != ".git"]
        for name in fn:
            rel = os.path.relpath(os.path.join(dp, name), root).replace(os.sep, "/")
            if rel == "MANIFEST.sha256":
                continue
            if rel not in listed:
                unlisted.append(rel)
    return listed, errors, unlisted


def regen_manifest(root):
    rows = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d != ".git"]
        for name in fn:
            full = os.path.join(dp, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            if rel == "MANIFEST.sha256":
                continue
            rows.append((rel, sha256(full)))
    rows.sort()
    content = "".join(f"{h}  {rel}\n" for rel, h in rows)
    with open(os.path.join(root, "MANIFEST.sha256"), "w", encoding="utf-8", newline="") as f:
        f.write(content)
    return len(rows)


def scan_delivery(root):
    problems = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d != ".git"]
        for name in fn:
            full = os.path.join(dp, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            ext = os.path.splitext(name)[1].lower()
            if ext in BAD_EXT or name == ".env" or name.startswith(".env.") \
                    or "/data/raw/" in rel.replace(os.sep, "/") + "/" and "/data/raw/" in "/" + rel.replace(os.sep, "/") + "/":
                problems.append(f"unexpected delivery file: {rel}")
                continue
            if ext in TEXT_EXT:
                raw = open(full, "rb").read()
                if raw.startswith(b"\xef\xbb\xbf"):
                    text = raw.decode("utf-8-sig")
                elif raw.startswith((b"\xff\xfe", b"\xfe\xff")):
                    text = raw.decode("utf-16")  # BOM-aware, as .NET ReadAllText does
                else:
                    text = raw.decode("utf-8")  # strict
                for pat in CRED_PATTERNS:
                    if re.search(pat, text):
                        problems.append(f"potential credential pattern in {rel} (no value printed)")
    return problems


def main():
    out = {}
    if os.path.exists(STAGING):
        raise SystemExit(f"Unique staging directory already exists: {STAGING}")
    shutil.copytree(SOURCE, STAGING)
    out["staging"] = STAGING
    listed, errors, unlisted = verify_manifest(STAGING)
    if errors or unlisted:
        raise SystemExit(json.dumps({"staging_manifest": {"errors": errors, "unlisted": unlisted}}))
    out["staging_manifest_ok"] = True
    out["staging_files"] = len(listed)

    tdir = os.path.join(STAGING, "results", "audit", AUDIT_ID, "transcripts")
    export = os.path.join(tdir, "auditor_session_closeout.json")
    previous = os.path.join(tdir, f"auditor_session_{SESSION}.json")
    stderr_path = os.path.join(STAGING, "results", "audit", "closeout_20261122", "export_stderr.txt")
    exported_at = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    with open(export, "wb") as outf, \
         open(stderr_path, "wb") as errf:
        proc = subprocess.run([OPENCODE, "session", "export", SESSION],
                              cwd=AUDIT_ROOT, stdout=outf, stderr=errf)
    if proc.returncode != 0:
        raise SystemExit(f"OpenCode export failed ({proc.returncode}); nothing published.")
    raw = open(export, "rb").read()
    text = raw.decode("utf-8")  # strict: fails on invalid UTF-8
    data = json.loads(text)
    if data["info"]["id"] != SESSION:
        raise SystemExit("Export session identity mismatch.")
    records = data["messages"]
    prev_ids = [m["id"] for m in json.load(open(previous, encoding="utf-8"))["messages"]
                if m.get("id")]
    cur_ids = {m["id"] for m in records if m.get("id")}
    missing = [i for i in prev_ids if i not in cur_ids]
    if len(records) < 204 or missing:
        raise SystemExit(json.dumps({"records": len(records), "missing_previous_ids": len(missing)}))
    tool_entries = sum(1 for m in records for c in (m.get("content") or [])
                       if isinstance(c, dict) and c.get("type") == "tool")
    meta = {
        "session_id": SESSION,
        "exported_at": exported_at,
        "snapshot_cutoff": exported_at,
        "cli": OPENCODE,
        "bytes": os.path.getsize(export),
        "sha256": sha256(export),
        "records": len(records),
        "tool_entries": tool_entries,
        "previous_snapshot_records": len(prev_ids),
        "missing_previous_ids": 0,
        "scope": ("Final closeout export of this one Agent C session; every record ID "
                  "from the previous snapshot is retained. The snapshot cutoff is the "
                  "exported_at instant; assistant messages produced after that instant "
                  "(e.g. the final closeout report) are not included. This export is not "
                  "a claim of complete API request capture; no comparison against the "
                  "live store was used as a completeness proof."),
    }
    meta_path = os.path.join(STAGING, "results", "audit", "closeout_20261122",
                             "final_export_metadata.json")
    with open(meta_path, "w", encoding="utf-8", newline="") as f:
        json.dump(meta, f, indent=2)
    out["final_export"] = meta

    problems = scan_delivery(STAGING)
    if problems:
        raise SystemExit(json.dumps({"delivery_scan": problems}))
    out["delivery_scan"] = "clean (no unexpected file types, no credential patterns)"
    n = regen_manifest(STAGING)
    listed, errors, unlisted = verify_manifest(STAGING)
    if errors or unlisted:
        raise SystemExit(json.dumps({"final_manifest": {"errors": errors, "unlisted": unlisted}}))
    out["final_manifest_files"] = n
    out["final_manifest_ok"] = True
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
