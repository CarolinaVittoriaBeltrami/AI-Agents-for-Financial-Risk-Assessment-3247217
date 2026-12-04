"""Calibration helpers shared by development and frozen prediction.

Only scikit-learn estimators are stored in the saved artefacts (or None for the
identity option), so a pickled pipeline contains no run-specific classes and
can be loaded by any later stage or environment that imports scikit-learn.
"""

from __future__ import annotations

import numpy as np
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression

METHODS = ("none", "sigmoid", "isotonic")


def logit(p) -> np.ndarray:
    p = np.clip(np.asarray(p, dtype=float), 1e-12, 1 - 1e-12)
    return np.log(p / (1 - p)).reshape(-1, 1)


def fit_calibrator(method: str, p_oof, y_oof):
    """Fit a calibration map on out-of-fold predictions. Returns (method, model)."""
    p_oof = np.asarray(p_oof, dtype=float)
    y_oof = np.asarray(y_oof, dtype=int)
    if method == "none":
        return "none", None
    if method not in METHODS:
        raise ValueError(f"unknown calibration method: {method}")
    if len(np.unique(y_oof)) < 2 or len(np.unique(p_oof)) < 2:
        print(f"[warn] calibration '{method}' not identifiable on this sample; using 'none'")
        return "none", None
    if method == "sigmoid":
        model = LogisticRegression(C=1e6, solver="lbfgs", max_iter=1000)
        model.fit(logit(p_oof), y_oof)
        return "sigmoid", model
    model = IsotonicRegression(out_of_bounds="clip", y_min=0.0, y_max=1.0)
    model.fit(p_oof, y_oof)
    return "isotonic", model


def apply_calibrator(method: str, model, p) -> np.ndarray:
    p = np.asarray(p, dtype=float)
    if method == "none" or model is None:
        return p
    if method == "sigmoid":
        return model.predict_proba(logit(p))[:, 1]
    if method == "isotonic":
        return np.clip(model.predict(p), 0.0, 1.0)
    raise ValueError(f"unknown calibration method: {method}")
