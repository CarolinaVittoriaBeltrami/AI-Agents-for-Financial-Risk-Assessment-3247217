#!/usr/bin/env python3
"""Run the workflow's frozen data-audit scripts in a compatibility sandbox.

The historical scripts resolve their project root relative to their own
location (src/workflow/ -> project root) and read analyst_inputs/ from it.
This runner builds a fresh sandbox under local_checks/ that reproduces that
layout from the curated tree, copies the frozen scripts there unchanged, and
executes them with the current interpreter (stdlib only; no fitting).

Outputs go exclusively into the sandbox; frozen results under results/ are
never touched. Every produced audit CSV must be byte-identical to the frozen
original under results/workflow/ (compare-against can point elsewhere for
disposable fixtures). ANY of the following makes the run fail with a nonzero
exit code and a clear report: a failed subprocess, a missing output, or
outputs whose bytes differ from the reference.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPTS = ("audit_step1_structure.py", "audit_step2_integrity_v2.py")
INPUTS = ("INPUTS_README.md", "sp500_history_to_2020.csv", "train_validation.csv",
          "vix_history_to_2020.csv")
EXPECTED_OUTPUTS = {
    "audit_step1_structure.py": ["results/workflow/audit_step1_structure.csv"],
    "audit_step2_integrity_v2.py": ["results/workflow/audit_step2_integrity.csv",
                                    "results/workflow/audit_step2_findings.csv"],
}


def sha256_bytes(data: bytes) -> str:
    import hashlib
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--output-dir", type=Path, default=None,
                        help="fresh sandbox directory (default: local_checks/workflow_audit_sandbox)")
    parser.add_argument("--compare-against", type=Path, default=None,
                        help="directory whose frozen outputs are the comparison "
                             "reference (default: <repo-root>; for disposable fixtures only)")
    args = parser.parse_args()
    root = args.repo_root.resolve()
    frozen_root = (args.compare_against or root).resolve()
    out = args.output_dir or (root / "local_checks" / "workflow_audit_sandbox")
    if out.exists():
        parser.error(f"output directory already exists: {out} (each run needs a fresh directory)")

    sandbox = out
    (sandbox / "src" / "workflow").mkdir(parents=True)
    (sandbox / "analyst_inputs").mkdir(parents=True)
    (sandbox / "results" / "workflow").mkdir(parents=True)

    for name in SCRIPTS:
        shutil.copy2(root / "code/workflow" / name, sandbox / "src" / "workflow" / name)
    for name in INPUTS:
        shutil.copy2(root / "data/development" / name, sandbox / "analyst_inputs" / name)

    report = {"sandbox": str(sandbox), "reference_root": str(frozen_root), "runs": []}
    failures = []
    for name in SCRIPTS:
        proc = subprocess.run([sys.executable, "-B", str(sandbox / "src" / "workflow" / name)],
                              capture_output=True, text=True)
        entry = {"script": name, "exit_code": proc.returncode,
                 "stdout_tail": proc.stdout.strip().splitlines()[-3:]}
        if proc.returncode != 0:
            failures.append(f"script {name} failed with exit code {proc.returncode}")
            entry["status"] = "SUBPROCESS_FAILED"
            entry["stderr_tail"] = proc.stderr.strip()[-500:]
            report["runs"].append(entry)
            continue
        produced = []
        for rel in EXPECTED_OUTPUTS[name]:
            f = sandbox / rel
            if not f.is_file():
                failures.append(f"script {name} did not produce required output {rel}")
                produced.append({"file": rel, "status": "MISSING_OUTPUT"})
                continue
            fresh_bytes = f.read_bytes()
            ref = frozen_root / rel
            if not ref.is_file():
                failures.append(f"reference file missing for comparison: {rel} "
                                f"(reference root {frozen_root})")
                produced.append({"file": rel, "status": "MISSING_REFERENCE"})
                continue
            ref_bytes = ref.read_bytes()
            identical = fresh_bytes == ref_bytes
            if not identical:
                failures.append(
                    f"output {rel} differs from the reference "
                    f"(fresh sha256 {sha256_bytes(fresh_bytes)}, "
                    f"reference sha256 {sha256_bytes(ref_bytes)})")
            produced.append({"file": rel, "status": "OK" if identical else "BYTES_DIFFER",
                             "bytes_identical_to_frozen": identical,
                             "fresh_sha256": sha256_bytes(fresh_bytes),
                             "reference_sha256": sha256_bytes(ref_bytes),
                             "fresh_bytes": len(fresh_bytes), "reference_bytes": len(ref_bytes)})
        entry["status"] = "OK" if not any(p.get("status") != "OK" for p in produced) else "FAILED"
        entry["produced"] = produced
        report["runs"].append(entry)

    report["failures"] = failures
    report["passed"] = not failures
    with (out / "sandbox_run_report.json").open("w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(json.dumps({"exit": "ok" if report["passed"] else "failed",
                      "failures": failures}))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
