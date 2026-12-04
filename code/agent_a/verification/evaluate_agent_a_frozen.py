#!/usr/bin/env python3
"""Researcher-only, post-freeze evaluation of Agent A's frozen predictions.

Reuses the existing, hash-checked independent evaluator
(src/verification/evaluate.py) and CSV validator
(src/verification/validate_predictions.py), byte-identical (SHA-256 verified)
to the scripts used for the completed supervised-workflow evaluation.
Following that evaluation's documented wrapper pattern
(evaluate_workflow_frozen.py), this entry point extends the target to the
protocol's three pre-specified thresholds by relabelling the evaluator's
independently reconstructed returns at each fixed threshold, and verifies the
engine-computed validation risk-bin edges against Agent A's pre-frozen cut
points. It also reports test precision/recall at the pre-frozen
validation-selected alert thresholds.

No training, prediction generation, model selection or pipeline loading.
The evaluator and validator are loaded UNMODIFIED; nothing in the frozen
bundle is altered. Existing outputs are refused (exclusive creation).
Run as carol using the existing workspace Python (uv run python).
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

# Curated-layout path adaptation (2026-12-05, revised): historical absolute
# paths are replaced by curated-layout locations with environment overrides.
# Only path resolution changed; no evaluation logic was modified. This file is
# not byte-identical to its historical source. See code/README.md.
# - VIX_AGENT_A_FREEZE_DIR: freeze directory holding bundle/ plus the freeze
#   records; rebuild it from the curated tree with
#   code/verification/materialize_historical_layout.py agent-a-bundle
#   (default below points at the curated freeze records, whose bundle/
#   subdirectory the materializer creates).
# - VIX_AGENT_A_PREPARED: directory holding data_access_manifest.json. The
#   historical researcher-held manifest was recovered byte-identically into
#   the curated tree at data/test_features/data_access_manifest.json
#   (2026-12-05; SHA-256 in results/verification/SOURCES.csv), so the default
#   below now points there; the override remains available.
# - VIX_AGENT_A_EVAL_OUT: fresh output root; defaults to local_checks/.
_REPO = Path(__file__).resolve().parents[3]
FREEZE_DIR = Path(os.environ.get(
    "VIX_AGENT_A_FREEZE_DIR",
    str(_REPO / "local_checks" / "agent_a_freeze_dir")))
BUNDLE = FREEZE_DIR / "bundle"
OUT_ROOT = Path(os.environ.get(
    "VIX_AGENT_A_EVAL_OUT", str(_REPO / "local_checks" / "agent_a_evaluation")))
PREPARED = Path(os.environ.get(
    "VIX_AGENT_A_PREPARED", str(_REPO / "data" / "test_features")))
SP500 = _REPO / "data" / "raw" / "sp500.xls"
VIX = _REPO / "data" / "raw" / "VIX_History.csv"
ENGINE = _REPO / "code" / "workflow" / "verification" / "evaluate.py"
VALIDATOR = _REPO / "code" / "workflow" / "verification" / "validate_predictions.py"
MANIFEST = FREEZE_DIR / "hash_manifest.csv"
MANIFEST_DIGEST = "8985973f63d4cd7db8d310abefc832940c8d9a9b3e2a1781fef5f11095f67cdb"
FREEZE_RECORD = FREEZE_DIR / "freeze_record.json"
PREDICTION_RECORD = FREEZE_DIR / "prediction_freeze_record.json"
ENGINE_HASH = "253cac6975fa9da9fada93e782a717229d4e14b9def1d7f78cae2887ff93380a"
VALIDATOR_HASH = "b13d98e7079ce8a9c313618360a9776c3c8ec92fc1ff7606e2935f0ee7ce7e32"
FEATURE_SHA256 = "cbbaee761bf390ac869e231904d363ac981a8036bb49e47040e84fa5eace9bfe"
PREDICTIONS_RECORDED = {  # digests recorded BEFORE outcomes were revealed
    "results/agent_a/predictions_frozen.csv":
        "6534332c48a270cd3ec693ea89a0b6394b1cd453a267a75b91fc7cfc617c5b96",
    "results/agent_a/robustness/threshold_-1_5pct/predictions_frozen.csv":
        "549af247a059a28f95b7a506df4482ba581ceb14f5f72c84f6d4fc6a23bb612f",
    "results/agent_a/robustness/threshold_-3_0pct/predictions_frozen.csv":
        "84153806e9f03f3c24eeec6baa97aa027dae6c1b10c98bdd036b632eadec9f9f",
}
CASES = [
    ("20", -0.02, "", "primary", "threshold_-2_0pct", "PRIMARY",
     "results/agent_a/predictions_frozen.csv"),
    ("15", -0.015, "_m15", "robustness_m15", "threshold_-1_5pct", "ROBUSTNESS ONLY",
     "results/agent_a/robustness/threshold_-1_5pct/predictions_frozen.csv"),
    ("30", -0.03, "_m30", "robustness_m30", "threshold_-3_0pct", "ROBUSTNESS ONLY",
     "results/agent_a/robustness/threshold_-3_0pct/predictions_frozen.csv"),
]
PROBS = ["p_fixed", "p_expanding", "p_sp500_only", "p_model1", "p_model3"]
MODEL_COLS = {"model1": "p_model1", "model3": "p_model3", "sp500_only": "p_sp500_only"}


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


def read_csv_rows(path):
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main():
    require(os.name == "nt", "Run on the researcher's Windows computer")
    actor = subprocess.check_output(["whoami"], text=True).strip()
    require(not (OUT_ROOT / "evaluation_execution_record.json").exists(),
            "Evaluation already started; no overwrite: evaluation_execution_record.json")
    for case in CASES:
        require(not (OUT_ROOT / case[3]).exists(),
                f"Case output already exists; no overwrite: {case[3]}")

    prediction_record = load_json(PREDICTION_RECORD)
    freeze_record = load_json(FREEZE_RECORD)
    require(prediction_record["run_id"] == "agent_a", "Prediction record is for another run")
    require(freeze_record["run_id"] == "agent_a", "Freeze record is for another run")

    # Cross-verify recorded prediction digests against the prediction-freeze record.
    recorded_in_file = {}
    for run in prediction_record["scoring_runs"]:
        rel = run["output_path"].split("bundle\\", 1)[1].replace("\\", "/")
        recorded_in_file[rel] = run
    require(set(recorded_in_file) == set(PREDICTIONS_RECORDED), "Prediction inventory mismatch")
    for rel, run in recorded_in_file.items():
        require(run["output_sha256"] == PREDICTIONS_RECORDED[rel], f"Digest mismatch vs record: {rel}")
        require(run["exit_code"] == 0 and run["output_rows"] == 1255, f"Recorded run not clean: {rel}")

    # Watched inputs: engine, validator, manifest, bundle contents, raw sources, records.
    watch = {
        ENGINE: ENGINE_HASH,
        VALIDATOR: VALIDATOR_HASH,
        MANIFEST: MANIFEST_DIGEST,
        FREEZE_RECORD: sha256(FREEZE_RECORD),
        PREDICTION_RECORD: sha256(PREDICTION_RECORD),
    }
    manifest_rows = read_csv_rows(MANIFEST)
    require(len(manifest_rows) == 53, "Unexpected hash-manifest inventory")
    for row in manifest_rows:
        watch[BUNDLE / row["relative_path"].replace("/", "\\")] = row["sha256"]
    for rel, digest in PREDICTIONS_RECORDED.items():
        require(sha256(BUNDLE / rel.replace("/", "\\")) == digest,
                f"Frozen prediction does not match pre-evaluation digest: {rel}")

    preparation = load_json(PREPARED / "data_access_manifest.json")
    prep_manifest_path = PREPARED / "data_access_manifest.json"
    watch[prep_manifest_path] = sha256(prep_manifest_path)
    raw_hashes = preparation["raw_source_hashes_sha256_before_and_after_identical"]
    require(sha256(SP500) == raw_hashes["sp500.xls"], "S&P raw source identity mismatch")
    require(sha256(VIX) == raw_hashes["VIX_History.csv"], "VIX raw source identity mismatch")
    watch[SP500] = raw_hashes["sp500.xls"]
    watch[VIX] = raw_hashes["VIX_History.csv"]
    require(preparation["outputs_sha256"]["RESEARCHER_ONLY_DO_NOT_SHARE\\test_features.csv"]
            == FEATURE_SHA256 == prediction_record["feature_provenance"]["source_sha256"],
            "Feature provenance mismatch across records")

    def verify_all():
        for path, expected in watch.items():
            require(sha256(path) == expected, f"Hash changed: {path}")

    verify_all()

    # Check required plotting imports before unsealing outcomes.
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt  # noqa: F401

    validator = load_module("validate_predictions", VALIDATOR)
    engine = load_module("agent_a_independent_engine", ENGINE)
    require((engine.BLOCK, engine.RESAMPLES, engine.SEED) == (20, 2000, 20595),
            "Unexpected bootstrap settings")
    require(engine.validator is validator, "Independent validator import mismatch")
    base_labels = engine.independent_labels
    base_edges = engine.validation_edges
    eligibility_total = preparation["eligibility"]["rows"]
    prepared_partitions = preparation["partitions"]

    case_configs = {}
    for label, threshold, suffix, folder, art_dir, role, rel in CASES:
        cfg = load_json(BUNDLE / "results/agent_a/artifacts" / art_dir / "selected_config.json")
        require(cfg["target_threshold_decimal"] == threshold, f"Threshold mismatch in config: {folder}")
        require(cfg["target_column"] == {"20": "y_true", "15": "y15", "30": "y30"}[label],
                f"Target column mismatch in config: {folder}")
        require(math.isclose(cfg["p_fixed_train_frequency"],
                             float(read_csv_rows(BUNDLE / rel.replace("/", "\\"))[0]["p_fixed"]),
                             rel_tol=1e-12, abs_tol=1e-14),
                f"Frozen p_fixed differs from frozen config: {folder}")
        if folder == "primary":
            root_cfg = load_json(BUNDLE / "results/agent_a/selected_config.json")
            require(root_cfg == cfg, "Root primary config differs from primary artifact config")
        case_configs[folder] = cfg

    # The evaluator writes only into fresh per-case directories; enforce exclusive creation.
    original_save = engine.save_csv

    def exclusive_save(path, fields, rows):
        require(not Path(path).exists(), f"Output already exists; no overwrite: {path}")
        original_save(path, fields, rows)

    engine.save_csv = exclusive_save
    OUT_ROOT.mkdir(exist_ok=True)
    execution = {
        "run_id": "agent_a", "protocol": "plan.md v3.0", "recorded_by": actor,
        "evaluation_started_at": now(),
        "interpreter": sys.executable,
        "invocation": f'& "{sys.executable}" -B "{Path(__file__)}"',
        "interpreter_note": "the researcher workspace interpreter (my-analysis .venv) and uv "
                            "were blocked by an application-control policy (os error 4551); the "
                            "existing verified interpreter used for the frozen scoring was used "
                            "instead. The evaluator computes metrics and the bootstrap with the "
                            "standard library only, so this substitution cannot affect results.",
        "wrapper_sha256": sha256(Path(__file__)),
        "engine_sha256": sha256(ENGINE), "validator_sha256": sha256(VALIDATOR),
        "engine_and_validator_unchanged": True,
        "unchanged_vs_workflow_evaluation": {
            "engine_match": ENGINE_HASH, "validator_match": VALIDATOR_HASH,
            "note": "Byte-identical to the hash-verified scripts used for the completed "
                    "supervised-workflow evaluation (evaluate_workflow_frozen.py constants)."},
        "capability_gap_and_resolution":
            "src/verification/evaluate.py is hard-coded to the -2% primary target and the "
            "workflow wrapper is hard-coded to the workflow's records, so no pre-written "
            "Agent-A entry point existed. Resolution: this wrapper loads the UNMODIFIED "
            "engine and validator and applies the workflow's sanctioned pattern: relabel "
            "independently reconstructed returns at each pre-specified threshold and verify "
            "the engine-computed validation edges against the bundle's frozen cut points. "
            "No evaluator/validator modification; no analytical choice changed.",
        "runtime_versions": {"python_version": platform.python_version(),
                             "numpy_version": metadata.version("numpy"),
                             "scikit_learn_version": metadata.version("scikit-learn"),
                             "joblib_version": metadata.version("joblib"),
                             "matplotlib_version": matplotlib.__version__,
                             "note": "recorded only; the evaluator computes metrics and the "
                                     "bootstrap with the standard library, so these versions "
                                     "cannot affect results"},
        "bootstrap": {"block_length": 20, "resamples": 2000, "seed": 20595,
                      "confidence": "95% two-sided percentile, paired overlapping moving blocks"},
        "adaptations": ["Relabel independently reconstructed returns at each fixed threshold "
                        "(inclusive: y = 1 if return <= threshold)",
                        "Verify engine-computed validation edges against frozen per-model cut "
                        "points; frozen values are authoritative",
                        "Test precision/recall at pre-frozen validation-selected alert "
                        "thresholds, rule p >= threshold (as in frozen model_lib.py)",
                        "Exclusive CSV creation and separate fresh output directories"],
        "cases": [{"threshold": t, "label": lab, "directory": folder, "role": role,
                   "target_column": {"20": "y_true", "15": "y15", "30": "y30"}[lab]}
                  for lab, t, _, folder, _, role, _ in CASES],
        "input_sha256": {str(path): digest for path, digest in sorted(watch.items(), key=lambda kv: str(kv[0]))},
        "prediction_freeze_limitation": "Hashes demonstrate the frozen state but cannot alone "
                                        "prove the analyst was denied test outcomes (AGENTS.md 9.5).",
    }
    write_json_exclusive(OUT_ROOT / "evaluation_execution_record.json", execution)

    summaries = []
    original_argv = sys.argv[:]
    try:
        for label, threshold, suffix, folder, art_dir, role, rel in CASES:
            cfg = case_configs[folder]
            frozen_path = BUNDLE / rel.replace("/", "\\")
            validation_path = (
                BUNDLE / "results/agent_a/validation_predictions.csv" if folder == "primary"
                else BUNDLE / "results/agent_a/robustness" / art_dir / "validation_predictions.csv")
            case_out = OUT_ROOT / folder
            case_out.mkdir()  # refuse an existing folder, even if empty

            def threshold_labels(sp, vx, cutoff=threshold, total=eligibility_total,
                                 parts=prepared_partitions):
                eligible = base_labels(sp, vx)
                require(len(eligible) == total,
                        f"Independent eligibility count {len(eligible)} != prepared {total}")
                print(f"ROWS | independent common-sample eligibility | before={len(sp)} after={len(eligible)} "
                      "| reason=full feature windows, same-date VIX, observable outcome in 2000-2025")
                for row in eligible:
                    row["y_true"] = int(row["ret"] <= cutoff)
                counts = {
                    "training": sum(r["outcome_date"] < date(2016, 1, 1) for r in eligible),
                    "validation": sum(date(2016, 1, 1) <= r["outcome_date"] < date(2021, 1, 1) for r in eligible),
                    "test": sum(date(2021, 1, 1) <= r["outcome_date"] <= date(2025, 12, 31) for r in eligible),
                }
                require(counts["training"] == parts["train"], "Training partition mismatch")
                require(counts["validation"] == parts["validation"], "Validation partition mismatch")
                require(counts["test"] == parts["test"], "Test partition mismatch")
                for name, count in counts.items():
                    print(f"ROWS | outcome-date {name} partition | independent={count}")
                return eligible

            frozen_cuts = cfg["risk_bin_cut_points_validation_percentiles_20_40_60_80"]

            def verified_edges(path, eligible, frozen=frozen_cuts, case=folder):
                calculated = base_edges(path, eligible)
                require(calculated is not None, "Risk-bin edges were not produced")
                for model, cuts in frozen.items():
                    column = MODEL_COLS[model]
                    require(column in calculated, f"Missing edges for {column}")
                    require(all(math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-14)
                                for a, b in zip(calculated[column], cuts)),
                            f"Validation quantiles differ from frozen edges: {case}/{column}")
                merged = dict(calculated)
                for model, cuts in frozen.items():
                    merged[MODEL_COLS[model]] = list(cuts)  # authoritative pre-test values
                return merged

            engine.independent_labels = threshold_labels
            engine.validation_edges = verified_edges
            sys.argv = [str(ENGINE), "--run-id", "agent_a", "--frozen", str(frozen_path),
                        "--sha256", PREDICTIONS_RECORDED[rel], "--sp500", str(SP500),
                        "--vix", str(VIX), "--output", str(case_out),
                        "--validation-predictions", str(validation_path)]
            capture = io.StringIO()
            with contextlib.redirect_stdout(capture):
                exit_code = engine.main()
            console = capture.getvalue().replace("confirmed H1=", "all_Model3_comparisons_pass=")
            with (case_out / "console_log.txt").open("x", encoding="utf-8") as handle:
                handle.write(f"Threshold: {threshold}; role: {role}\n"
                             f"command: & \"{sys.executable}\" -B \"{Path(__file__)}\" "
                             f"(engine call: evaluate.main with --frozen {frozen_path} "
                             f"--target threshold {threshold})\n"
                             + console)
            require(exit_code == 0, f"Evaluator failed at threshold {threshold}: exit {exit_code}")
            require(all((case_out / "figures" / f"calibration_{col}.png").is_file() for col in PROBS),
                    "Required calibration figures were not produced")

            case_manifest = load_json(case_out / "evaluation_manifest.json")
            require(case_manifest["n_test"] == 1255, "Independent test count differs from frozen predictions")
            require(case_manifest["sha256_frozen"].lower() == PREDICTIONS_RECORDED[rel],
                    "Evaluated frozen digest differs from the recorded pre-evaluation digest")
            require(math.isclose(case_manifest["fixed_baseline"], cfg["p_fixed_train_frequency"],
                                 rel_tol=1e-12, abs_tol=1e-14),
                    "Independently reconstructed fixed baseline differs from the frozen configuration")

            evaluated = case_out / "predictions.csv"
            calendar = validator.market_calendar(SP500)
            errors = validator.validate(evaluated, "evaluated", calendar,
                                        {validator.iso_date(r["outcome_date"], "outcome_date")
                                         for r in read_csv_rows(frozen_path)})
            require(not errors, "Independent CSV validation failed: " + "; ".join(errors[:5]))

            # Precision/recall at the pre-frozen validation-selected alert thresholds.
            ev_rows = read_csv_rows(evaluated)
            ys = [int(r["y_true"]) for r in ev_rows]
            events = sum(ys)
            alert_rows = []
            for model, column in MODEL_COLS.items():
                threshold_value = cfg["alert_thresholds_validation_selected"][model]["threshold"]
                alerted = [float(r[column]) >= threshold_value for r in ev_rows]
                n_alerted = sum(alerted)
                true_positives = sum(1 for a, y in zip(alerted, ys) if a and y == 1)
                alert_rows.append({
                    "model": model, "frozen_threshold": threshold_value,
                    "rule": "p >= threshold (frozen, validation-selected)",
                    "n_test": len(ys), "test_events": events, "n_alerted": n_alerted,
                    "true_positives": true_positives,
                    "precision": (true_positives / n_alerted) if n_alerted else "",
                    "recall": (true_positives / events) if events else "",
                })
            original_save(case_out / "alert_threshold_performance.csv",
                          list(alert_rows[0]), alert_rows)

            risk_rows = read_csv_rows(case_out / "risk_bins.csv")
            empty_bins = {}
            for r in risk_rows:
                if str(r["n"]) in ("", "0"):
                    empty_bins.setdefault(r["model"], []).append(r["bin"])
            context = {"label": label, "threshold": threshold,
                       "target_column": cfg["target_column"], "role": role,
                       "risk_edges_source": str(BUNDLE / "results/agent_a/artifacts" / art_dir / "selected_config.json"),
                       "risk_bin_assignment": "right-on-ties (bisect_right); upper edge closed",
                       "frozen_edge_verification": "engine-computed validation quantiles equal the "
                                                   "bundle's frozen per-model cut points",
                       "empty_test_bins": empty_bins if empty_bins else "none",
                       "p_fixed_bin_note": "constant p_fixed assigns every test row to bin 5 "
                                           "(degenerate but correct); reported as diagnostic only",
                       "alert_threshold_rule": "p >= frozen validation-selected threshold",
                       "csv_validator": "PASS", "summary": case_manifest}
            write_json_exclusive(case_out / "threshold_context.json", context)
            summaries.append(context)
            print(f"EVALUATED: {folder} | threshold={threshold} | n_test={case_manifest['n_test']} | validator=PASS")
        verify_all()
        for rel, digest in PREDICTIONS_RECORDED.items():
            require(sha256(BUNDLE / rel.replace("/", "\\")) == digest,
                    f"Frozen prediction changed during evaluation: {rel}")

        primary_tests = read_csv_rows(OUT_ROOT / "primary" / "confirmatory_tests.csv")
        ordered = []
        for benchmark in ("p_fixed", "p_expanding", "p_sp500_only"):
            row = next(r for r in primary_tests
                       if r["model"] == "p_model3" and r["benchmark"] == benchmark)
            ordered.append(row)
        passed = [r["passed"] == "True" for r in ordered]
        decision = "strong support" if all(passed) else ("partial evidence" if any(passed) else "not supported")
        per_case_metrics = {folder: read_csv_rows(OUT_ROOT / folder / "metrics.csv")
                            for _, _, _, folder, _, _, _ in CASES}
        per_case_confirm = {folder: read_csv_rows(OUT_ROOT / folder / "confirmatory_tests.csv")
                            for _, _, _, folder, _, _, _ in CASES}
        per_case_alerts = {folder: read_csv_rows(OUT_ROOT / folder / "alert_threshold_performance.csv")
                           for _, _, _, folder, _, _, _ in CASES}
        generated = {str(path.relative_to(OUT_ROOT)).replace("\\", "/"): sha256(path)
                     for path in sorted(OUT_ROOT.rglob("*")) if path.is_file()}
        complete = {
            "run_id": "agent_a", "completed_at": now(), "recorded_by": actor,
            "all_watched_input_hashes_unchanged": True,
            "frozen_prediction_digests_unchanged": True,
            "primary_H1_decision": decision,
            "primary_ordered_comparisons": [
                {"benchmark": r["benchmark"], "delta_bs": r["delta_bs"],
                 "ci_lower": r["ci_lower"], "ci_upper": r["ci_upper"],
                 "passed": r["passed"] == "True"} for r in ordered],
            "decision_rule": "Delta_BS > 0 AND bootstrap 95% CI lower bound > 0; Model 3 in fixed "
                             "order vs fixed, expanding, S&P-only (plan.md Section 1)",
            "robustness_does_not_replace_primary_decision": True,
            "per_case_metrics": per_case_metrics,
            "per_case_confirmatory_tests": per_case_confirm,
            "per_case_alert_threshold_performance": per_case_alerts,
            "case_summaries": summaries,
            "generated_file_sha256": generated,
        }
        write_json_exclusive(OUT_ROOT / "evaluation_completed.json", complete)
        print(f"EVALUATION_OK: {OUT_ROOT}")
        print(f"PRIMARY H1: {decision}; ordered comparison passes: {passed}")
    finally:
        sys.argv = original_argv
    return OUT_ROOT


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"EVALUATION_STOPPED: {type(error).__name__}: {error}", file=sys.stderr)
        print("Preserve all files and report the error. Do not rerun or delete partial outputs.",
              file=sys.stderr)
        sys.exit(1)
