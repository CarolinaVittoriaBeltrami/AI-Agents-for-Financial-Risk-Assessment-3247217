# -*- coding: utf-8 -*-
r"""
Researcher-controlled pre-freeze maintenance — synthetic verification driver.

Run by: C:\Users\vixagent_a\vix-agent-a\.venv\Scripts\python.exe run_checks.py
(with cwd = this file's directory).

Verifies the hardened src/agent_a/fit_and_predict.py and
src/agent_a/audit_and_build.py WITHOUT any real test data:
  - frozen prediction for all three target selectors (synthetic fixtures only,
    written via --output-redirect into this verification directory);
  - refusal to overwrite an existing output, with original bytes unchanged;
  - rejection of invalid inputs (empty input, missing/duplicate/unexpected
    columns, invalid/missing dates, duplicate feature or outcome dates,
    feature_date >= outcome_date, outcome dates outside 2021-2025, missing/
    non-numeric/non-finite feature values);
  - audit hard-failure on deliberately inconsistent development inputs
    (label, feature-tolerance, partition, duplicate-row, eligibility,
    outcome-date, duplicate-history-date and undeclared supplied-only
    scenarios), plus a control run whose outputs must be byte-identical to
    the original audit evidence.
No file is ever written to the real frozen-prediction paths; this driver
additionally verifies that those paths stay absent.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
VER = HERE.parent                       # agent_a_prefreeze_<ts>/
# per-run outputs directory: re-runs never collide (exclusive creation applies
# to every destination, so stale outputs from a previous run must not be reused)
RUN_TS = datetime.now().strftime("run_%Y%m%d_%H%M%S")
AGENT_A_ROOT = Path(r"C:\Users\vixagent_a\vix-agent-a")
FITP = AGENT_A_ROOT / "src" / "agent_a" / "fit_and_predict.py"
AUDIT_SRC = AGENT_A_ROOT / "src" / "agent_a" / "audit_and_build.py"
INPUTS = AGENT_A_ROOT / "analyst_inputs"
LIVE_DER = AGENT_A_ROOT / "data" / "derived" / "agent_a"
LIVE_RES = AGENT_A_ROOT / "results" / "agent_a"

FIX = HERE / "fixtures"
OUT = HERE / f"outputs_{RUN_TS}"
LOGS = HERE / f"logs_{RUN_TS}"
AUDIT_TESTS = VER / f"audit_guard_tests_{RUN_TS}"

REAL_OUTPUT_PATHS = [
    AGENT_A_ROOT / "results" / "agent_a" / "predictions_frozen.csv",
    AGENT_A_ROOT / "results" / "agent_a" / "robustness" / "threshold_-1_5pct" / "predictions_frozen.csv",
    AGENT_A_ROOT / "results" / "agent_a" / "robustness" / "threshold_-3_0pct" / "predictions_frozen.csv",
]

results_rows = []


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def record(check_id: str, scenario: str, expected: str, returncode: int,
           stdout: str, stderr: str, ok: bool) -> None:
    results_rows.append({
        "check_id": check_id, "scenario": scenario, "expected": expected,
        "returncode": returncode, "passed": bool(ok),
        "message_excerpt": (stderr.strip() or stdout.strip()).splitlines()[-1][:200] if (stdout or stderr) else "",
    })
    print(f"[{'PASS' if ok else 'FAIL'}] {check_id}: {scenario}")


def run_fitpredict(features: Path, target: str, out_dest: Path | None, log_name: str):
    cmd = [sys.executable, str(FITP), "test", "--features", str(features), "--target", target]
    if out_dest is not None:
        cmd += ["--output-redirect", str(out_dest)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    (LOGS / f"{log_name}.log").write_text(
        f"COMMAND: {cmd}\n\nRETURN CODE: {r.returncode}\n\nSTDOUT:\n{r.stdout}\n\nSTDERR:\n{r.stderr}",
        encoding="utf-8")
    return r


def write_csv(df: pd.DataFrame, path: Path) -> None:
    df.to_csv(path, index=False, lineterminator="\n")


def main() -> None:
    for d in (FIX, OUT, LOGS, AUDIT_TESTS):
        d.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Valid synthetic fixture: 6 rows; includes the boundary feature date
    # 2020-12-31 -> outcome 2021-01-04. Values are synthetic and carry no
    # relation to any real observation.
    # ------------------------------------------------------------------
    valid = pd.DataFrame({
        "feature_date": ["2020-12-31", "2021-01-04", "2021-01-05",
                         "2021-01-06", "2021-01-07", "2021-01-08"],
        "outcome_date": ["2021-01-04", "2021-01-05", "2021-01-06",
                         "2021-01-07", "2021-01-08", "2021-01-11"],
        "vix_close_t": [24.8, 25.1, 24.2, 23.7, 23.1, 22.6],
        "vix_change_t": [0.031, -0.012, 0.024, -0.021, -0.025, -0.018],
        "vix_relative20_t": [0.041, 0.052, 0.017, -0.004, -0.028, -0.050],
        "sp500_return_t": [-0.004, 0.002, -0.006, 0.003, 0.001, -0.002],
        "sp500_realized_vol20_t": [0.0112, 0.0109, 0.0111, 0.0108, 0.0105, 0.0101],
    })
    valid_path = FIX / "valid_features.csv"
    write_csv(valid, valid_path)

    # ------------------------------------------------------------------
    # A. Frozen prediction for all three target selectors
    # ------------------------------------------------------------------
    for target, fname in (("primary", "predictions_primary_synthetic.csv"),
                          ("m15", "predictions_m15_synthetic.csv"),
                          ("m30", "predictions_m30_synthetic.csv")):
        dest = OUT / fname
        r = run_fitpredict(valid_path, target, dest, f"a_prediction_{target}")
        ok = (r.returncode == 0 and dest.is_file())
        if ok:
            got = pd.read_csv(dest)
            cols = list(got.columns)
            expect_cols = ["feature_date", "outcome_date", "p_fixed",
                           "p_sp500_only", "p_model1", "p_model3"]
            prob = got[expect_cols[2:]]
            ok = (cols == expect_cols and len(got) == len(valid)
                  and not got.isna().any().any()
                  and ((prob >= 0) & (prob <= 1)).all().all()
                  and "2020-12-31" in set(got["feature_date"]))
        record(f"A_{target}", f"frozen prediction for selector {target} (synthetic)",
               "exit 0 + 6-column contract + boundary feature date 2020-12-31 accepted",
               r.returncode, r.stdout, r.stderr, ok)

    # ------------------------------------------------------------------
    # B. Refusal to overwrite existing output; original bytes unchanged
    # ------------------------------------------------------------------
    dest_b = OUT / "predictions_primary_synthetic.csv"
    h_before = sha256(dest_b)
    r = run_fitpredict(valid_path, "primary", dest_b, "b_overwrite_refusal")
    h_after = sha256(dest_b)
    ok = (r.returncode != 0 and "refusing to overwrite" in (r.stderr + r.stdout).lower()
          and h_before == h_after)
    record("B_refusal", "second run to the same destination is refused; bytes unchanged",
           "non-zero exit + FileExistsError message + identical SHA-256",
           r.returncode, r.stdout, r.stderr, ok)

    # ------------------------------------------------------------------
    # B2. --output-redirect must reject the real frozen-prediction paths
    # ------------------------------------------------------------------
    r = run_fitpredict(valid_path, "primary",
                       AGENT_A_ROOT / "results" / "agent_a" / "predictions_frozen.csv",
                       "b2_redirect_real_path_rejected")
    ok = r.returncode != 0 and not REAL_OUTPUT_PATHS[0].exists()
    record("B2_redirect", "--output-redirect targeting the real frozen path is rejected",
           "non-zero exit + no file created at the real path",
           r.returncode, r.stdout, r.stderr, ok)

    # ------------------------------------------------------------------
    # C. Invalid-input rejection (each variant must exit non-zero, create
    #    no output file, and name the violated rule)
    # ------------------------------------------------------------------
    def variant(name: str, frame: pd.DataFrame) -> Path:
        p = FIX / f"invalid_{name}.csv"
        write_csv(frame, p)
        return p

    # header-only (empty input)
    variant("empty", valid.iloc[0:0])
    # missing column
    variant("missing_column", valid.drop(columns=["vix_change_t"]))
    # duplicate column (write raw text with a repeated header field)
    dupcol_path = FIX / "invalid_duplicate_column.csv"
    lines = valid_path.read_text(encoding="utf-8").splitlines()
    lines[0] = lines[0].replace("vix_close_t", "vix_close_t,vix_close_t", 1)
    dupcol_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    # unexpected column
    v = valid.copy(); v["analyst_note"] = "x"
    variant("unexpected_column", v)
    # outcome-like / forbidden column
    v = valid.copy(); v["y_true"] = 0
    variant("forbidden_column", v)
    # invalid date value
    v = valid.copy(); v.loc[2, "feature_date"] = "2021-13-45"
    variant("invalid_date", v)
    # missing date value
    v = valid.copy(); v.loc[2, "outcome_date"] = None
    variant("missing_date", v)
    # duplicate feature dates
    v = valid.copy(); v.loc[3, "feature_date"] = "2021-01-04"
    variant("duplicate_feature_date", v)
    # duplicate outcome dates (feature dates differ and stay unique)
    v = valid.copy()
    v.loc[0, "feature_date"] = "2020-12-30"
    v.loc[1, "feature_date"] = "2020-12-31"
    v.loc[1, "outcome_date"] = "2021-01-04"
    variant("duplicate_outcome_date", v)
    # feature_date >= outcome_date
    v = valid.copy(); v.loc[2, "feature_date"] = "2021-01-06"
    variant("feature_ge_outcome", v)
    # outcome date before the frozen test window
    v = valid.copy(); v.loc[0] = ["2020-06-28", "2020-06-29", 30.1, 0.02, 0.03, -0.005, 0.0130]
    variant("outcome_before_2021", v)
    # outcome date after the frozen test window
    v = valid.copy(); v.loc[5] = ["2026-01-04", "2026-01-05", 20.1, 0.01, 0.02, 0.001, 0.0090]
    variant("outcome_after_2025", v)
    # missing feature value
    v = valid.copy(); v.loc[2, "vix_close_t"] = None
    variant("missing_feature_value", v)
    # non-numeric feature value
    v = valid.copy(); v["vix_close_t"] = v["vix_close_t"].astype(object)
    v.loc[2, "vix_close_t"] = "abc"
    variant("nonnumeric_feature_value", v)
    # non-finite feature value
    v = valid.copy(); v["vix_close_t"] = v["vix_close_t"].astype(object)
    v.loc[2, "vix_close_t"] = "inf"
    variant("nonfinite_feature_value", v)

    scenarios = {
        "empty": "empty input (header only)",
        "missing_column": "missing required column",
        "duplicate_column": "duplicate column in header",
        "unexpected_column": "unexpected column",
        "forbidden_column": "outcome-like (forbidden) column",
        "invalid_date": "invalid date value",
        "missing_date": "missing date value",
        "duplicate_feature_date": "duplicate feature dates",
        "duplicate_outcome_date": "duplicate outcome dates",
        "feature_ge_outcome": "feature_date >= outcome_date",
        "outcome_before_2021": "outcome date before 2021-01-01",
        "outcome_after_2025": "outcome date after 2025-12-31",
        "missing_feature_value": "missing feature value",
        "nonnumeric_feature_value": "non-numeric feature value",
        "nonfinite_feature_value": "non-finite feature value",
    }
    for name, desc in scenarios.items():
        dest = OUT / f"rejected_{name}.csv"          # must NOT be created
        r = run_fitpredict(FIX / f"invalid_{name}.csv", "primary", dest,
                           f"c_reject_{name}")
        combined = (r.stdout + r.stderr).lower()
        ok = r.returncode != 0 and "abort" in combined and not dest.exists()
        record(f"C_{name}", desc, "non-zero exit + ABORT message + no output file",
               r.returncode, r.stdout, r.stderr, ok)

    # ------------------------------------------------------------------
    # D. Real frozen-prediction paths must still be absent
    # ------------------------------------------------------------------
    none_created = not any(p.exists() for p in REAL_OUTPUT_PATHS)
    record("D_real_paths", "no real frozen-prediction path was created by the checks",
           "all three real paths absent", 0, "all real paths absent", "",
           none_created)

    # ------------------------------------------------------------------
    # E. Audit guards in isolated temporary copies
    # ------------------------------------------------------------------
    tv_raw = pd.read_csv(INPUTS / "train_validation.csv")

    def make_audit_copy(name: str, tv: pd.DataFrame | None = None,
                        sp_extra_line: str | None = None) -> Path:
        root = AUDIT_TESTS / name
        if root.exists():
            shutil.rmtree(root)
        (root / "src" / "agent_a").mkdir(parents=True)
        (root / "analyst_inputs").mkdir(parents=True)
        shutil.copy(AUDIT_SRC, root / "src" / "agent_a" / "audit_and_build.py")
        for f in ("sp500_history_to_2020.csv", "vix_history_to_2020.csv",
                  "train_validation.csv"):
            shutil.copy(INPUTS / f, root / "analyst_inputs" / f)
        if tv is not None:
            write_csv(tv, root / "analyst_inputs" / "train_validation.csv")
        if sp_extra_line is not None:
            sp_path = root / "analyst_inputs" / "sp500_history_to_2020.csv"
            text = sp_path.read_text(encoding="utf-8-sig")
            sp_path.write_text(text + sp_extra_line + "\n", encoding="utf-8-sig")
        return root

    def run_audit(name: str):
        root = AUDIT_TESTS / name
        r = subprocess.run([sys.executable, str(root / "src" / "agent_a" / "audit_and_build.py")],
                           capture_output=True, text=True, cwd=root)
        (LOGS / f"e_audit_{name}.log").write_text(
            f"SCENARIO: {name}\n\nRETURN CODE: {r.returncode}\n\nSTDOUT:\n{r.stdout}\n\nSTDERR:\n{r.stderr}",
            encoding="utf-8")
        return r

    # control: unmodified inputs — must pass and reproduce the original
    # audit evidence byte-for-byte
    make_audit_copy("control")
    r = run_audit("control")
    compared = []
    identical = True
    if r.returncode == 0:
        pairs = [
            ("data/derived/agent_a/sp500_clean.csv", LIVE_DER / "sp500_clean.csv"),
            ("data/derived/agent_a/vix_clean.csv", LIVE_DER / "vix_clean.csv"),
            ("data/derived/agent_a/features_reconstructed.csv", LIVE_DER / "features_reconstructed.csv"),
            ("data/derived/agent_a/common_sample.csv", LIVE_DER / "common_sample.csv"),
            ("results/agent_a/data_integrity_report.md", LIVE_RES / "data_integrity_report.md"),
            ("results/agent_a/audit_facts.json", LIVE_RES / "audit_facts.json"),
        ]
        for rel, live in pairs:
            new = AUDIT_TESTS / "control" / rel
            same = new.is_file() and sha256(new) == sha256(live)
            compared.append(f"{rel}: {'IDENTICAL' if same else 'DIFFERS'}")
            identical &= same
    else:
        compared.append("control run failed - no comparison possible")
        identical = False
    record("E_control", "unmodified inputs: audit passes; all derived data and audit "
           "outputs byte-identical to the original run",
           "exit 0 + byte-identical outputs", r.returncode, r.stdout, r.stderr, identical)
    (LOGS / "e_control_byte_comparison.txt").write_text("\n".join(compared), encoding="utf-8")

    # tamper scenarios — each must FAIL with a guard message
    def flip_label(df: pd.DataFrame) -> pd.DataFrame:
        v = df.copy()
        i = v.index[v["y_true"] == 0][0]
        v.loc[i, "y_true"] = 1
        return v

    def perturb_feature(df: pd.DataFrame) -> pd.DataFrame:
        v = df.copy()
        v.loc[0, "vix_close_t"] = v.loc[0, "vix_close_t"] + 1e-6
        return v

    def flip_partition(df: pd.DataFrame) -> pd.DataFrame:
        v = df.copy()
        v.loc[0, "partition"] = "validation" if v.loc[0, "partition"] == "train" else "train"
        return v

    def duplicate_row(df: pd.DataFrame) -> pd.DataFrame:
        return pd.concat([df, df.iloc[[0]]], ignore_index=True)

    def drop_row(df: pd.DataFrame) -> pd.DataFrame:
        return df.iloc[1:].reset_index(drop=True)

    def change_outcome(df: pd.DataFrame) -> pd.DataFrame:
        v = df.copy()
        v.loc[0, "outcome_date"] = "2000-02-05"   # not a session, not another row's outcome
        return v

    def add_supplied_only_row(df: pd.DataFrame) -> pd.DataFrame:
        v = df.copy()
        row = v.iloc[0].copy()
        row["feature_date"] = "2000-01-03"        # real session but ineligible (no rolling window)
        row["outcome_date"] = "2000-01-04"
        for c in ("vix_close_t", "vix_change_t", "vix_relative20_t",
                  "sp500_return_t", "sp500_realized_vol20_t"):
            row[c] = 0.01
        row["y_true"] = 0
        row["partition"] = "train"
        return pd.concat([v, pd.DataFrame([row])], ignore_index=True)

    # duplicate S&P history date: repeat the first data line with a changed Close
    sp_text = (INPUTS / "sp500_history_to_2020.csv").read_text(encoding="utf-8-sig")
    sp_lines = sp_text.splitlines()
    first_data = sp_lines[3]
    dup_line = first_data.replace(",", ",", 1)
    parts = first_data.split(",")
    parts[2] = f"{float(parts[2]) + 1.0:.6f}"    # Close column differs, date identical
    dup_line = ",".join(parts)

    audit_scenarios = {
        "t1_label_flip": (flip_label(tv_raw), None, "y_true label mismatch"),
        "t2_feature_perturbation": (perturb_feature(tv_raw), None, "feature deviation beyond 1e-9 tolerance"),
        "t3_partition_flip": (flip_partition(tv_raw), None, "partition assignment mismatch"),
        "t4_duplicate_outcome_row": (duplicate_row(tv_raw), None, "duplicate outcome dates in supplied file"),
        "t5_dropped_eligibility_row": (drop_row(tv_raw), None, "reconstructed eligibility row absent from supplied file"),
        "t6_outcome_date_change": (change_outcome(tv_raw), None, "outcome_date mismatch vs next-session rule"),
        "t7_duplicate_sp_history_date": (None, dup_line, "duplicate S&P history date (invalid input)"),
        "t8_undeclared_supplied_only": (add_supplied_only_row(tv_raw), None, "supplied-only eligibility row not declared"),
    }
    for name, (tv, sp_extra, desc) in audit_scenarios.items():
        make_audit_copy(name, tv=tv, sp_extra_line=sp_extra)
        r = run_audit(name)
        combined = r.stdout + r.stderr
        ok = r.returncode != 0 and "AUDIT GUARD FAILED" in combined
        record(f"E_{name}", desc, "non-zero exit + AUDIT GUARD FAILED message",
               r.returncode, r.stdout, r.stderr, ok)

    # ------------------------------------------------------------------
    # summary
    # ------------------------------------------------------------------
    res = pd.DataFrame(results_rows)
    res.to_csv(HERE / "check_results.csv", index=False)
    n_pass = int(res["passed"].sum()); n_tot = len(res)
    print(f"\nCHECK SUMMARY: {n_pass}/{n_tot} passed")
    if n_pass != n_tot:
        print(res.loc[~res["passed"], ["check_id", "scenario"]].to_string(index=False))
    return 0 if n_pass == n_tot else 1


if __name__ == "__main__":
    sys.exit(main())
