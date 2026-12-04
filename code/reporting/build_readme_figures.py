#!/usr/bin/env python3
"""Rebuild the README reporting figures and packaged CSVs from saved evidence.

Reporting-only script: it reads already-saved evaluation outputs (or the
packaged copies under results/audit/) and writes the figures under
assets/figures/. It never refits models, never reruns the bootstrap, never
changes saved intervals and never touches frozen predictions or results.

Packaging adaptation (2026-12-04, curated submission): adapted from the
assembly-time script (`scripts/build_readme_figures.py` at commit
1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055). Only input/output path constants
were translated to the curated layout; the plotting code, display scaling and
data selection are unchanged. It is not byte-identical to the original.

Two modes:
  python code/reporting/build_readme_figures.py --project-root .
      Uses the packaged CSVs under results/audit/ and rewrites assets/figures/.
  python code/reporting/build_readme_figures.py --project-root . --results-dir results
      Additionally rebuilds results/audit/saved_metrics.csv and
      results/audit/model3_risk_groups.csv from the saved evidence
      (saved_comparisons.csv is always a byte-preserving copy of C's
      consolidated table), then writes the figures from those data.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RUNS = ("workflow", "agent_a", "agent_b")
RUN_LABELS = {"workflow": "Workflow", "agent_a": "Agent A", "agent_b": "Agent B"}
MODELS = ("p_fixed", "p_expanding", "p_sp500_only", "p_model1", "p_model3")
MODEL_LABELS = {
    "p_fixed": "Fixed frequency",
    "p_expanding": "Expanding frequency",
    "p_sp500_only": "S&P-only",
    "p_model1": "Model 1",
    "p_model3": "Model 3",
}
BENCHMARKS = ("p_fixed", "p_expanding", "p_sp500_only")
BENCHMARK_LABELS = {
    "p_fixed": "vs fixed",
    "p_expanding": "vs expanding",
    "p_sp500_only": "vs S&P-only",
}
THRESHOLDS = ("-1.5%", "-2%", "-3%")
PRIMARY = "-2%"
SCALE = 1000.0  # display scale for Brier differences (axis units: ×1,000)

DATASET_DIRS = {
    ("workflow", "-2%"): "workflow/primary",
    ("workflow", "-1.5%"): "workflow/robustness_m15",
    ("workflow", "-3%"): "workflow/robustness_m30",
    ("agent_a", "-2%"): "agent_a/evaluation/primary",
    ("agent_a", "-1.5%"): "agent_a/evaluation/m15",
    ("agent_a", "-3%"): "agent_a/evaluation/m30",
    ("agent_b", "-2%"): "agent_b/evaluation/primary",
    ("agent_b", "-1.5%"): "agent_b/evaluation/thr_1p5",
    ("agent_b", "-3%"): "agent_b/evaluation/thr_3p0",
}
A_CORRECTED_BINS = (
    "agent_a/diagnostics_corrected/primary/corrected_risk_bins_models.csv"
)
A_EVAL_BINS = "agent_a/primary/risk_bins.csv"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def refresh_data(results_dir: Path, audit_dir: Path) -> None:
    """Rebuild packaged CSVs from the saved results tree."""
    metrics_rows = []
    for (run, threshold), rel in DATASET_DIRS.items():
        source = results_dir / rel / "metrics.csv"
        for row in read_csv(source):
            metrics_rows.append({
                "run": run, "threshold": threshold, "model": row["model"],
                "n_test": row["n_test"], "test_events": row["test_events"],
                "event_prevalence": row["event_prevalence"],
                "brier_score": row["brier_score"],
                "average_precision": row["average_precision"],
                "roc_auc": row["roc_auc"],
                "mean_predicted_probability": row["mean_predicted_probability"],
                "source_path": f"results/{rel}/metrics.csv",
            })
    write_csv(audit_dir / "saved_metrics.csv", metrics_rows)

    b05 = audit_dir / "saved_comparisons.csv"
    if not b05.is_file():
        raise SystemExit(
            "results/audit/saved_comparisons.csv is missing; it is the "
            "byte-preserving copy of C's consolidated table delivered with "
            "the repository and is not regenerated from metric files.")
    risk_rows = []
    for run in RUNS:
        rel = DATASET_DIRS[(run, PRIMARY)]
        if run == "agent_a":
            bins = [r for r in read_csv(results_dir / A_CORRECTED_BINS)
                    if r["model"] == "p_model3"]
            edges_src = {
                r["bin"]: r["validation_bin_edges"]
                for r in read_csv(results_dir / A_EVAL_BINS) if r["model"] == "p_model3"
            }
            source_path = f"results/{A_CORRECTED_BINS}"
        else:
            bins = [r for r in read_csv(results_dir / rel / "risk_bins.csv")
                    if r["model"] == "p_model3"]
            edges_src = {r["bin"]: r["validation_bin_edges"] for r in bins}
            source_path = f"results/{rel}/risk_bins.csv"
        for r in bins:
            n = int(r["n"])
            edges = edges_src.get(r["bin"], "")
            if n == 0:
                risk_rows.append({
                    "run": run, "group": r["bin"], "n": n, "events": 0,
                    "observed_rate": "", "mean_p": "",
                    "validation_bin_edges": edges,
                    "source_path": source_path,
                })
                continue
            if run == "agent_a":
                events, rate, mean_p = int(r["events"]), float(r["observed_rate"]), float(r["mean_p"])
            else:
                rate, mean_p = float(r["event_rate"]), float(r["mean_p"])
                events = round(rate * n)
            risk_rows.append({
                "run": run, "group": r["bin"], "n": n, "events": events,
                "observed_rate": repr(rate), "mean_p": repr(mean_p),
                "validation_bin_edges": edges,
                "source_path": source_path,
            })
    write_csv(audit_dir / "model3_risk_groups.csv", risk_rows)


def comparisons_from(assets_data: Path) -> list[dict]:
    return read_csv(assets_data / "saved_comparisons.csv")


def figure_primary_brier(comparisons: list[dict], out_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=150)
    width = 0.24
    colors = {"workflow": "#1f77b4", "agent_a": "#2ca02c", "agent_b": "#d62728"}
    for i, run in enumerate(RUNS):
        xs, deltas, lowers, uppers = [], [], [], []
        for j, bench in enumerate(BENCHMARKS):
            row = next(r for r in comparisons
                       if r["run"] == run and r["threshold"] == PRIMARY
                       and r["model"] == "p_model3" and r["benchmark"] == bench)
            xs.append(j + (i - 1) * width)
            deltas.append(float(row["delta_bs"]) * SCALE)
            lowers.append(float(row["ci_lower"]) * SCALE)
            uppers.append(float(row["ci_upper"]) * SCALE)
        xs = [x + width / 2 for x in xs]
        for x, d, lo, hi in zip(xs, deltas, lowers, uppers):
            ax.plot([x, x], [lo, hi], color=colors[run], linewidth=1.4)
            ax.plot([x - 0.03, x + 0.03], [lo, lo], color=colors[run], linewidth=1.4)
            ax.plot([x - 0.03, x + 0.03], [hi, hi], color=colors[run], linewidth=1.4)
            ax.plot(x, d, "o", color=colors[run], markersize=6)
    ax.axhline(0.0, color="black", linewidth=0.8)
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels([f"Model 3\n{BENCHMARK_LABELS[b]}" for b in BENCHMARKS])
    ax.set_ylabel(r"$\Delta_{BS}$ = BS(benchmark) − BS(Model 3)  × 1,000")
    handles = [plt.Line2D([], [], color=colors[r], marker="o", linestyle="-",
                          label=RUN_LABELS[r]) for r in RUNS]
    ax.legend(handles=handles, loc="upper left", frameon=False)
    ax.set_ylim(-1.8, 3.4)
    ax.set_title("Primary test (−2%): Model 3 Brier improvements with saved 95% intervals")
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(out_dir / f"primary_brier_improvement.{ext}")
    plt.close(fig)


def figure_robustness(comparisons: list[dict], out_dir: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.6), dpi=150, sharey=True)
    colors = {"workflow": "#1f77b4", "agent_a": "#2ca02c", "agent_b": "#d62728"}
    for ax, thr in zip(axes, THRESHOLDS):
        for i, run in enumerate(RUNS):
            row = next(r for r in comparisons
                       if r["run"] == run and r["threshold"] == thr
                       and r["model"] == "p_model3" and r["benchmark"] == "p_sp500_only")
            d = float(row["delta_bs"]) * SCALE
            lo, hi = float(row["ci_lower"]) * SCALE, float(row["ci_upper"]) * SCALE
            ax.plot([i, i], [lo, hi], color=colors[run], linewidth=1.4)
            ax.plot([i - 0.05, i + 0.05], [lo, lo], color=colors[run], linewidth=1.4)
            ax.plot([i - 0.05, i + 0.05], [hi, hi], color=colors[run], linewidth=1.4)
            ax.plot(i, d, "o", color=colors[run], markersize=6)
            passed = row["passed_saved"] == "True"
            label = "PASS" if passed else "FAIL"
            ax.annotate(label, (i, hi), textcoords="offset points",
                        xytext=(6, 4), fontsize=7, color=colors[run])
        ax.axhline(0.0, color="black", linewidth=0.8)
        ax.set_xlim(-0.45, 2.55)
        ax.set_xticks([0, 1, 2])
        ax.set_xticklabels(["Workflow", "Agent A", "Agent B"], fontsize=8)
        ax.set_title(f"Loss threshold {thr}", fontsize=10)
    axes[0].set_ylabel(r"$\Delta_{BS}$ = BS(S&P-only) − BS(Model 3)  × 1,000")
    fig.suptitle(
        "Model 3 versus S&P-only across robustness thresholds — saved 95% intervals; all nine comparisons FAIL",
        fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    for ext in ("png", "svg"):
        fig.savefig(out_dir / f"incremental_vix_robustness.{ext}")
    plt.close(fig)


def figure_calibration(risk_rows: list[dict], out_dir: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.6), dpi=150, sharex=True, sharey=True)
    colors = {"workflow": "#1f77b4", "agent_a": "#2ca02c", "agent_b": "#d62728"}
    lim = 0.15
    for ax, run in zip(axes, RUNS):
        rows = sorted((r for r in risk_rows if r["run"] == run),
                      key=lambda r: int(r["group"]))
        ax.plot([0, lim], [0, lim], color="grey", linewidth=0.7, linestyle="--")
        for r in rows:
            n = int(r["n"])
            if n == 0:
                ax.annotate("G2 empty\n(frozen cut points)", (0.035, 0.115),
                            fontsize=7, color=colors[run])
                continue
            mean_p, rate = float(r["mean_p"]), float(r["observed_rate"])
            size = 18 + 700 * n / 1255
            ax.scatter([mean_p], [rate], s=size, color=colors[run], alpha=0.75,
                       edgecolors="black", linewidths=0.5, zorder=3)
            offsets = {1: (7, 6), 2: (7, -5), 3: (9, -3), 4: (6, -12), 5: (5, -10)}
            ax.annotate(f"G{r['group']}", (mean_p, rate),
                        textcoords="offset points", xytext=offsets[int(r["group"])],
                        fontsize=7)
        ax.set_xlim(0, lim)
        ax.set_ylim(0, lim)
        ax.set_xlabel("Mean predicted probability", fontsize=8)
        ax.set_title(f"{RUN_LABELS[run]} — validation-frozen groups", fontsize=10)
    axes[0].set_ylabel("Observed event frequency", fontsize=8)
    fig.suptitle("Primary Model 3 calibration in validation-defined risk groups (descriptive; no bin-level intervals)",
                 fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    for ext in ("png", "svg"):
        fig.savefig(out_dir / f"primary_model3_calibration.{ext}")
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=Path("."))
    parser.add_argument("--results-dir", type=Path, default=None,
                        help="evidence results root; enables refreshing assets/data from saved evidence")
    parser.add_argument("--figures-dir", type=Path, default=None,
                        help="alternative output directory for figures (default: <project-root>/assets/figures)")
    args = parser.parse_args()

    root = args.project_root.resolve()
    audit_data = root / "results" / "audit"
    figures_dir = args.figures_dir if args.figures_dir else root / "assets" / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)

    if args.results_dir:
        results_dir = (root / args.results_dir).resolve() if not args.results_dir.is_absolute() else args.results_dir
        refresh_data(results_dir, root / "results" / "audit")

    comparisons = comparisons_from(audit_data)
    risk_rows = read_csv(audit_data / "model3_risk_groups.csv")

    figure_primary_brier(comparisons, figures_dir)
    figure_robustness(comparisons, figures_dir)
    figure_calibration(risk_rows, figures_dir)
    print(json.dumps({
        "status": "figures written",
        "figures_dir": str(figures_dir),
        "comparisons_used": len(comparisons),
        "risk_groups_used": len(risk_rows),
    }))
    return 0


if __name__ == "__main__":
    sys.exit(main())
