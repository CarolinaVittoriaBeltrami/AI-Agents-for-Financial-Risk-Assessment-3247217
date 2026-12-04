#!/usr/bin/env python3
"""Run all submission verification checks in sequence.

Creates a fresh output directory (default: `verification_run_<timestamp>`) and
runs, in order:

1. `tools/verify_artifacts.py` — frozen/evaluated hash verification;
2. `tools/reproduce_evaluation.py` — metrics, confirmatory tests and alerts;
3. `tools/verify_corrected_diagnostics.py` — corrected risk-bin diagnostics.

Standard library only. Exit code 0 only if every check passes.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=ROOT / f"verification_run_{datetime.now():%Y%m%d_%H%M%S}",
                        help="fresh output directory for verification evidence")
    args = parser.parse_args()
    if args.output.exists():
        parser.error(f"output directory already exists: {args.output}")
    args.output.mkdir(parents=True)

    commands = [
        ("artifacts", [sys.executable, "-B", str(ROOT / "tools/verify_artifacts.py")]),
        ("evaluation", [sys.executable, "-B", str(ROOT / "tools/reproduce_evaluation.py"),
                        "--output", str(args.output / "evaluation")]),
        ("diagnostics", [sys.executable, "-B", str(ROOT / "tools/verify_corrected_diagnostics.py"),
                         "--output", str(args.output / "diagnostics")]),
    ]
    results = {}
    for name, command in commands:
        print(f"=== {name} ===", flush=True)
        completed = subprocess.run(command, cwd=ROOT)
        results[name] = completed.returncode
        print(f"=== {name}: exit {completed.returncode} ===", flush=True)

    print("\nSUMMARY")
    for name, code in results.items():
        print(f"  {name}: {'PASS' if code == 0 else 'FAIL'}")
    return 0 if all(code == 0 for code in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
