# Original pre-correction risk-bin tables (Agent A)

These are the **original** risk-bin diagnostic tables produced by the
independent evaluation engine (bisect_right tie rule), before Agent A's
diagnostic correction. They are retained unchanged because
[`code/agent_a/correction/correct_risk_bins.py`](../../../code/agent_a/correction/correct_risk_bins.py)
reads them as its reference input: it verifies their integrity, derives the
baseline `validation_bin_edges`, records the original empty-bin pattern in
its comparison summaries, and re-derives the original (right-rule)
assignments only for the explicit before/after comparison.

They are **not** the corrected diagnostics. The corrected tables produced by
the frozen `side="left"` rule are under
[`results/agent_a/diagnostics_corrected/`](../diagnostics_corrected/).

| File | Historical source (Git commit `1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055`) | SHA-256 |
|---|---|---|
| [primary.csv](primary.csv) | `evidence/results/verification/agent_a_evaluation_20261117_182907/primary/risk_bins.csv` | `a606e0b645b09bea…` (full hash in `results/verification/SOURCES.csv`) |
| [m15.csv](m15.csv) | `evidence/results/verification/agent_a_evaluation_20261117_182907/robustness_m15/risk_bins.csv` | see SOURCES.csv |
| [m30.csv](m30.csv) | `evidence/results/verification/agent_a_evaluation_20261117_182907/robustness_m30/risk_bins.csv` | see SOURCES.csv |

The primary table was previously located at `results/agent_a/primary/risk_bins.csv`
and moved here (2026-12-05) so that all three original tables share one
labelled location; its bytes are unchanged.
