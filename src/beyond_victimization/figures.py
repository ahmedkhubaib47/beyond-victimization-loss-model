"""Deterministic SVG figures generated from actual model outputs.

All figures depict the labeled worked example / synthetic severity demo
under scenario assumptions. They are not empirical estimates.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .harm import assess_payment, sensitivity_analysis
from .interventions import rank_interventions
from .report import synthetic_demo_losses
from .severity import compare_families

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "svg.hashsalt": "beyond-victimization-20261217",
})
COLORS = ["#1f4e79", "#c0504d", "#4f81bd", "#9bbb59", "#8064a2", "#4bacc6"]


def _save(fig, path: Path) -> str:
    fig.tight_layout()
    fig.savefig(path, format="svg", metadata={"Date": None})
    plt.close(fig)
    return str(path)


def make_figures(out_dir: str | Path = "results/figures",
                 seed: int = 20261217) -> dict[str, str]:
    """Generate the four publication figures; returns name -> path."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths: dict[str, str] = {}

    # 1. Severity model-choice disagreement (synthetic demo, labeled).
    sev = pd.DataFrame(compare_families(
        synthetic_demo_losses(seed=seed), threshold=10_000.0))
    sev["model"] = sev["body_family"] + " + " + sev["tail_family"]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    x = range(len(sev))
    ax.bar([i - 0.2 for i in x], 100 * sev["dollar_share_above_10000"],
           width=0.4, color=COLORS[0], label="Dollar share > $10k")
    ax.bar([i + 0.2 for i in x], 100 * sev["dollar_share_above_100000"],
           width=0.4, color=COLORS[1], label="Dollar share > $100k")
    ax.set_xticks(list(x), sev["model"], rotation=20, ha="right")
    ax.set_ylabel("Share of dollars (%)")
    ax.set_title("Figure 1. Severity model-choice disagreement "
                 "(synthetic demo sample, seed 20261217)")
    ax.legend(frameon=False)
    paths["severity_model_choice"] = _save(
        fig, out / "fig1_severity_model_choice.svg")

    # 2. Harm decomposition, low/base/high (worked example).
    harm = assess_payment(50_000.0, "bank_transfer", "investment").to_dict()
    comps = ["unrecovered_transfer", "repeat_expected",
             "downstream_financial", "family_time", "response_cost"]
    labels = ["Unrecovered transfer", "Repeat extraction (EV)",
              "Downstream financial", "Family/time", "Response cost"]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    bottom = [0.0, 0.0, 0.0]
    for comp, label, color in zip(comps, labels, COLORS):
        vals = [harm[comp][k] for k in ("low", "base", "high")]
        ax.bar(["Low", "Base", "High"], vals, bottom=bottom,
               color=color, label=label)
        bottom = [b + v for b, v in zip(bottom, vals)]
    for i, total in enumerate(bottom):
        ax.text(i, total * 1.01, f"${total:,.0f}", ha="center", fontsize=9)
    ax.set_ylabel("Total harm if scam ($)")
    ax.set_title("Figure 2. Harm decomposition, $50,000 bank-transfer "
                 "investment scam (scenario ranges)")
    ax.legend(frameon=False, fontsize=8, ncol=2)
    paths["harm_decomposition"] = _save(
        fig, out / "fig2_harm_decomposition.svg")

    # 3. Sensitivity tornado.
    sens = pd.DataFrame(sensitivity_analysis(
        50_000.0, "bank_transfer", "investment")).iloc[::-1]
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    base = float(sens["total_harm_base"].iloc[0])
    ax.barh(sens["parameter"],
            sens["total_harm_at_low"] - base, color=COLORS[2],
            label="At low register value")
    ax.barh(sens["parameter"],
            sens["total_harm_at_high"] - base, color=COLORS[1],
            label="At high register value")
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_xlabel(f"Change in total harm vs. base (${base:,.0f})")
    ax.set_title("Figure 3. One-at-a-time sensitivity (tornado); "
                 "scenario swings, not confidence intervals")
    ax.legend(frameon=False, fontsize=8)
    paths["sensitivity_tornado"] = _save(
        fig, out / "fig3_sensitivity_tornado.svg")

    # 4. Intervention ranking.
    ranked = rank_interventions(50_000.0, 0.05, "bank_transfer",
                                "investment").iloc[::-1]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    ax.barh(ranked["intervention"], ranked["expected_net_benefit"],
            color=COLORS[0])
    for y, (val, be) in enumerate(zip(ranked["expected_net_benefit"],
                                      ranked["break_even_p_scam"])):
        ax.text(val * 1.01, y, f"${val:,.0f}  (break-even p={be:.2%})",
                va="center", fontsize=8)
    ax.set_xlabel("Expected net benefit per flagged payment ($), "
                  "assumed p(scam)=5%")
    ax.set_title("Figure 4. Intervention ranking (scenario efficacies/costs)")
    ax.set_xlim(0, ranked["expected_net_benefit"].max() * 1.45)
    paths["intervention_ranking"] = _save(
        fig, out / "fig4_intervention_ranking.svg")
    return paths
