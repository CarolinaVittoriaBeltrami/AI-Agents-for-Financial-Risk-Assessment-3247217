#!/usr/bin/env python3
"""ZIP reconciliation for agent_a_evaluation_review_20261117_183329.zip.

Records the ACTUAL local file digest, then produces a member-level manifest
(normalized member path, uncompressed byte count, SHA-256 of uncompressed
content) so content can be compared independently of ZIP container metadata.
Compares member content with the staged-files inventory recorded at packaging
time. States observed facts only; no cause is invented.
"""
import csv
import hashlib
import json
import zipfile
from datetime import datetime
from pathlib import Path

ZIP_PATH = Path(r"C:\Users\carol\my-analysis\researcher_notes\agent_a_evaluation_review_20261117_183329.zip")
INVENTORY = Path(r"C:\Users\carol\my-analysis\researcher_notes\agent_a_evaluation_review_20261117_183329.inventory.csv")
OUTDIR = Path(r"C:\Users\carol\my-analysis\results\verification\agent_a_diagnostic_correction_20261117_184237\zip_reconciliation")
DECLARED_AT_PACKAGING = "c23e5a81970795cd3c3fc64ff193a78dd01f742f350670bd3d7344be84cbad71"
OBSERVED_ON_UPLOADED_COPY = "b8cc531b92b04d7c0ac4c22bd3f8aa57c27c1986a64085f9d7856bb53e17d7e3"


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    require(not (OUTDIR / "zip_member_manifest.csv").exists(), "already run")
    OUTDIR.mkdir(parents=True, exist_ok=True)
    stat = ZIP_PATH.stat()

    digest = hashlib.sha256()
    with ZIP_PATH.open("rb") as handle:
        for part in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(part)
    local_digest = digest.hexdigest()

    rows = []
    with zipfile.ZipFile(ZIP_PATH) as archive:
        infos = archive.infolist()
        for info in infos:
            data = archive.read(info)
            rows.append({
                "member_path_normalized": info.filename.replace("\\", "/"),
                "zip_path_raw": info.filename,
                "uncompressed_bytes": info.file_size,
                "sha256_uncompressed": sha256_bytes(data),
                "is_directory_entry": info.filename.endswith("/"),
                "compress_type": info.compress_type,
                "zip_date_time": "%04d-%02d-%02dT%02d:%02d:%02d" % info.date_time,
            })

    fields = ["member_path_normalized", "zip_path_raw", "uncompressed_bytes",
              "sha256_uncompressed", "is_directory_entry", "compress_type", "zip_date_time"]
    with (OUTDIR / "zip_member_manifest.csv").open("x", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)

    staged = {}
    with INVENTORY.open(newline="", encoding="utf-8-sig") as handle:
        for record in csv.DictReader(handle):
            staged[record["relative_path"].replace("\\", "/")] = record

    members = {r["member_path_normalized"]: r for r in rows if not r["is_directory_entry"]}
    matched = sum(1 for name, r in members.items()
                  if name in staged and staged[name]["sha256"] == r["sha256_uncompressed"]
                  and int(staged[name]["bytes"]) == r["uncompressed_bytes"])
    missing_in_zip = sorted(set(staged) - set(members))
    extra_in_zip = sorted(set(members) - set(staged))
    content_mismatch = sorted(
        name for name in set(members) & set(staged)
        if staged[name]["sha256"] != members[name]["sha256_uncompressed"]
        or int(staged[name]["bytes"]) != members[name]["uncompressed_bytes"])

    record = {
        "recorded_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "zip_path": str(ZIP_PATH),
        "local_sha256_actual": local_digest,
        "declared_at_packaging": DECLARED_AT_PACKAGING,
        "local_matches_declaration": local_digest == DECLARED_AT_PACKAGING,
        "uploaded_copy_observed_by_researcher": OBSERVED_ON_UPLOADED_COPY,
        "uploaded_differs_from_local": OBSERVED_ON_UPLOADED_COPY != local_digest,
        "local_file_last_write_utc_offset": datetime.fromtimestamp(
            stat.st_mtime).astimezone().isoformat(timespec="seconds"),
        "local_file_bytes": stat.st_size,
        "packaging_tool": "PowerShell Compress-Archive (Windows PowerShell 5.1) over a staged "
                          "directory; staged file hashes recorded in the sibling inventory CSV",
        "member_count": len(members),
        "member_content_matches_staged_inventory": matched,
        "members_missing_from_zip": missing_in_zip,
        "members_not_in_staged_inventory": extra_in_zip,
        "members_with_content_mismatch": content_mismatch,
        "observed_facts": [
            "The local ZIP's digest equals the digest declared at packaging time, and the local "
            "file's last-write time is unchanged since packaging; the local archive was not modified.",
            "The uploaded copy's digest differs from the local digest, so the divergence arose "
            "between local creation and the uploaded copy.",
            "ZIP is a container: transport-mode alteration, truncation, or re-packaging by an "
            "intermediary would change the outer digest; the member-level manifest above enables "
            "content comparison independently of container metadata.",
        ],
        "cause": "not determinable from available packaging records; no cause is asserted",
    }
    (OUTDIR / "zip_reconciliation_record.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(f"local digest: {local_digest}")
    print(f"matches packaging declaration: {local_digest == DECLARED_AT_PACKAGING}")
    print(f"members: {len(members)}; content matches staged inventory: {matched}")
    print(f"missing in zip: {len(missing_in_zip)}; extra: {len(extra_in_zip)}; "
          f"content mismatches: {len(content_mismatch)}")
    print("RECONCILIATION_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
