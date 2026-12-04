"""Agent B — mechanics test of the frozen prediction stage.

Run: uv run python src/agent_b/04_frozen_stage_smoke_test.py

This is NOT a test-period prediction and produces no test result. It uses the
already-permitted validation rows, writes them as a feature-only file in the
documented schema, and exercises `fit_and_predict.py`'s frozen stage.

Two things are checked:

1. The **default** (strict) contract rejects validation-period dates. That
   proves the test-period window check cannot be bypassed silently.
2. The same call in **explicit mechanics mode** (`allow_non_test_dates=True`)
   loads the saved pipelines, predicts without fitting, and emits exactly the
   analyst-stage contract columns.

Outputs (clearly labelled smoke test, never used for reporting):
  data/derived/agent_b/smoke_test/features_validation_subset.csv
  data/derived/agent_b/smoke_test/predictions_smoke_thr_<value>.csv
  data/derived/agent_b/smoke_test/smoke_test_report.csv
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fit_and_predict as fp  # noqa: E402
import run_common as rc  # noqa: E402

OUT = rc.derived_dir() / "smoke_test"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    print("=" * 78)
    print("MECHANICS TEST — not a test-period prediction. Validation rows only.")
    print("=" * 78)

    dataset = pd.read_csv(rc.derived_dir() / "modelling_dataset.csv")
    val = dataset[dataset["partition"] == "validation"].copy()
    feats = val[["feature_date", "outcome_date"] + rc.FEATURES_ALL].copy()
    feats_path = OUT / "features_validation_subset.csv"
    feats.to_csv(feats_path, index=False)
    print(f"[smoke] feature-only rows={len(feats)} -> {feats_path}")

    # This test owns its output files. Clear only its own previous outputs so a
    # rerun is possible; the frozen stage itself never overwrites anything.
    for thr in (rc.PRIMARY_THRESHOLD, *rc.ROBUSTNESS_THRESHOLDS):
        stale = OUT / f"predictions_smoke_thr_{abs(thr) * 100:.1f}".replace(".", "p")
        stale = stale.with_suffix(".csv")
        if stale.exists():
            stale.unlink()

    # 1. Strict mode must refuse non-test outcome dates and must not write.
    strict_target = OUT / "predictions_strict_should_not_exist.csv"
    if strict_target.exists():
        strict_target.unlink()
    try:
        fp.stage_predict_frozen(feats_path, rc.PRIMARY_THRESHOLD, strict_target,
                                risk_bins_out=None, allow_non_test_dates=False)
    except fp.ContractError as exc:
        strict_rejection = f"rejected: {exc}"
    else:
        raise SystemExit("STOP: strict mode accepted validation dates; the guard is broken.")
    if strict_target.exists():
        raise SystemExit("STOP: strict mode wrote an output file despite rejecting the input.")
    print(f"[guard] strict mode {strict_rejection}")
    print("[guard] no output file was created by the rejected run")

    # 2. Explicit mechanics mode may run, and must still satisfy the contract.
    rows = []
    for thr in (rc.PRIMARY_THRESHOLD, *rc.ROBUSTNESS_THRESHOLDS):
        out_path = OUT / f"predictions_smoke_thr_{abs(thr) * 100:.1f}".replace(".", "p")
        out_path = out_path.with_suffix(".csv")
        fp.stage_predict_frozen(feats_path, thr, out_path, risk_bins_out=None,
                                allow_non_test_dates=True)
        produced = pd.read_csv(out_path)
        schema_ok = list(produced.columns) == fp.OUTPUT_COLUMNS
        rows.append(
            {
                "threshold": thr,
                "rows": len(produced),
                "columns": ",".join(produced.columns),
                "schema_matches_contract": schema_ok,
                "contains_y_true": "y_true" in produced.columns,
                "contains_p_expanding": "p_expanding" in produced.columns,
                "has_nulls": bool(produced.isna().any().any()),
                "duplicate_outcome_dates": int(produced["outcome_date"].duplicated().sum()),
                "min_probability": float(produced[fp.OUTPUT_COLUMNS[2:]].min().min()),
                "max_probability": float(produced[fp.OUTPUT_COLUMNS[2:]].max().max()),
                "contract_ok": bool(
                    schema_ok
                    and "y_true" not in produced.columns
                    and "p_expanding" not in produced.columns
                    and not produced.isna().any().any()
                    and produced["outcome_date"].duplicated().sum() == 0
                ),
            }
        )

    report = pd.DataFrame(rows)
    report.to_csv(OUT / "smoke_test_report.csv", index=False)
    print("\n" + report.to_string(index=False))
    if not report["contract_ok"].all():
        raise SystemExit("STOP: frozen prediction stage does not satisfy the output contract.")
    print("\nFrozen prediction stage mechanics verified on permitted validation rows.")
    print("Strict test-period checks remain the default and were proven active.")


if __name__ == "__main__":
    main()
