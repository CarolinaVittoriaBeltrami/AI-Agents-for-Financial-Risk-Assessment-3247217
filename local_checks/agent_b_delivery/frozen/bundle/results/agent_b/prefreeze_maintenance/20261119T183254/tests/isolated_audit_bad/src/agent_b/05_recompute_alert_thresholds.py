"""Regenerate alert-threshold diagnostics from saved validation predictions.

Run: uv run python src/agent_b/05_recompute_alert_thresholds.py \
        --maintenance-dir results/agent_b/prefreeze_maintenance/<timestamp>

Scope limits (researcher-requested pre-freeze maintenance):
  * reads only the existing `validation_predictions.csv` files;
  * fits, refits, recalibrates and re-selects nothing;
  * writes only `alert_threshold_frozen.json` (and a comparison table);
  * predictions, models, metrics, bootstrap results and risk bins are untouched.

The original JSON files must already be preserved in the maintenance
directory. The script records the SHA-256 of each prediction file before and
after recomputation in the regenerated JSON, so any change to a prediction file
would be visible; it does not write to any prediction, model or metric file.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_common as rc  # noqa: E402
from alert_thresholds import select_alert_threshold, confusion  # noqa: E402

MODELS = ["p_sp500_only", "p_model1", "p_model3"]
THRESHOLD_DIRS = {
    -0.02: lambda: rc.results_dir(),
    -0.015: lambda: rc.results_dir() / "thresholds" / "thr_1p5",
    -0.03: lambda: rc.results_dir() / "thresholds" / "thr_3p0",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--maintenance-dir", type=Path, required=True)
    args = ap.parse_args()
    maint = args.maintenance_dir
    if not maint.exists():
        raise SystemExit(f"STOP: maintenance directory not found: {maint}")

    rows = []
    for thr, dirmaker in THRESHOLD_DIRS.items():
        tdir = dirmaker()
        json_path = tdir / "alert_threshold_frozen.json"
        preds_path = tdir / "validation_predictions.csv"

        preds_hash_before = sha256(preds_path)
        old = json.loads(json_path.read_text(encoding="utf-8"))
        old_models = {k: dict(v) for k, v in old["models"].items()}

        df = pd.read_csv(preds_path)
        y = df["y_true"].to_numpy()
        new_models = {}
        for name in MODELS:
            # Correct cross-check for the previously stored threshold.
            prev = old_models[name]
            prev_conf = confusion(df[name].to_numpy(), y, prev["threshold"])
            sel = select_alert_threshold(df[name].to_numpy(), y)
            sel["stored_threshold_still_selected"] = bool(
                abs(prev["threshold"] - sel["threshold"]) < 1e-15
            )
            new_models[name] = sel
            rows.append(
                {
                    "loss_threshold": thr,
                    "model": name,
                    "old_threshold": round(prev["threshold"], 10),
                    "old_reported_f1": prev["validation_f1"],
                    "old_f1_recomputed_at_old_threshold": round(prev_conf["f1"], 6),
                    "new_threshold": round(sel["threshold"], 10),
                    "new_precision": sel["validation_precision"],
                    "new_recall": sel["validation_recall"],
                    "new_f1": sel["validation_f1"],
                    "new_flagged": sel["validation_flagged"],
                    "new_tp": sel["validation_true_positives"],
                    "new_fp": sel["validation_false_positives"],
                    "new_fn": sel["validation_false_negatives"],
                    "f1_exact_fraction": sel["f1_exact_fraction"],
                    "threshold_changed": not sel["stored_threshold_still_selected"],
                }
            )

        payload = {
            "threshold": thr,
            "selected_on": "validation",
            "models": new_models,
            "frozen_at": old.get("frozen_at"),
            "recomputed_at": datetime.now().astimezone().isoformat(),
            "recomputation": {
                "reason": "researcher-requested pre-freeze maintenance: tie-safe threshold evaluation",
                "scope": "alert-threshold diagnostics only; predictions, models and metrics unchanged",
                "predictions_sha256_before": preds_hash_before,
                "predictions_sha256_after": sha256(preds_path),
                "method": "candidate thresholds are unique predicted probabilities; "
                          "classification is p >= threshold evaluated per tie group",
            },
            "note": "Diagnostic only; not used to change the pre-specified decision rule.",
        }
        json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"[write] {json_path}")

    out = pd.DataFrame(rows)
    out.to_csv(maint / "alert_threshold_recomputation.csv", index=False)
    print("\n" + out[["loss_threshold", "model", "old_reported_f1",
                      "old_f1_recomputed_at_old_threshold", "new_f1", "threshold_changed"]]
          .to_string(index=False))


if __name__ == "__main__":
    main()
