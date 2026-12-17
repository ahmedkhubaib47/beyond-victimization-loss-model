"""Beyond-money-sent harm accounting for a prospective scam payment.

Components are kept separate and never collapsed silently:

1. unrecovered transfer (amount sent minus expected recovery, by channel);
2. downstream financial costs (retirement-shortfall translation, debt/fees);
3. repeat-extraction expected value;
4. family/time costs;
5. agency/bank response costs;
6. health/well-being -- reported as a non-monetized risk band by default;
   monetized only when the caller supplies an explicit sensitivity value.

Transfers vs resource costs: money sent to a scammer is a loss to the
victim (and to U.S. welfare when the scammer is abroad) but partly a
transfer in global accounting.  Downstream, family-time, and response
costs are real resource/welfare costs.  Both totals are reported.

IMPORTANT: channel recovery rates and downstream parameters below are
*scenario assumptions*, not empirical estimates.  No public U.S. table of
recovery by channel x age x scam type exists (see docs/data_provenance.md);
partner transaction data is the decisive missing input.  Every output
carries low/base/high ranges from those assumption ranges.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace

CHANNELS = (
    "bank_transfer",
    "wire",
    "crypto",
    "gift_card",
    "credit_card",
    "debit_card",
    "check",
    "cash",
    "payment_app",
)

# Scenario recovery-rate ranges (low, base, high). ASSUMPTIONS, ordered by
# reversibility of the rail; not measured U.S. recovery rates. The UK APP
# regime returned 88% of claimed Faster Payments losses in its first nine
# months under a reimbursement mandate -- that is a policy outcome, not a
# U.S. baseline, and is not used as one here.
DEFAULT_RECOVERY_RATES: dict[str, tuple[float, float, float]] = {
    "bank_transfer": (0.02, 0.10, 0.30),
    "wire": (0.01, 0.05, 0.20),
    "crypto": (0.00, 0.02, 0.10),
    "gift_card": (0.00, 0.03, 0.15),
    "credit_card": (0.50, 0.80, 0.95),
    "debit_card": (0.20, 0.45, 0.75),
    "check": (0.05, 0.20, 0.50),
    "cash": (0.00, 0.01, 0.05),
    "payment_app": (0.05, 0.20, 0.50),
}

# Repeat-extraction scenario multipliers by scam type (probability of at
# least one further extraction x expected repeat size as a share of the
# first loss). ASSUMPTIONS informed qualitatively by repeat-victimization
# research; not estimated dose-response.
DEFAULT_REPEAT_FACTORS: dict[str, float] = {
    "investment": 0.45,
    "romance": 0.50,
    "government_impersonation": 0.15,
    "business_impersonation": 0.20,
    "tech_support": 0.25,
    "family_emergency": 0.10,
    "lottery_prize": 0.35,
    "other": 0.20,
}


@dataclass(frozen=True)
class VictimProfile:
    age: int = 72
    liquid_wealth: float = 150_000.0
    annual_income: float = 45_000.0
    horizon_years: int = 18
    discount_rate: float = 0.02

    def __post_init__(self) -> None:
        if not 18 <= self.age <= 110:
            raise ValueError("age must be between 18 and 110")
        if self.liquid_wealth < 0 or self.annual_income < 0:
            raise ValueError("wealth and income must be non-negative")
        if self.horizon_years <= 0:
            raise ValueError("horizon_years must be positive")
        if not -0.05 < self.discount_rate < 0.25:
            raise ValueError("discount_rate out of plausible range")

    @property
    def fragility(self) -> float:
        """Balance-sheet fragility in [0, 1]: low wealth/income, older age."""
        wealth_term = 1.0 / (1.0 + self.liquid_wealth / 100_000.0)
        income_term = 1.0 / (1.0 + self.annual_income / 40_000.0)
        age_term = min(max((self.age - 60) / 40.0, 0.0), 1.0)
        return float(0.5 * wealth_term + 0.3 * income_term + 0.2 * age_term)


@dataclass(frozen=True)
class HarmAssumptions:
    """All scenario parameters in one auditable place."""

    recovery_rates: dict[str, tuple[float, float, float]] = field(
        default_factory=lambda: dict(DEFAULT_RECOVERY_RATES)
    )
    repeat_factors: dict[str, float] = field(
        default_factory=lambda: dict(DEFAULT_REPEAT_FACTORS)
    )
    # Debt/fees as a share of unrecovered loss (low, base, high).
    debt_fee_share: tuple[float, float, float] = (0.01, 0.04, 0.12)
    # Family/victim time: hours (low, base, high) and value per hour.
    family_hours: tuple[float, float, float] = (4.0, 15.0, 60.0)
    time_value_per_hour: float = 25.0
    # Agency + bank response unit cost per case (low, base, high).
    response_cost: tuple[float, float, float] = (250.0, 900.0, 3_500.0)
    # Optional health monetization sensitivity; None = non-monetized.
    health_value_per_case: float | None = None

    def __post_init__(self) -> None:
        for channel, rates in self.recovery_rates.items():
            if len(rates) != 3 or not (0 <= rates[0] <= rates[1] <= rates[2] <= 1):
                raise ValueError(f"recovery rates for {channel} must be ordered in [0,1]")


def retirement_shortfall(
    unrecovered: float, profile: VictimProfile
) -> dict[str, float]:
    """Translate an unrecovered loss into retirement-security terms.

    Annuity-equivalent annual income loss over the remaining horizon,
    years of income lost, and share of liquid wealth.  This is a
    translation of the same dollars, reported alongside -- never added
    to -- the unrecovered transfer.
    """
    if unrecovered < 0:
        raise ValueError("unrecovered must be non-negative")
    r, n = profile.discount_rate, profile.horizon_years
    annuity_factor = n if abs(r) < 1e-12 else (1 - (1 + r) ** -n) / r
    return {
        "annuity_equivalent_annual_loss": unrecovered / annuity_factor,
        "years_of_income_lost": unrecovered / profile.annual_income
        if profile.annual_income > 0
        else float("inf"),
        "share_of_liquid_wealth": unrecovered / profile.liquid_wealth
        if profile.liquid_wealth > 0
        else float("inf"),
    }


def health_risk_band(unrecovered: float, profile: VictimProfile) -> str:
    """Non-monetized well-being risk band from loss relative to wealth.

    Survey evidence consistently links fraud victimization to stress,
    anxiety, and depression; causal dose-response by dollars lost is not
    established.  Hence a band, not a dollar figure.
    """
    share = (
        unrecovered / profile.liquid_wealth
        if profile.liquid_wealth > 0
        else float("inf")
    )
    if share < 0.02:
        return "low"
    if share < 0.10:
        return "moderate"
    if share < 0.35:
        return "high"
    return "severe"


@dataclass(frozen=True)
class HarmBreakdown:
    amount: float
    channel: str
    scam_type: str
    # (low, base, high) per component
    unrecovered_transfer: tuple[float, float, float]
    downstream_financial: tuple[float, float, float]
    repeat_expected: tuple[float, float, float]
    family_time: tuple[float, float, float]
    response_cost: tuple[float, float, float]
    health_monetized: tuple[float, float, float] | None
    health_band: str
    retirement: dict[str, float]
    fragility: float

    def _total(self, idx: int, include_transfer: bool) -> float:
        parts = [
            self.downstream_financial[idx],
            self.repeat_expected[idx],
            self.family_time[idx],
            self.response_cost[idx],
        ]
        if include_transfer:
            parts.append(self.unrecovered_transfer[idx])
        if self.health_monetized is not None:
            parts.append(self.health_monetized[idx])
        return float(sum(parts))

    @property
    def victim_harm(self) -> tuple[float, float, float]:
        """Unrecovered transfer + downstream + repeat + family (+health sens.)."""
        return tuple(
            self._total(i, include_transfer=True) - self.response_cost[i]
            for i in range(3)
        )  # type: ignore[return-value]

    @property
    def social_resource_cost(self) -> tuple[float, float, float]:
        """Real resource costs only; excludes the transfer itself."""
        return tuple(self._total(i, include_transfer=False) for i in range(3))  # type: ignore[return-value]

    @property
    def total_harm(self) -> tuple[float, float, float]:
        return tuple(self._total(i, include_transfer=True) for i in range(3))  # type: ignore[return-value]

    def to_dict(self) -> dict:
        def rng(t: tuple[float, float, float] | None):
            return None if t is None else {"low": t[0], "base": t[1], "high": t[2]}

        return {
            "amount": self.amount,
            "channel": self.channel,
            "scam_type": self.scam_type,
            "unrecovered_transfer": rng(self.unrecovered_transfer),
            "downstream_financial": rng(self.downstream_financial),
            "repeat_expected": rng(self.repeat_expected),
            "family_time": rng(self.family_time),
            "response_cost": rng(self.response_cost),
            "health_monetized_sensitivity": rng(self.health_monetized),
            "health_band_non_monetized": self.health_band,
            "retirement_translation": self.retirement,
            "fragility": self.fragility,
            "victim_harm": rng(self.victim_harm),
            "social_resource_cost": rng(self.social_resource_cost),
            "total_harm": rng(self.total_harm),
            "basis": (
                "Scenario assumptions (recovery/downstream/repeat ranges), "
                "not empirical estimates; see docs/methodology.md."
            ),
        }


def assess_payment(
    amount: float,
    channel: str = "bank_transfer",
    scam_type: str = "investment",
    profile: VictimProfile | None = None,
    assumptions: HarmAssumptions | None = None,
) -> HarmBreakdown:
    """Expected beyond-money-sent harm if this payment is a scam."""
    if amount <= 0:
        raise ValueError("amount must be positive")
    profile = profile or VictimProfile()
    assumptions = assumptions or HarmAssumptions()
    if channel not in assumptions.recovery_rates:
        raise ValueError(
            f"unknown channel {channel!r}; expected {sorted(assumptions.recovery_rates)}"
        )
    if scam_type not in assumptions.repeat_factors:
        raise ValueError(
            f"unknown scam_type {scam_type!r}; expected {sorted(assumptions.repeat_factors)}"
        )
    rec_low, rec_base, rec_high = assumptions.recovery_rates[channel]
    # Low harm = high recovery, and vice versa.
    unrecovered = (
        amount * (1 - rec_high),
        amount * (1 - rec_base),
        amount * (1 - rec_low),
    )
    fragility = profile.fragility
    downstream = tuple(
        unrecovered[i] * assumptions.debt_fee_share[i] * (0.5 + fragility)
        for i in range(3)
    )
    repeat_factor = assumptions.repeat_factors[scam_type]
    repeat = tuple(unrecovered[i] * repeat_factor for i in range(3))
    family = tuple(
        assumptions.family_hours[i] * assumptions.time_value_per_hour
        for i in range(3)
    )
    health = None
    if assumptions.health_value_per_case is not None:
        v = assumptions.health_value_per_case
        health = (0.25 * v, v, 2.5 * v)
    return HarmBreakdown(
        amount=float(amount),
        channel=channel,
        scam_type=scam_type,
        unrecovered_transfer=unrecovered,  # type: ignore[arg-type]
        downstream_financial=downstream,  # type: ignore[arg-type]
        repeat_expected=repeat,  # type: ignore[arg-type]
        family_time=family,  # type: ignore[arg-type]
        response_cost=assumptions.response_cost,
        health_monetized=health,
        health_band=health_risk_band(unrecovered[1], profile),
        retirement=retirement_shortfall(unrecovered[1], profile),
        fragility=fragility,
    )


def sensitivity_analysis(
    amount: float,
    channel: str = "bank_transfer",
    scam_type: str = "investment",
    profile: VictimProfile | None = None,
    assumptions: HarmAssumptions | None = None,
) -> list[dict]:
    """One-at-a-time (tornado) sensitivity of base total harm.

    Each assumption is moved to its low and high register values
    (`total_harm_at_low`/`at_high` refer to the parameter value, so for
    recovery rate the low-parameter end gives the higher harm) while
    the others stay at base, so users can see which assumptions drive
    the answer before quoting it. This is a scenario diagnostic, not
    an uncertainty interval: it does not assign probabilities to the
    assumption values.
    """
    profile = profile or VictimProfile()
    base_assumptions = assumptions or HarmAssumptions()
    base = assess_payment(amount, channel, scam_type, profile, base_assumptions)
    base_total = base.total_harm[1]

    def variant(**changes) -> float:
        changed = replace(base_assumptions, **changes)
        return assess_payment(amount, channel, scam_type, profile, changed).total_harm[1]

    rec = base_assumptions.recovery_rates[channel]
    repeat = base_assumptions.repeat_factors[scam_type]
    rows = [
        ("channel_recovery_rate", rec[1],
         variant(recovery_rates={**base_assumptions.recovery_rates,
                                 channel: (rec[0], rec[0], rec[2])}),
         variant(recovery_rates={**base_assumptions.recovery_rates,
                                 channel: (rec[0], rec[2], rec[2])})),
        ("repeat_factor", repeat,
         variant(repeat_factors={**base_assumptions.repeat_factors,
                                 scam_type: repeat * 0.5}),
         variant(repeat_factors={**base_assumptions.repeat_factors,
                                 scam_type: repeat * 1.5})),
        ("debt_fee_share", base_assumptions.debt_fee_share[1],
         variant(debt_fee_share=(base_assumptions.debt_fee_share[0],) * 2
                 + (base_assumptions.debt_fee_share[2],)),
         variant(debt_fee_share=(base_assumptions.debt_fee_share[0],
                                 base_assumptions.debt_fee_share[2],
                                 base_assumptions.debt_fee_share[2]))),
        ("family_hours", base_assumptions.family_hours[1],
         variant(family_hours=(base_assumptions.family_hours[0],) * 2
                 + (base_assumptions.family_hours[2],)),
         variant(family_hours=(base_assumptions.family_hours[0],
                               base_assumptions.family_hours[2],
                               base_assumptions.family_hours[2]))),
        ("response_cost", base_assumptions.response_cost[1],
         variant(response_cost=(base_assumptions.response_cost[0],) * 2
                 + (base_assumptions.response_cost[2],)),
         variant(response_cost=(base_assumptions.response_cost[0],
                                base_assumptions.response_cost[2],
                                base_assumptions.response_cost[2]))),
    ]
    result = []
    for name, base_value, low_total, high_total in rows:
        result.append({
            "parameter": name,
            "base_value": base_value,
            "total_harm_at_low": low_total,
            "total_harm_base": base_total,
            "total_harm_at_high": high_total,
            "swing": abs(high_total - low_total),
            "basis": "One-at-a-time scenario sensitivity; not a confidence interval.",
        })
    return sorted(result, key=lambda row: row["swing"], reverse=True)
