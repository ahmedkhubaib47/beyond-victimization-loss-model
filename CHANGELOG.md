# Changelog

All notable changes to this project are documented here. Dates are the
actual release dates; versions follow semantic versioning, with 0.x
signaling research-in-progress status.

## [0.2.0] — 2026-12-17

- One-at-a-time sensitivity (tornado) analysis over the assumption
  register, exposed as the `sensitivity` CLI command and as a generated
  table/figure.
- Researcher-grade documentation pass: abstract, numbered
  contributions and non-claims, related work with full references,
  notation and identifiability discussion, assumption register with
  sensitivity column, data-provenance table, BibTeX citation.
- Deterministic SVG figures generated from model outputs
  (`results/figures/`) and one-command reproduction
  (`scripts/reproduce.py`).
- `CITATION.cff` and author line.

## [0.1.0] — 2026-12-17

- Initial public release: spliced severity distribution with
  model-choice comparison, reporting-bias intervals, separate
  beyond-money-sent harm ranges, intervention ranking by expected harm
  averted per false positive, provenance-tracked public inputs, CLI and
  report bundle, test suite and CI.
