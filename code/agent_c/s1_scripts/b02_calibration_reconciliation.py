"""b02_calibration_reconciliation.py — extracts the exact code evidence for the
Agent B calibration/refit provenance reconciliation (S1-T1) and the
preprocessing/OOF boundaries for the workflow and Agent A (S1-T2, S1-T3).

Evidence is captured verbatim from the original analyst artifacts into
outputs/b02_calibration_reconciliation.json. Read-only. No fitting occurs.
"""
import json
import os
import re

# Curated-layout path adaptation (2026-12-05): the historical absolute audit
# workspace path (originally 'C:\\Users\\carol\\vix-agent-c') is now resolved from the VIX_AUDIT_ROOT
# environment variable, defaulting to this repository's root. Only path
# resolution changed; no check logic was modified. Executing these scripts
# requires the archived historical C workspace layout documented in
# results/audit/audit_run_manifest.md; see code/README.md.
ROOT = os.environ.get("VIX_AUDIT_ROOT") or os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
OUT = r"C:\Users\carol\vix-agent-c\results\audit\S1_supplement_20261127_124513\outputs"
os.makedirs(OUT, exist_ok=True)


def excerpt(path, start, end, label):
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    return {"file": os.path.relpath(path, ROOT).replace(os.sep, "/"),
            "label": label, "lines": f"{start}-{end}",
            "code": [f"{i}: {lines[i-1]}" for i in range(start, min(end, len(lines)) + 1)]}


def main():
    ev = {}
    b03 = os.path.join(ROOT, "inputs", "agent_b", "src", "agent_b", "03_develop_models.py")
    ev["agent_b_validation_provenance"] = [
        excerpt(b03, 396, 423, "calibration selection and validation predictions from TRAIN-ONLY fits"),
        excerpt(b03, 427, 433, "preds dict feeding validation_predictions.csv / validation_metrics.csv"),
        excerpt(b03, 532, 562, "final frozen artifacts: train+validation refit; calibrator refit on OOF over train+validation; never evaluated on validation"),
        excerpt(b03, 556, 559, "artifact fields incl. validation_brier = train-only-fit value"),
        excerpt(b03, 145, 164, "oof_predictions: expanding TimeSeriesSplit(5) on the passed (train) data"),
    ]
    ev["agent_a_boundaries"] = [
        excerpt(os.path.join(ROOT, "inputs", "agent_a", "src", "agent_a", "model_lib.py"),
                105, 120, "make_pipeline: Platt via CalibratedClassifierCV(sigmoid, TimeSeriesSplit(5)) inside the pipeline; scaler only for logistic"),
        excerpt(os.path.join(ROOT, "inputs", "agent_a", "src", "agent_a", "develop_models.py"),
                84, 92, "candidate fits on X_tr (train-only) and validation predictions"),
        excerpt(os.path.join(ROOT, "inputs", "agent_a", "src", "agent_a", "develop_models.py"),
                295, 299, "selected_config: final_refit_on_train_plus_validation = False"),
    ]
    ev["workflow_boundaries"] = [
        excerpt(os.path.join(ROOT, "inputs", "workflow", "src", "workflow", "fit_and_predict.py"),
                190, 194, "make_pipeline: scaler + LR"),
        excerpt(os.path.join(ROOT, "inputs", "workflow", "src", "workflow", "fit_and_predict.py"),
                414, 427, "dev stage: fit on Xtr/y_train; val_brier on validation"),
        excerpt(os.path.join(ROOT, "inputs", "workflow", "src", "workflow", "fit_and_predict.py"),
                559, 566, "model_config fields: preprocessing training-only; calibration none; final_fit training rows only"),
    ]
    # data-level OOF consistency
    import csv
    cal = list(csv.DictReader(open(os.path.join(
        ROOT, "inputs", "agent_b", "results", "agent_b", "calibration_selection.csv"),
        encoding="utf-8-sig", newline="")))
    ev["agent_b_oof_counts"] = sorted({(r["threshold"], r["oof_rows"], r["oof_events"]) for r in cal})
    ev["interpretation"] = {
        "agent_b_report_claim": "every validation number reported here comes from the train-only fit (report.md section 3)",
        "agent_c_prior_claim": "post-refit validation diagnostics are partially in-sample (v1 report C6; carried into v2/v3)",
        "finding": ("Agent B's claim is CORRECT: validation predictions/metrics/bootstrap/risk bins/"
                    "alert thresholds/reliability are computed from train-only fits with calibrators "
                    "fitted on train-only OOF (03_develop_models.py L396-517). The train+validation refit "
                    "(L532-562) exists, is declared and frozen, and feeds only the frozen test pipeline; "
                    "no code path evaluates it on validation. Agent C's prior caveat was an unverified "
                    "inference from pipeline_config.json wording and is hereby corrected (C documentation "
                    "error, not an Agent B error). Residual correct caveat: calibration-option selection "
                    "consumes validation labels (selection optimism), as does hyperparameter selection, "
                    "for all three runs."),
        "reproduction_limitation": ("sklearn-based reproduction not feasible: the only interpreter with "
                                    "sklearn (vix-workflow .venv) is blocked by application-control policy "
                                    "(os error 4551); package installation prohibited"),
    }
    with open(os.path.join(OUT, "b02_calibration_reconciliation.json"), "w", encoding="utf-8") as f:
        json.dump(ev, f, indent=2)
    print(json.dumps({"written": os.path.join(OUT, "b02_calibration_reconciliation.json"),
                      "excerpts": sum(len(v) for v in ev.values() if isinstance(v, list))}, indent=2))


if __name__ == "__main__":
    main()
