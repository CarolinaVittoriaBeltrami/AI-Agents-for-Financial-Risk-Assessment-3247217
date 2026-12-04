"""Alert-threshold selection with tie-safe group evaluation.

The pre-declared rule (plan.md s.6, decisions.md D-010) is:

    maximise validation F1; tie-break by higher recall; then by higher
    threshold.

A classification at a candidate probability threshold is ``p >= threshold``.
Because tree ensembles and isotonic maps produce many tied predicted
probabilities, candidate thresholds must be evaluated on *groups* of equal
probabilities: every observation tied at the candidate value is inside the
flagged set. Evaluating an arbitrary prefix of a tied block (for example by
cumulating over a sorted array) overstates precision and F1 and can select a
threshold that does not correspond to the classification it reports.

This module implements the grouped evaluation. It fits and selects nothing;
it is a pure function of already-saved predictions and labels.
"""

from __future__ import annotations

import numpy as np


def classify(p, threshold: float) -> np.ndarray:
    """The actual decision rule: flag every observation with p >= threshold."""
    return np.asarray(p, dtype=float) >= float(threshold)


def confusion(p, y, threshold: float) -> dict:
    pred = classify(p, threshold)
    y = np.asarray(y, dtype=int)
    tp = int(np.sum(pred & (y == 1)))
    fp = int(np.sum(pred & (y == 0)))
    fn = int(np.sum((~pred) & (y == 1)))
    tn = int(np.sum((~pred) & (y == 0)))
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "flagged": int(pred.sum()),
    }


def candidate_thresholds(p) -> list[float]:
    """Unique predicted probabilities, descending.

    Only these values can change the flagged set, so only these are evaluated.
    """
    return sorted({float(v) for v in np.asarray(p, dtype=float)}, reverse=True)


def select_alert_threshold(p, y) -> dict:
    """Select the threshold by the declared rule, evaluated per tie group."""
    p = np.asarray(p, dtype=float)
    y = np.asarray(y, dtype=int)
    if p.size == 0:
        raise ValueError("empty prediction vector")
    if p.size != y.size:
        raise ValueError("predictions and labels differ in length")
    if not np.all(np.isfinite(p)):
        raise ValueError("non-finite predictions")

    scored = []
    for thr in candidate_thresholds(p):
        c = confusion(p, y, thr)
        scored.append((thr, c))

    # highest F1, then highest recall, then highest threshold
    scored.sort(key=lambda t: (t[1]["f1"], t[1]["recall"], t[0]))
    thr, best = scored[-1]

    # Cross-check: re-derive from a clean classification call.
    check = confusion(p, y, thr)
    if (check["tp"], check["fp"], check["fn"]) != (best["tp"], best["fp"], best["fn"]):
        raise RuntimeError("internal inconsistency in threshold evaluation")

    return {
        "threshold": float(thr),
        "selection_rule": "max validation F1, tie-break higher recall, then higher threshold",
        "evaluation": "grouped on unique predicted probabilities; flagged set is p >= threshold",
        "n_observations": int(p.size),
        "n_events": int(y.sum()),
        "n_candidate_thresholds": len(scored),
        "validation_precision": round(best["precision"], 6),
        "validation_recall": round(best["recall"], 6),
        "validation_f1": round(best["f1"], 6),
        "validation_flagged": best["flagged"],
        "validation_true_positives": best["tp"],
        "validation_false_positives": best["fp"],
        "validation_false_negatives": best["fn"],
        "f1_exact_fraction": f"{2 * best['tp']}/{(2 * best['tp']) + best['fp'] + best['fn']}"
        if (2 * best["tp"] + best["fp"] + best["fn"]) else "0/1",
    }
