"""Plot pre-specified Model 3 paired Brier improvements from saved tests."""
import argparse
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def make_plot(source, output):
    with Path(source).open(newline='', encoding='utf-8-sig') as handle:
        rows = list(csv.DictReader(handle))
    names = [('p_fixed', 'Fixed frequency'), ('p_expanding', 'Expanding frequency'),
             ('p_sp500_only', 'S&P-only model')]
    fig, ax = plt.subplots(figsize=(8.2, 3.9), constrained_layout=True)
    for y, (name, label) in zip([2, 1, 0], names):
        row = next(r for r in rows if r['model'] == 'p_model3' and r['benchmark'] == name)
        mean, lo, hi = [1000 * float(row[k]) for k in ('delta_bs', 'ci_lower', 'ci_upper')]
        passed = row['passed'] == 'True'
        color = '#2368a0' if passed else '#6b7280'
        ax.errorbar(mean, y, xerr=[[mean-lo], [hi-mean]], fmt='o', color=color,
                    ecolor=color, capsize=5, linewidth=2, markersize=7)
    ax.axvline(0, color='#111827', linestyle='--', linewidth=1)
    ax.set_yticks([2, 1, 0], [label for _, label in names])
    ax.set_ylim(-.6, 2.6)
    ax.set_xlabel('Brier-score improvement: benchmark minus Model 3 (×10⁻³)')
    ax.set_title('Primary target: next-session loss of at least 2%', loc='left', pad=16)
    ax.text(0, 1.02, 'Points: mean improvement · Bars: paired moving-block 95% intervals',
            transform=ax.transAxes, fontsize=9, color='#4b5563')
    ax.grid(axis='x', color='#e5e7eb')
    ax.spines[['top','right','left']].set_visible(False)
    ax.tick_params(axis='y', length=0)
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=200, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tests', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    make_plot(args.tests, args.output)
