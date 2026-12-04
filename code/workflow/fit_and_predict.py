"""Model fitting and prediction for the supervised workflow (run_id: workflow).

Implements the two stages required by AGENTS.md section 9.2:

Stage 1 (development; --stage dev):
  - Loads data/derived/workflow/common_sample.csv (produced by
    build_common_sample.py from the audited restricted inputs).
  - Validates the sample while loading it: partition labels must be
    exactly 'train'/'validation' with reconciled counts and outcome-date
    ranges (train 2000-01-01..2015-12-31, validation 2016-01-01..2020-12-31),
    labels must be binary and consistent with r_next; unknown partitions,
    out-of-period rows and inconsistent labels abort (no silent omission).
  - Splits by partition (train <= 2015-12-31, validation 2016-2020,
    assigned by outcome_date).
  - For each threshold (primary -2%; robustness -1.5% "_m15"; -3% "_m30")
    and each configuration (S&P-only control, Model 1, Model 3), fits
    logistic-regression pipelines over the approved C grid
    {0.03, 0.1, 0.3, 1, 3, 10}, class_weight=None, on TRAINING rows only,
    with a training-only StandardScaler inside each sklearn Pipeline.
  - Selects C by validation Brier Score; tie-break: among candidates
    within 1e-12 of the minimum, choose the smallest C. Only candidates
    with fit_status exactly "OK" are selectable: failed fits and
    convergence-warning candidates are excluded from selection.
  - NO post-hoc calibration and NO out-of-fold calibration procedure:
    native logistic probabilities are used as produced (approved choice).
  - NO imputation: the frozen pipeline aborts on missing/invalid values
    instead of filling them.
  - Final pipelines remain fitted on training only (no train+validation
    refit; approved choice).
  - Required baselines: A (fixed training event frequency, unchanged for
    every validation/test forecast) and B (expanding-window event
    frequency for VALIDATION forecasts; the test-period expanding
    baseline is computed by the independent evaluator).
  - Outputs (all exclusive creation, never overwritten):
      results/workflow/validation_predictions{,_m15,_m30}.csv
      results/workflow/grid_search_results.csv   (complete search results)
      results/workflow/validation_diagnostics.csv
      results/workflow/risk_bins_frozen.csv
      results/workflow/pipeline_{sp500_only,model1,model3}{,_m15,_m30}.joblib
        (each saved through an exclusively created 'xb' binary file handle;
         an existing pipeline file is never overwritten)
      results/workflow/model_config.json

Stage 2 (frozen test prediction; --stage frozen-test --test-features PATH):
  - Loads ONLY the saved pipelines and model_config.json.
  - Loads the researcher-supplied test feature matrix. Columns are
    resolved by NAME: the column set must match exactly (no extras, no
    missing columns; any header order is accepted and mapped correctly).
    Aborts if the file contains y_true, if any value is missing/invalid/
    non-finite, if dates are unparseable, if feature_date >= outcome_date,
    if feature_date or outcome_date breaks strict ascending/unique
    ordering, or if outcome dates fall outside 2021-01-01..2025-12-31
    (the first test feature date may legitimately be in 2020).
  - Predicts with the frozen pipelines. NO fitting, NO selection, NO
    recalibration, NO test-outcome access.
  - Writes results/workflow/predictions_frozen{,_m15,_m30}.csv with
    feature_date, outcome_date, p_fixed, p_sp500_only, p_model1,
    p_model3 (no y_true; the test p_expanding baseline is computed by
    the independent evaluator).

Risk-bin quantiles use linear interpolation at index (n-1)*q (numpy
method="linear"); bin assignment is right-on-ties (a probability exactly
equal to a cut point joins the bin to its right; implemented with
np.searchsorted side="right"). Ties at cut points and empty bins are
documented in risk_bins_frozen.csv.

Fixed seed: 20595. All fits/predictions are deterministic (lbfgs).
Failed fits and convergence-warning candidates are reported explicitly
and excluded from selection (never silently replaced); a configuration
with no fit_status == "OK" candidate aborts the run. Degenerate metrics
are never invented: AP and ROC-AUC are treated separately - both classes
present: both computed normally; all validation labels positive:
AP = 1 (precision is 1 at every threshold), ROC-AUC
undefined_single_class; no positive validation labels: AP
undefined_no_positive, ROC-AUC undefined_single_class. Brier and
observed prevalence stay numeric.

Run with the workspace interpreter (-B). No test-period information is
accessed in stage 1; the independent evaluator is outside analyst scope.
"""

import argparse
import csv
import json
import math
import os
import platform
import sys
import warnings
from datetime import datetime

import joblib
import numpy as np
import sklearn
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))

SAMPLE_PATH = os.path.join(PROJECT_ROOT, "data", "derived", "workflow", "common_sample.csv")
RESULTS_DIR = os.path.join(PROJECT_ROOT, "results", "workflow")

RUN_ID = "workflow"
SEED = 20595

# Protocol period boundaries (outcome dates).
TRAIN_OD_START = datetime.strptime("2000-01-01", "%Y-%m-%d").date()
TRAIN_OD_END = datetime.strptime("2015-12-31", "%Y-%m-%d").date()
VALID_OD_START = datetime.strptime("2016-01-01", "%Y-%m-%d").date()
VALID_OD_END = datetime.strptime("2020-12-31", "%Y-%m-%d").date()
TEST_OD_START = datetime.strptime("2021-01-01", "%Y-%m-%d").date()
TEST_OD_END = datetime.strptime("2025-12-31", "%Y-%m-%d").date()

FEATURE_NAMES = ["vix_close_t", "vix_change_t", "vix_relative20_t",
                 "sp500_return_t", "sp500_realized_vol20_t"]

# (label, threshold, filename suffix)
THRESHOLDS = [("20", -0.02, ""), ("15", -0.015, "_m15"), ("30", -0.03, "_m30")]
Y_COLUMN = {"20": "y_20", "15": "y_15", "30": "y_30"}

# (configuration name, feature columns) - identical pipelines/budget for
# algorithm-matched comparisons (plan.md section 5).
CONFIGS = [
    ("sp500_only", ["sp500_return_t", "sp500_realized_vol20_t"]),
    ("model1", ["vix_close_t"]),
    ("model3", list(FEATURE_NAMES)),
]

C_GRID = [0.03, 0.1, 0.3, 1.0, 3.0, 10.0]
TIE_TOL = 1e-12
LR_STATIC = {"penalty": "l2", "class_weight": None, "solver": "lbfgs",
             "max_iter": 1000, "random_state": SEED}

PRED_COLUMNS = ["p_fixed", "p_expanding", "p_sp500_only", "p_model1", "p_model3"]

REQUIRED_TEST_COLUMNS = ["feature_date", "outcome_date"] + FEATURE_NAMES

VALIDATION_COLUMNS = ["feature_date", "outcome_date", "y_true"] + PRED_COLUMNS
FROZEN_COLUMNS = ["feature_date", "outcome_date", "p_fixed", "p_sp500_only",
                  "p_model1", "p_model3"]

GRID_COLUMNS = ["threshold", "config", "C", "fit_status", "val_brier", "selected"]
DIAG_COLUMNS = ["threshold", "prediction_column", "validation_brier",
                "average_precision", "roc_auc", "observed_prevalence",
                "mean_predicted_probability"]
RISKBIN_COLUMNS = ["threshold", "prediction_column", "cut20", "cut40", "cut60",
                   "cut80", "ties20", "ties40", "ties60", "ties80",
                   "bin1_n", "bin2_n", "bin3_n", "bin4_n", "bin5_n",
                   "quantile_method", "assignment_rule", "notes"]


def log_rows(action, before, after, reason):
    print("ROWS | %-64s | before=%d after=%d removed=%d | %s"
          % (action, before, after, before - after, reason))


def abort(msg):
    sys.exit("ABORT: %s\nNothing was written." % msg)


def parse_date_strict(raw):
    s = raw.strip()
    if s == "":
        return None
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        return None


def out_path(name):
    return os.path.join(RESULTS_DIR, name)


def ensure_unique(paths):
    existing = [p for p in paths if os.path.exists(p)]
    if existing:
        abort("output file(s) already exist: %s\nNothing was written."
              % "; ".join(existing))


def brier(p, y):
    return float(np.mean((np.asarray(p, dtype=float) - np.asarray(y, dtype=float)) ** 2))


def make_pipeline(C):
    return Pipeline([
        ("scaler", StandardScaler()),
        ("lr", LogisticRegression(C=C, **LR_STATIC)),
    ])


def dump_pipeline_exclusive(path, obj):
    """Save a fitted pipeline through an exclusively created binary file
    handle ('xb'). An existing pipeline is never overwritten: if the file
    appeared after the preliminary existence check, the run aborts and the
    existing bytes are left unchanged."""
    try:
        with open(path, "xb") as fh:
            joblib.dump(obj, fh)
    except FileExistsError:
        sys.exit("ABORT: pipeline file already exists (created after the "
                 "preliminary existence check); exclusive creation refused "
                 "and the existing bytes were left unchanged: %s" % path)


def fit_with_status(pipeline, X, y):
    """Fit and return (status, pipeline). Failures are explicit, never silent."""
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            pipeline.fit(X, y)
        except Exception as exc:  # noqa: BLE001 - failures must be reported as-is
            return "FAILED: %s: %s" % (type(exc).__name__, exc), pipeline
    conv = [str(w.message) for w in caught
            if issubclass(w.category, ConvergenceWarning)]
    if conv:
        return "OK; CONVERGENCE_WARNING: " + " | ".join(conv), pipeline
    return "OK", pipeline


def predict_probs(pipeline, X, label):
    p = pipeline.predict_proba(X)[:, 1]
    if not np.all(np.isfinite(p)) or np.any(p < 0.0) or np.any(p > 1.0):
        abort("%s produced probabilities outside [0,1] or non-finite; "
              "no silent clipping is permitted." % label)
    return p


def select_C(grid_rows):
    """grid_rows: list of dicts with keys C, fit_status, val_brier.
    Selection: minimum validation Brier among candidates with fit_status
    exactly "OK" (failed fits and CONVERGENCE_WARNING candidates are
    excluded from selection, per the implemented policy); among candidates
    within TIE_TOL of the minimum, the smallest C.
    Returns (selected_row, status)."""
    ok = [r for r in grid_rows if r["fit_status"] == "OK"]
    if not ok:
        return None, "no successful fit"
    best = min(r["val_brier"] for r in ok)
    tied = sorted([r for r in ok if r["val_brier"] <= best + TIE_TOL],
                  key=lambda r: r["C"])
    return tied[0], ("min_brier=%.17g; ties_within_%.0e=%d; chose smallest C"
                     % (best, TIE_TOL, len(tied)))


def risk_cuts_and_bins(p):
    """Quantile cut points (linear interpolation at (n-1)*q) and right-on-ties
    bin assignment for one model's validation probabilities."""
    p = np.asarray(p, dtype=float)
    cuts = np.quantile(p, [0.2, 0.4, 0.6, 0.8], method="linear")
    bins = np.searchsorted(cuts, p, side="right") + 1  # 1..5, right-on-ties
    counts = [int(np.sum(bins == k)) for k in range(1, 6)]
    ties = [int(np.sum(p == c)) for c in cuts]
    notes = []
    if len(set(cuts.tolist())) < 4:
        notes.append("duplicated cut values (tied validation probabilities); "
                     "affected bins may be empty or combined")
    if 0 in counts:
        notes.append("empty bins: %s" % ",".join(
            str(k) for k, c in enumerate(counts, start=1) if c == 0))
    if not notes:
        notes.append("none")
    return cuts, ties, counts, "; ".join(notes)


def load_sample():
    if not os.path.exists(SAMPLE_PATH):
        abort("common sample not found: %s (run build_common_sample.py first)"
              % SAMPLE_PATH)
    with open(SAMPLE_PATH, "r", newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        abort("common sample is empty")
    expected_header = (["feature_date", "outcome_date", "partition"]
                       + FEATURE_NAMES + ["r_next", "y_20", "y_15", "y_30",
                                          "y_true_file", "sp_rec_feature",
                                          "sp_rec_outcome"])
    if list(rows[0].keys()) != expected_header:
        abort("common sample header does not match the builder schema")
    # Input integrity: partition labels and outcome-date ranges, binary
    # labels and their consistency with r_next. Unknown partitions and
    # out-of-period rows are never silently omitted; any violation aborts.
    prev_od = None
    for r in rows:
        od = parse_date_strict(r["outcome_date"])
        if od is None:
            abort("common sample row has an unparseable outcome_date")
        if prev_od is not None and od <= prev_od:
            abort("common sample is not strictly ascending by outcome_date")
        prev_od = od
        part = (r["partition"] or "").strip()
        if part not in ("train", "validation"):
            abort("common sample row (outcome %s): partition %r is unknown; "
                  "every row must belong to exactly one permitted partition "
                  "('train'/'validation'); no row may be silently omitted"
                  % (r["outcome_date"], r["partition"]))
        if part == "train" and not (TRAIN_OD_START <= od <= TRAIN_OD_END):
            abort("common sample row: partition 'train' but outcome_date %s "
                  "outside 2000-01-01..2015-12-31" % r["outcome_date"])
        if part == "validation" and not (VALID_OD_START <= od <= VALID_OD_END):
            abort("common sample row: partition 'validation' but outcome_date "
                  "%s outside 2016-01-01..2020-12-31" % r["outcome_date"])
        for name in FEATURE_NAMES + ["r_next"]:
            v = float(r[name])
            if not math.isfinite(v):
                abort("common sample row (%s): %s is not finite"
                      % (r["outcome_date"], name))
        r_next = float(r["r_next"])
        for lbl, thr, _suf in THRESHOLDS:
            col = Y_COLUMN[lbl]
            y_val = (r[col] or "").strip()
            if y_val not in ("0", "1"):
                abort("common sample row (%s): %s is not exactly '0'/'1'"
                      % (r["outcome_date"], col))
            if int(y_val) != (1 if r_next <= thr else 0):
                abort("common sample row (%s): label %s=%s is inconsistent "
                      "with r_next=%r (y = 1 iff r_next <= %s)"
                      % (r["outcome_date"], col, y_val, r_next, thr))
        y_file = (r["y_true_file"] or "").strip()
        if y_file not in ("0", "1"):
            abort("common sample row (%s): y_true_file is not exactly '0'/'1'"
                  % r["outcome_date"])
        if int(y_file) != int((r["y_20"] or "").strip()):
            abort("common sample row (%s): y_true_file=%s is inconsistent "
                  "with the verified primary target y_20=%s"
                  % (r["outcome_date"], y_file, r["y_20"]))
    n_train_c = sum(1 for r in rows if r["partition"] == "train")
    n_valid_c = sum(1 for r in rows if r["partition"] == "validation")
    log_rows("Validate partitions/date ranges/labels (no filtering)",
             len(rows), len(rows),
             "train=%d validation=%d; reconciled: %d + %d == %d"
             % (n_train_c, n_valid_c, n_train_c, n_valid_c, len(rows)))
    log_rows("Load common sample (audited; no filtering)", len(rows), len(rows),
             "sample is used as produced by build_common_sample.py")
    return rows


def split_partitions(rows):
    train = [r for r in rows if r["partition"] == "train"]
    valid = [r for r in rows if r["partition"] == "validation"]
    log_rows("Split by partition (outcome-date assignment as audited)",
             len(rows), len(rows), "train=%d validation=%d" % (len(train), len(valid)))
    if not train:
        abort("no training rows in the common sample")
    if not valid:
        abort("no validation rows in the common sample")
    return train, valid


def expanding_validation(train_y, valid_rows, ycol):
    """Baseline B for validation: expanding event frequency starting from
    the training observations, updated only after an outcome becomes
    observable (sequential, never the target at t+1 or later)."""
    s = int(np.sum(train_y))
    n = int(len(train_y))
    out = []
    for r in valid_rows:
        if n <= 0:
            abort("expanding baseline has an empty history")
        out.append(s / n)
        s += int(r[ycol])
        n += 1
    return out


def run_dev():
    rows = load_sample()
    train, valid = split_partitions(rows)

    all_out = [out_path("grid_search_results.csv"), out_path("risk_bins_frozen.csv"),
               out_path("validation_diagnostics.csv"), out_path("model_config.json")]
    for _lbl, _thr, suf in THRESHOLDS:
        all_out.append(out_path("validation_predictions%s.csv" % suf))
    for _lbl, _thr, suf in THRESHOLDS:
        for cfg, _feats in CONFIGS:
            all_out.append(out_path("pipeline_%s%s.joblib" % (cfg, suf)))
    ensure_unique(all_out)

    print("Development stage - Run ID: %s | seed %d | C grid %s"
          % (RUN_ID, SEED, C_GRID))
    print("Preprocessing: training-only StandardScaler; no imputation; "
          "no calibration; class_weight=None; final fit on training rows only.")
    print()

    X_train_all = {name: np.array([float(r[name]) for r in train]) for name in FEATURE_NAMES}
    X_valid_all = {name: np.array([float(r[name]) for r in valid]) for name in FEATURE_NAMES}

    grid_rows = []
    diag_rows = []
    riskbin_rows = []
    fitted = {}          # (threshold_label, config) -> selected fitted pipeline
    selection_info = {}
    train_prev = {}
    val_predictions = {}  # suffix -> list of dicts

    for lbl, thr, suf in THRESHOLDS:
        ycol = Y_COLUMN[lbl]
        y_train = np.array([int(r[ycol]) for r in train])
        y_valid = np.array([int(r[ycol]) for r in valid])
        train_prev[lbl] = float(np.mean(y_train))
        p_fixed_val = np.full(len(valid), train_prev[lbl])
        p_exp_val = np.array(expanding_validation(y_train, valid, ycol))

        print("Threshold %s (y <= %.3f): train prevalence %.17g, n_train=%d, n_valid=%d"
              % (lbl, thr, train_prev[lbl], len(train), len(valid)))

        val_probs = {"p_fixed": p_fixed_val, "p_expanding": p_exp_val}
        for cfg, feats in CONFIGS:
            Xtr = np.column_stack([X_train_all[f] for f in feats])
            Xva = np.column_stack([X_valid_all[f] for f in feats])
            c_rows = []
            pipes = {}
            for C in C_GRID:
                pipe = make_pipeline(C)
                status, pipe_fit = fit_with_status(pipe, Xtr, y_train)
                val_brier = ""
                if status == "OK":
                    p = predict_probs(pipe_fit, Xva, "%s%s C=%g" % (cfg, suf, C))
                    val_brier = brier(p, y_valid)
                c_rows.append({"threshold": lbl, "config": cfg, "C": C,
                               "fit_status": status,
                               "val_brier": val_brier, "selected": ""})
                pipes[C] = pipe_fit
                grid_rows.append(c_rows[-1])
                if status != "OK":
                    print("  FIT FAILED (reported, excluded from selection): "
                          "%s%s C=%g -> %s" % (cfg, suf, C, status))
                elif "CONVERGENCE_WARNING" in status:
                    print("  CONVERGENCE WARNING (reported; candidate excluded "
                          "from selection): %s%s C=%g -> %s" % (cfg, suf, C, status))
            sel, sel_status = select_C(c_rows)
            if sel is None:
                abort("configuration %s%s has no successful fit; cannot "
                      "silently replace a failed model." % (cfg, suf))
            sel["selected"] = "yes"
            sel_pipe = pipes[sel["C"]]
            fitted[(lbl, cfg)] = sel_pipe
            p_sel = predict_probs(sel_pipe, Xva, "%s%s (selected C=%g)"
                                  % (cfg, suf, sel["C"]))
            val_probs["p_" + cfg] = p_sel
            selection_info["%s|%s" % (lbl, cfg)] = {
                "selected_C": sel["C"], "val_brier": sel["val_brier"],
                "selection_status": sel_status, "features": feats,
            }
            print("  %s%s: selected C=%g (validation Brier %.17g) [%s]"
                  % (cfg, suf, sel["C"], sel["val_brier"], sel_status))

            # AP and ROC-AUC are treated separately; degenerate cases are
            # reported as explicit labels/conventions, never invented
            # numbers (Brier and prevalence remain numeric).
            n_pos = int(np.sum(y_valid == 1))
            if 0 < n_pos < len(y_valid):
                ap_s = "%.17g" % average_precision_score(y_valid, p_sel)
                auc_s = "%.17g" % roc_auc_score(y_valid, p_sel)
            elif n_pos == len(y_valid):
                # All validation labels positive: precision is 1 at every
                # threshold, so AP = 1 by convention; ROC-AUC is undefined.
                ap_s = "%.17g" % 1.0
                auc_s = "undefined_single_class"
            else:
                # No positive validation labels.
                ap_s = "undefined_no_positive"
                auc_s = "undefined_single_class"
            diag_rows.append({
                "threshold": lbl, "prediction_column": "p_" + cfg,
                "validation_brier": "%.17g" % brier(p_sel, y_valid),
                "average_precision": ap_s,
                "roc_auc": auc_s,
                "observed_prevalence": "%.17g" % float(np.mean(y_valid)),
                "mean_predicted_probability": "%.17g" % float(np.mean(p_sel)),
            })

        for col in PRED_COLUMNS:
            p = val_probs[col]
            cuts, ties, counts, notes = risk_cuts_and_bins(p)
            riskbin_rows.append({
                "threshold": lbl, "prediction_column": col,
                "cut20": repr(float(cuts[0])), "cut40": repr(float(cuts[1])),
                "cut60": repr(float(cuts[2])), "cut80": repr(float(cuts[3])),
                "ties20": ties[0], "ties40": ties[1],
                "ties60": ties[2], "ties80": ties[3],
                "bin1_n": counts[0], "bin2_n": counts[1], "bin3_n": counts[2],
                "bin4_n": counts[3], "bin5_n": counts[4],
                "quantile_method": "linear at index (n-1)*q (numpy method='linear')",
                "assignment_rule": "right-on-ties: np.searchsorted(cuts, p, side='right')+1",
                "notes": notes,
            })

        # Validation predictions file for this threshold (y_true included:
        # validation labels are legitimately available to the analyst).
        vp = []
        for k, r in enumerate(valid):
            vp.append({
                "feature_date": r["feature_date"],
                "outcome_date": r["outcome_date"],
                "y_true": int(r[ycol]),
                "p_fixed": repr(float(val_probs["p_fixed"][k])),
                "p_expanding": repr(float(val_probs["p_expanding"][k])),
                "p_sp500_only": repr(float(val_probs["p_sp500_only"][k])),
                "p_model1": repr(float(val_probs["p_model1"][k])),
                "p_model3": repr(float(val_probs["p_model3"][k])),
            })
        val_predictions[suf] = vp
        print()

    # ---- All computation done; now write outputs (paths pre-checked). ----
    os.makedirs(RESULTS_DIR, exist_ok=True)

    with open(out_path("grid_search_results.csv"), "x", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=GRID_COLUMNS)
        w.writeheader()
        for r in grid_rows:
            out = dict(r)
            if out["val_brier"] != "":
                out["val_brier"] = "%.17g" % out["val_brier"]
            w.writerow(out)

    for _lbl, _thr, suf in THRESHOLDS:
        with open(out_path("validation_predictions%s.csv" % suf), "x",
                  newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=VALIDATION_COLUMNS)
            w.writeheader()
            w.writerows(val_predictions[suf])

    with open(out_path("validation_diagnostics.csv"), "x", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=DIAG_COLUMNS)
        w.writeheader()
        w.writerows(diag_rows)

    with open(out_path("risk_bins_frozen.csv"), "x", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=RISKBIN_COLUMNS)
        w.writeheader()
        w.writerows(riskbin_rows)

    for lbl, _thr, suf in THRESHOLDS:
        for cfg, _feats in CONFIGS:
            dump_pipeline_exclusive(out_path("pipeline_%s%s.joblib" % (cfg, suf)),
                                    fitted[(lbl, cfg)])

    config = {
        "run_id": RUN_ID,
        "created": datetime.now().isoformat(timespec="seconds"),
        "seed": SEED,
        "python_version": platform.python_version(),
        "sklearn_version": sklearn.__version__,
        "numpy_version": np.__version__,
        "joblib_version": joblib.__version__,
        "algorithm": "logistic regression (L2, lbfgs)",
        "lr_static_params": LR_STATIC,
        "c_grid": C_GRID,
        "tie_break": "among candidates within 1e-12 of the minimum validation "
                     "Brier, choose the smallest C",
        "selection_metric": "validation Brier Score (common-sample validation rows)",
        "preprocessing": "StandardScaler fitted on training rows only, inside "
                         "each sklearn Pipeline; no imputation (abort on "
                         "missing/invalid values at scoring); no feature "
                         "selection; no resampling",
        "calibration": "none (no post-hoc map, no OOF procedure); native "
                       "logistic probabilities as produced (approved choice)",
        "final_fit": "training rows only; no train+validation refit "
                     "(approved choice)",
        "class_weight": "None throughout (approved choice)",
        "common_sample": SAMPLE_PATH,
        "rows": {"total": len(rows), "train": len(train), "validation": len(valid)},
        "p_fixed_train": {lbl: repr(train_prev[lbl]) for lbl, _thr, _suf in THRESHOLDS},
        "thresholds": {lbl: thr for lbl, thr, _suf in THRESHOLDS},
        "selection": selection_info,
        "risk_bins_file": out_path("risk_bins_frozen.csv"),
        "frozen_test_note": "stage 'frozen-test' loads pipelines + this config "
                            "only; no fitting, selection or recalibration; "
                            "test p_expanding is computed by the independent "
                            "evaluator",
    }
    with open(out_path("model_config.json"), "x", encoding="utf-8") as fh:
        json.dump(config, fh, indent=2, sort_keys=False)

    print("Development stage complete.")
    print("Outputs written to: %s" % RESULTS_DIR)
    print("Grid candidates evaluated: %d | failed fits reported: %d"
          % (len(grid_rows),
             sum(1 for r in grid_rows if r["fit_status"].startswith("FAILED"))))
    print("Convergence warnings reported: %d (candidates with convergence "
          "warnings are excluded from selection)"
          % sum(1 for r in grid_rows if "CONVERGENCE_WARNING" in r["fit_status"]))
    print("NOTE: validation supported selection only; it is NOT an "
          "independent final evaluation. Test-period evaluation is performed "
          "by the independent evaluator after the freeze.")


def run_frozen_test(test_features_path):
    if not test_features_path:
        abort("--test-features is required for --stage frozen-test")
    if not os.path.exists(test_features_path):
        abort("test features file not found: %s" % test_features_path)
    if not os.path.exists(out_path("model_config.json")):
        abort("model_config.json not found; run --stage dev first")
    cfg_path = out_path("model_config.json")
    with open(cfg_path, "r", encoding="utf-8") as fh:
        config = json.load(fh)

    pipes = {}
    for lbl, _thr, suf in THRESHOLDS:
        for cfg_name, _feats in CONFIGS:
            path = out_path("pipeline_%s%s.joblib" % (cfg_name, suf))
            if not os.path.exists(path):
                abort("frozen pipeline not found: %s" % path)
            pipes[(lbl, cfg_name)] = joblib.load(path)
    log_rows("Load frozen pipelines (no fitting, selection or recalibration)",
             len(pipes), len(pipes),
             "9 pipelines loaded from disk (3 configurations x 3 thresholds)")

    all_out = [out_path("predictions_frozen%s.csv" % suf)
               for _lbl, _thr, suf in THRESHOLDS]
    ensure_unique(all_out)

    with open(test_features_path, "r", newline="", encoding="utf-8-sig") as fh:
        reader = csv.reader(fh)
        raw_header = next(reader, None)
        if raw_header is None:
            abort("test features file is empty")
        header = [h.strip() for h in raw_header]
        if "y_true" in header:
            abort("test features file contains y_true; data records were not read")
        if sorted(header) != sorted(REQUIRED_TEST_COLUMNS):
            abort("test features header does not match the required columns")
        # Columns are resolved by NAME (the header is checked before any
        # data record is read): any header order is accepted, but every
        # field is mapped through its column name, so reordered headers
        # cannot be interpreted positionally.
        col_index = {
            name: header.index(name) for name in REQUIRED_TEST_COLUMNS
        }
        data = list(reader)
    log_rows("Test features: exclude header record", len(data) + 1, len(data),
             "documented structure: record 1 header (header checked first; "
             "data records are streamed and never read on a rejected header)")

    prev_fd = None
    prev_od = None
    parsed = []
    for i, rec in enumerate(data, start=2):
        if len(rec) != len(REQUIRED_TEST_COLUMNS):
            abort("test features record %d has %d fields (expected %d)"
                  % (i, len(rec), len(REQUIRED_TEST_COLUMNS)))
        fd = parse_date_strict(rec[col_index["feature_date"]])
        od = parse_date_strict(rec[col_index["outcome_date"]])
        if fd is None:
            abort("test features record %d: feature_date missing/invalid" % i)
        if od is None:
            abort("test features record %d: outcome_date missing/invalid" % i)
        if not fd < od:
            abort("test features record %d: feature_date %s is not before "
                  "outcome_date %s"
                  % (i, rec[col_index["feature_date"]],
                     rec[col_index["outcome_date"]]))
        if od < TEST_OD_START or od > TEST_OD_END:
            abort("test features record %d: outcome_date %s is outside the "
                  "test period 2021-01-01..2025-12-31" % (i, od.isoformat()))
        if prev_fd is not None and fd <= prev_fd:
            abort("test features record %d: feature_date %s breaks strict "
                  "ascending/unique ordering by feature_date"
                  % (i, fd.isoformat()))
        if prev_od is not None and od <= prev_od:
            abort("test features record %d: outcome_date %s breaks strict "
                  "ascending/unique ordering by outcome_date"
                  % (i, od.isoformat()))
        prev_fd = fd
        prev_od = od
        feats = []
        for name in FEATURE_NAMES:
            s = rec[col_index[name]].strip()
            try:
                v = float(s)
            except ValueError:
                abort("test features record %d: %s is not a valid number (%r)"
                      % (i, name, s))
            if not math.isfinite(v):
                abort("test features record %d: %s is missing/invalid/non-finite; "
                      "the frozen pipeline does not impute" % (i, name))
            feats.append(v)
        parsed.append({"feature_date": rec[col_index["feature_date"]].strip(),
                       "outcome_date": rec[col_index["outcome_date"]].strip(),
                       "feats": feats})
    log_rows("Test features: retain all records (no filtering)", len(data),
             len(parsed), "every record verified; anomalies abort")
    if not parsed:
        abort("no test feature records")

    print("Frozen-test stage - Run ID: %s | seed %d (from config: %s)"
          % (RUN_ID, SEED, config.get("seed")))
    print("Frozen pipelines are used for prediction only; the test "
          "p_expanding baseline is computed by the independent evaluator.")
    print()

    X_test = {name: np.array([r["feats"][k] for r in parsed])
              for k, name in enumerate(FEATURE_NAMES)}
    p_fixed_cfg = config["p_fixed_train"]

    for lbl, thr, suf in THRESHOLDS:
        p_fixed = float(p_fixed_cfg[lbl])
        preds = {"p_fixed": np.full(len(parsed), p_fixed)}
        for cfg_name, feats in CONFIGS:
            X = np.column_stack([X_test[f] for f in feats])
            preds["p_" + cfg_name] = predict_probs(
                pipes[(lbl, cfg_name)], X,
                "frozen pipeline %s%s" % (cfg_name, suf))
        out_rows = []
        for k, r in enumerate(parsed):
            out_rows.append({
                "feature_date": r["feature_date"],
                "outcome_date": r["outcome_date"],
                "p_fixed": repr(float(preds["p_fixed"][k])),
                "p_sp500_only": repr(float(preds["p_sp500_only"][k])),
                "p_model1": repr(float(preds["p_model1"][k])),
                "p_model3": repr(float(preds["p_model3"][k])),
            })
        with open(out_path("predictions_frozen%s.csv" % suf), "x",
                  newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=FROZEN_COLUMNS)
            w.writeheader()
            w.writerows(out_rows)
        print("Threshold %s (y <= %.3f): %d frozen predictions -> %s"
              % (lbl, thr, len(out_rows), out_path("predictions_frozen%s.csv" % suf)))

    print()
    print("Frozen-test stage complete. No y_true column was present in the "
          "prediction files; no fitting, selection or recalibration was "
          "performed. Final evaluation belongs to the independent evaluator.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--stage", required=True, choices=["dev", "frozen-test"])
    parser.add_argument("--test-features", default=None,
                        help="path to the researcher-supplied test feature "
                             "matrix (frozen-test stage only)")
    args = parser.parse_args(argv)
    if args.stage == "dev":
        run_dev()
    else:
        run_frozen_test(args.test_features)


if __name__ == "__main__":
    main()
