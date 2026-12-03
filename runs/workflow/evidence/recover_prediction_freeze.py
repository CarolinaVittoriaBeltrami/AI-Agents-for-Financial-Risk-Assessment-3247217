"""Verify existing VIX predictions and recover their empty freeze record.

Run as carol with the existing vix-workflow Python, outside OpenCode.
Does not fit models, regenerate prediction CSVs, read test outcomes, or
overwrite the failed record. The new timestamp is a recovery timestamp.
"""

import csv
import hashlib
import json
import math
import os
import platform
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import sklearn


REVIEWED_CODE_RECORD_SHA256 = "dd4c73c35196ce00e6f9a699b0790a445a846c488c629c73aef5c746b587d718"
FEATURES = ["vix_close_t", "vix_change_t", "vix_relative20_t",
            "sp500_return_t", "sp500_realized_vol20_t"]
MODEL_FEATURES = {
    "sp500_only": FEATURES[3:],
    "model1": FEATURES[:1],
    "model3": FEATURES,
}
THRESHOLDS = [("20", ""), ("15", "_m15"), ("30", "_m30")]
PRED_HEADER = ["feature_date", "outcome_date", "p_fixed", "p_sp500_only",
               "p_model1", "p_model3"]


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def timestamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def expected_artifacts():
    names = [
        "src/workflow/build_common_sample.py", "src/workflow/fit_and_predict.py",
        "pyproject.toml", "uv.lock", "plan.md", "AGENTS.md",
        "data/derived/workflow/common_sample.csv",
        "results/workflow/model_config.json",
        "results/workflow/grid_search_results.csv",
        "results/workflow/validation_diagnostics.csv",
        "results/workflow/risk_bins_frozen.csv",
    ]
    for _, suffix in THRESHOLDS:
        names.append(f"results/workflow/validation_predictions{suffix}.csv")
        names.extend(f"results/workflow/pipeline_{name}{suffix}.joblib"
                     for name in MODEL_FEATURES)
    return names


def read_table(path, expected):
    with Path(path).open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        header = reader.fieldnames
        require(header is not None and sorted(header) == sorted(expected),
                f"Unexpected header: {Path(path).name}; data records not read")
        rows = list(reader)
    require(bool(rows), f"Empty table: {Path(path).name}")
    require(all(None not in r and None not in r.values() for r in rows),
            f"Malformed row: {Path(path).name}")
    return rows


def recover(root, private, features_path, actor, expected_record_hash):
    """All work is verified before writing the new record or appending the log."""
    root, private, features_path = map(Path, (root, private, features_path))
    started = timestamp()
    code_record = private / "workflow_code_model_freeze.json"
    failed_record = private / "workflow_prediction_freeze.json"
    recovered_record = private / "workflow_prediction_freeze_recovered.json"
    decision_log = root / "results/workflow/decisions.md"
    require(not recovered_record.exists(), "Recovery record already exists; stop, do not retry")
    require(failed_record.is_file() and failed_record.stat().st_size == 0,
            "The original record is missing or not empty; manual review required")
    require(decision_log.is_file(), "Existing decisions.md was not found")
    require(sha256(code_record) == expected_record_hash,
            "Code/model freeze record differs from the reviewed record")
    frozen = json.loads(code_record.read_text(encoding="utf-8-sig"))
    require(frozen["run_id"] == "workflow" and frozen["protocol"] == "plan.md v3.0",
            "Wrong freeze run/protocol")
    require(str(root).casefold() == frozen["workspace"].casefold(), "Wrong workspace")
    require(actor.casefold() == frozen["recorded_by"].casefold(),
            "Run from the same researcher account that recorded the code/model freeze")
    artifacts = frozen["artifacts"]
    paths = [r["path"] for r in artifacts]
    require(len(paths) == len(set(paths)) and set(paths) == set(expected_artifacts()),
            "Incomplete or unexpected code/model inventory")

    def verify_frozen():
        require(sha256(code_record) == expected_record_hash, "Code/model record changed")
        for entry in artifacts:
            require(re.fullmatch(r"[0-9a-f]{64}", entry["sha256"]) is not None,
                    "Invalid digest in code/model inventory")
            path = root / entry["path"]
            require(path.stat().st_size == entry["size_bytes"] and
                    sha256(path) == entry["sha256"], f"Frozen artifact changed: {entry['path']}")

    verify_frozen()
    original_failed_hash = sha256(failed_record)
    feature_hash = sha256(features_path)
    preparation_path = features_path.with_name("data_access_manifest.json")
    preparation_hash = sha256(preparation_path)
    preparation = json.loads(preparation_path.read_text(encoding="utf-8-sig"))
    recorded = [value for key, value in preparation["outputs_sha256"].items()
                if key.replace("\\", "/") == "RESEARCHER_ONLY_DO_NOT_SHARE/test_features.csv"]
    require(len(recorded) == 1 and recorded[0].lower() == feature_hash,
            "Test-feature hash does not match the original preparation manifest")
    config = json.loads((root / "results/workflow/model_config.json").read_text(encoding="utf-8-sig"))
    observed_versions = {"python_version": platform.python_version(),
                         "numpy_version": np.__version__,
                         "sklearn_version": sklearn.__version__,
                         "joblib_version": joblib.__version__}
    require(all(config.get(key) == value for key, value in observed_versions.items()),
            "Runtime versions differ from the saved model configuration")

    features = read_table(features_path, ["feature_date", "outcome_date"] + FEATURES)
    pairs = [(r["feature_date"], r["outcome_date"]) for r in features]
    previous = None
    for row, pair in zip(features, pairs):
        fd = datetime.strptime(pair[0], "%Y-%m-%d").date()
        od = datetime.strptime(pair[1], "%Y-%m-%d").date()
        require(fd < od and 2021 <= od.year <= 2025, "Invalid test date pair")
        require(previous is None or (pair[0] > previous[0] and pair[1] > previous[1]),
                "Test dates are not strictly ordered and unique")
        require(all(math.isfinite(float(row[name])) for name in FEATURES),
                "Non-finite test feature")
        previous = pair

    output_paths = [root / f"results/workflow/predictions_frozen{suffix}.csv"
                    for _, suffix in THRESHOLDS]
    before_hashes = {str(p): sha256(p) for p in output_paths}
    verified = []
    for (label, suffix), path in zip(THRESHOLDS, output_paths):
        predictions = read_table(path, PRED_HEADER)
        require([(r["feature_date"], r["outcome_date"]) for r in predictions] == pairs,
                f"Prediction date pairs differ from test features: {path.name}")
        for row in predictions:
            require(all(math.isfinite(float(row[name])) and 0 <= float(row[name]) <= 1
                        for name in PRED_HEADER[2:]), f"Invalid probability: {path.name}")
        p_fixed = float(config["p_fixed_train"][label])
        require(all(float(r["p_fixed"]) == p_fixed for r in predictions),
                f"Fixed baseline differs from the frozen configuration: {path.name}")
        discrepancies = {}
        for name, names in MODEL_FEATURES.items():
            pipeline = joblib.load(root / f"results/workflow/pipeline_{name}{suffix}.joblib")
            matrix = np.array([[float(row[f]) for f in names] for row in features])
            require(np.array_equal(pipeline.named_steps["lr"].classes_, [0, 1]),
                    "Pipeline class order differs from [0, 1]")
            recalculated = pipeline.predict_proba(matrix)[:, 1]  # no fitting
            saved = np.array([float(row[f"p_{name}"]) for row in predictions])
            require(np.all(np.isfinite(recalculated)) and
                    np.allclose(saved, recalculated, rtol=1e-10, atol=1e-12),
                    f"Existing probabilities differ from prediction-only check: {path.name}/{name}")
            discrepancies[name] = float(np.max(np.abs(saved - recalculated)))
        verified.append({"path": str(path.relative_to(root)).replace("\\", "/"),
                         "size_bytes": path.stat().st_size, "rows": len(predictions),
                         "sha256": before_hashes[str(path)],
                         "prediction_only_check_max_abs_difference": discrepancies})

    verify_frozen()
    require(sha256(features_path) == feature_hash, "Test features changed during recovery")
    require(sha256(preparation_path) == preparation_hash, "Preparation manifest changed")
    require(all(sha256(p) == before_hashes[str(p)] for p in output_paths),
            "An existing prediction file changed during recovery")
    require(failed_record.stat().st_size == 0 and sha256(failed_record) == original_failed_hash,
            "Original failed record changed")
    recovered_at = timestamp()
    evidence = {
        "run_id": "workflow", "protocol": "plan.md v3.0", "recorded_by": actor,
        "record_type": "RECOVERED prediction freeze evidence",
        "verification_started_at": started, "prediction_freeze_recorded_at": recovered_at,
        "timestamp_note": "Recovery-time recording; not a retrospective certification of the original execution time.",
        "original_execution_exit_code": "Not independently recovered from the earlier console session",
        "supersedes_failed_record": {"path": str(failed_record), "size_bytes": 0,
                                     "sha256": original_failed_hash, "preserved": True},
        "code_model_record": str(code_record), "code_model_record_sha256": expected_record_hash,
        "current_artifacts_match_pretest_freeze": True,
        "test_features_path": str(features_path), "test_features_sha256": feature_hash,
        "test_features_match_preparation_manifest": True,
        "preparation_manifest_sha256": preparation_hash, "runtime_versions": observed_versions,
        "verification": "Existing CSVs checked against frozen pipelines using prediction only; no CSV regenerated and no model fitted.",
        "comparison_tolerances": {"relative": 1e-10, "absolute": 1e-12},
        "test_outcomes_read_during_recovery": False, "test_metrics_computed": False,
        "predictions": verified,
    }
    payload = json.dumps(evidence, indent=2, ensure_ascii=True, allow_nan=False) + "\n"
    with recovered_record.open("x", encoding="utf-8", newline="\n") as handle:
        handle.write(payload)
    correction = (f"\n\n## Prediction-freeze recovery — {recovered_at}\n"
                  f"Recorded by: {actor}\n"
                  "Correction: the earlier entry referencing workflow_prediction_freeze.json "
                  "does not certify a completed freeze: that record is empty. "
                  "The empty file and prior log entries are preserved.\n"
                  f"Authoritative recovery record: {recovered_record}\n"
                  f"Record SHA-256: {sha256(recovered_record)}\n"
                  "Current code/model hashes match the pre-test freeze; existing predictions "
                  "match a prediction-only check. Original execution timing/checks are not "
                  "retroactively certified. No model refitted or prediction CSV rewritten.\n"
                  + "".join(f"{r['sha256']}  {r['path']}\n" for r in verified)
                  + "Independent evaluation: NOT STARTED.\n")
    try:
        with decision_log.open("r+", encoding="utf-8", newline="\n") as handle:
            handle.seek(0, os.SEEK_END)
            handle.write(correction)
    except Exception:
        print(f"RECOVERY RECORD SAVED, BUT LOG APPEND FAILED: {recovered_record}")
        raise
    print(f"RECOVERY_OK: {recovered_record}")
    for row in verified:
        print(f"VERIFIED: {row['path']} | rows={row['rows']} | SHA256={row['sha256']}")
    print("Original empty record, all prediction CSVs, and frozen model artifacts preserved.")
    print("No test outcomes read and no test metrics calculated.")
    return recovered_record


def main():
    require(os.name == "nt", "Run this recovery script on the researcher's Windows computer")
    actor = subprocess.check_output(["whoami"], text=True).strip()
    return recover(Path(r"C:\Users\carol\vix-workflow"),
                   Path(r"C:\Users\carol\my-analysis"),
                   Path(r"C:\Users\carol\vix_private_prepared\RESEARCHER_ONLY_DO_NOT_SHARE\test_features.csv"),
                   actor, REVIEWED_CODE_RECORD_SHA256)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"RECOVERY_STOPPED: {type(error).__name__}: {error}", file=sys.stderr)
        print("Do not delete files or rerun prediction generation. Report this message.", file=sys.stderr)
        sys.exit(1)
