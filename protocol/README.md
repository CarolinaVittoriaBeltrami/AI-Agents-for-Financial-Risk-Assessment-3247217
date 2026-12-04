# Protocol guide

This directory holds the frozen research protocol and the standing
(permanent) instructions and definitions that governed all four components.
Each file is the single byte-identical copy shared by the original
repositories (identity was verified by SHA-256 across sources before the
full snapshots were removed from the current tree).

| File | Role |
|---|---|
| [plan.md](plan.md) | Frozen research protocol (v3.0): research question, models, partitions, decision rules, robustness thresholds, seed 20595 |
| [AGENTS.md](AGENTS.md) | Standing operating instructions for every agent session: workspace rules, access restrictions, output contracts, decision-log requirements |
| [clarifications.md](clarifications.md) | Shared clarification register (empty, as issued) |
| [SKILL.md](SKILL.md) | Agent C's audit skill (historical instructions for the auditor role) |
| [audit_protocol.md](audit_protocol.md) | Agent C's approved audit procedure (C1–C8 checks) |
| [audit_ontology.json](audit_ontology.json) | Permitted values and identifiers for audit findings |
| [bias_taxonomy.json](bias_taxonomy.json) / [bias_taxonomy.md](bias_taxonomy.md) | The project's bias taxonomy applied by Agent C |
| [data_README.md](data_README.md) | Approved data dictionary: features, targets, timing, partitions |

Notes:

- These are historical, frozen documents; they were not edited for this
  submission. The data dictionary describes the original analyst-input
  package (`data/development/`); the original raw files are in `data/raw/`.
- The user prompts that authorized each stage are in [`prompts/`](../prompts/README.md);
  AGENTS.md is the standing instruction set, not a prompt transcript.
- Historical intermediate process reports (Word/PDF) are not part of this
  curated tree; they remain in the repository's Git history and in the
  researcher's external local backup.
