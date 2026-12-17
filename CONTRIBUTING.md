# Contributing

Thank you for your interest in the Beyond Victimization Loss Model.

## License status (read first)

Copyright © 2026 Ahmed Khubaib. All rights reserved; **no license is
granted at this time**. The repository is public for research review and
citation. Contributions are accepted only by prior permission from the
author, and submitting a contribution does not grant any license to the
project or transfer ownership. Please open an issue or contact the
author before preparing a pull request.

## What contributions are most useful

1. **Data**: public, citable figures with exact definitions (source,
   population, URL, access date) that can be added to
   `data/beyond_inputs.json` without double-counting overlapping
   systems (FTC Sentinel, FBI IC3, and SAR figures are never summed).
2. **Methods**: severity-model identification, reporting-bias bounds,
   sensitivity/uncertainty methods, and validation designs, with
   assumptions stated explicitly.
3. **Corrections**: errors in figures, citations, or arithmetic, with a
   primary source.

Partner or institutional data must never be posted in issues or pull
requests; contact the author about data-sharing arrangements instead.

## Standards

- Every number must trace to a cited source or a labeled scenario
  assumption. No fabricated estimates, no single-point national totals,
  no causal health/mortality dollars without identified evidence.
- American spelling; measured, academic tone.
- Code style: Python 3.11+, type hints, docstrings stating basis and
  limits, no new dependency without justification and a pinned range in
  `requirements.txt`/`pyproject.toml`.
- Tests are required for new code:
  `PYTHONPATH=src python -m unittest discover -s tests -v` must pass,
  and generated results must be reproducible via
  `PYTHONPATH=src python scripts/reproduce.py`.

## Issues

Use issues for questions, corrections, and proposals. Include the
command or figure involved, the source for any disputed figure, and
whether the point concerns data, method, or interpretation.
