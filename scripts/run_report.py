"""One-command worked-example report generation (seeded, reproducible)."""

from beyond_victimization.report import build_report

if __name__ == "__main__":
    paths = build_report("results/report", seed=20261217)
    for name, path in paths.items():
        print(f"{name}: {path}")
