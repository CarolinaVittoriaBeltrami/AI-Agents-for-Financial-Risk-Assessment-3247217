#!/usr/bin/env python3
"""Researcher post-evaluation maintenance: corrected risk-group diagnostics.

The frozen analyst code (model_lib.py) assigns risk bins with
searchsorted(cuts, p, side="left"): values equal to a cut point belong to the
LOWER-numbered bin, i.e. intervals (-inf, c1], (c1, c2], (c2, c3], (c3, c4],
(c4, inf). The independent evaluation engine used bisect_right, which sends
tied values to the higher bin. This script re-produces the risk-bin tables and
calibration figures with the frozen side="left" rule, using:

  - the ORIGINAL frozen prediction CSV probabilities at full precision;
  - the already-verified evaluated labels (joined one-to-one by outcome_date);
  - the exact cut points from the frozen selected_config.json files;
  - baseline edges taken from the original evaluation's risk_bins.csv
    (validation_bin_edges, engine-recorded).

It changes nothing else: no metrics, confirmatory tests, predictions,
bundle files or earlier integrity records are modified or re-run.
All outputs are written exclusively (no overwrite). Assignments under the
original right-rule are recomputed ONLY for the explicit comparison.
"""
import bisect
import os
import csv
import hashlib
import json
import math
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Curated-layout path adaptation (2026-12-05, revised same day): historical
# absolute paths are replaced by curated-layout locations with environment
# overrides. Only path resolution and the scope of the delivered-files hash
# check changed; no correction logic was modified. This file is not
# byte-identical to its historical source. See code/README.md.
# - VIX_AGENT_A_FREEZE_DIR: freeze directory with bundle/ (materialize with
#   code/verification/materialize_historical_layout.py agent-a-bundle).
# - VIX_AGENT_A_CORR_OUT: fresh output directory; defaults to local_checks/.
_REPO = Path(__file__).resolve().parents[3]
FREEZE = Path(os.environ.get(
    "VIX_AGENT_A_FREEZE_DIR",
    str(_REPO / "local_checks" / "agent_a_freeze_dir")))
BUNDLE = FREEZE / "bundle"
EVALDIR = _REPO / "results" / "agent_a" / "evaluation"
# Historical case name -> curated evaluation subdirectory and original
# (pre-correction) engine risk-bin table. The original tables are retained
# byte-identically at results/agent_a/original_risk_bins/ (see its README);
# they are the engine's bisect_right diagnostics, NOT the corrected tables.
CASE_DIRS = {"primary": "primary", "robustness_m15": "m15", "robustness_m30": "m30"}
ORIGINAL_RISK_BINS = {
    "primary": _REPO / "results/agent_a/original_risk_bins/primary.csv",
    "robustness_m15": _REPO / "results/agent_a/original_risk_bins/m15.csv",
    "robustness_m30": _REPO / "results/agent_a/original_risk_bins/m30.csv",
}
# Generated outputs of the original evaluation retained in the curated tree;
# the completed-record hash check covers exactly these files. Files not
# retained here (archive copies, console logs, per-case figures, and the
# evaluation wrapper, which is retained in ADAPTED form at
# code/agent_a/verification/evaluate_agent_a_frozen.py) are skipped and
# counted; the historical bytes remain in Git history at commit
# 1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055.
RETAINED_GENERATED = {"metrics.csv", "confirmatory_tests.csv",
                      "alert_threshold_performance.csv", "threshold_context.json",
                      "evaluation_manifest.json", "predictions.csv"}
OUT = Path(os.environ.get(
    "VIX_AGENT_A_CORR_OUT", str(_REPO / "local_checks" / "agent_a_diagnostic_correction")))
OUT = Path(os.environ.get(
    "VIX_AGENT_A_CORR_OUT", str(_REPO / "local_checks" / "agent_a_diagnostic_correction")))
CASES = [
    ("primary", "threshold_-2_0pct", "results/agent_a/predictions_frozen.csv"),
    ("robustness_m15", "threshold_-1_5pct", "results/agent_a/robustness/threshold_-1_5pct/predictions_frozen.csv"),
    ("robustness_m30", "threshold_-3_0pct", "results/agent_a/robustness/threshold_-3_0pct/predictions_frozen.csv"),
]
MODELS = ["model1", "model3", "sp500_only"]
MODEL_COLS = {"model1": "p_model1", "model3": "p_model3", "sp500_only": "p_sp500_only"}
BASELINES = ["p_fixed", "p_expanding"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for part in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(part)
    return digest.hexdigest()


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def save_exclusive(path, fields, rows):
    require(not Path(path).exists(), f"output exists: {path}")
    with open(path, "x", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def fmt(x):
    if isinstance(x, float):
        return format(x, ".16g")
    return x


def save(path, fields, rows):
    save_exclusive(path, fields, [{k: fmt(r.get(k, "")) for k in fields} for r in rows])


def bins_table(rows, cuts, column, labels):
    counts = {b: {"n": 0, "events": 0, "p_sum": 0.0} for b in range(1, 6)}
    for row, label in zip(rows, labels):
        counts[label]["n"] += 1
        counts[label]["events"] += int(row["y_true"])
        counts[label]["p_sum"] += float(row[column])
    table = []
    for b in range(1, 6):
        info = counts[b]
        n = info["n"]
        table.append({
            "model": column, "bin": b, "n": n, "events": info["events"],
            "observed_rate": (info["events"] / n) if n else "",
            "mean_p": (info["p_sum"] / n) if n else "",
        })
    return table


def main():
    started = datetime.now().astimezone().isoformat(timespec="seconds")
    require(not (OUT / "correction_record.json").exists(), "correction already run")
    log_lines = []

    def log(message):
        print(message)
        log_lines.append(message)

    record_inputs = {}
    (OUT / "originals").mkdir(parents=True, exist_ok=True)
    completed = json.loads((EVALDIR / "evaluation_completed.json").read_text(encoding="utf-8-sig"))
    checked = 0
    skipped = []
    for name, digest in completed["generated_file_sha256"].items():
        historical_dir = name.split("/", 1)[0] if "/" in name else ""
        base = name.split("/", 1)[1] if "/" in name else name
        curated_dir = CASE_DIRS.get(historical_dir)
        if curated_dir and base in RETAINED_GENERATED:
            path = EVALDIR / curated_dir / base
            require(sha256(path) == digest, f"original evaluation output changed: {name}")
            checked += 1
        else:
            skipped.append(name)
    log(f"delivered-output hash check: {checked} retained files verified, "
        f"{len(skipped)} generated files not retained in the curated tree "
        "(archive copies, console logs, per-case figures, and the evaluation "
        "wrapper, which is retained in adapted form); historical bytes remain "
        "in Git history at commit 1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055")

    for case in CASE_DIRS:
        require((ORIGINAL_RISK_BINS[case]).is_file(),
                f"original risk-bin table missing: {ORIGINAL_RISK_BINS[case]}")
        require((EVALDIR / CASE_DIRS[case] / "predictions.csv").is_file(),
                f"evaluated predictions missing: {case}")
        require((EVALDIR / "evaluation_completed.json").is_file(),
                "evaluation_completed.json missing")
    for case, art_dir, rel in CASES:
        require((BUNDLE / rel).is_file(), f"frozen predictions missing in bundle: {rel}")
        require((BUNDLE / "results/agent_a/artifacts" / art_dir / "selected_config.json").is_file(),
                f"selected configuration missing in bundle: {art_dir}")

    for case, art_dir, rel in CASES:
        require(not (OUT / case).exists(), f"case dir exists: {case}")
        (OUT / case).mkdir()
        (OUT / "originals" / case).mkdir()

        frozen_path = BUNDLE / rel
        frozen_rows = read_rows(frozen_path)
        evaluated_rows = read_rows(EVALDIR / CASE_DIRS[case] / "predictions.csv")
        require(len(frozen_rows) == len(evaluated_rows) == 1255, f"row count mismatch: {case}")
        frozen_dates = [r["outcome_date"] for r in frozen_rows]
        evaluated_dates = [r["outcome_date"] for r in evaluated_rows]
        require(frozen_dates == evaluated_dates, f"one-to-one outcome-date join failed: {case}")
        labels = {r["outcome_date"]: int(r["y_true"]) for r in evaluated_rows}
        require(len(labels) == 1255, f"duplicate outcome dates in evaluated labels: {case}")
        for row in frozen_rows:  # join labels onto frozen rows one-to-one
            row["y_true"] = labels[row["outcome_date"]]
        require(sum(int(r["y_true"]) for r in frozen_rows) ==
                sum(int(r["y_true"]) for r in evaluated_rows), f"label join mismatch: {case}")

        cfg = json.loads((BUNDLE / "results/agent_a/artifacts" / art_dir / "selected_config.json")
                         .read_text(encoding="utf-8-sig"))
        frozen_cuts = cfg["risk_bin_cut_points_validation_percentiles_20_40_60_80"]
        original_risk = read_rows(ORIGINAL_RISK_BINS[case])
        baseline_edges = {b: json.loads(next(r for r in original_risk
                                             if r["model"] == b and r["bin"] == "1")["validation_bin_edges"])
                          for b in BASELINES}
        record_inputs[f"{case}:frozen_predictions"] = sha256(frozen_path)
        record_inputs[f"{case}:evaluated_predictions"] = sha256(EVALDIR / CASE_DIRS[case] / "predictions.csv")
        record_inputs[f"{case}:selected_config"] = sha256(
            BUNDLE / "results/agent_a/artifacts" / art_dir / "selected_config.json")
        record_inputs[f"{case}:original_risk_bins"] = sha256(ORIGINAL_RISK_BINS[case])

        events_total = sum(int(r["y_true"]) for r in frozen_rows)
        comparison_rows = []
        summary_rows = []
        model_tables = {}
        for model in MODELS:
            column = MODEL_COLS[model]
            cuts = [float(c) for c in frozen_cuts[model]]  # exact frozen values, full precision
            require(cuts == sorted(cuts) and all(0.0 <= c <= 1.0 for c in cuts),
                    f"invalid cut points: {case}/{model}")
            corrected_labels = []
            original_labels = []
            ties = 0
            for row in frozen_rows:
                p = float(row[column])
                corrected = bisect.bisect_left(cuts, p) + 1   # frozen rule: side="left"
                original = bisect.bisect_right(cuts, p) + 1   # engine rule (for comparison only)
                corrected_labels.append(corrected)
                original_labels.append(original)
                if p in cuts:
                    ties += 1
                    comparison_rows.append({
                        "case": case, "model": model, "feature_date": row["feature_date"],
                        "outcome_date": row["outcome_date"], "probability": p,
                        "equal_to_cut": True, "bin_original_right_rule": original,
                        "bin_corrected_left_rule": corrected})
                elif original != corrected:
                    comparison_rows.append({
                        "case": case, "model": model, "feature_date": row["feature_date"],
                        "outcome_date": row["outcome_date"], "probability": p,
                        "equal_to_cut": False, "bin_original_right_rule": original,
                        "bin_corrected_left_rule": corrected})
            require(sum(1 for b in corrected_labels if not 1 <= b <= 5) == 0,
                    f"bin out of range: {case}/{model}")
            table = bins_table(frozen_rows, cuts, column, corrected_labels)
            model_tables[column] = table
            n_check = sum(t["n"] for t in table)
            e_check = sum(t["events"] for t in table)
            require(n_check == 1255 and e_check == events_total,
                    f"totals do not reconcile: {case}/{model}")
            differing = sum(1 for o, c in zip(original_labels, corrected_labels) if o != c)
            empty = [t["bin"] for t in table if t["n"] == 0]
            summary_rows.append({
                "case": case, "model": column, "cut_points_frozen": json.dumps(cuts),
                "rows": n_check, "events": e_check,
                "rows_equal_to_a_cut": ties,
                "rows_with_different_bin_right_vs_left": differing,
                "empty_bins_corrected": json.dumps(empty),
                "empty_bins_original_engine": json.dumps(
                    [int(rr["bin"]) for rr in original_risk
                     if rr["model"] == column and str(rr["n"]) in ("", "0")]),
                "note": "corrected assignment uses the frozen side=\"left\" rule; the original "
                        "engine used bisect_right; metrics/decisions are unaffected",
            })
            log(f"{case} | {column}: rows={n_check} events={e_check} ties_at_cuts={ties} "
                f"rows_differing_right_vs_left={differing} empty_bins={empty}")

        save(OUT / case / "corrected_risk_bins_models.csv",
             ["model", "bin", "n", "events", "observed_rate", "mean_p"],
             [row for column in (MODEL_COLS[m] for m in MODELS) for row in model_tables[column]])

        # Baselines separately; edges are the engine's validation-derived values.
        # p_fixed comes from the frozen file (full precision); p_expanding exists only
        # in the evaluated file (computed there by the engine).
        baseline_rows = [{"y_true": int(e["y_true"]),
                          "p_fixed": float(f["p_fixed"]),
                          "p_expanding": float(e["p_expanding"])}
                         for f, e in zip(frozen_rows, evaluated_rows)]
        baseline_tables = []
        for b in BASELINES:
            cuts = baseline_edges[b]
            corrected_labels = [bisect.bisect_left(cuts, r[b]) + 1 for r in baseline_rows]
            table = bins_table(baseline_rows, cuts, b, corrected_labels)
            for t in table:
                t["note"] = ("baseline diagnostic only; a constant-probability benchmark "
                             "has no meaningful risk stratification" if b == "p_fixed" else
                             "baseline diagnostic only")
            baseline_tables.extend(table)
        save(OUT / case / "corrected_risk_bins_baselines.csv",
             ["model", "bin", "n", "events", "observed_rate", "mean_p", "note"], baseline_tables)

        save(OUT / case / "assignment_comparison_summary.csv",
             ["case", "model", "cut_points_frozen", "rows", "events", "rows_equal_to_a_cut",
              "rows_with_different_bin_right_vs_left", "empty_bins_corrected",
              "empty_bins_original_engine", "note"], summary_rows)
        if comparison_rows:
            save(OUT / case / "assignment_differences.csv",
                 ["case", "model", "feature_date", "outcome_date", "probability", "equal_to_cut",
                  "bin_original_right_rule", "bin_corrected_left_rule"], comparison_rows)
        save_exclusive(OUT / "originals" / case / "risk_bins.csv",
                       list(original_risk[0]), original_risk)

        figures = OUT / case / "figures"
        figures.mkdir()
        for column, table in model_tables.items():
            plotted = [t for t in table if t["n"]]
            fig, ax = plt.subplots()
            ax.plot([0, 1], [0, 1], linestyle="--", label="Perfect calibration")
            ax.scatter([t["mean_p"] for t in plotted], [t["observed_rate"] for t in plotted],
                       label="Test risk bins (corrected, side=left)")
            ax.set(xlabel="Mean predicted probability", ylabel="Observed event rate",
                   title=f"{column} calibration — {case} (corrected left-rule bins)")
            ax.legend()
            fig.savefig(figures / f"calibration_{column}_corrected.png", dpi=160, bbox_inches="tight")
            plt.close(fig)
        for b in BASELINES:
            table = [t for t in baseline_tables if t["model"] == b and t["n"]]
            fig, ax = plt.subplots()
            ax.plot([0, 1], [0, 1], linestyle="--", label="Perfect calibration")
            ax.scatter([t["mean_p"] for t in table], [t["observed_rate"] for t in table],
                       label="Baseline bins (diagnostic only)")
            ax.set(xlabel="Mean predicted probability", ylabel="Observed event rate",
                   title=f"{b} baseline — {case} (diagnostic, not a risk model)")
            ax.legend()
            fig.savefig(figures / f"calibration_{b}_baseline_corrected.png", dpi=160, bbox_inches="tight")
            plt.close(fig)

    checks = {
        "started": started,
        "finished": datetime.now().astimezone().isoformat(timespec="seconds"),
        "original_evaluation_outputs_verified": f"{checked} files, all hashes match evaluation_completed.json",
        "join_rule": "one-to-one by outcome_date between frozen predictions and evaluated labels",
        "corrected_rule": 'searchsorted(cuts, p, side="left") + 1 == bisect_left(cuts, p) + 1',
        "original_engine_rule": "bisect_right(cuts, p) + 1 (recomputed only for comparison)",
        "input_sha256": record_inputs,
        "changes_to": "risk-bin diagnostic tables/figures only",
        "unchanged": ["predictions", "metrics.csv", "confirmatory_tests.csv", "y_true labels",
                      "frozen bundle", "earlier integrity records", "H1 conclusions"],
    }
    require(not (OUT / "checks_log.txt").exists(), "checks log exists")
    (OUT / "checks_log.txt").write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    require(not (OUT / "correction_record.json").exists(), "record exists")
    (OUT / "correction_record.json").write_text(json.dumps(checks, indent=2) + "\n", encoding="utf-8")
    print("CORRECTION_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
