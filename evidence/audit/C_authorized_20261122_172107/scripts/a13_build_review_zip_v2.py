"""a13_build_review_zip_v2.py — builds the v2 review package (new filename,
non-overwriting; the v1 ZIP is preserved). Contains the consolidated report
v2.0, unified records v2.0, updated manifest/queue/decisions, review_readme,
audit_protocol copy, all scripts (a01–a13) and all outputs/logs.
Excludes: the ZIP itself, the v1 ZIP, raw datasets, serialized analyst models,
credentials. Standard library only.
"""
import hashlib
import os
import zipfile

AUD = r"C:\Users\carol\vix-agent-c\results\audit\C_authorized_20261122_172107"
ZIP_PATH = os.path.join(AUD, "review_package_v2_C_authorized_20261122_172107.zip")
EXCLUDE_NAMES = {"review_package_C_authorized_20261122_172107.zip", ZIP_PATH}
EXCLUDE_SUFFIXES = (".joblib", ".xls", ".pyc")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    if os.path.exists(ZIP_PATH):
        raise SystemExit("ZIP already exists; refusing to overwrite: " + ZIP_PATH)
    docs = ["audit_report.md", "audit_report_v2.md", "audit_records.json",
            "audit_records_v2.json", "run_manifest.md", "decisions.md",
            "human_review_queue.md", "review_readme.md"]
    entries = []
    for d in docs:
        p = os.path.join(AUD, d)
        if not os.path.isfile(p):
            raise SystemExit("missing document: " + d)
        entries.append((p, d))
    entries.append((r"C:\Users\carol\vix-agent-c\audit_protocol.md", "audit_protocol.md"))
    for sub in ("scripts", "outputs"):
        sdir = os.path.join(AUD, sub)
        for fn in sorted(os.listdir(sdir)):
            p = os.path.join(sdir, fn)
            if os.path.isfile(p) and fn not in EXCLUDE_NAMES \
                    and not fn.lower().endswith(EXCLUDE_SUFFIXES):
                entries.append((p, f"{sub}/{fn}"))
    n = 0
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as z:
        for src, arc in entries:
            z.write(src, arc)
            n += 1
    print(f"zip_members: {n}")
    print(f"zip_path: {ZIP_PATH}")
    print(f"zip_bytes: {os.path.getsize(ZIP_PATH)}")
    print(f"zip_sha256: {sha256(ZIP_PATH)}")


if __name__ == "__main__":
    main()
