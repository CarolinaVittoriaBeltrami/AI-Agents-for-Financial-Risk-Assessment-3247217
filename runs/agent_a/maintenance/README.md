# Pre-freeze maintenance evidence (D-011)

This directory documents the researcher-requested technical maintenance applied **before**
the formal freeze. No model, hyperparameter, calibration, cut point, alert threshold,
validation prediction or selection result was changed; the clean-path outputs were verified
byte-identical in isolated control runs.

Contents:

- `maintenance_report.md` — the maintenance report (same file as the frozen bundle's
  `_maintenance_reference/maintenance_report.md`).
- `bundle_maintenance_reference_README.md` — the bundle's note describing that reference copy.
- `pre_correction_hashes.csv` — SHA-256 snapshot of scripts, pipelines, configurations and
  validation outputs before the maintenance.
- `post_maintenance_hashes.csv` — the same inventory after the maintenance (documentation and
  hardening changes only; analytical artifacts unchanged).
- `script_hashes_before_after.csv` — focused script-level before/after hashes.

The full pre-correction snapshot directory (which duplicates pipeline binaries and validation
outputs) is retained by the researcher as an operational record and is intentionally **not**
duplicated here; the hash inventories above are sufficient to detect any change.
