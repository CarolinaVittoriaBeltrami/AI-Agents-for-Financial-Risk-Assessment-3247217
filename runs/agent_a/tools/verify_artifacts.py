#!/usr/bin/env python3
"""Verify every piece of frozen and evaluated evidence in this submission.

Standard library only. Checks, in order:

1. the frozen bundle: `freeze/hash_manifest.csv` digest and all 53 file
   hashes, against the submission's canonical locations (mapping in
   `freeze/submission_bundle_mapping.csv`);
2. the three frozen-prediction digests recorded before outcomes were released;
3. the evaluator and validator hashes (byte-identical to the scripts used for
   the completed supervised-workflow evaluation);
4. the 44 evaluation outputs against `evaluation/evaluation_completed.json`;
5. that every evaluated per-date file is a faithful join of the frozen
   probabilities with the audited labels (same dates, same probabilities,
   event totals 40 / 82 / 11);
6. `submission_manifest.csv` completeness (every file present with the recorded
   SHA-256, and every committed file listed).

Exit code 0 only if all checks pass. No file is written unless --output is
given; the default is a read-only verification.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MANIFEST_DIGEST = "8985973f63d4cd7db8d310abefc832940c8d9a9b3e2a1781fef5f11095f67cdb"
ENGINE_HASH = "253cac6975fa9da9fada93e782a717229d4e14b9def1d7f78cae2887ff93380a"
VALIDATOR_HASH = "b13d98e7079ce8a9c313618360a9776c3c8ec92fc1ff7606e2935f0ee7ce7e32"
PREDICTIONS = {
    "results/agent_a/predictions_frozen.csv":
        "6534332c48a270cd3ec693ea89a0b6394b1cd453a267a75b91fc7cfc617c5b96",
    "results/agent_a/robustness/threshold_-1_5pct/predictions_frozen.csv":
        "549af247a059a28f95b7a506df4482ba581ceb14f5f72c84f6d4fc6a23bb612f",
    "results/agent_a/robustness/threshold_-3_0pct/predictions_frozen.csv":
        "84153806e9f03f3c24eeec6baa97aa027dae6c1b10c98bdd036b632eadec9f9f",
}
EVENT_TOTALS = {"primary": 40, "m15": 82, "m30": 11}
CASE_DIRS = {"primary": "primary", "robustness_m15": "m15",
             "robustness_m30": "m30"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for part in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(part)
    return digest.hexdigest()


def read_rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def bundle_target(rel: str) -> str:
    """Map a frozen-bundle relative path to its submission location."""
    rel = rel.replace("\\", "/")
    fixed = {
        "plan.md": "protocol/plan.md",
        "AGENTS.md": "protocol/AGENTS.md",
        "clarifications.md": "protocol/clarifications.md",
        "data/README.md": "protocol/data_dictionary.md",
        "pyproject.toml": "environment/pyproject.toml",
        "uv.lock": "environment/uv.lock",
        "environment_versions.txt": "environment/environment_versions.txt",
        "results/agent_a/decisions.md": "records/frozen/decisions.md",
        "results/agent_a/run_manifest.md": "records/frozen/run_manifest.md",
        "results/agent_a/report.md": "reports/agent_a_report.md",
        "results/agent_a/selected_config.json": "artifacts/selected_config.json",
        "results/agent_a/predictions_frozen.csv": "predictions/frozen/primary.csv",
        "results/agent_a/robustness/threshold_-1_5pct/predictions_frozen.csv":
            "predictions/frozen/m15.csv",
        "results/agent_a/robustness/threshold_-3_0pct/predictions_frozen.csv":
            "predictions/frozen/m30.csv",
        "_maintenance_reference/maintenance_report.md":
            "maintenance/maintenance_report.md",
        "_maintenance_reference/README.md":
            "maintenance/bundle_maintenance_reference_README.md",
    }
    if rel in fixed:
        return fixed[rel]
    if rel.startswith("src/agent_a/"):
        return "code/agent_a/" + rel[len("src/agent_a/"):]
    if rel.startswith("results/agent_a/artifacts/"):
        return "artifacts/" + rel[len("results/agent_a/artifacts/"):]
    for prefix, case in (("results/agent_a/robustness/threshold_-1_5pct/", "m15"),
                         ("results/agent_a/robustness/threshold_-3_0pct/", "m30")):
        if rel.startswith(prefix):
            return f"validation/{case}/" + rel[len(prefix):]
    if rel.startswith("results/agent_a/"):
        return "validation/primary/" + rel[len("results/agent_a/"):]
    raise KeyError(f"unmapped bundle path: {rel}")


def evaluation_target(rel: str) -> str:
    rel = rel.replace("\\", "/")
    if rel.startswith("archive/"):
        return "code/verification/" + rel
    fixed = {
        "evaluate_agent_a_frozen.py": "code/verification/evaluate_agent_a_frozen.py",
        "evaluation_execution_record.json": "evaluation/evaluation_execution_record.json",
    }
    if rel in fixed:
        return fixed[rel]
    case, _, rest = rel.partition("/")
    short = CASE_DIRS[case]
    if rest == "predictions.csv":
        return f"predictions/evaluated/{short}.csv"
    if rest == "risk_bins.csv":
        return f"historical/superseded_diagnostics/{case}/risk_bins.csv"
    if rest.startswith("figures/"):
        return f"historical/superseded_diagnostics/{case}/{rest}"
    return f"evaluation/{short}/{rest}"


def main() -> int:
    failures: list[str] = []
    checks: list[str] = []

    def check(ok: bool, label: str) -> None:
        (checks if ok else failures).append(label)

    # 1. Frozen bundle.
    manifest_path = ROOT / "freeze" / "hash_manifest.csv"
    check(sha256(manifest_path) == MANIFEST_DIGEST,
          "freeze/hash_manifest.csv digest equals 8985973F...67CDB")
    manifest = read_rows(manifest_path)
    check(len(manifest) == 53, "hash manifest lists 53 frozen files")
    for row in manifest:
        rel = row["relative_path"].replace("\\", "/")
        target = ROOT / bundle_target(rel)
        ok = target.is_file() and sha256(target) == row["sha256"]
        check(ok, f"frozen hash: {rel} -> {bundle_target(rel)}")

    # 2. Frozen predictions.
    for rel, digest in PREDICTIONS.items():
        target = ROOT / bundle_target(rel)
        check(target.is_file() and sha256(target) == digest,
              f"frozen prediction digest: {target.relative_to(ROOT).as_posix()}")

    # 3. Engine and validator.
    check(sha256(ROOT / "code/verification/evaluate.py") == ENGINE_HASH,
          "evaluator equals independently verified hash 253CAC69...380A")
    check(sha256(ROOT / "code/verification/validate_predictions.py") == VALIDATOR_HASH,
          "validator equals independently verified hash B13D98E7...7E32")

    # 4. Evaluation outputs.
    completed = json.loads(
        (ROOT / "evaluation/evaluation_completed.json").read_text(encoding="utf-8-sig"))
    generated = completed["generated_file_sha256"]
    check(len(generated) == 44, "evaluation completion record lists 44 generated files")
    for rel, digest in generated.items():
        target = ROOT / evaluation_target(rel)
        check(target.is_file() and sha256(target) == digest,
              f"evaluation output hash: {rel} -> {target.relative_to(ROOT).as_posix()}")

    # 5. Evaluated predictions are a faithful join of frozen + audited labels.
    #    The evaluator serialises probabilities with 16 significant digits, so
    #    equality is required up to that documented serialisation precision.
    for case, short in (("primary", "primary"), ("robustness_m15", "m15"),
                        ("robustness_m30", "m30")):
        frozen = read_rows(ROOT / "predictions/frozen" / f"{short}.csv")
        evaluated = read_rows(ROOT / "predictions/evaluated" / f"{short}.csv")
        ok = len(frozen) == len(evaluated) == 1255
        dates_match = [r["outcome_date"] for r in frozen] == \
            [r["outcome_date"] for r in evaluated]
        probs_match = all(
            abs(float(f[col]) - float(e[col])) <= 1e-15
            for f, e in zip(frozen, evaluated)
            for col in ("p_fixed", "p_sp500_only", "p_model1", "p_model3"))
        events = sum(int(r["y_true"]) for r in evaluated)
        check(ok and dates_match and probs_match and events == EVENT_TOTALS[short],
              f"evaluated {short}: 1,255 rows, dates aligned, probabilities equal "
              f"to 16-digit serialisation, {EVENT_TOTALS[short]} events")

    # 6. Submission manifest completeness.
    manifest_csv = ROOT / "submission_manifest.csv"
    if manifest_csv.is_file():
        listed = {r["path"].replace("\\", "/"): r for r in read_rows(manifest_csv)}
        present = {
            p.relative_to(ROOT).as_posix(): p for p in ROOT.rglob("*")
            if p.is_file()
            and ".git" not in p.relative_to(ROOT).parts
            and "__pycache__" not in p.relative_to(ROOT).parts
            and p.suffix != ".pyc"
            and not p.relative_to(ROOT).parts[0].startswith("verification_run")
            and p.name != "submission_manifest.csv"
        }
        missing = sorted(set(listed) - set(present))
        extra = sorted(set(present) - set(listed))
        mismatched = [name for name in set(listed) & set(present)
                      if sha256(present[name]) != listed[name]["sha256"]
                      or str(present[name].stat().st_size) != listed[name]["bytes"]]
        check(not missing and not extra and not mismatched,
              f"submission_manifest.csv covers all committed files "
              f"(missing={len(missing)}, extra={len(extra)}, "
              f"mismatched={len(mismatched)})")
        for name in missing:
            failures.append(f"manifest lists absent file: {name}")
        for name in extra:
            failures.append(f"unlisted committed file: {name}")
        for name in mismatched:
            failures.append(f"manifest hash mismatch: {name}")

    print(f"CHECKS PASSED: {len(checks)}")
    if failures:
        print(f"CHECKS FAILED: {len(failures)}")
        for failure in failures:
            print("  FAIL:", failure)
        return 1
    print("ARTIFACTS VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
