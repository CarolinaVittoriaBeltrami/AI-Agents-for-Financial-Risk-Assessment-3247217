#!/usr/bin/env python3
"""Independent, post-freeze evaluator for the VIX/S&P 500 project (plan.md v3.0).

Run ONLY in a separate verification workspace, never in the analyst workspace.
Standard-library only for metrics/bootstrap; matplotlib is optional for plots.
It reconstructs outcomes and the common eligible sample independently from the
original read-only market files, then checks frozen analyst probabilities.
It never trains or selects a predictive model.

Example (from project root):
uv run python src/verification/evaluate.py --run-id agent_a \
  --frozen results/agent_a/predictions_frozen.csv \
  --sha256 <HASH_FROM_PRE_EVALUATION_MANIFEST> \
  --sp500 data/raw/sp500.xls --vix data/raw/VIX_History.csv \
  --output results/agent_a --validation-predictions results/agent_a/validation_predictions.csv

Preconditions: analyst predictions and SHA-256 were frozen before the evaluator
was given test outcomes. SHA-256 detects later changes, NOT prior leakage.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import statistics
import sys
from bisect import bisect_right
from datetime import date
from pathlib import Path

# The input contract and date checks are defined by the independent validator.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_predictions as validator

SEED = 20595
BLOCK = 20
RESAMPLES = 2000
PROB_COLS = ('p_fixed', 'p_expanding', 'p_sp500_only', 'p_model1', 'p_model3')
MODELS = ('p_sp500_only', 'p_model1', 'p_model3')
BASELINES = ('p_fixed', 'p_expanding')
TEST_START = date(2021, 1, 1)
TEST_END = date(2025, 12, 31)


def read_sp500(path: Path) -> list[tuple[date, float]]:
    out = []
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        hdr = next(reader)
        if 'Close' not in hdr or hdr[0] not in ('Price', 'Date'):
            raise ValueError('Unrecognized S&P 500 text-CSV header')
        ci = hdr.index('Close')
        for row in reader:
            if not row or row[0] in ('Ticker', 'Date'):
                continue
            d = validator.iso_date(row[0], 'S&P date')
            p = float(row[ci])
            if not math.isfinite(p) or p <= 0:
                raise ValueError(f'Invalid S&P close on {d}')
            out.append((d, p))
    if len({d for d, _ in out}) != len(out):
        raise ValueError('Duplicate S&P dates')
    return sorted(out)


def read_vix(path: Path) -> list[tuple[date, float]]:
    out = []
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not {'DATE', 'CLOSE'} <= set(reader.fieldnames):
            raise ValueError('Unrecognized VIX CSV header')
        for row in reader:
            d = date.strptime(row['DATE'], '%m/%d/%Y') if hasattr(date, 'strptime') else __import__('datetime').datetime.strptime(row['DATE'], '%m/%d/%Y').date()
            v = float(row['CLOSE'])
            if not math.isfinite(v) or v <= 0:
                raise ValueError(f'Invalid VIX close on {d}')
            out.append((d, v))
    if len({d for d, _ in out}) != len(out):
        raise ValueError('Duplicate VIX dates')
    return sorted(out)


def independent_labels(sp: list[tuple[date, float]], vix: list[tuple[date, float]]):
    """Common sample requires 20 S&P returns, 20 VIX closes by feature date."""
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
        # Valid VIX change, 20-session VIX MA and 20 S&P close-to-close returns.
        if not all(math.isfinite(v) and v > 0 for v in vv[j - 19:j + 1]):
            continue
        price_window = [p0 for _, p0 in sp[i - 20:i + 1]]
        if not all(math.isfinite(x) and x > 0 for x in price_window):
            continue
        ret = p_next / p - 1
        rows.append({'feature_date': t, 'outcome_date': future, 'y_true': int(ret <= -0.02), 'ret': ret})
    return rows


def fmt(x):
    return format(x, '.16g') if isinstance(x, float) else str(x)


def save_csv(path: Path, fields: list[str], rows: list[dict]):
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        for row in rows:
            w.writerow({k: fmt(row.get(k, '')) for k in fields})


def brier(ps, ys):
    return sum((p-y)**2 for p,y in zip(ps,ys)) / len(ys)


def average_precision(ps, ys):
    positives = sum(ys)
    if not positives:
        return float('nan')
    order = sorted(range(len(ps)), key=lambda i: ps[i], reverse=True)
    # Group equal scores so tied observations are treated as one threshold.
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


def roc_auc(ps, ys):
    npos = sum(ys)
    nneg = len(ys) - npos
    if not npos or not nneg:
        return float('nan')
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    ranksum = 0.
    i = 0
    while i < len(order):
        k = i + 1
        while k < len(order) and ps[order[k]] == ps[order[i]]:
            k += 1
        avg_rank = ((i+1) + k) / 2
        ranksum += sum(ys[order[j]] * avg_rank for j in range(i,k))
        i = k
    return (ranksum - npos*(npos+1)/2) / (npos*nneg)


def block_ci(diffs, seed=SEED, block=BLOCK, n_draws=RESAMPLES):
    n = len(diffs)
    if n < block:
        raise ValueError('Too few observations for prescribed 20-session blocks')
    rng = random.Random(seed)
    starts = n - block + 1
    values = []
    for _ in range(n_draws):
        sample = []
        while len(sample) < n:
            start = rng.randrange(starts)
            sample.extend(diffs[start:start + block])
        values.append(sum(sample[:n]) / n)
    values.sort()
    # Fixed percentile method using linear interpolation of sorted draws.
    def quantile(q):
        x = q * (len(values) - 1)
        lo = int(x)
        hi = min(lo + 1, len(values) - 1)
        return values[lo] * (1 - (x - lo)) + values[hi] * (x - lo)
    return quantile(.025), quantile(.975), len(values)


def validation_edges(path: Path | None, eligible: list[dict]):
    if path is None:
        return None
    headers, rows = validator.read_csv(path)
    needed = set(MODELS + ('p_fixed',)) | {'outcome_date'}
    if not needed <= set(headers):
        raise ValueError('Validation predictions missing required columns')
    if not rows:
        raise ValueError('Empty validation prediction file')
    val_dates = [r['outcome_date'] for r in eligible if date(2016,1,1) <= r['outcome_date'] < TEST_START]
    got_dates = [validator.iso_date(row['outcome_date'],'validation outcome_date') for row in rows]
    if got_dates != val_dates:
        raise ValueError('Validation predictions must cover all eligible validation outcomes chronologically')
    prior = [r for r in eligible if r['outcome_date'] < date(2016,1,1)]
    event_count = sum(r['y_true'] for r in prior)
    outcome_count = len(prior)
    for row, truth in zip(rows, (r for r in eligible if date(2016,1,1) <= r['outcome_date'] < TEST_START)):
        row['p_expanding'] = str(event_count / outcome_count)
        event_count += truth['y_true']
        outcome_count += 1
    edges = {}
    for m in MODELS + BASELINES:
        vals = sorted(float(row[m]) for row in rows)
        if any(not math.isfinite(v) or not 0 <= v <= 1 for v in vals):
            raise ValueError(f'Invalid validation probability {m}')
        def q(x):
            index = (len(vals) - 1) * x
            i = int(index)
            j = min(i+1, len(vals)-1)
            return vals[i]*(1-(index-i))+vals[j]*(index-i)
        edges[m] = [q(v) for v in (.2, .4, .6, .8)]
    return edges


def main():
    pa = argparse.ArgumentParser(description=__doc__)
    pa.add_argument('--run-id', required=True, choices=('workflow','agent_a','agent_b'))
    pa.add_argument('--frozen', type=Path, required=True)
    pa.add_argument('--sha256', required=True, help='Independent hash recorded BEFORE outcomes were revealed')
    pa.add_argument('--sp500', type=Path, required=True)
    pa.add_argument('--vix', type=Path, required=True)
    pa.add_argument('--output', type=Path, required=True)
    pa.add_argument('--validation-predictions', type=Path, help='Pre-test predictions on 2016-2020 needed for frozen risk bins')
    a = pa.parse_args()
    if a.output.resolve() == a.frozen.resolve():
        raise ValueError('Output directory cannot be the frozen prediction file')
    digest = hashlib.sha256(a.frozen.read_bytes()).hexdigest()
    if digest.lower() != a.sha256.lower():
        raise ValueError(f'SHA-256 mismatch: observed {digest}; expected {a.sha256}')
    headers, raw = validator.read_csv(a.frozen)
    if 'y_true' in headers:
        raise ValueError('Frozen file must not include y_true')
    # p_expanding can be calculated exclusively by evaluator; frozen need not provide it.
    required = {'feature_date','outcome_date','p_fixed','p_sp500_only','p_model1','p_model3'}
    if not required <= set(headers):
        raise ValueError(f'Frozen predictions missing columns: {sorted(required-set(headers))}')
    sp = read_sp500(a.sp500)
    vix = read_vix(a.vix)
    all_eligible = independent_labels(sp, vix)
    train = [r for r in all_eligible if r['outcome_date'] < date(2016,1,1)]
    test = [r for r in all_eligible if TEST_START <= r['outcome_date'] <= TEST_END]
    if not train or not test:
        raise ValueError('No eligible training/test rows')
    fixed = sum(r['y_true'] for r in train) / len(train)
    errors = validator.validate(a.frozen, 'frozen', validator.market_calendar(a.sp500), {r['outcome_date'] for r in test})
    if errors:
        raise ValueError('Frozen CSV failed validator: ' + '; '.join(errors[:5]))
    frozen = {validator.iso_date(r['outcome_date'],'outcome_date'): r for r in raw}
    # Update expanding-frequency baseline only after each outcome becomes known.
    prior = [r for r in all_eligible if r['outcome_date'] < TEST_START]
    event_count = sum(r['y_true'] for r in prior)
    outcome_count = len(prior)
    rows = []
    for r in test:
        d = r['outcome_date']
        src = frozen[d]
        item = {'feature_date': r['feature_date'].isoformat(), 'outcome_date': d.isoformat(), 'y_true': r['y_true']}
        for col in ('p_fixed','p_sp500_only','p_model1','p_model3'):
            item[col] = float(src[col])
        if abs(item['p_fixed']-fixed) > 1e-10:
            raise ValueError(f'Incorrect fixed training-frequency prediction on {d}: {item["p_fixed"]}; expected {fixed}')
        item['p_expanding'] = event_count / outcome_count
        if 'p_expanding' in headers and src['p_expanding'] not in ('', None):
            if abs(float(src['p_expanding']) - item['p_expanding']) > 1e-10:
                raise ValueError(f'Incorrect expanding baseline prediction on {d}')
        rows.append(item)
        event_count += r['y_true']
        outcome_count += 1
    outdir = a.output
    outdir.mkdir(parents=True, exist_ok=True)
    fields = ['feature_date','outcome_date','y_true','p_fixed','p_expanding','p_sp500_only','p_model1','p_model3']
    evaluated = outdir / 'predictions.csv'
    save_csv(evaluated, fields, rows)
    err = validator.validate(evaluated, 'evaluated', validator.market_calendar(a.sp500), {r['outcome_date'] for r in test})
    if err:
        raise ValueError('Evaluated predictions failed validator: ' + '; '.join(err[:5]))
    ys = [r['y_true'] for r in rows]
    metrics = []
    for m in PROB_COLS:
        ps = [r[m] for r in rows]
        metrics.append({'model': m, 'n_test':len(ys), 'test_events':sum(ys),
                        'event_prevalence':sum(ys)/len(ys), 'brier_score':brier(ps,ys),
                        'average_precision':average_precision(ps,ys),
                        'roc_auc':roc_auc(ps,ys), 'mean_predicted_probability':statistics.mean(ps)})
    save_csv(outdir/'metrics.csv', list(metrics[0]), metrics)
    comparisons = [(m,b) for m in MODELS for b in BASELINES] + [('p_model3','p_sp500_only')]
    confirm = []
    for m,b in comparisons:
        lm = [(r[m]-r['y_true'])**2 for r in rows]
        lb = [(r[b]-r['y_true'])**2 for r in rows]
        diff = [x-y for x,y in zip(lb,lm)]
        lower,upper,nvalid = block_ci(diff)
        bm, bb = statistics.mean(lm), statistics.mean(lb)
        confirm.append({'model':m, 'benchmark':b, 'n_test':len(ys), 'test_events':sum(ys),
                        'bs_model':bm, 'bs_benchmark':bb, 'delta_bs':bb-bm,
                        'brier_skill_score':1-bm/bb if bb else float('nan'),
                        'ci_lower':lower, 'ci_upper':upper, 'bootstrap_valid':nvalid,
                        'bootstrap_block_length':BLOCK, 'bootstrap_seed':SEED,
                        'passed':(bb-bm)>0 and lower>0})
    save_csv(outdir/'confirmatory_tests.csv',list(confirm[0]),confirm)
    edges = validation_edges(a.validation_predictions, all_eligible)
    riskrows = []
    if edges is not None:
        for model in PROB_COLS:
            cut = edges[model]
            buckets = [[] for _ in range(5)]
            for row in rows:
                idx = bisect_right(cut, row[model])  # right-on-ties; document in report
                buckets[idx].append(row)
            for i, bucket in enumerate(buckets):
                riskrows.append({'model':model,'bin':i+1, 'n':len(bucket),
                                 'mean_p':statistics.mean(r[model] for r in bucket) if bucket else '',
                                 'event_rate':statistics.mean(r['y_true'] for r in bucket) if bucket else '',
                                 'validation_bin_edges':json.dumps(cut)})
        save_csv(outdir/'risk_bins.csv',list(riskrows[0]),riskrows)
        try:
            import matplotlib
            matplotlib.use('Agg')
            import matplotlib.pyplot as plt
            figdir = outdir/'figures'
            figdir.mkdir(exist_ok=True)
            for model in PROB_COLS:
                rr = [r for r in riskrows if r['model']==model and r['n']]
                fig, ax = plt.subplots()
                ax.plot([0,1],[0,1],linestyle='--',label='Perfect calibration')
                ax.scatter([r['mean_p'] for r in rr],[r['event_rate'] for r in rr],label='Test risk bins')
                ax.set(xlabel='Mean predicted probability',ylabel='Observed event rate', title=f'{model} calibration')
                ax.legend()
                fig.savefig(figdir/f'calibration_{model}.png',dpi=160,bbox_inches='tight')
                plt.close(fig)
        except ImportError:
            print('WARNING: matplotlib unavailable; calibration figures not generated')
    else:
        print('WARNING: --validation-predictions not supplied; pre-specified risk bins and plots NOT produced.')
        print('WARNING: Evaluation is INCOMPLETE under plan.md v3.0 until validation predictions are supplied.')
    summary = {'run_id':a.run_id,'sha256_frozen':digest,'n_train':len(train),
               'n_test':len(test),'test_events':sum(ys),'fixed_baseline':fixed,
               'method':'paired overlapping moving-block bootstrap','block_length':BLOCK,
               'resamples':RESAMPLES,'seed':SEED,'risk_bins_complete':edges is not None,
               'test_access_limitation':'Hash alone cannot prove analyst was denied test outcomes.',
               'strong_H1_support': all(next(r for r in confirm if r['model']=='p_model3' and r['benchmark']==b)['passed'] for b in ('p_fixed','p_expanding','p_sp500_only'))}
    (outdir/'evaluation_manifest.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print('PASS: validated prediction dates, baseline values and frozen SHA-256')
    print(f'Run {a.run_id}: test n={len(test)}, events={sum(ys)}, confirmed H1={summary["strong_H1_support"]}')
    print(f'Outputs: {evaluated}, metrics.csv, confirmatory_tests.csv, evaluation_manifest.json')
    return 0 if edges is not None else 2


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, csv.Error, KeyError, ZeroDivisionError) as exc:
        print(f'FAIL: {exc}', file=sys.stderr)
        sys.exit(1)
