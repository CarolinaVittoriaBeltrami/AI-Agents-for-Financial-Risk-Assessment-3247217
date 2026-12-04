#!/usr/bin/env python3
"""Portable, assembly-time wrapper for Agent B's delivery inventory check.

Agent B's frozen verifier `runs/agent_b/scripts/verify_delivery.py` reads the
paths recorded in `delivery/delivery_inventory.csv` with Windows backslash
separators, so on non-Windows systems `Path(root) / "dir\\file"` can report
MISSING even though the file exists. The frozen verifier is preserved
unchanged; this wrapper performs the same inventory check with explicit
path normalization on every platform (Windows, Linux, macOS).

It is standard-library only. It never modifies `delivery/`.
Scope: inventory integrity (hashes, sizes, extra files). It is not an
evaluation reproduction and does not load models.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def normalize(rel: str) -> str:
    return rel.replace("\\", "/").strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--delivery-root", type=Path, required=True,
                        help="Agent B delivery directory (contains delivery_inventory.csv)")
    parser.add_argument("--output-dir", type=Path, required=True,
                        help="fresh directory for the report; existing directories are refused")
    args = parser.parse_args()
    try:
        args.output_dir.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        parser.error("--output-dir already exists; choose a fresh directory")

    root = args.delivery_root.resolve()
    inv_path = root / "delivery_inventory.csv"
    rows = list(csv.DictReader(inv_path.open(encoding="utf-8-sig", newline="")))

    detail, missing, sha_bad, size_bad, ok = [], 0, 0, 0, 0
    for entry in rows:
        rel = normalize(entry["path"])
        full = root / rel
        if not full.is_file():
            missing += 1
            detail.append({"path": rel, "status": "MISSING",
                           "expected_sha256": entry["sha256"], "actual_sha256": "",
                           "expected_bytes": entry["bytes"], "actual_bytes": ""})
            continue
        actual = sha256(full)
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
                       "actual_sha256": actual, "expected_bytes": entry["bytes"],
                       "actual_bytes": size})

    inventoried = {normalize(e["path"]).lower() for e in rows}
    on_disk = []
    for f in root.rglob("*"):
        if f.is_file():
            rel = normalize(str(f.relative_to(root)))
            if rel.lower() in ("delivery_inventory.csv",) or rel.lower() not in inventoried:
                if rel.lower() != "delivery_inventory.csv":
                    on_disk.append(rel)

    report = {
        "wrapper": "submission/verify_agent_b_delivery_portable.py (assembly-time, 2026-12)",
        "frozen_verifier": "runs/agent_b/scripts/verify_delivery.py (unchanged)",
        "delivery_root": str(root),
        "inventory_rows": len(rows),
        "matched_ok": ok,
        "missing": missing,
        "sha_mismatches": sha_bad,
        "size_mismatches": size_bad,
        "extra_files_not_in_inventory": on_disk,
        "passed": missing == 0 and sha_bad == 0 and size_bad == 0 and not on_disk,
    }
    with (args.output_dir / "inventory_detail.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(detail[0].keys()))
        w.writeheader()
        w.writerows(detail)
    with (args.output_dir / "inventory_report.json").open("w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(json.dumps({k: report[k] for k in ("inventory_rows", "matched_ok", "missing",
                                             "sha_mismatches", "size_mismatches",
                                             "passed")}))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
