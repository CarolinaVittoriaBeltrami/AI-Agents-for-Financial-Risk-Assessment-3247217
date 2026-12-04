"""Shared helpers for the Agent B publication reproduction checks.

These helpers are written for the publication repository and are independent of
the analyst's `src/agent_b/run_common.py`. They re-implement the label
reconstruction, metrics and moving-block bootstrap so that a fresh checkout can
recompute the published numbers from the delivered frozen probabilities and the
researcher's raw market files, without importing any trained model.

Nothing here fits, selects, recalibrates or thresholds a model.
"""

from __future__ import annotations

import csv
import os
import hashlib
import math
import random
import statistics
from datetime import date, datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Frozen protocol constants (plan.md v3.0)
# ---------------------------------------------------------------------------
SEED = 20595
BLOCK = 20
RESAMPLES = 2000
CI = 0.95
EXPLORATORY_BLOCKS = (10, 40)

PRIMARY_THRESHOLD = -0.02
ROBUSTNESS_THRESHOLDS = (-0.015, -0.03)

TEST_START = date(2021, 1, 1)
TEST_END = date(2025, 12, 31)
VALIDATION_START = date(2016, 1, 1)
TRAIN_END = date(2015, 12, 31)

PROB_COLS = ("p_fixed", "p_expanding", "p_sp500_only", "p_model1", "p_model3")
MODELS = ("p_sp500_only", "p_model1", "p_model3")
BASELINES = ("p_fixed", "p_expanding")
COMPARISONS = [(m, b) for m in MODELS for b in BASELINES] + [("p_model3", "p_sp500_only")]

# Case directory name -> (threshold, role)
CASES = {
    "primary": (-0.02, "confirmatory primary"),
    "thr_1p5": (-0.015, "pre-specified robustness diagnostic"),
    "thr_3p0": (-0.03, "pre-specified robustness diagnostic"),
}

# Numerical tolerances used when comparing recomputed values with the
# delivered evaluation outputs. They are reported explicitly in the run log.
TOL_EXACT = 0.0          # labels, dates, row counts, bin membership
TOL_PROB = 1e-15         # probabilities (delivered CSV prints 16 significant digits)
TOL_METRIC = 1e-12       # Brier / AP / AUC / mean probability
TOL_BOOT = 1e-12         # bootstrap CI endpoints and delta_BS
# Re-applying a saved RandomForest + isotonic calibrator is not bit-reproducible:
# predict_proba varies by ~3e-17 between calls (threaded summation order) and the
# isotonic map has local slopes up to ~840, so a last-bit input difference is
# amplified to ~3e-15 in the probability. 1e-12 is used and the measured maximum
# deviation is reported, never described as file identity.
TOL_MODEL_APPLY = 1e-12


# ---------------------------------------------------------------------------
# Repository layout
# ---------------------------------------------------------------------------
def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def delivery_dir() -> Path:
    """Location of Agent B's historical delivery layout.

    Curated-layout adaptation (2026-12-05): the historical path was
    repo_root()/delivery (the Agent B snapshot layout). In the curated
    repository the delivery tree is not packaged; set VIX_AGENT_B_DELIVERY to
    a reconstructed delivery directory (see
    code/verification/materialize_historical_layout.py agent-b-delivery,
    which rebuilds it from this repository's Git history into a fresh local_checks/ directory).
    Statistical and checking logic are unchanged; this file is not
    byte-identical to its historical source."""
    override = os.environ.get("VIX_AGENT_B_DELIVERY")
    if override:
        return Path(override)
    return repo_root() / "delivery"

def raw_sp500() -> Path:
    return delivery_dir() / "researcher_raw" / "sp500.xls"


def raw_vix() -> Path:
    return delivery_dir() / "researcher_raw" / "VIX_History.csv"


def evaluation_dir(case: str) -> Path:
    return delivery_dir() / "evaluation" / case


def frozen_predictions(case: str) -> Path:
    return delivery_dir() / "frozen" / "frozen_predictions" / case / "predictions_frozen.csv"


def frozen_bundle() -> Path:
    return delivery_dir() / "frozen" / "bundle"


def test_features() -> Path:
    return delivery_dir() / "frozen" / "controlled_test_inputs" / "test_features.csv"


def default_output_dir() -> Path:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return repo_root() / "verification_output" / stamp


# ---------------------------------------------------------------------------
# IO helpers
# ---------------------------------------------------------------------------
def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_rows(path: Path) -> list[dict]:
    with Path(path).open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError(f"invalid CSV header: {path}")
        return list(reader)


def save_rows(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"refusing to write an empty table: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def fmt(x):
    if isinstance(x, float):
        return format(x, ".17g")
    return str(x)


# ---------------------------------------------------------------------------
# Independent label reconstruction from the researcher's raw market files
# ---------------------------------------------------------------------------
def _iso_date(text: str, what: str) -> date:
    try:
        return datetime.strptime(text.strip(), "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError(f"unparseable {what}: {text!r}") from exc


def read_sp500(path: Path) -> list[tuple[date, float]]:
    """Read the S&P 500 text-CSV (behind an .xls extension), skipping metadata."""
    out: list[tuple[date, float]] = []
    with Path(path).open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        if "Close" not in header or header[0] not in ("Price", "Date"):
            raise ValueError(f"unrecognised S&P 500 header in {path}: {header}")
        close_idx = header.index("Close")
        for row in reader:
            if not row or row[0] in ("Ticker", "Date"):
                continue
            d = _iso_date(row[0], "S&P date")
            p = float(row[close_idx])
            if not math.isfinite(p) or p <= 0:
                raise ValueError(f"invalid S&P close on {d}")
            out.append((d, p))
    if len({d for d, _ in out}) != len(out):
        raise ValueError("duplicate S&P 500 dates")
    return sorted(out)


def read_vix(path: Path) -> list[tuple[date, float]]:
    out: list[tuple[date, float]] = []
    with Path(path).open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames or not {"DATE", "CLOSE"} <= set(reader.fieldnames):
            raise ValueError(f"unrecognised VIX header in {path}")
        for row in reader:
            d = datetime.strptime(row["DATE"].strip(), "%m/%d/%Y").date()
            v = float(row["CLOSE"])
            if not math.isfinite(v) or v <= 0:
                raise ValueError(f"invalid VIX close on {d}")
            out.append((d, v))
    if len({d for d, _ in out}) != len(out):
        raise ValueError("duplicate VIX dates")
    return sorted(out)


def independent_labels(
    sp: list[tuple[date, float]],
    vix: list[tuple[date, float]],
    threshold: float,
):
    """Rebuild the common sample and the target without using analyst code.

    The common sample requires, at feature date t:
      * 21 consecutive observed S&P 500 closes (20 returns for realized vol),
      * 20 consecutive observed VIX closes (for the 20-session VIX average),
      * a same-date VIX close,
      * an observable next S&P 500 session whose outcome date is in 2000..2025.
    """
    vd = [d for d, _ in vix]
    vv = [x for _, x in vix]
    vpos = {d: i for i, d in enumerate(vd)}
    rows = []
    for i in range(20, len(sp) - 1):
        t, p = sp[i]
        future, p_next = sp[i + 1]
        if future > TEST_END or future.year < 2000:
            continue
        j = vpos.get(t)
        if j is None or j < 19:
            continue
        if not all(math.isfinite(v) and v > 0 for v in vv[j - 19:j + 1]):
            continue
        if not all(math.isfinite(x) and x > 0 for _, x in sp[i - 20:i + 1]):
            continue
        ret = p_next / p - 1.0
        rows.append(
            {
                "feature_date": t,
                "outcome_date": future,
                "ret": ret,
                "y_true": int(ret <= threshold),
            }
        )
    return rows


def split(rows: list[dict]):
    train = [r for r in rows if r["outcome_date"] <= TRAIN_END]
    validation = [r for r in rows if VALIDATION_START <= r["outcome_date"] <= date(2020, 12, 31)]
    test = [r for r in rows if TEST_START <= r["outcome_date"] <= TEST_END]
    return train, validation, test


# ---------------------------------------------------------------------------
# Metrics (identical definitions to the independent evaluator)
# ---------------------------------------------------------------------------
def brier(ps, ys) -> float:
    return sum((p - y) ** 2 for p, y in zip(ps, ys)) / len(ys)


def average_precision(ps, ys) -> float:
    positives = sum(ys)
    if not positives:
        return float("nan")
    order = sorted(range(len(ps)), key=lambda i: ps[i], reverse=True)
    tp = 0
    ap = 0.0
    i = 0
    while i < len(order):
        score = ps[order[i]]
        k = i
        added = 0
        while k < len(order) and ps[order[k]] == score:
            added += ys[order[k]]
            k += 1
        tp += added
        if added:
            ap += (added / positives) * (tp / k)
        i = k
    return ap


def roc_auc(ps, ys) -> float:
    npos = sum(ys)
    nneg = len(ys) - npos
    if not npos or not nneg:
        return float("nan")
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    ranksum = 0.0
    i = 0
    while i < len(order):
        k = i + 1
        while k < len(order) and ps[order[k]] == ps[order[i]]:
            k += 1
        avg_rank = ((i + 1) + k) / 2
        ranksum += sum(ys[order[j]] * avg_rank for j in range(i, k))
        i = k
    return (ranksum - npos * (npos + 1) / 2) / (npos * nneg)


def block_ci(diffs, seed=SEED, block=BLOCK, n_draws=RESAMPLES):
    """Percentile moving-block bootstrap exactly as the independent evaluator."""
    n = len(diffs)
    if n < block:
        raise ValueError("too few observations for the prescribed 20-session blocks")
    rng = random.Random(seed)
    starts = n - block + 1
    values = []
    for _ in range(n_draws):
        sample: list[float] = []
        while len(sample) < n:
            start = rng.randrange(starts)
            sample.extend(diffs[start:start + block])
        values.append(sum(sample[:n]) / n)
    values.sort()

    def quantile(q):
        x = q * (len(values) - 1)
        lo = int(x)
        hi = min(lo + 1, len(values) - 1)
        return values[lo] * (1 - (x - lo)) + values[hi] * (x - lo)

    return quantile(0.025), quantile(0.975), len(values)


def quantile_edges(values, qs=(0.2, 0.4, 0.6, 0.8)):
    vals = sorted(values)

    def q(x):
        index = (len(vals) - 1) * x
        i = int(index)
        j = min(i + 1, len(vals) - 1)
        return vals[i] * (1 - (index - i)) + vals[j] * (index - i)

    return [q(v) for v in qs]


# ---------------------------------------------------------------------------
# Comparison reporting
# ---------------------------------------------------------------------------
class Deviations:
    """Collects numeric comparisons and their maximum absolute deviation."""

    def __init__(self):
        self.checks = 0
        self.max_abs = 0.0
        self.failures: list[str] = []
        self.rows: list[dict] = []

    def numeric(self, label: str, got: float, want: float, tol: float):
        self.checks += 1
        dev = abs(float(got) - float(want))
        if math.isnan(dev):
            dev = float("inf")
        if dev > self.max_abs:
            self.max_abs = dev
        if dev > tol:
            self.failures.append(f"{label}: got {got!r} want {want!r} |dev|={dev:.3e} > {tol:.1e}")

    def exact(self, label: str, got, want):
        self.checks += 1
        if got != want:
            self.failures.append(f"{label}: got {got!r} want {want!r}")

    def summary(self, name: str, tol: float) -> dict:
        return {
            "check_group": name,
            "comparisons": self.checks,
            "max_abs_deviation": self.max_abs,
            "tolerance": tol,
            "passed": not self.failures,
            "first_failures": " ; ".join(self.failures[:5]),
        }
