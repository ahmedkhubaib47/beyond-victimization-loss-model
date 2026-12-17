"""Prevention-targeting: rank interventions by harm averted per false positive.

For a prospective payment with scam probability ``p`` and expected harm
``H`` (from :mod:`beyond_victimization.harm`), an intervention with
efficacy ``e`` (share of scam harm it prevents), unit cost ``c``, and
false-positive customer harm ``f`` (delayed legitimate payment, missed
bills, distress -- a real cost, especially for older customers) has

    expected net benefit = p * e * H - c - (1 - p) * f

and break-even scam probability ``p* = (c + f) / (e * H + f)``.
Ranking by harm averted per false positive keeps the friction budget
honest: an intervention that stops scams by blocking everyone scores
poorly, as it should.  Efficacies below are scenario assumptions to be
replaced by pilot/partner measurements, not claimed effect sizes.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from .harm import HarmAssumptions, VictimProfile, assess_payment


@dataclass(frozen=True)
class Intervention:
    name: str
    efficacy: float  # share of scam harm prevented, scenario assumption
    unit_cost: float  # operational cost per application, USD
    false_positive_harm: float  # customer harm when payment was legitimate, USD-equivalent

    def __post_init__(self) -> None:
        if not 0.0 <= self.efficacy <= 1.0:
            raise ValueError("efficacy must lie in [0, 1]")
        if self.unit_cost < 0 or self.false_positive_harm < 0:
            raise ValueError("costs must be non-negative")


DEFAULT_INTERVENTIONS: tuple[Intervention, ...] = (
    Intervention("warning_banner", efficacy=0.15, unit_cost=0.10, false_positive_harm=2.0),
    Intervention("step_up_verification", efficacy=0.35, unit_cost=3.0, false_positive_harm=15.0),
    Intervention("trusted_contact_escalation", efficacy=0.55, unit_cost=25.0, false_positive_harm=40.0),
    Intervention("transaction_hold_24h", efficacy=0.70, unit_cost=40.0, false_positive_harm=120.0),
    Intervention("branch_escalation", efficacy=0.80, unit_cost=90.0, false_positive_harm=200.0),
    Intervention("reimbursement_guarantee", efficacy=0.85, unit_cost=60.0, false_positive_harm=5.0),
)


def break_even_probability(intervention: Intervention, expected_harm: float) -> float:
    """Scam probability at which expected net benefit is zero."""
    if expected_harm <= 0:
        raise ValueError("expected_harm must be positive")
    denom = intervention.efficacy * expected_harm + intervention.false_positive_harm
    if denom <= 0:
        return float("inf")
    return (intervention.unit_cost + intervention.false_positive_harm) / denom


def evaluate_intervention(
    intervention: Intervention, p_scam: float, expected_harm: float
) -> dict[str, float | str]:
    if not 0.0 <= p_scam <= 1.0:
        raise ValueError("p_scam must lie in [0, 1]")
    if expected_harm <= 0:
        raise ValueError("expected_harm must be positive")
    harm_averted = p_scam * intervention.efficacy * expected_harm
    fp_harm = (1.0 - p_scam) * intervention.false_positive_harm
    return {
        "intervention": intervention.name,
        "efficacy_assumed": intervention.efficacy,
        "expected_harm_averted": harm_averted,
        "unit_cost": intervention.unit_cost,
        "expected_false_positive_harm": fp_harm,
        "expected_net_benefit": harm_averted - intervention.unit_cost - fp_harm,
        "harm_averted_per_false_positive_dollar": harm_averted / fp_harm
        if fp_harm > 0
        else float("inf"),
        "break_even_p_scam": break_even_probability(intervention, expected_harm),
    }


def rank_interventions(
    amount: float,
    p_scam: float,
    channel: str = "bank_transfer",
    scam_type: str = "investment",
    profile: VictimProfile | None = None,
    assumptions: HarmAssumptions | None = None,
    interventions: tuple[Intervention, ...] = DEFAULT_INTERVENTIONS,
) -> pd.DataFrame:
    """Rank interventions for one prospective payment, best net benefit first."""
    harm = assess_payment(amount, channel, scam_type, profile, assumptions)
    expected_harm = harm.total_harm[1]  # base case
    rows = [evaluate_intervention(iv, p_scam, expected_harm) for iv in interventions]
    frame = pd.DataFrame(rows).sort_values(
        "expected_net_benefit", ascending=False
    ).reset_index(drop=True)
    frame.insert(0, "amount", amount)
    frame.insert(1, "channel", channel)
    frame.insert(2, "scam_type", scam_type)
    frame.insert(3, "p_scam", p_scam)
    frame.insert(4, "expected_harm_base", expected_harm)
    return frame


def targeting_grid(
    amounts: tuple[float, ...] = (500.0, 2_000.0, 10_000.0, 50_000.0, 100_000.0, 500_000.0),
    channels: tuple[str, ...] = ("bank_transfer", "crypto", "credit_card", "gift_card"),
    scam_type: str = "investment",
    p_scam: float = 0.05,
    profile: VictimProfile | None = None,
    assumptions: HarmAssumptions | None = None,
) -> pd.DataFrame:
    """Best intervention per amount x channel cell (prevention-targeting map)."""
    rows = []
    for amount in amounts:
        for channel in channels:
            ranked = rank_interventions(
                amount, p_scam, channel, scam_type, profile, assumptions
            )
            best = ranked.iloc[0].to_dict()
            best["any_positive_net_benefit"] = bool(
                (ranked["expected_net_benefit"] > 0).any()
            )
            rows.append(best)
    return pd.DataFrame(rows)
