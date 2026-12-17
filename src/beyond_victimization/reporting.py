"""Reporting-bias scenarios: from reported losses to interval totals.

Complaint systems (FTC Sentinel, FBI IC3) observe a self-selected slice.
Reporting propensity rises with loss size, so a flat multiplier has the
wrong shape.  This module therefore only ever produces *intervals under
stated reporting-probability scenarios* -- never a single "true total".

The FTC's published method is replicated as one scenario family: its
high end assumes Sentinel captures 2.0% of losses under $1,000 and 6.7%
of losses of $1,000 or more (rates from nine enforcement cases, none with
average losses of $10,000+); its conservative end assumes 100% reporting
at $10,000 or more.  Those are FTC assumptions, reported as such.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class ReportingBands:
    """Reported dollars by loss-size band (must be non-negative)."""

    under_1k: float
    from_1k_to_10k: float
    at_least_10k: float

    def __post_init__(self) -> None:
        for name in ("under_1k", "from_1k_to_10k", "at_least_10k"):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} must be non-negative")

    @property
    def total_reported(self) -> float:
        return self.under_1k + self.from_1k_to_10k + self.at_least_10k


def _check_rate(rate: float, name: str) -> None:
    if not 0.0 < rate <= 1.0:
        raise ValueError(f"{name} must lie in (0, 1]")


def implied_total(
    bands: ReportingBands,
    rate_under_1k: float,
    rate_1k_to_10k: float,
    rate_at_least_10k: float,
) -> float:
    """Total implied by band-specific dollar reporting rates."""
    _check_rate(rate_under_1k, "rate_under_1k")
    _check_rate(rate_1k_to_10k, "rate_1k_to_10k")
    _check_rate(rate_at_least_10k, "rate_at_least_10k")
    return (
        bands.under_1k / rate_under_1k
        + bands.from_1k_to_10k / rate_1k_to_10k
        + bands.at_least_10k / rate_at_least_10k
    )


def ftc_style_interval(bands: ReportingBands) -> dict[str, float | str]:
    """FTC-method low/high interval from reported band dollars.

    Low: 2.0% / 6.7% below $10k, 100% at $10k+.
    High: 2.0% under $1k, 6.7% at $1k+ (including the tail).
    """
    low = implied_total(bands, 0.02, 0.067, 1.0)
    high = implied_total(bands, 0.02, 0.067, 0.067)
    return {
        "reported_total": bands.total_reported,
        "implied_low": low,
        "implied_high": high,
        "multiplier_low": low / bands.total_reported if bands.total_reported else float("nan"),
        "multiplier_high": high / bands.total_reported if bands.total_reported else float("nan"),
        "method": (
            "FTC Protecting Older Consumers underreporting method: "
            "2.0% reporting under $1,000, 6.7% at $1,000+; conservative "
            "end assumes 100% reporting at $10,000+. Scenario interval, "
            "not a confidence interval."
        ),
    }


def reporting_probability(
    loss: float | np.ndarray,
    intercept: float = -4.0,
    slope_per_log10: float = 1.2,
    floor: float = 0.005,
    ceiling: float = 0.95,
) -> np.ndarray:
    """Logistic reporting propensity rising with log10(loss).

    Default parameters are an *illustrative scenario* roughly matching
    the FTC band rates, not estimated parameters.  Callers must state
    the parameters they use.
    """
    if not 0.0 <= floor < ceiling <= 1.0:
        raise ValueError("require 0 <= floor < ceiling <= 1")
    values = np.asarray(loss, dtype=float)
    if np.any(values <= 0):
        raise ValueError("losses must be strictly positive")
    logit = intercept + slope_per_log10 * np.log10(values)
    prob = 1.0 / (1.0 + np.exp(-logit))
    return np.clip(prob, floor, ceiling)


def reweight_for_reporting(
    losses: np.ndarray,
    intercept: float = -4.0,
    slope_per_log10: float = 1.2,
    max_weight: float = 100.0,
) -> dict[str, float]:
    """Inverse-probability reweighting of a reported-loss sample.

    Weights are capped (``max_weight``) because uncapped inverse weights
    for rarely reported small losses explode; the cap and the effective
    sample size are reported so the fragility is visible.
    """
    values = np.asarray(losses, dtype=float).ravel()
    values = values[np.isfinite(values)]
    if values.size == 0 or np.any(values <= 0):
        raise ValueError("losses must be finite and strictly positive")
    if max_weight < 1:
        raise ValueError("max_weight must be at least 1")
    probs = reporting_probability(values, intercept, slope_per_log10)
    weights = np.minimum(1.0 / probs, max_weight)
    effective_n = float(weights.sum() ** 2 / np.sum(weights**2))
    return {
        "n_reported": int(values.size),
        "reported_total": float(values.sum()),
        "implied_victim_count": float(weights.sum()),
        "implied_total": float(np.sum(weights * values)),
        "implied_mean": float(np.sum(weights * values) / weights.sum()),
        "reported_mean": float(values.mean()),
        "effective_sample_size": effective_n,
        "share_weights_capped": float(np.mean(1.0 / probs > max_weight)),
        "max_weight": float(max_weight),
    }


def scenario_grid(bands: ReportingBands) -> list[dict[str, float | str]]:
    """Named reporting scenarios spanning optimistic to FTC-high."""
    scenarios = [
        ("reported_only", 1.0, 1.0, 1.0),
        ("high_reporting", 0.25, 0.50, 0.90),
        ("moderate", 0.10, 0.25, 0.60),
        ("ftc_conservative", 0.02, 0.067, 1.0),
        ("low_tail_reporting", 0.02, 0.067, 0.25),
        ("ftc_high", 0.02, 0.067, 0.067),
    ]
    rows = []
    for name, r1, r2, r3 in scenarios:
        total = implied_total(bands, r1, r2, r3)
        rows.append(
            {
                "scenario": name,
                "rate_under_1k": r1,
                "rate_1k_to_10k": r2,
                "rate_at_least_10k": r3,
                "implied_total": total,
                "multiplier_vs_reported": total / bands.total_reported
                if bands.total_reported
                else float("nan"),
            }
        )
    return rows
