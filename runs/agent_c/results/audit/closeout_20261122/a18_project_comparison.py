"""Project saved audit results into the closeout CSV; no model or bootstrap rerun."""
from pathlib import Path
import argparse
import csv
import json

FIELDS = ['run', 'threshold', 'bs_model1', 'bs_model3', 'bs_sp500_only',
          'delta_incremental', 'ci_lower', 'ci_upper', 'passed_fixed',
          'passed_expanding', 'passed_incremental', 'source']

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path(__file__).parent / 'project_comparison.csv')
    args = parser.parse_args()
    source = Path(__file__).parent.parent / 'C_authorized_20261122_172107/outputs/a06_summary.json'
    records = json.loads(source.read_text(encoding='utf-8'))
    with args.output.open('x', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        for record in records:
            metrics = record['metrics_recomputed']
            comparisons = record['bootstrap_recomputed']
            incremental = comparisons['p_model3_vs_p_sp500_only']
            writer.writerow(dict(
                run=record['run'], threshold=record['thr'],
                bs_model1=metrics['p_model1']['brier'],
                bs_model3=metrics['p_model3']['brier'],
                bs_sp500_only=metrics['p_sp500_only']['brier'],
                delta_incremental=incremental['delta_bs'],
                ci_lower=incremental['ci_lower'], ci_upper=incremental['ci_upper'],
                passed_fixed=comparisons['p_model3_vs_p_fixed']['my_passed'],
                passed_expanding=comparisons['p_model3_vs_p_expanding']['my_passed'],
                passed_incremental=incremental['my_passed'],
                source='../C_authorized_20261122_172107/outputs/a06_summary.json',
            ))
    print(f'Projected {len(records)} saved datasets to {args.output}. No analyses rerun.')

if __name__ == '__main__':
    main()
