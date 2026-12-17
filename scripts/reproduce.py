"""One-command reproduction: report bundle, sensitivity table, figures.

Usage: PYTHONPATH=src python scripts/reproduce.py
Seeded (20261217) and deterministic; rerunning produces identical files.
"""

from pathlib import Path

import pandas as pd

from beyond_victimization.figures import make_figures
from beyond_victimization.harm import sensitivity_analysis
from beyond_victimization.report import build_report

if __name__ == "__main__":
    for name, path in build_report("results/report", seed=20261217).items():
        print(f"{name}: {path}")
    sens = pd.DataFrame(sensitivity_analysis(
        50_000.0, "bank_transfer", "investment"))
    sens_path = Path("results/report/sensitivity_tornado.csv")
    sens.to_csv(sens_path, index=False)
    print(f"sensitivity_tornado: {sens_path}")
    for name, path in make_figures("results/figures", seed=20261217).items():
        print(f"{name}: {path}")
