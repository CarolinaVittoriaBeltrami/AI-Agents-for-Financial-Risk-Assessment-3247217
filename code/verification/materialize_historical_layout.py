#!/usr/bin/env python3
"""Materialize historical package layouts from this repository's Git history.

The curated submission keeps the frozen scripts but not every intermediate
directory layout they were historically executed against. This tool
materializes such layouts byte-for-byte from a recorded baseline commit into
a fresh directory under local_checks/, so the historical verifiers can run
unchanged.

REQUIREMENT: a **full Git clone** of this repository containing the baseline
commit 1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055 (a shallow clone or an
extracted ZIP does not work; the tool verifies this before writing anything).
Running from an extracted ZIP without Git is therefore not possible for these
two materializations.

Subcommands:
  agent-b-delivery  Agent B's full delivery/ tree (331 inventoried files),
                    for code/agent_b/scripts/verify_delivery.py.
  agent-a-bundle    Agent A's freeze directory (bundle/ plus freeze records),
                    for code/agent_a/verification/evaluate_agent_a_frozen.py
                    and code/agent_a/correction/correct_risk_bins.py.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

BASELINE = "1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def to_os_path(p: Path) -> str:
    """Windows long-path form where appropriate; plain path elsewhere."""
    if os.name == "nt":
        return "\\\\?\\" + str(p)
    return str(p)


def git_binary() -> str:
    found = shutil.which("git")
    if not found:
        raise SystemExit(
            "git executable not found on PATH. Materialization requires a full "
            "Git clone of this repository (it cannot run from an extracted ZIP).")
    return found


def require_baseline(git: str, repo: Path, baseline: str) -> None:
    r = subprocess.run([git, "-C", str(repo), "cat-file", "-e",
                        f"{baseline}^{{commit}}"], capture_output=True)
    if r.returncode != 0:
        raise SystemExit(
            f"baseline commit {baseline} not found in this clone. Materialization "
            "requires a full Git clone containing commit "
            "1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055 (see code/README.md).")


def require_source_paths(git: str, repo: Path, baseline: str, paths: list[str]) -> None:
    """Pre-flight: every source path must exist in the baseline commit before
    any output byte is written (no partial output trees on failure)."""
    missing = []
    for rel in paths:
        r = subprocess.run([git, "-C", str(repo), "cat-file", "-e",
                            f"{baseline}:{rel}"], capture_output=True)
        if r.returncode != 0:
            missing.append(rel)
    if missing:
        raise SystemExit(
            "pre-flight failed: the following source paths are absent from the "
            "baseline commit:\n  " + "\n  ".join(missing[:20]) +
            ("\n  ..." if len(missing) > 20 else ""))


def git_show(repo: Path, baseline: str, path: str) -> bytes:
    import shutil
    git = shutil.which("git")
    if not git:
        raise SystemExit("git executable not found on PATH; the materializer needs a full Git clone")
    r = subprocess.run([git, "-C", str(repo), "show", f"{baseline}:{path}"],
                       capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"git show failed for {path}: {r.stderr.decode(errors='replace')[:200]}")
    return r.stdout


def write_long(out_root: Path, rel: str, data: bytes) -> Path:
    dest = out_root / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    with open(to_os_path(dest), "wb") as fh:
        fh.write(data)
    return dest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("what", choices=["agent-b-delivery", "agent-a-bundle"])
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--baseline", default=BASELINE)
    parser.add_argument("--output-dir", type=Path, default=None,
                        help="fresh target directory (default: local_checks/<name>)")
    args = parser.parse_args()
    root = args.repo_root.resolve()
    if args.what == "agent-b-delivery":
        out = args.output_dir or (root / "local_checks" / "agent_b_delivery")
        prefix = "runs/agent_b/delivery/"
        rows = [(r["path"], None, None)
                for r in csv.DictReader((root / "code/agent_b/delivery_inventory.csv")
                                        .open(encoding="utf-8-sig", newline=""))]
    else:
        out = args.output_dir or (root / "local_checks" / "agent_a_freeze_dir")
        prefix = "runs/agent_a/"
        mapping = list(csv.DictReader((root / "results/agent_a/freeze/submission_bundle_mapping.csv")
                                      .open(encoding="utf-8-sig", newline="")))
        rows = [(m["bundle_relative_path"], m["submission_path"], m["sha256"]) for m in mapping]

    if out.exists():
        parser.error(f"output directory already exists: {out} (each run needs a fresh directory)")
    out = out.resolve()

    git = git_binary()
    require_baseline(git, root, args.baseline)

    if args.what == "agent-b-delivery":
        source_paths = ([prefix + "delivery_inventory.csv"] +
                        [prefix + rel.replace("\\", "/") for rel, _s, _h in rows])
    else:
        source_paths = [prefix + (sub_path or rel).replace("\\", "/")
                        for rel, sub_path, _h in rows]
    require_source_paths(git, root, args.baseline, source_paths)
    out.mkdir(parents=True)

    written, mismatches = 0, 0
    if args.what == "agent-b-delivery":
        # verify_delivery.py reads the inventory from the delivery root itself
        inv = git_show(root, args.baseline, prefix + "delivery_inventory.csv")
        write_long(out, "delivery_inventory.csv", inv)
    for rel, sub_path, expected in rows:
        if args.what == "agent-b-delivery":
            src = prefix + rel
            dest_rel = rel
        else:
            src = prefix + (sub_path or rel)
            dest_rel = "bundle/" + rel
        data = git_show(root, args.baseline, src.replace("\\", "/"))
        dest = write_long(out, dest_rel.replace("\\", "/"), data)
        written += 1
        if expected and sha256(dest).lower() != expected.lower():
            mismatches += 1
            print("HASH MISMATCH", dest_rel)

    # copy the curated freeze records alongside the bundle (agent-a-bundle only)
    copied_records = []
    if args.what == "agent-a-bundle":
        for name in ("hash_manifest.csv", "freeze_record.json",
                     "prediction_freeze_record.json", "scoring_report.md",
                     "submission_bundle_mapping.csv"):
            src = root / "results/agent_a/freeze" / name
            if src.is_file():
                shutil_copy(src, out / name)
                copied_records.append(name)

    report = {
        "baseline_commit": args.baseline,
        "what": args.what,
        "files_materialized": written,
        "hash_mismatches": mismatches,
        "records_copied_from_curated_tree": copied_records,
        "output_dir": str(out),
    }
    # written OUTSIDE the materialized tree so that frozen verifiers which
    # forbid extra files inside it are not affected
    report_path = out.parent / f"{out.name}_materialization_report.json"
    with report_path.open("w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(json.dumps({k: report[k] for k in ("files_materialized", "hash_mismatches", "records_copied_from_curated_tree")}))
    return 0 if mismatches == 0 else 1


def shutil_copy(src: Path, dst: Path) -> None:
    import shutil
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


if __name__ == "__main__":
    sys.exit(main())
