"""Researcher-side adapter for the unchanged shared evaluator (protocol v3).

No analyst module or trained model is imported. Probabilities, calibration,
selection and alert thresholds are never fitted or changed here.
"""
from __future__ import annotations

import argparse
from bisect import bisect_right
import csv
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import statistics
import sys

ENGINE_SHA = '253cac6975fa9da9fada93e782a717229d4e14b9def1d7f78cae2887ff93380a'
VALIDATOR_SHA = 'b13d98e7079ce8a9c313618360a9776c3c8ec92fc1ff7606e2935f0ee7ce7e32'
MODELS = ('p_sp500_only', 'p_model1', 'p_model3')
PROBABILITIES = ('p_fixed', 'p_expanding', *MODELS)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def save_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def read_rows(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError(f'Invalid CSV header: {path}')
        return list(reader)


def save_rows(path, rows):
    if not rows:
        raise ValueError('Refusing empty diagnostic table')
    with Path(path).open('x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def load_engine(engine_path):
    engine_path = Path(engine_path).resolve()
    if sha(engine_path) != ENGINE_SHA:
        raise ValueError('Shared evaluator differs from the independently reviewed version')
    if sha(engine_path.with_name('validate_predictions.py')) != VALIDATOR_SHA:
        raise ValueError('Shared validator differs from the independently reviewed version')
    spec = importlib.util.spec_from_file_location('agent_b_shared_evaluator', engine_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def threshold_labels(original, threshold):
    def labels(sp, vix):
        rows = original(sp, vix)
        for row in rows:
            row['y_true'] = int(row['ret'] <= threshold)
        return rows
    return labels


def frozen_edges(original, bins, expected_validation_path, evidence):
    def edges(validation_path, eligible):
        if Path(validation_path).resolve() != Path(expected_validation_path).resolve():
            raise ValueError('Unexpected validation prediction file')
        calculated = original(validation_path, eligible)
        for model in MODELS:
            cuts = bins['cutpoints'][model]
            if len(cuts) != 4 or any(not math.isfinite(x) or not 0 <= x <= 1 for x in cuts):
                raise ValueError(f'Invalid frozen cut points for {model}')
            if cuts != sorted(cuts):
                raise ValueError(f'Unsorted frozen cut points for {model}')
            deviation = max(abs(x-y) for x, y in zip(cuts, calculated[model]))
            if deviation > 1e-12:
                raise ValueError(f'Frozen bins differ from validation quantiles: {model}')
            evidence.append({'model': model, 'maximum_recomputed_cutpoint_difference': deviation,
                             'cutpoints_used': cuts, 'tie_rule': 'bisect_right / searchsorted(side=right)'})
            # Exact saved numbers govern membership, including boundaries.
            calculated[model] = list(cuts)
        return calculated
    return edges


def check_assignments(frozen_rows, assignment_rows, bins):
    if len(frozen_rows) != len(assignment_rows):
        raise ValueError('Frozen risk-bin assignments have different coverage')
    checked = 0
    for pred, assigned in zip(frozen_rows, assignment_rows):
        if any(pred[key] != assigned[key] for key in ('feature_date', 'outcome_date')):
            raise ValueError('Risk-bin assignment date mismatch')
        for model in MODELS:
            expected = bisect_right(bins['cutpoints'][model], float(pred[model])) + 1
            if assigned[f'{model}_risk_bin'] != str(expected):
                raise ValueError(f'Frozen risk-bin assignment mismatch: {model}, {pred["outcome_date"]}')
            checked += 1
    return checked


def alert_scores(rows, alerts):
    result = []
    for model in MODELS:
        threshold = float(alerts['models'][model]['threshold'])
        if not math.isfinite(threshold) or not 0 <= threshold <= 1:
            raise ValueError(f'Invalid frozen alert threshold for {model}')
        tp = fp = fn = tn = 0
        for row in rows:
            flag = row[model] >= threshold
            target = row['y_true']
            tp += int(flag and target == 1)
            fp += int(flag and target == 0)
            fn += int(not flag and target == 1)
            tn += int(not flag and target == 0)
        result.append({'model': model, 'alert_threshold_frozen_on_validation': threshold,
                       'classification_rule': 'p >= frozen threshold', 'n': len(rows),
                       'events': tp+fn, 'flagged': tp+fp, 'true_positives': tp,
                       'false_positives': fp, 'false_negatives': fn, 'true_negatives': tn,
                       'precision': tp/(tp+fp) if tp+fp else '',
                       'recall': tp/(tp+fn) if tp+fn else '',
                       'f1': 2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else ''})
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('engine', 'frozen', 'assignments', 'config', 'risk-bins', 'alerts',
                 'validation-predictions', 'sp500', 'vix', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--threshold', required=True, type=float, choices=(-.02, -.015, -.03))
    args = parser.parse_args(argv)
    if args.output.exists():
        raise ValueError('Evaluation destination already exists; never overwrite an evaluation')
    if sha(args.frozen).lower() != args.sha256.lower():
        raise ValueError('Frozen probabilities do not match the pre-evaluation hash')
    protected_paths = (args.engine, args.engine.with_name('validate_predictions.py'), args.frozen,
                       args.assignments, args.config, args.risk_bins, args.alerts,
                       args.validation_predictions, args.sp500, args.vix)
    before = {str(p.resolve()): sha(p) for p in protected_paths}
    config, bins, alerts = map(read_json, (args.config, args.risk_bins, args.alerts))
    if any(float(x['threshold']) != args.threshold for x in (config, bins, alerts)):
        raise ValueError('Target threshold disagrees with frozen configuration')
    frozen = read_rows(args.frozen)
    checked_assignments = check_assignments(frozen, read_rows(args.assignments), bins)
    engine = load_engine(args.engine)
    cutpoint_evidence = []
    engine.independent_labels = threshold_labels(engine.independent_labels, args.threshold)
    engine.validation_edges = frozen_edges(engine.validation_edges, bins, args.validation_predictions,
                                          cutpoint_evidence)
    original_argv = sys.argv
    sys.argv = [str(args.engine), '--run-id', 'agent_b', '--frozen', str(args.frozen),
                '--sha256', args.sha256, '--sp500', str(args.sp500), '--vix', str(args.vix),
                '--output', str(args.output), '--validation-predictions', str(args.validation_predictions)]
    try:
        exit_code = engine.main()
    finally:
        sys.argv = original_argv
    if exit_code != 0:
        raise ValueError(f'Shared evaluator exited with code {exit_code}')

    eligible = engine.independent_labels(engine.read_sp500(args.sp500), engine.read_vix(args.vix))
    prior = [r for r in eligible if r['outcome_date'] < engine.TEST_START]
    test_truth = [r for r in eligible if engine.TEST_START <= r['outcome_date'] <= engine.TEST_END]
    event_count, outcome_count = sum(r['y_true'] for r in prior), len(prior)
    evaluated = read_rows(args.output/'predictions.csv')
    if len(evaluated) != len(frozen):
        raise ValueError('Evaluated and frozen predictions have different coverage')
    rows = []
    if len(test_truth) != len(frozen):
        raise ValueError('Independent common sample differs from frozen coverage')
    for pred, assessed, truth in zip(frozen, evaluated, test_truth):
        if any(pred[key] != assessed[key] for key in ('feature_date', 'outcome_date')):
            raise ValueError('Evaluated date-pair mismatch')
        if int(assessed['y_true']) != truth['y_true']:
            raise ValueError('Reconstructed outcome disagrees with saved evaluated outcome')
        expanding = event_count / outcome_count
        if abs(float(assessed['p_expanding'])-expanding) > 1e-14:
            raise ValueError('Expanding baseline disagrees with chronological reconstruction')
        row = {'feature_date': pred['feature_date'], 'outcome_date': pred['outcome_date'],
               'y_true': truth['y_true'], 'p_expanding': expanding}
        # Use full-precision frozen probabilities for boundary checks and alerts.
        row.update({m: float(pred[m]) for m in ('p_fixed', *MODELS)})
        rows.append(row)
        event_count += truth['y_true']
        outcome_count += 1
    save_rows(args.output/'alert_diagnostics.csv', alert_scores(rows, alerts))
    exploratory = []
    comparisons = [(m, b) for m in MODELS for b in ('p_fixed', 'p_expanding')] + [('p_model3', 'p_sp500_only')]
    for block in (10, 40):
        for model, benchmark in comparisons:
            diffs = [(r[benchmark]-r['y_true'])**2-(r[model]-r['y_true'])**2 for r in rows]
            low, high, valid = engine.block_ci(diffs, seed=20595, block=block, n_draws=2000)
            exploratory.append({'model': model, 'benchmark': benchmark, 'block_length': block,
                                'resamples': valid, 'seed': 20595, 'delta_bs': statistics.mean(diffs),
                                'ci_lower': low, 'ci_upper': high, 'role': 'exploratory; primary block remains 20'})
    save_rows(args.output/'bootstrap_exploratory.csv', exploratory)
    save_json(args.output/'frozen_bins_verification.json', {
        'frozen_assignment_checks_passed': checked_assignments, 'cutpoints': cutpoint_evidence,
        'model_cutpoints': 'exact saved JSON values; never estimated from test',
        'baseline_cutpoints': 'shared evaluator, validation probabilities; expanding updated chronologically'})
    # Verify aggregate model bins against the already frozen per-row assignments.
    risk_rows = read_rows(args.output/'risk_bins.csv')
    for model in MODELS:
        for bin_number in range(1, 6):
            members = [r for r in rows if bisect_right(bins['cutpoints'][model], r[model])+1 == bin_number]
            aggregate = next(r for r in risk_rows if r['model'] == model and r['bin'] == str(bin_number))
            if int(aggregate['n']) != len(members):
                raise ValueError('Aggregate risk-bin membership mismatch')
            if members and (abs(float(aggregate['mean_p'])-statistics.mean(r[model] for r in members)) > 1e-12 or
                            abs(float(aggregate['event_rate'])-statistics.mean(r['y_true'] for r in members)) > 1e-12):
                raise ValueError('Aggregate risk-bin statistics mismatch')
    for key, digest in before.items():
        if sha(key) != digest:
            raise ValueError(f'Protected evaluation input changed: {key}')
    summary = read_json(args.output/'evaluation_manifest.json')
    figures = list((args.output/'figures').glob('calibration_*.png'))
    if len(figures) != 5:
        raise ValueError('Expected five calibration figures; verify matplotlib availability')
    save_json(args.output/'adapter_record.json', {
        'adapter': 'researcher-controlled runtime adapter; shared source files unmodified',
        'completed_utc': datetime.now(timezone.utc).isoformat(), 'threshold': args.threshold,
        'primary_target': args.threshold == -.02, 'sha256_frozen': args.sha256,
        'n_test': summary['n_test'], 'test_events': summary['test_events'],
        'strong_support_under_same_criterion': summary['strong_H1_support'],
        'threshold_role': 'confirmatory primary' if args.threshold == -.02 else 'pre-specified robustness diagnostic',
        'protected_input_hashes_unchanged': before,
        'bootstrap': {'primary_block': 20, 'exploratory_blocks': [10, 40], 'draws': 2000, 'seed': 20595},
        'risk_bin_figures': len(figures), 'frozen_assignment_checks_passed': checked_assignments,
        'alert_thresholds': 'frozen validation thresholds; no test optimisation',
        'precision_note': 'Shared predictions.csv formats floats with 16 significant digits. Original frozen CSVs remain authoritative.'})
    print(f'PASS adapter: threshold={args.threshold}, frozen model-bin assignments={checked_assignments}, figures=5')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, csv.Error) as exc:
        print(f'FAIL adapter: {exc}', file=sys.stderr)
        sys.exit(1)
