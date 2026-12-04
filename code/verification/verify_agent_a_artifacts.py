#!/usr/bin/env python3
"""Verify Agent A's retained artifacts against its original freeze manifest.

Thin assembly-time wrapper (2026-12-04, curated submission). Agent A's frozen
verifier `tools_original/verify_artifacts.py` checked a 53-file bundle against
`freeze/hash_manifest.csv` using Agent A's original snapshot layout. This
wrapper performs the same hash verification against the curated layout by
translating the recorded canonical paths with an explicit prefix map. The
frozen verifier and its mapping CSV are retained unchanged.

Standard library only; read-only; writes a report only to the fresh output
directory given with --output-dir.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

# Curated-layout translations for the canonical submission paths recorded in
# freeze/submission_bundle_mapping.csv (original snapshot layout on the left).
PATH_MAP = [
    ("protocol/data_dictionary.md", "protocol/data_README.md"),
    ("environment/", "code/agent_a/environment/"),
    ("artifacts/", "results/agent_a/artifacts/"),
    ("predictions/", "results/agent_a/predictions/"),
    ("evaluation/", "results/agent_a/evaluation/"),
    ("validation/", "results/agent_a/validation/"),
    ("diagnostics_corrected/", "results/agent_a/diagnostics_corrected/"),
    ("freeze/", "results/agent_a/freeze/"),
    ("code/agent_a/", "code/agent_a/"),
    ("code/verification/evaluate.py", "code/workflow/verification/evaluate.py"),
    ("code/verification/validate_predictions.py", "code/workflow/verification/validate_predictions.py"),
    ("records/frozen/decisions.md", "results/agent_a/records_frozen/decisions.md"),
    ("records/frozen/run_manifest.md", "results/agent_a/records_frozen/run_manifest.md"),
    ("maintenance/maintenance_report.md", "results/error_evidence/agent_a_maintenance_report.md"),
    ("reports/agent_a_report.md", "results/error_evidence/agent_a_report_point_in_time.md"),
    ("protocol/AGENTS.md", "protocol/AGENTS.md"),
    ("protocol/clarifications.md", "protocol/clarifications.md"),
    ("protocol/plan.md", "protocol/plan.md"),
]
# Canonical paths intentionally not retained in the curated tree (documented
# in results/verification/SOURCES.csv and results/error_evidence/INDEX.md);
# each is a secondary copy, a snapshot inventory file, or superseded material.
EXCLUDED = {
    "_maintenance_reference/maintenance_report.md",
    "_maintenance_reference/README.md",
    "maintenance/bundle_maintenance_reference_README.md",
    "submission_manifest.csv",
    "README.md",
    "freeze/bundle_copy_verification.csv",
    "freeze/freeze_report.md",
    "freeze/submission_bundle_mapping.csv",
    "freeze/hash_manifest.csv",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def translate(canonical: str) -> str | None:
    for old, new in PATH_MAP:
        if canonical == old or canonical.startswith(old):
            return new + canonical[len(old):]
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--output-dir", type=Path, required=True,
                        help="fresh directory for the report; existing directories are refused")
    args = parser.parse_args()
    try:
        args.output_dir.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        parser.error("--output-dir already exists; choose a fresh directory")

    root = args.repo_root.resolve()
    manifest_path = root / "results/agent_a/freeze/hash_manifest.csv"
    mapping_path = root / "results/agent_a/freeze/submission_bundle_mapping.csv"
    mapping = {r["bundle_relative_path"].replace("\\", "/"): r["submission_path"]
               for r in csv.DictReader(mapping_path.open(encoding="utf-8-sig", newline=""))}

    detail, ok, bad, excluded, unmapped = [], 0, 0, 0, 0
    for row in csv.DictReader(manifest_path.open(encoding="utf-8-sig", newline="")):
        rel = row["relative_path"].replace("\\", "/")
        expected = row["sha256"].lower()
        bundle_rel = mapping.get(rel, rel)
        if rel in EXCLUDED or bundle_rel in EXCLUDED:
            excluded += 1
            detail.append({"path": rel, "status": "EXCLUDED", "note": "not retained in the curated tree; see SOURCES.csv"})
            continue
        target_rel = translate(bundle_rel)
        if target_rel is None:
            unmapped += 1
            detail.append({"path": rel, "status": "UNMAPPED", "expected_sha256": expected})
            continue
        full = root / target_rel
        if not full.is_file():
            bad += 1
            detail.append({"path": rel, "target": target_rel, "status": "MISSING", "expected_sha256": expected})
            continue
        if sha256(full) != expected:
            bad += 1
            detail.append({"path": rel, "target": target_rel, "status": "HASH_MISMATCH",
                           "expected_sha256": expected, "actual_sha256": sha256(full)})
            continue
        ok += 1
        detail.append({"path": rel, "target": target_rel, "status": "OK", "sha256": expected})

    report = {
        "wrapper": "code/verification/verify_agent_a_artifacts.py (assembly-time adaptation)",
        "frozen_verifier": "code/agent_a/tools_original/verify_artifacts.py (unchanged, original layout)",
        "manifest_rows": ok + bad + excluded + unmapped,
        "verified_ok": ok,
        "failed": bad,
        "excluded_not_retained": excluded,
        "unmapped": unmapped,
        "passed": bad == 0 and unmapped == 0,
    }
    fieldnames = ["path", "target", "status", "expected_sha256", "actual_sha256", "sha256", "note"]
    with (args.output_dir / "agent_a_artifact_check.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(detail)
    with (args.output_dir / "agent_a_artifact_check.json").open("w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(json.dumps({k: report[k] for k in ("manifest_rows", "verified_ok", "failed", "excluded_not_retained", "unmapped", "passed")}))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
