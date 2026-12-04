#!/usr/bin/env python3
"""Run the workflow's frozen data-audit scripts in a compatibility sandbox.

The historical scripts resolve their project root relative to their own
location (src/workflow/ -> project root) and read analyst_inputs/ from it.
This runner builds a fresh sandbox under local_checks/ that reproduces that
layout from the curated tree, copies the frozen scripts there unchanged, and
executes them with the current interpreter (stdlib only; no fitting).

Outputs go exclusively into the sandbox; frozen results under results/ are
never touched. The fresh audit CSVs are then compared byte-wise with the
frozen originals for confirmation.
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


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--output-dir", type=Path, default=None,
                        help="fresh sandbox directory (default: local_checks/workflow_audit_sandbox)")
    args = parser.parse_args()
    root = args.repo_root.resolve()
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

    env_outputs = {
        "audit_step1_structure.py": ["results/workflow/audit_step1_structure.csv"],
        "audit_step2_integrity_v2.py": ["results/workflow/audit_step2_integrity.csv",
                                        "results/workflow/audit_step2_findings.csv"],
    }
    report = {"sandbox": str(sandbox), "runs": []}
    ok = True
    for name in SCRIPTS:
        proc = subprocess.run([sys.executable, "-B", str(sandbox / "src" / "workflow" / name)],
                              capture_output=True, text=True)
        entry = {"script": name, "exit_code": proc.returncode,
                 "stdout_tail": proc.stdout.strip().splitlines()[-3:],
                 "stderr": proc.stderr.strip()[-500:]}
        produced = []
        for rel in env_outputs[name]:
            f = sandbox / rel
            if f.is_file():
                produced.append({"file": rel, "sha256": sha256(f)})
            else:
                ok = False
                entry["missing_output"] = rel
        entry["produced"] = produced
        ok = ok and proc.returncode == 0 and bool(produced)
        report["runs"].append(entry)

    # compare the fresh audit CSVs with the frozen originals (values, not bytes:
    # the sandbox may use a different Python minor version)
    comparisons = []
    pairs = [("results/workflow/audit_step1_structure.csv", "results/workflow/audit_step1_structure.csv"),
             ("results/workflow/audit_step2_integrity.csv", "results/workflow/audit_step2_integrity.csv"),
             ("results/workflow/audit_step2_findings.csv", "results/workflow/audit_step2_findings.csv")]
    for fresh_rel, frozen_rel in pairs:
        fresh = (sandbox / fresh_rel).read_text(encoding="utf-8-sig")
        frozen = (root / frozen_rel).read_text(encoding="utf-8-sig")
        comparisons.append({"file": fresh_rel, "equal_to_frozen_bytes": fresh == frozen})
    report["comparison_to_frozen"] = comparisons

    with (out / "sandbox_run_report.json").open("w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(json.dumps({"exit": "ok" if ok else "failed",
                      "comparisons": {c["file"]: c["equal_to_frozen_bytes"] for c in comparisons}}))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
