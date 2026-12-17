"""Scenario report generation: CSV/JSON tables + markdown/HTML summary.

Every generated report carries its caveats inline: scenario assumptions
are labeled, totals are intervals, health is non-monetized unless a
sensitivity value was explicitly supplied, and FTC/IC3/SAR figures are
never summed.
"""

from __future__ import annotations

import html
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .harm import HarmAssumptions, VictimProfile, assess_payment
from .inputs import load_inputs
from .interventions import rank_interventions, targeting_grid
from .reporting import ReportingBands, ftc_style_interval, scenario_grid
from .severity import compare_families

CAVEATS = [
    "Research-in-progress, public-data v1: outputs are scenario calculations under stated assumptions, not empirical estimates of true incidence or validated predictions.",
    "Channel recovery, downstream, repeat-extraction, and intervention-efficacy parameters are assumptions pending partner transaction/outcome data; no public U.S. recovery table by channel x age x scam type exists.",
    "National totals are intervals under reporting scenarios, never single points. FTC, IC3, and SAR figures overlap and are never summed.",
    "Health/well-being is a non-monetized risk band unless an explicit sensitivity value was supplied; no causal health or mortality dollars are claimed.",
    "Bank-side fraud-cost multipliers are never applied to victim losses.",
]


def synthetic_demo_losses(n: int = 20_000, seed: int = 20261217) -> np.ndarray:
    """Labeled synthetic severity sample for exercising the toolkit.

    Lognormal body with a Pareto tail component.  NOT empirical data.
    """
    rng = np.random.default_rng(seed)
    body = rng.lognormal(mean=7.3, sigma=1.4, size=n)
    tail_mask = rng.random(n) < 0.06
    tail = 10_000.0 * (1.0 - rng.random(int(tail_mask.sum()))) ** (-1.0 / 1.5)
    body[tail_mask] = tail
    return body


def build_report(
    out_dir: str | Path,
    amount: float = 50_000.0,
    channel: str = "bank_transfer",
    scam_type: str = "investment",
    p_scam: float = 0.05,
    profile: VictimProfile | None = None,
    assumptions: HarmAssumptions | None = None,
    seed: int = 20261217,
) -> dict[str, str]:
    """Generate the full scenario report bundle; returns output paths."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    profile = profile or VictimProfile()
    assumptions = assumptions or HarmAssumptions()

    harm = assess_payment(amount, channel, scam_type, profile, assumptions)
    ranked = rank_interventions(
        amount, p_scam, channel, scam_type, profile, assumptions
    )
    grid = targeting_grid(scam_type=scam_type, p_scam=p_scam, profile=profile,
                          assumptions=assumptions)
    figures = load_inputs()
    # Illustrative band split consistent with FTC tail concentration;
    # labeled as a worked example, not transcribed band dollars.
    bands = ReportingBands(
        under_1k=60_000_000.0, from_1k_to_10k=400_000_000.0,
        at_least_10k=1_940_000_000.0,
    )
    interval = ftc_style_interval(bands)
    reporting = pd.DataFrame(scenario_grid(bands))
    severity_rows = pd.DataFrame(
        compare_families(synthetic_demo_losses(seed=seed), threshold=10_000.0)
    )

    ranked.to_csv(out / "intervention_ranking.csv", index=False)
    grid.to_csv(out / "targeting_grid.csv", index=False)
    reporting.to_csv(out / "reporting_scenarios.csv", index=False)
    severity_rows.to_csv(out / "severity_model_comparison_synthetic.csv", index=False)

    payload = {
        "worked_example": {
            "amount": amount, "channel": channel, "scam_type": scam_type,
            "p_scam_assumed": p_scam,
            "profile": vars(profile),
            "harm": harm.to_dict(),
            "best_intervention": ranked.iloc[0].to_dict(),
        },
        "reporting_interval_worked_example": interval,
        "cited_inputs": figures,
        "caveats": CAVEATS,
        "seed": seed,
    }
    (out / "summary.json").write_text(
        json.dumps(payload, indent=2, default=float), encoding="utf-8"
    )

    harm_d = harm.to_dict()
    md = _markdown(amount, channel, scam_type, p_scam, harm_d, ranked, interval)
    (out / "summary.md").write_text(md, encoding="utf-8")
    (out / "summary.html").write_text(_html(md), encoding="utf-8")
    return {
        name: str(out / name)
        for name in (
            "summary.md", "summary.html", "summary.json",
            "intervention_ranking.csv", "targeting_grid.csv",
            "reporting_scenarios.csv", "severity_model_comparison_synthetic.csv",
        )
    }


def _money(value: float) -> str:
    return f"${value:,.0f}"


def _markdown(amount, channel, scam_type, p_scam, harm_d, ranked, interval) -> str:
    total = harm_d["total_harm"]
    lines = [
        "# Beyond Victimization — scenario report",
        "",
        "Research-in-progress, public-data v1. Scenario calculations under "
        "stated assumptions; not empirical estimates.",
        "",
        f"## Worked example: {_money(amount)} via {channel} ({scam_type})",
        "",
        f"- Expected total harm if scam (low/base/high): "
        f"{_money(total['low'])} / {_money(total['base'])} / {_money(total['high'])}",
        f"- Unrecovered transfer (base): {_money(harm_d['unrecovered_transfer']['base'])}",
        f"- Downstream financial (base): {_money(harm_d['downstream_financial']['base'])}",
        f"- Repeat-extraction expected (base): {_money(harm_d['repeat_expected']['base'])}",
        f"- Family/time (base): {_money(harm_d['family_time']['base'])}; "
        f"response cost (base): {_money(harm_d['response_cost']['base'])}",
        f"- Health/well-being band (non-monetized): {harm_d['health_band_non_monetized']}",
        f"- Retirement translation: {harm_d['retirement_translation']['years_of_income_lost']:.2f} "
        f"years of income; {harm_d['retirement_translation']['share_of_liquid_wealth']:.1%} "
        "of liquid wealth (same dollars, not added to total).",
        "",
        f"## Intervention ranking at assumed p(scam) = {p_scam:.1%}",
        "",
        "| Intervention | Harm averted | Net benefit | Break-even p |",
        "|---|---:|---:|---:|",
    ]
    for _, row in ranked.iterrows():
        lines.append(
            f"| {row['intervention']} | {_money(row['expected_harm_averted'])} "
            f"| {_money(row['expected_net_benefit'])} | {row['break_even_p_scam']:.2%} |"
        )
    lines += [
        "",
        "## Reporting interval (worked-example band split)",
        "",
        f"Reported {_money(interval['reported_total'])} implies "
        f"{_money(interval['implied_low'])}–{_money(interval['implied_high'])} "
        "under FTC-method scenarios. Interval, not a point estimate.",
        "",
        "## Caveats",
        "",
        *[f"- {c}" for c in CAVEATS],
        "",
    ]
    return "\n".join(lines)


def _html(markdown_text: str) -> str:
    body = html.escape(markdown_text)
    return (
        "<!DOCTYPE html><html><head><meta charset='utf-8'>"
        "<title>Beyond Victimization — scenario report</title></head>"
        f"<body><pre>{body}</pre></body></html>\n"
    )
