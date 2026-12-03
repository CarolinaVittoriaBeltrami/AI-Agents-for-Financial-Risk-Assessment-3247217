# Reports

- **`../final_report.md` is authoritative.** It separates the five phases (development,
  maintenance, freeze/scoring, evaluation, diagnostic correction), reports the verified
  metrics and confirmatory tests, uses the corrected risk-group diagnostics, records the
  errors found and their impact, documents the ZIP reconciliation and the session recovery,
  and states the limitations.
- `agent_a_report.md` — the analyst's point-in-time report, frozen in the bundle before test
  scoring. Its candidate-count wording was corrected during pre-freeze maintenance (D-011);
  it predates evaluation and the diagnostic correction.
- `valutazione_indipendente_v2.md` — the researcher's Italian summary written after the
  diagnostic correction. Kept as a historical document; its sentence about Model 1's tied
  rows ("bin 1 absorbs the 264 tied rows") is imprecise and is superseded by
  `final_report.md` §7 (the ties are redistributed: 138 / 120 / 6 across bins 1, 3, 4).
- `historical/valutazione_indipendente.md` — the first Italian summary, preserved verbatim.
  It describes the engine-rule diagnostics and its alert row was corrected before
  publication; treat `final_report.md` as the authoritative statement in all cases.
