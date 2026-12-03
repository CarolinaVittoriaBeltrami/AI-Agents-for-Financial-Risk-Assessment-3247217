"""Compare C's b05 transcription table against original saved CSV sources."""
import csv
import argparse
import io
import json
import zipfile
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--results-zip', type=Path, required=True)
parser.add_argument('--audit-zip', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
if args.output.exists():
    parser.error('Output already exists; choose a fresh path.')
BASES = {
    'workflow': 'results/workflow_independent_evaluation',
    'agent_a': 'results/verification/agent_a_evaluation_20261117_182907',
    'agent_b': 'results/verification/agent_b_evaluation_20261119_194851_241',
}
TABLE = 'audit/S1_supplement_20261127_124513/outputs/b05_saved_comparisons_table.csv'
numeric_fields = {
    'bs_model_saved': 'bs_model',
    'bs_benchmark_saved': 'bs_benchmark',
    'delta_bs': 'delta_bs',
    'bss': 'brier_skill_score',
    'ci_lower': 'ci_lower',
    'ci_upper': 'ci_upper',
}
metadata_fields = {
    'bootstrap_valid': 'bootstrap_valid', 'block': 'bootstrap_block_length',
    'seed': 'bootstrap_seed', 'test_events': 'test_events', 'n_test': 'n_test',
}
conflicts, numeric_differences, source_members = [], [], set()
with zipfile.ZipFile(args.results_zip) as saved, zipfile.ZipFile(args.audit_zip) as audit:
    def read(archive, member):
        return list(csv.DictReader(io.StringIO(archive.read(member).decode('utf-8-sig'))))

    table = read(audit, TABLE)
    for row in table:
        run = row['run']
        threshold = {'-2%': 'primary', '-1.5%': 'thr_1p5' if run == 'agent_b' else 'robustness_m15', '-3%': 'thr_3p0' if run == 'agent_b' else 'robustness_m30'}[row['threshold']]
        prefix = f'{BASES[run]}/{threshold}'
        confirm_path = f'{prefix}/confirmatory_tests.csv'
        metrics_path = f'{prefix}/metrics.csv'
        source_members.update([confirm_path, metrics_path])
        matches = [r for r in read(saved, confirm_path) if (r['model'], r['benchmark']) == (row['model'], row['benchmark'])]
        metric_matches = [r for r in read(saved, metrics_path) if r['model'] == row['model']]
        if len(matches) != 1 or len(metric_matches) != 1:
            raise ValueError(f'Non-unique key: {row}')
        original, metric = matches[0], metric_matches[0]
        for field, original_field in numeric_fields.items():
            error = abs(float(row[field]) - float(original[original_field]))
            numeric_differences.append(error)
            if error != 0:
                conflicts.append(dict(run=run, threshold=threshold, model=row['model'], benchmark=row['benchmark'], field=field, error=error))
        error = abs(float(row['bs_model_metrics_csv']) - float(metric['brier_score']))
        numeric_differences.append(error)
        if error != 0:
            conflicts.append(dict(run=run, threshold=threshold, model=row['model'], benchmark=row['benchmark'], field='bs_model_metrics_csv', error=error))
        for field, original_field in metadata_fields.items():
            if int(row[field]) != int(original[original_field]):
                conflicts.append(dict(run=run, threshold=threshold, field=field))
        if row['passed_saved'].lower() != original['passed'].lower():
            conflicts.append(dict(run=run, threshold=threshold, field='passed_saved'))

result = {
    'scope': 'Direct comparison with existing saved confirmatory_tests.csv and metrics.csv; no bootstrap rerun.',
    'audit_table': TABLE,
    'rows_checked': len(table),
    'numerical_fields_per_row': 7,
    'numerical_values_checked': len(numeric_differences),
    'maximum_absolute_difference': max(numeric_differences),
    'pass_flags_checked': len(table),
    'metadata_integer_values_checked': len(table) * len(metadata_fields),
    'original_source_members': sorted(source_members),
    'conflicts': conflicts,
}
args.output.parent.mkdir(parents=True, exist_ok=True)
with args.output.open('x', encoding='utf-8') as output:
    output.write(json.dumps(result, indent=2) + '\n')
print(json.dumps({k: v for k, v in result.items() if k != 'original_source_members'}, indent=2))
raise SystemExit(1 if conflicts else 0)
