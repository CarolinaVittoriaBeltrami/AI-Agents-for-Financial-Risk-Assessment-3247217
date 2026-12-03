"""a10_build_review_zip.py — Agent C review-package builder.

Creates a non-overwriting review ZIP inside the audit workspace containing the
audit documents, the approved audit_protocol.md copy, all auditor scripts and
all check outputs/logs. Excludes: the ZIP itself, raw datasets, serialized
analyst models (.joblib), and credentials (none exist in the workspace).
Standard library only.
"""
import hashlib
import os
import zipfile

AUD = r"C:\Users\carol\vix-agent-c\results\audit\C_authorized_20261122_172107"
ZIP_PATH = os.path.join(AUD, "review_package_C_authorized_20261122_172107.zip")
EXCLUDE_SUFFIXES = (".joblib", ".xls", ".pyc")
EXCLUDE_NAMES = {ZIP_PATH}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    if os.path.exists(ZIP_PATH):
        raise SystemExit("ZIP already exists; refusing to overwrite: " + ZIP_PATH)
    docs = ["audit_report.md", "audit_records.json", "run_manifest.md",
            "decisions.md", "human_review_queue.md", "review_readme.md"]
    entries = []
    for d in docs:
        p = os.path.join(AUD, d)
        if not os.path.isfile(p):
            raise SystemExit("missing document: " + d)
        entries.append((p, d))
    proto_src = r"C:\Users\carol\vix-agent-c\audit_protocol.md"
    entries.append((proto_src, "audit_protocol.md"))
    for sub in ("scripts", "outputs"):
        sdir = os.path.join(AUD, sub)
        for fn in sorted(os.listdir(sdir)):
            p = os.path.join(sdir, fn)
            if os.path.isfile(p) and not fn.lower().endswith(EXCLUDE_SUFFIXES):
                entries.append((p, f"{sub}/{fn}"))
    n = 0
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as z:
        for src, arc in entries:
            z.write(src, arc)
            n += 1
    manifest = os.path.join(AUD, "outputs", "a10_zip_manifest.csv")
    with open(manifest, "w", newline="", encoding="utf-8-sig") as f:
        f.write("arcname,bytes,sha256\n")
        with zipfile.ZipFile(ZIP_PATH) as z:
            for info in z.infolist():
                f.write(f"\"{info.filename}\",{info.file_size},\n")
    digest = sha256(ZIP_PATH)
    print(f"zip_members: {n}")
    print(f"zip_path: {ZIP_PATH}")
    print(f"zip_bytes: {os.path.getsize(ZIP_PATH)}")
    print(f"zip_sha256: {digest}")


if __name__ == "__main__":
    main()
