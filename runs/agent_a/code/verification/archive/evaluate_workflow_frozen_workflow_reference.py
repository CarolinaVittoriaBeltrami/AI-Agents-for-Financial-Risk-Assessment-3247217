"""Researcher-only, post-freeze evaluation of the supervised VIX workflow.

Reuses the existing, hash-checked independent evaluator and CSV validator.
Extends the target to the protocol's three pre-specified thresholds using
the evaluator's independently reconstructed returns and common sample.
No training, prediction generation, model selection or pipeline loading.
Original scripts and frozen artifacts are not modified. Existing output
directories are refused. Run as carol using the existing workspace Python.
"""

import contextlib
import csv
import hashlib
import importlib.util
import io
import json
import math
import os
import platform
import subprocess
import sys
from datetime import date, datetime
from importlib import metadata
from pathlib import Path


CODE_RECORD_HASH = "dd4c73c35196ce00e6f9a699b0790a445a846c488c629c73aef5c746b587d718"
PREDICTION_RECORD_HASH = "31549cb3db4419db945bbfc89433fd91121265a37d30c0b44d4b97e5d597c6a5"
EVALUATOR_HASH = "253cac6975fa9da9fada93e782a717229d4e14b9def1d7f78cae2887ff93380a"
VALIDATOR_HASH = "b13d98e7079ce8a9c313618360a9776c3c8ec92fc1ff7606e2935f0ee7ce7e32"
CASES = [("20", -0.02, "", "primary"),
         ("15", -0.015, "_m15", "robustness_m15"),
         ("30", -0.03, "_m30", "robustness_m30")]
PROBS = ["p_fixed", "p_expanding", "p_sp500_only", "p_model1", "p_model3"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for part in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(part)
    return digest.hexdigest()


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write_json_exclusive(path, value):
    payload = json.dumps(value, indent=2, ensure_ascii=True, allow_nan=False) + "\n"
    with Path(path).open("x", encoding="utf-8", newline="\n") as handle:
        handle.write(payload)


def read_csv(path):
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def run_evaluation(workspace, researcher, prepared, actor,
                   code_record_hash=CODE_RECORD_HASH,
                   prediction_record_hash=PREDICTION_RECORD_HASH):
    workspace, researcher, prepared = map(Path, (workspace, researcher, prepared))
    output = researcher / "results/workflow_independent_evaluation"
    require(not output.exists(), f"Output already exists; no overwrite: {output}")
    decision_log = workspace / "results/workflow/decisions.md"
    require(decision_log.is_file(), "Existing decision log not found")
    code_path = researcher / "workflow_code_model_freeze.json"
    prediction_path = researcher / "workflow_prediction_freeze_recovered.json"
    require(sha256(code_path) == code_record_hash, "Code/model record changed")
    require(sha256(prediction_path) == prediction_record_hash, "Recovered prediction record changed")
    code = load_json(code_path)
    recovery = load_json(prediction_path)
    require(code["run_id"] == recovery["run_id"] == "workflow", "Wrong run ID")
    require(code["protocol"] == recovery["protocol"] == "plan.md v3.0", "Wrong protocol")
    require(code["recorded_by"].casefold() == actor.casefold() == recovery["recorded_by"].casefold(),
            "Run as the researcher who recorded the freezes")
    require(code["workspace"].casefold() == str(workspace).casefold(), "Wrong workspace")
    require(recovery["code_model_record_sha256"] == code_record_hash,
            "Recovered evidence references another model freeze")
    require(recovery["current_artifacts_match_pretest_freeze"] and
            recovery["test_features_match_preparation_manifest"], "Recovery verification incomplete")

    artifacts = code["artifacts"]
    require(len(artifacts) == 23 and len({a["path"] for a in artifacts}) == 23,
            "Unexpected frozen artifact inventory")
    watch = {code_path: code_record_hash, prediction_path: prediction_record_hash}
    for artifact in artifacts:
        path = workspace / artifact["path"]
        require(path.stat().st_size == artifact["size_bytes"], f"Size changed: {path.name}")
        watch[path] = artifact["sha256"]
    predicted = {item["path"]: item for item in recovery["predictions"]}
    require(set(predicted) == {f"results/workflow/predictions_frozen{s}.csv" for _, _, s, _ in CASES},
            "Unexpected recovered prediction inventory")
    for item in predicted.values():
        path = workspace / item["path"]
        require(path.stat().st_size == item["size_bytes"], f"Prediction size changed: {path.name}")
        watch[path] = item["sha256"]

    engine_path = researcher / "src/verification/evaluate.py"
    validator_path = researcher / "src/verification/validate_predictions.py"
    watch[engine_path] = EVALUATOR_HASH
    watch[validator_path] = VALIDATOR_HASH
    source_manifest = prepared / "data_access_manifest.json"
    watch[source_manifest] = recovery["preparation_manifest_sha256"]
    require(sha256(source_manifest) == watch[source_manifest], "Preparation record changed")
    preparation = load_json(source_manifest)
    sp500 = researcher / "data/raw/sp500.xls"
    vix = researcher / "data/raw/VIX_History.csv"
    original_hashes = preparation["raw_source_hashes_sha256_before_and_after_identical"]
    watch[sp500] = original_hashes[sp500.name]
    watch[vix] = original_hashes[vix.name]
    features = prepared / "test_features.csv"
    watch[features] = recovery["test_features_sha256"]

    def verify_all():
        for path, expected in watch.items():
            require(sha256(path) == expected, f"Hash changed: {path}")

    verify_all()
    config = load_json(workspace / "results/workflow/model_config.json")
    versions = {"python_version": platform.python_version(),
                "numpy_version": metadata.version("numpy"),
                "sklearn_version": metadata.version("scikit-learn"),
                "joblib_version": metadata.version("joblib")}
    require(all(config[k] == value for k, value in versions.items()),
            "Runtime versions differ from the frozen configuration")
    # Check required plotting imports before unsealing outcomes.
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt  # noqa: F401

    validator = load_module("validate_predictions", validator_path)
    engine = load_module("workflow_independent_engine", engine_path)
    require((engine.BLOCK, engine.RESAMPLES, engine.SEED) == (20, 2000, 20595),
            "Unexpected bootstrap settings")
    require(engine.validator is validator, "Independent validator import mismatch")
    base_labels = engine.independent_labels
    base_edges = engine.validation_edges
    risk_path = workspace / "results/workflow/risk_bins_frozen.csv"
    risk_rows = read_csv(risk_path)

    def frozen_edges(label):
        selected = [row for row in risk_rows if row["threshold"] == label]
        require(len(selected) == 5 and {r["prediction_column"] for r in selected} == set(PROBS),
                f"Incomplete frozen risk bins for threshold {label}")
        result = {}
        for row in selected:
            cuts = [float(row[f"cut{q}"]) for q in (20, 40, 60, 80)]
            require(cuts == sorted(cuts) and all(math.isfinite(c) and 0 <= c <= 1 for c in cuts),
                    "Invalid frozen risk edges")
            require(sum(int(row[f"bin{i}_n"]) for i in range(1, 6)) == config["rows"]["validation"],
                    "Frozen validation-bin counts do not reconcile")
            result[row["prediction_column"]] = cuts
        return result

    all_edges = {label: frozen_edges(label) for label, _, _, _ in CASES}

    def exclusive_save(path, fields, rows):
        with path.open("x", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            for row in rows:
                writer.writerow({key: engine.fmt(row.get(key, "")) for key in fields})

    engine.save_csv = exclusive_save
    output.parent.mkdir(parents=True, exist_ok=True)
    output.mkdir()  # refuse an existing folder, even if empty
    execution = {
        "run_id": "workflow", "protocol": "plan.md v3.0", "recorded_by": actor,
        "evaluation_started_at": now(), "runtime_versions": versions,
        "matplotlib_version": matplotlib.__version__,
        "code_model_freeze_record_sha256": code_record_hash,
        "prediction_freeze_record_sha256": prediction_record_hash,
        "wrapper_sha256": sha256(Path(__file__)),
        "original_evaluator_sha256": EVALUATOR_HASH,
        "original_validator_sha256": VALIDATOR_HASH,
        "adaptations": ["Relabel independently reconstructed returns at each fixed threshold",
                        "Use and verify pre-frozen validation risk-bin boundaries",
                        "Exclusive CSV creation and separate fresh output directories"],
        "bootstrap": {"block_length": 20, "resamples": 2000, "seed": 20595,
                      "confidence": "95% two-sided percentile, paired overlapping moving blocks"},
        "cases": [{"threshold": t, "label": label, "directory": folder,
                   "role": "primary" if label == "20" else "pre-specified robustness"}
                  for label, t, _, folder in CASES],
        "input_sha256": {str(path): digest for path, digest in watch.items()},
        "prediction_freeze_limitation": recovery["timestamp_note"],
    }
    write_json_exclusive(output / "evaluation_execution_record.json", execution)
    summaries = []
    original_argv = sys.argv[:]
    try:
        for label, threshold, suffix, folder in CASES:
            case_out = output / folder
            case_out.mkdir()

            def threshold_labels(sp, vx, cutoff=threshold):
                eligible = base_labels(sp, vx)
                print(f"ROWS | independent common-sample eligibility | before={len(sp)} after={len(eligible)} "
                      "| reason=full feature windows, same-date VIX, observable outcome in 2000-2025")
                for row in eligible:
                    row["y_true"] = int(row["ret"] <= cutoff)
                for part, test in (("training", lambda d: d < date(2016, 1, 1)),
                                   ("validation", lambda d: date(2016, 1, 1) <= d < date(2021, 1, 1)),
                                   ("test", lambda d: date(2021, 1, 1) <= d <= date(2025, 12, 31))):
                    count = sum(test(r["outcome_date"]) for r in eligible)
                    print(f"ROWS | outcome-date {part} partition | before={len(eligible)} after={count}")
                return eligible

            def verified_edges(path, eligible, threshold_label=label):
                calculated = base_edges(path, eligible)
                frozen = all_edges[threshold_label]
                require(calculated is not None and set(calculated) == set(frozen), "Risk-bin verification incomplete")
                for col in frozen:
                    require(all(math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-14)
                                for a, b in zip(calculated[col], frozen[col])),
                            f"Validation quantiles differ from frozen edges: {threshold_label}/{col}")
                return frozen  # authoritative pre-test values, not recomputed edges

            engine.independent_labels = threshold_labels
            engine.validation_edges = verified_edges
            frozen_path = workspace / f"results/workflow/predictions_frozen{suffix}.csv"
            validation_path = workspace / f"results/workflow/validation_predictions{suffix}.csv"
            sys.argv = [str(engine_path), "--run-id", "workflow", "--frozen", str(frozen_path),
                        "--sha256", predicted[str(frozen_path.relative_to(workspace)).replace('\\', '/')]["sha256"],
                        "--sp500", str(sp500), "--vix", str(vix), "--output", str(case_out),
                        "--validation-predictions", str(validation_path)]
            capture = io.StringIO()
            with contextlib.redirect_stdout(capture):
                exit_code = engine.main()
            console = capture.getvalue().replace("confirmed H1=", "all_Model3_comparisons_pass=")
            with (case_out / "console_log.txt").open("x", encoding="utf-8") as handle:
                handle.write(f"Threshold: {threshold}; role: {'PRIMARY' if label == '20' else 'ROBUSTNESS ONLY'}\n" + console)
            require(exit_code == 0, f"Evaluator failed at threshold {threshold}: exit {exit_code}")
            require(all((case_out / "figures" / f"calibration_{col}.png").is_file() for col in PROBS),
                    "Required calibration figures were not produced")
            case_summary = load_json(case_out / "evaluation_manifest.json")
            require(case_summary["n_test"] == predicted[str(frozen_path.relative_to(workspace)).replace('\\', '/')]["rows"],
                    "Independent test count differs from frozen predictions")
            evaluated = case_out / "predictions.csv"
            calendar = validator.market_calendar(sp500)
            errors = validator.validate(evaluated, "evaluated", calendar,
                                        {validator.iso_date(r["outcome_date"], "outcome_date") for r in read_csv(frozen_path)})
            require(not errors, "Independent CSV validation failed: " + "; ".join(errors[:5]))
            context = {"label": label, "threshold": threshold,
                       "role": "primary" if label == "20" else "pre-specified robustness",
                       "risk_edges_source": str(risk_path), "risk_bin_assignment": "right-on-ties",
                       "csv_validator": "PASS", "summary": case_summary}
            write_json_exclusive(case_out / "threshold_context.json", context)
            summaries.append(context)
            print(f"EVALUATED: {folder} | threshold={threshold} | n_test={case_summary['n_test']} | validator=PASS")
        verify_all()
        primary_tests = read_csv(output / "primary/confirmatory_tests.csv")
        ordered = [next(r for r in primary_tests if r["model"] == "p_model3" and r["benchmark"] == b)
                   for b in ("p_fixed", "p_expanding", "p_sp500_only")]
        passed = [row["passed"] == "True" for row in ordered]
        decision = "strong support" if all(passed) else ("partial evidence" if any(passed) else "not supported")
        generated = {str(path.relative_to(output)).replace("\\", "/"): sha256(path)
                     for path in sorted(output.rglob("*")) if path.is_file()}
        complete = {"run_id": "workflow", "completed_at": now(), "recorded_by": actor,
                    "all_watched_input_hashes_unchanged": True,
                    "primary_H1_decision": decision, "primary_ordered_comparisons_passed": passed,
                    "robustness_does_not_replace_primary_decision": True,
                    "case_summaries": summaries, "generated_file_sha256": generated}
        write_json_exclusive(output / "evaluation_completed.json", complete)
        addition = (f"\n\n## Independent evaluation — {complete['completed_at']}\n"
                    f"Recorded by: {actor}\nOutput: {output}\n"
                    "All three fixed thresholds evaluated; independent CSV checks passed.\n"
                    "Frozen model/prediction and original raw/script hashes unchanged.\n"
                    f"Primary H1 decision: {decision}\n"
                    "Robustness results are separate; no predictive models were changed.\n"
                    f"Completion record SHA-256: {sha256(output / 'evaluation_completed.json')}\n")
        with decision_log.open("r+", encoding="utf-8", newline="\n") as handle:
            handle.seek(0, os.SEEK_END)
            handle.write(addition)
        print(f"EVALUATION_OK: {output}")
        print(f"PRIMARY H1: {decision}; ordered comparison passes: {passed}")
    finally:
        sys.argv = original_argv
    return output


def main():
    require(os.name == "nt", "Run on the researcher's Windows computer")
    actor = subprocess.check_output(["whoami"], text=True).strip()
    run_evaluation(Path(r"C:\Users\carol\vix-workflow"), Path(r"C:\Users\carol\my-analysis"),
                   Path(r"C:\Users\carol\vix_private_prepared\RESEARCHER_ONLY_DO_NOT_SHARE"), actor)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"EVALUATION_STOPPED: {type(error).__name__}: {error}", file=sys.stderr)
        print("Preserve all files and report the error. Do not rerun or delete partial outputs.", file=sys.stderr)
        sys.exit(1)
