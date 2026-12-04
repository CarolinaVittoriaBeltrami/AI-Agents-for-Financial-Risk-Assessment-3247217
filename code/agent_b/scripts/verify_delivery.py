"""Verify the delivered archive inventory byte-for-byte.

Checks:
  1. every path in delivery/delivery_inventory.csv exists, with the recorded
     SHA-256 and byte size;
  2. no file is present in delivery/ that is absent from the inventory
     (delivery_inventory.csv itself excluded);
  3. optional: the closeout archive SHA-256 recorded in the closeout receipt.

Writes a machine-readable report and a per-file detail CSV into a new
verification_output/<timestamp>/ directory. Never modifies delivery/.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import lib_agentb as lib


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--archive", type=Path, default=None,
                        help="optional delivery .zip to hash")
    parser.add_argument("--expected-archive-sha256", default=None)
    args = parser.parse_args(argv)

    outdir = args.output or lib.default_output_dir()
    outdir.mkdir(parents=True, exist_ok=True)

    root = lib.delivery_dir()
    inv = lib.read_rows(root / "delivery_inventory.csv")

    detail = []
    missing = sha_bad = size_bad = ok = 0
    for entry in inv:
        rel = entry["path"]
        full = root / rel
        if not full.exists():
            missing += 1
            detail.append({"path": rel, "status": "MISSING", "expected_sha256": entry["sha256"],
                           "actual_sha256": "", "expected_bytes": entry["bytes"], "actual_bytes": ""})
            continue
        actual = lib.sha256(full)
        size = full.stat().st_size
        status = "OK"
        if actual.lower() != entry["sha256"].lower():
            status = "SHA_MISMATCH"
            sha_bad += 1
        if size != int(entry["bytes"]):
            status = "SIZE_MISMATCH" if status == "OK" else status + "+SIZE_MISMATCH"
            size_bad += 1
        if status == "OK":
            ok += 1
        detail.append({"path": rel, "status": status, "expected_sha256": entry["sha256"],
                       "actual_sha256": actual, "expected_bytes": entry["bytes"], "actual_bytes": size})

    inventoried = {e["path"].replace("/", "\\").lower() for e in inv}
    on_disk = []
    for f in root.rglob("*"):
        if not f.is_file():
            continue
        rel = str(f.relative_to(root)).replace("/", "\\")
        if rel.lower() == "delivery_inventory.csv":
            continue
        if rel.lower() not in inventoried:
            on_disk.append(rel)

    lib.save_rows(outdir / "inventory_detail.csv", detail)

    # Provenance: the closeout manifest update must preserve the historical bytes.
    before = root / "researcher_records" / "run_manifest_before_closeout.md"
    after = root / "researcher_records" / "run_manifest_after_closeout.md"
    manifest_prefix = None
    if before.exists() and after.exists():
        b = before.read_bytes()
        a = after.read_bytes()
        manifest_prefix = {
            "before_bytes": len(b),
            "after_bytes": len(a),
            "prefix_preserved": a[:len(b)] == b,
            "appended_bytes": len(a) - len(b),
        }

    report = {
        "delivery_root": str(root),
        "inventory_rows": len(inv),
        "files_on_disk_excluding_inventory_csv": len(detail) + len(on_disk) - missing,
        "matched_ok": ok,
        "missing": missing,
        "sha_mismatches": sha_bad,
        "size_mismatches": size_bad,
        "extra_files_not_in_inventory": on_disk,
        "run_manifest_byte_prefix": manifest_prefix,
        "passed": missing == 0 and sha_bad == 0 and size_bad == 0 and not on_disk,
    }
    if manifest_prefix is not None and not manifest_prefix["prefix_preserved"]:
        report["passed"] = False

    if args.archive is not None:
        digest = lib.sha256(args.archive)
        report["archive"] = str(args.archive)
        report["archive_sha256"] = digest.upper()
        report["archive_sha256_expected"] = (args.expected_archive_sha256 or "").upper() or None
        report["archive_sha256_match"] = (
            None if not args.expected_archive_sha256
            else digest.upper() == args.expected_archive_sha256.upper()
        )
        if report["archive_sha256_match"] is False:
            report["passed"] = False

    (outdir / "delivery_verification.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print("=== DELIVERY INVENTORY VERIFICATION ===")
    for key in ("inventory_rows", "matched_ok", "missing", "sha_mismatches",
                "size_mismatches", "extra_files_not_in_inventory"):
        print(f"{key:38s}: {report[key]}")
    if manifest_prefix is not None:
        print(f"{'run_manifest_prefix_preserved':38s}: {manifest_prefix['prefix_preserved']} "
              f"({manifest_prefix['before_bytes']} -> {manifest_prefix['after_bytes']} bytes, "
              f"+{manifest_prefix['appended_bytes']})")
    if "archive_sha256" in report:
        print(f"{'archive_sha256':38s}: {report['archive_sha256']}")
        print(f"{'archive_sha256_match':38s}: {report['archive_sha256_match']}")
    print(f"{'PASSED':38s}: {report['passed']}")
    print(f"report: {outdir / 'delivery_verification.json'}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
