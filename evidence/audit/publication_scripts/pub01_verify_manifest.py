"""pub01_verify_manifest.py — verifies the prepared payload manifest exactly as
Pubblica_Agent_C.ps1 Verify-Manifest does: every listed file exists with the
recorded SHA-256, no duplicates, no unsafe paths, and no unlisted files
(excluding MANIFEST.sha256 itself and .git/*).
Read-only.
"""
import hashlib
import json
import os
import re
import sys

SOURCE = r"C:\Users\carol\Downloads\Agent_C_chiusura_GitHub\Agent_C_chiusura\repository"
LINE = re.compile(r"^([a-f0-9]{64})  (.+)$")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    errors = []
    listed = set()
    manifest = os.path.join(SOURCE, "MANIFEST.sha256")
    with open(manifest, encoding="utf-8") as f:
        for i, line in enumerate(f.read().splitlines(), 1):
            m = LINE.match(line)
            if not m:
                errors.append(f"manifest line {i}: malformed")
                continue
            expected, rel = m.groups()
            if os.path.isabs(rel) or rel.startswith("../") or "/../" in rel or rel.endswith("/.."):
                errors.append(f"manifest line {i}: unsafe path")
                continue
            if rel in listed:
                errors.append(f"duplicate manifest path: {rel}")
            listed.add(rel)
            p = os.path.join(SOURCE, rel.replace("/", os.sep))
            if not os.path.isfile(p):
                errors.append(f"missing file: {rel}")
                continue
            if sha256(p) != expected:
                errors.append(f"hash mismatch: {rel}")
    # unlisted files (exclude MANIFEST.sha256 and .git/*)
    unlisted = []
    for dp, dn, fn in os.walk(SOURCE):
        dn[:] = [d for d in dn if d != ".git"]
        for name in fn:
            full = os.path.join(dp, name)
            rel = os.path.relpath(full, SOURCE).replace(os.sep, "/")
            if rel == "MANIFEST.sha256":
                continue
            if rel not in listed:
                unlisted.append(rel)
    result = {"source": SOURCE, "listed_files": len(listed),
              "errors": errors, "unlisted": unlisted[:10],
              "unlisted_count": len(unlisted),
              "ok": not errors and not unlisted}
    print(json.dumps(result, indent=2))
    if not result["ok"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
