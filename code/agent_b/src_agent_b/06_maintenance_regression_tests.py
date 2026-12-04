"""Pre-freeze maintenance regression tests for Agent B.

Run:
    uv run python src/agent_b/06_maintenance_regression_tests.py \
        --maintenance-dir results/agent_b/prefreeze_maintenance/<timestamp>

Scope: this script never reruns model development. It reads the saved
validation predictions and the saved modelling dataset, and writes only inside
the maintenance directory.

Covered:
  * alert-threshold selection on tied probabilities (synthetic + real data)
  * frozen-prediction contract: no overwrite, path aliases, schema, empty input,
    non-numeric/non-finite features, duplicate dates, date windows, output
    columns
  * data-audit checks: duplicate/missing date pairs, feature discrepancies,
    label and partition mismatches, invalid values
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import alert_thresholds as at  # noqa: E402
import audit_checks as ac  # noqa: E402
import fit_and_predict as fp  # noqa: E402
import run_common as rc  # noqa: E402

RESULTS: list[dict] = []


def record(name: str, passed: bool, detail: str) -> None:
    RESULTS.append({"test": name, "passed": bool(passed), "detail": detail})
    print(("[PASS] " if passed else "[FAIL] ") + name + " :: " + detail)


def expect_error(name: str, fn, needle: str = "") -> None:
    """Assert that `fn()` raises ContractError (optionally mentioning `needle`)."""
    try:
        fn()
    except fp.ContractError as exc:
        msg = str(exc)
        record(name, needle.lower() in msg.lower() if needle else True, msg)
    except Exception as exc:  # unexpected exception type
        record(name, False, f"unexpected {type(exc).__name__}: {exc}")
    else:
        record(name, False, "no error raised")


def expect_ok(name: str, fn) -> None:
    try:
        fn()
    except Exception as exc:
        record(name, False, f"{type(exc).__name__}: {exc}")
    else:
        record(name, True, "completed")


# ---------------------------------------------------------------------------
# 1. Alert-threshold selection
# ---------------------------------------------------------------------------

def test_alert_synthetic() -> None:
    p = np.array([0.9, 0.9, 0.8, 0.8, 0.7, 0.7, 0.6, 0.6])
    y = np.array([0, 0, 1, 1, 0, 0, 1, 0])

    # Actual classification at 0.8: tp=2, fp=2, fn=1 -> F1 = 4/7.
    conf = at.confusion(p, y, 0.8)
    record(
        "alert_synthetic_classification_at_0.8",
        conf["tp"] == 2 and conf["fp"] == 2 and conf["fn"] == 1,
        f"tp={conf['tp']} fp={conf['fp']} fn={conf['fn']}",
    )
    record(
        "alert_synthetic_f1_at_0.8_is_4_over_7",
        abs(conf["f1"] - 4 / 7) < 1e-12,
        f"f1={conf['f1']:.12f} (4/7={4/7:.12f})",
    )

    sel = at.select_alert_threshold(p, y)
    record(
        "alert_synthetic_selects_0.8",
        abs(sel["threshold"] - 0.8) < 1e-12,
        f"threshold={sel['threshold']} f1={sel['validation_f1']}",
    )
    record(
        "alert_synthetic_no_forbidden_0.6",
        abs(sel["threshold"] - 0.6) > 1e-12,
        "the old cumulative-prefix helper selected 0.6",
    )

    # A case where the old helper reported an unreachable F1.
    p2 = np.array([0.9, 0.8, 0.8])
    y2 = np.array([0, 1, 0])
    sel2 = at.select_alert_threshold(p2, y2)
    conf2 = at.confusion(p2, y2, sel2["threshold"])
    record(
        "alert_tie_block_metric_is_reachable",
        abs(conf2["f1"] - sel2["validation_f1"]) < 1e-6,
        f"reported={sel2['validation_f1']} recomputed={conf2['f1']:.6f} at thr={sel2['threshold']}",
    )


def test_alert_real_data() -> None:
    preds = pd.read_csv(rc.results_dir() / "validation_predictions.csv")
    y = preds["y_true"].to_numpy()
    sel = at.select_alert_threshold(preds["p_model3"].to_numpy(), y)
    tp, fp, fn = (sel["validation_true_positives"], sel["validation_false_positives"],
                  sel["validation_false_negatives"])
    exact = 2 * tp / (2 * tp + fp + fn)
    record(
        "alert_model3_primary_f1_matches_confusion",
        abs(sel["validation_f1"] - round(exact, 6)) < 1e-9,
        f"reported={sel['validation_f1']} exact={exact:.9f} ({2*tp}/{2*tp+fp+fn})",
    )
    record(
        "alert_model3_primary_is_32_over_103",
        abs(sel["validation_f1"] - 32 / 103) < 1e-6,
        f"f1={sel['validation_f1']} (32/103={32/103:.9f})",
    )
    # Every model/threshold combination must reproduce its own confusion matrix.
    ok, detail = True, []
    for tdir in [rc.results_dir(), rc.results_dir() / "thresholds" / "thr_1p5",
                 rc.results_dir() / "thresholds" / "thr_3p0"]:
        d = pd.read_csv(tdir / "validation_predictions.csv")
        for col in ("p_sp500_only", "p_model1", "p_model3"):
            s = at.select_alert_threshold(d[col].to_numpy(), d["y_true"].to_numpy())
            f1 = 2 * s["validation_true_positives"] / (
                2 * s["validation_true_positives"] + s["validation_false_positives"]
                + s["validation_false_negatives"]
            )
            if abs(f1 - s["validation_f1"]) > 1e-6:
                ok = False
                detail.append(f"{tdir.name}/{col}: {s['validation_f1']} vs {f1:.6f}")
    record("alert_all_saved_metrics_reachable", ok, "; ".join(detail) or "9 model-threshold pairs consistent")


# ---------------------------------------------------------------------------
# 2. Frozen-prediction contract
# ---------------------------------------------------------------------------

def write_csv(path: Path, df: pd.DataFrame) -> Path:
    df.to_csv(path, index=False)
    return path


def make_variant(base: pd.DataFrame, path: Path, mutate) -> Path:
    df = base.copy().reset_index(drop=True)
    result = mutate(df)
    if result is not None:
        df = result
    return write_csv(path, df)


def test_frozen_contract(tmp: Path) -> None:
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True, exist_ok=True)
    dataset = pd.read_csv(rc.derived_dir() / "modelling_dataset.csv")
    val = dataset[dataset["partition"] == "validation"].head(12).copy()
    feats = val[["feature_date", "outcome_date"] + rc.FEATURES_ALL].copy()
    valid = write_csv(tmp / "features_valid_validation_dates.csv", feats)

    # Strict mode refuses validation-period dates and writes nothing.
    strict_out = tmp / "strict_should_not_exist.csv"
    if strict_out.exists():
        strict_out.unlink()
    expect_error(
        "frozen_strict_rejects_validation_dates",
        lambda: fp.stage_predict_frozen(valid, rc.PRIMARY_THRESHOLD, strict_out, None, False),
        "use --allow-non-test-dates",
    )
    record("frozen_rejected_run_writes_no_file", not strict_out.exists(), f"exists={strict_out.exists()}")

    # 2020-12-31 feature date with a 2021 outcome is the documented boundary.
    single = feats.head(1).copy()

    def to_boundary(df: pd.DataFrame) -> None:
        df.loc[0, "feature_date"] = "2020-12-31"
        df.loc[0, "outcome_date"] = "2021-01-04"
    boundary = make_variant(single, tmp / "features_boundary.csv", to_boundary)
    boundary_out = tmp / "predictions_boundary.csv"
    if boundary_out.exists():
        boundary_out.unlink()
    expect_ok(
        "frozen_accepts_2020-12-31_feature_and_2021_outcome",
        lambda: fp.stage_predict_frozen(boundary, rc.PRIMARY_THRESHOLD, boundary_out, None, False),
    )
    if boundary_out.exists():
        produced = pd.read_csv(boundary_out)
        record("frozen_boundary_output_has_contract_columns",
               list(produced.columns) == fp.OUTPUT_COLUMNS,
               ",".join(produced.columns))
        record("frozen_boundary_output_has_no_outcome_or_expanding",
               "y_true" not in produced.columns and "p_expanding" not in produced.columns,
               "no y_true / p_expanding")
    else:
        record("frozen_boundary_output_has_contract_columns", False, "file missing")

    # Future outcomes are never allowed, even in mechanics mode.
    def to_future(df: pd.DataFrame) -> None:
        df.loc[0, "feature_date"] = "2026-01-02"
        df.loc[0, "outcome_date"] = "2026-01-05"
    future = make_variant(feats, tmp / "features_future.csv", to_future)
    expect_error(
        "frozen_rejects_future_even_in_mechanics_mode",
        lambda: fp.stage_predict_frozen(future, rc.PRIMARY_THRESHOLD, tmp / "future_out.csv", None, True),
        "after 2025-12-31",
    )

    # No overwrite.
    existing = tmp / "existing_output.csv"
    existing.write_text("do not overwrite\n", encoding="utf-8")
    expect_error(
        "frozen_refuses_existing_output",
        lambda: fp.stage_predict_frozen(boundary, rc.PRIMARY_THRESHOLD, existing, None, False),
        "already exists",
    )
    record("frozen_existing_output_unchanged",
           existing.read_text(encoding="utf-8") == "do not overwrite\n", "content intact")

    # Path aliases.
    expect_error(
        "frozen_rejects_output_aliasing_input",
        lambda: fp.stage_predict_frozen(boundary, rc.PRIMARY_THRESHOLD, boundary, None, False),
        "alias",
    )
    expect_error(
        "frozen_rejects_risk_bins_aliasing_input",
        lambda: fp.stage_predict_frozen(boundary, rc.PRIMARY_THRESHOLD, tmp / "aliased_bins_out.csv", boundary, False),
        "alias",
    )
    expect_error(
        "frozen_rejects_output_aliasing_risk_bins_output",
        lambda: fp.stage_predict_frozen(boundary, rc.PRIMARY_THRESHOLD, tmp / "same.csv", tmp / "same.csv", False),
        "alias",
    )

    # Unsupported threshold.
    expect_error(
        "frozen_rejects_unsupported_threshold",
        lambda: fp.stage_predict_frozen(boundary, -0.0123, tmp / "bad_thr.csv", None, False),
        "unsupported threshold",
    )

    # Schema variants.
    missing_col = make_variant(feats, tmp / "features_missing_col.csv",
                               lambda d: d.drop(columns=[rc.FEATURES_ALL[0]]))
    expect_error("frozen_rejects_missing_column",
                 lambda: fp.stage_predict_frozen(missing_col, rc.PRIMARY_THRESHOLD, tmp / "a.csv", None, True),
                 "schema mismatch")

    extra_col = make_variant(feats, tmp / "features_extra_col.csv",
                             lambda d: d.assign(unexpected_feature=0.0))
    expect_error("frozen_rejects_extra_column",
                 lambda: fp.stage_predict_frozen(extra_col, rc.PRIMARY_THRESHOLD, tmp / "b.csv", None, True),
                 "schema mismatch")

    label_col = make_variant(feats, tmp / "features_with_y.csv", lambda d: d.assign(y_true=0))
    expect_error("frozen_rejects_outcome_column",
                 lambda: fp.stage_predict_frozen(label_col, rc.PRIMARY_THRESHOLD, tmp / "c.csv", None, True),
                 "schema mismatch")

    # Empty / header-only input.
    empty = tmp / "features_empty.csv"
    empty.write_text("", encoding="utf-8")
    expect_error("frozen_rejects_empty_file",
                 lambda: fp.stage_predict_frozen(empty, rc.PRIMARY_THRESHOLD, tmp / "d.csv", None, True),
                 "empty")

    header_only = tmp / "features_header_only.csv"
    header_only.write_text(",".join(fp.INPUT_COLUMNS) + "\n", encoding="utf-8")
    expect_error("frozen_rejects_header_only_file",
                 lambda: fp.stage_predict_frozen(header_only, rc.PRIMARY_THRESHOLD, tmp / "e.csv", None, True),
                 "no rows")

    # Duplicate column names.
    dup_header = tmp / "features_duplicate_columns.csv"
    cols = fp.INPUT_COLUMNS + [rc.FEATURES_ALL[-1]]
    body = feats.copy()
    body["__dup__"] = body[rc.FEATURES_ALL[-1]]
    dup_header.write_text(",".join(cols) + "\n" + body.to_csv(index=False, header=False), encoding="utf-8")
    expect_error("frozen_rejects_duplicate_column_names",
                 lambda: fp.stage_predict_frozen(dup_header, rc.PRIMARY_THRESHOLD, tmp / "f.csv", None, True),
                 "duplicate column")

    # Non-finite and non-numeric feature values.
    inf_feats = make_variant(feats, tmp / "features_inf.csv",
                             lambda d: d.__setitem__(rc.FEATURES_ALL[1], np.inf))
    expect_error("frozen_rejects_infinite_feature",
                 lambda: fp.stage_predict_frozen(inf_feats, rc.PRIMARY_THRESHOLD, tmp / "g.csv", None, True),
                 "non-finite")

    nan_feats = make_variant(feats, tmp / "features_nan.csv",
                             lambda d: d.__setitem__(rc.FEATURES_ALL[1], np.nan))
    expect_error("frozen_rejects_missing_feature_value",
                 lambda: fp.stage_predict_frozen(nan_feats, rc.PRIMARY_THRESHOLD, tmp / "h.csv", None, True),
                 "non-numeric or missing")

    text_feats = make_variant(feats, tmp / "features_text.csv",
                              lambda d: d.__setitem__(rc.FEATURES_ALL[1], "not-a-number"))
    expect_error("frozen_rejects_non_numeric_feature",
                 lambda: fp.stage_predict_frozen(text_feats, rc.PRIMARY_THRESHOLD, tmp / "i.csv", None, True),
                 "non-numeric")

    # Duplicate dates and non-chronological order.
    dup_date = make_variant(feats, tmp / "features_duplicate_date.csv",
                            lambda d: d.__setitem__("feature_date", d["feature_date"].iloc[0]))
    expect_error("frozen_rejects_duplicate_feature_date",
                 lambda: fp.stage_predict_frozen(dup_date, rc.PRIMARY_THRESHOLD, tmp / "j.csv", None, True),
                 "duplicate feature_date")

    same_day = make_variant(feats, tmp / "features_same_day.csv",
                            lambda d: d.__setitem__("feature_date", d["outcome_date"]))
    expect_error("frozen_rejects_feature_date_not_before_outcome",
                 lambda: fp.stage_predict_frozen(same_day, rc.PRIMARY_THRESHOLD, tmp / "k.csv", None, True),
                 "not before outcome_date")

    # Output may not alias a frozen artefact (config or model).
    expect_error(
        "frozen_rejects_output_aliasing_frozen_config",
        lambda: fp.stage_predict_frozen(boundary, rc.PRIMARY_THRESHOLD,
                                        rc.results_dir() / "pipeline_config.json", None, False),
        "alias",
    )
    expect_error(
        "frozen_rejects_output_aliasing_frozen_model",
        lambda: fp.stage_predict_frozen(boundary, rc.PRIMARY_THRESHOLD,
                                        rc.results_dir() / "models" / "model3.joblib", None, False),
        "alias",
    )
    expect_error(
        "frozen_rejects_output_aliasing_frozen_risk_bins",
        lambda: fp.stage_predict_frozen(boundary, rc.PRIMARY_THRESHOLD,
                                        rc.results_dir() / "risk_bins_frozen.json", None, False),
        "alias",
    )


# ---------------------------------------------------------------------------
# 3. Audit checks
# ---------------------------------------------------------------------------

def base_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "feature_date": pd.to_datetime(["2010-01-04", "2010-01-05", "2010-01-06"]),
            "outcome_date": pd.to_datetime(["2010-01-05", "2010-01-06", "2010-01-07"]),
            "partition": ["train", "train", "train"],
            "y_true": [0, 1, 0],
            "next_day_return": [0.01, -0.05, 0.02],
            **{f: [0.1, 0.2, 0.3] for f in rc.FEATURES_ALL},
        }
    )


def test_audit_checks() -> None:
    good = base_frame()
    record("audit_good_frame_passes", ac.check_frame(good, "good", True) == [], "no failures")
    record("audit_good_alignment_passes", ac.check_alignment(good, good, 1e-9) == [], "no failures")

    dup = pd.concat([good, good.iloc[[1]]], ignore_index=True)
    checks = {f["check"] for f in ac.check_frame(dup, "dup", True)}
    record("audit_detects_duplicate_date_pair", "duplicate_date_pair" in checks, ",".join(sorted(checks)))

    missing = good.drop(columns=[rc.FEATURES_ALL[0]])
    checks = {f["check"] for f in ac.check_frame(missing, "missing", True)}
    record("audit_detects_missing_column", "missing_columns" in checks, ",".join(sorted(checks)))

    nonfinite = good.copy()
    nonfinite.loc[0, rc.FEATURES_ALL[1]] = np.inf
    checks = {f["check"] for f in ac.check_frame(nonfinite, "nonfinite", True)}
    record("audit_detects_non_finite_feature", "non_finite_feature" in checks, ",".join(sorted(checks)))

    bad_part = good.copy()
    bad_part.loc[0, "partition"] = "test"
    checks = {f["check"] for f in ac.check_frame(bad_part, "bad_part", True)}
    record("audit_detects_illegal_partition", "illegal_partition" in checks, ",".join(sorted(checks)))

    bad_y = good.copy()
    bad_y.loc[0, "y_true"] = 2
    checks = {f["check"] for f in ac.check_frame(bad_y, "bad_y", True)}
    record("audit_detects_non_binary_target", "non_binary_target" in checks, ",".join(sorted(checks)))

    empty = good.iloc[0:0]
    checks = {f["check"] for f in ac.check_frame(empty, "empty", True)}
    record("audit_detects_empty_frame", "empty_frame" in checks, ",".join(sorted(checks)))

    # Alignment: extra row in the package, missing row in the recomputation.
    pkg_extra = pd.concat([good, base_frame().iloc[[0]].assign(
        feature_date=pd.Timestamp("2020-01-07"), outcome_date=pd.Timestamp("2020-01-08"))],
        ignore_index=True)
    checks = {f["check"] for f in ac.check_alignment(pkg_extra, good, 1e-9)}
    record("audit_detects_date_pair_only_in_package",
           "date_pairs_only_in_package" in checks, ",".join(sorted(checks)))

    calc_extra = pd.concat([good, good.iloc[[0]].assign(
        feature_date=pd.Timestamp("2020-01-07"), outcome_date=pd.Timestamp("2020-01-08"))],
        ignore_index=True)
    checks = {f["check"] for f in ac.check_alignment(good, calc_extra, 1e-9)}
    record("audit_detects_date_pair_only_in_recomputation",
           "date_pairs_only_in_recomputation" in checks, ",".join(sorted(checks)))

    calc_feat = good.copy()
    calc_feat.loc[1, rc.FEATURES_ALL[2]] += 1e-3
    checks = {f["check"] for f in ac.check_alignment(good, calc_feat, 1e-9)}
    record("audit_detects_feature_discrepancy", "feature_discrepancy" in checks, ",".join(sorted(checks)))

    calc_y = good.copy()
    calc_y.loc[0, "next_day_return"] = -0.05
    checks = {f["check"] for f in ac.check_alignment(good, calc_y, 1e-9)}
    record("audit_detects_target_mismatch", "target_mismatch" in checks, ",".join(sorted(checks)))

    calc_part = good.copy()
    calc_part.loc[2, "partition"] = "validation"
    checks = {f["check"] for f in ac.check_alignment(calc_part, good, 1e-9)}
    record("audit_detects_partition_mismatch", "partition_mismatch" in checks, ",".join(sorted(checks)))


# ---------------------------------------------------------------------------
# 4. Isolated integration test of the hardened audit scripts
# ---------------------------------------------------------------------------

def prepare_isolated(maint: Path, name: str) -> Path:
    """Copy scripts and approved inputs into a self-contained project root."""
    iso = (maint / "tests" / name).resolve()
    if iso.exists():
        shutil.rmtree(iso)
    (iso / "src" / "agent_b").mkdir(parents=True)
    (iso / "analyst_inputs").mkdir(parents=True)
    for script in HERE.glob("*.py"):
        shutil.copy2(script, iso / "src" / "agent_b" / script.name)
    for fname in ("train_validation.csv", "sp500_history_to_2020.csv", "vix_history_to_2020.csv"):
        shutil.copy2(rc.inputs_dir() / fname, iso / "analyst_inputs" / fname)
    return iso


def run_script(iso: Path, script: str, failure_dir: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(iso / "src" / "agent_b" / script), "--failure-dir", str(failure_dir)],
        cwd=str(iso), capture_output=True, text=True,
    )


def test_audit_integration(maint: Path) -> None:
    good = prepare_isolated(maint, "isolated_audit_good")
    res = run_script(good, "01_data_audit.py", good / "results" / "agent_b" / "audit_failures")
    derived = good / "data" / "derived" / "agent_b"
    ok = (
        res.returncode == 0
        and (derived / "features_all_restricted_sessions.csv").exists()
        and (derived / "eligible_common_sample.csv").exists()
    )
    record("audit_integration_clean_inputs_pass",
           ok, f"exit={res.returncode}; {(res.stderr or res.stdout).strip().splitlines()[-1] if (res.stderr or res.stdout).strip() else ''}")

    bad = prepare_isolated(maint, "isolated_audit_bad")
    pkg_path = bad / "analyst_inputs" / "train_validation.csv"
    pkg = pd.read_csv(pkg_path)
    pkg = pd.concat([pkg, pkg.iloc[[10]]], ignore_index=True)  # duplicate date pair
    pkg.to_csv(pkg_path, index=False)
    fail_dir = bad / "results" / "agent_b" / "audit_failures"
    res1 = run_script(bad, "01_data_audit.py", fail_dir)
    bad_derived = bad / "data" / "derived" / "agent_b"
    fail_csv = fail_dir / "audit_failures.csv"
    detail = "exit=" + str(res1.returncode)
    ok = res1.returncode != 0 and fail_csv.exists() and not (
        bad_derived / "features_all_restricted_sessions.csv"
    ).exists() and not (bad_derived / "eligible_common_sample.csv").exists()
    if fail_csv.exists():
        checks = set(pd.read_csv(fail_csv)["check"].astype(str))
        detail += f"; checks={sorted(checks)}"
    record("audit_integration_duplicate_package_aborts_before_derived_write", ok, detail)

    res2 = run_script(bad, "02_build_dataset.py", fail_dir)
    build_fail = fail_dir / "build_dataset_failures.csv"
    ok2 = (
        res2.returncode != 0
        and build_fail.exists()
        and not (bad_derived / "modelling_dataset.csv").exists()
    )
    record("build_dataset_aborts_on_bad_package_before_write", ok2,
           f"exit={res2.returncode}; failure evidence={build_fail.exists()}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--maintenance-dir", type=Path, required=True)
    args = ap.parse_args()
    maint = args.maintenance_dir
    if not maint.exists():
        raise SystemExit(f"STOP: maintenance directory not found: {maint}")
    tmp = maint / "tests" / "contract_scratch"
    tmp.mkdir(parents=True, exist_ok=True)

    print("=" * 78)
    print("PRE-FREEZE MAINTENANCE REGRESSION TESTS")
    print("=" * 78)

    test_alert_synthetic()
    test_alert_real_data()
    test_frozen_contract(tmp)
    test_audit_checks()
    test_audit_integration(maint)

    report = pd.DataFrame(RESULTS)
    report.to_csv(maint / "tests" / "regression_test_results.csv", index=False)
    summary = {
        "total": int(len(report)),
        "passed": int(report["passed"].sum()),
        "failed": int((~report["passed"]).sum()),
        "all_passed": bool(report["passed"].all()),
    }
    (maint / "tests" / "regression_test_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print("\n" + json.dumps(summary, indent=2))
    if not summary["all_passed"]:
        print("\nFailed tests:")
        print(report[~report["passed"]].to_string(index=False))
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        raise SystemExit(1)
