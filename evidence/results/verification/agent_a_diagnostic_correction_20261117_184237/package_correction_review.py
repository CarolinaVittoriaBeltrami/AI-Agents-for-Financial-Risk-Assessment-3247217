#!/usr/bin/env python3
"""Package the diagnostic-correction review ZIP (researcher post-eval maintenance).

Creates researcher_notes\\agent_a_correction_review_20261117_184621.zip from
agent_a_diagnostic_correction_20261117_184237, plus a sibling inventory CSV
(relative path, bytes, SHA-256 of each staged file) so ZIP content can be
verified independently of container metadata. Excludes raw datasets, virtual
environments, joblib binaries and any credential-like file by explicit
assertion. The ZIP's own digest is printed (never self-referenced inside it).
"""
import csv
import hashlib
import json
import zipfile
from datetime import datetime
from pathlib import Path

CORRECTION = Path(r"C:\Users\carol\my-analysis\results\verification\agent_a_diagnostic_correction_20261117_184237")
NOTES = Path(r"C:\Users\carol\my-analysis\researcher_notes")
ZIP_PATH = NOTES / "agent_a_correction_review_20261117_184621.zip"
INVENTORY = NOTES / "agent_a_correction_review_20261117_184621.inventory.csv"
TOP = "agent_a_correction_review_20261117_184621"
FORBIDDEN_PARTS = {".venv", "venv", "__pycache__", "data", "raw", ".git"}
FORBIDDEN_SUFFIX = (".joblib", ".xls", ".xlsx", ".pkl", ".docx")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for part in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(part)
    return digest.hexdigest()


def main():
    require(not ZIP_PATH.exists() and not INVENTORY.exists(), "output already exists")
    require(ZIP_PATH.parent == NOTES, "unexpected destination")

    staged = sorted(
        p for p in CORRECTION.rglob("*")
        if p.is_file() and p.name != "package_correction_review.py"
    )
    require(all(CORRECTION in p.parents or p.parent == CORRECTION for p in staged),
            "file outside correction directory")
    for p in staged:
        rel = p.relative_to(CORRECTION)
        require(not (set(rel.parts[:-1]) & FORBIDDEN_PARTS), f"forbidden part: {rel}")
        require(not rel.name.endswith(FORBIDDEN_SUFFIX), f"forbidden suffix: {rel}")
        require("credential" not in rel.name.lower() and "secret" not in rel.name.lower(),
                f"credential-like name: {rel}")
    require(len(staged) == 37, f"unexpected staged count: {len(staged)}")

    records = []
    for path in staged:
        rel = path.relative_to(CORRECTION).as_posix()
        records.append({"relative_path": rel, "bytes": path.stat().st_size,
                        "sha256": sha256_file(path)})
    with INVENTORY.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["relative_path", "bytes", "sha256"])
        writer.writeheader()
        writer.writerows(records)

    with zipfile.ZipFile(ZIP_PATH, "x", zipfile.ZIP_DEFLATED) as archive:
        for path in staged:
            archive.write(path, f"{TOP}/{path.relative_to(CORRECTION).as_posix()}")

    # Verify every member's uncompressed content against the staged inventory.
    zip_digest = hashlib.sha256()
    with ZIP_PATH.open("rb") as handle:
        for part in iter(lambda: handle.read(1024 * 1024), b""):
            zip_digest.update(part)
    declared = {r["relative_path"]: r for r in records}
    with zipfile.ZipFile(ZIP_PATH) as archive:
        members = {i.filename: i for i in archive.infolist()}
        expected = {f"{TOP}/{name}": rec for name, rec in declared.items()}
        require(set(members) == set(expected),
                f"member set mismatch: extra={set(members) - set(expected)} "
                f"missing={set(expected) - set(members)}")
        mismatched = [name for name, info in members.items()
                      if hashlib.sha256(archive.read(info)).hexdigest()
                      != expected[name]["sha256"]
                      or info.file_size != int(expected[name]["bytes"])]
    require(not mismatched, f"member content mismatch: {mismatched}")

    summary = {
        "recorded_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "zip_path": str(ZIP_PATH),
        "zip_sha256": zip_digest.hexdigest(),
        "zip_bytes": ZIP_PATH.stat().st_size,
        "inventory_path": str(INVENTORY),
        "member_count": len(records),
        "member_content_verified": True,
        "excluded_by_assertion": "raw datasets, .venv, joblib binaries, credential-like names",
        "note": "ZIP digest is intentionally not recorded inside the archive; "
                "it is recorded in decisions.md (D-014) and the final report.",
    }
    (CORRECTION / "packaging_record.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"zip: {ZIP_PATH}")
    print(f"zip_sha256: {zip_digest.hexdigest()}")
    print(f"zip_bytes: {ZIP_PATH.stat().st_size}")
    print(f"members: {len(records)} verified against inventory")
    print("PACKAGING_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
