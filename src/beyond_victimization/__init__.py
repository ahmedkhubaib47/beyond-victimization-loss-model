"""Beyond Victimization loss model (research-in-progress, public-data v1).

Measures what scams cost older victims beyond the money sent --
unrecovered transfers by payment channel, downstream financial costs,
repeat extraction, family/time, and response costs, with health kept
non-monetized by default -- so agencies and financial institutions can
target prevention where expected harm averted per false positive is
highest.  Scenario assumptions are labeled as assumptions throughout;
nothing here claims empirical validation on partner data.
"""

from .harm import (
    CHANNELS,
    HarmAssumptions,
    HarmBreakdown,
    VictimProfile,
    assess_payment,
    health_risk_band,
    retirement_shortfall,
    sensitivity_analysis,
)
from .inputs import InputDataError, get_figure, load_inputs
from .interventions import (
    DEFAULT_INTERVENTIONS,
    Intervention,
    break_even_probability,
    evaluate_intervention,
    rank_interventions,
    targeting_grid,
)
from .reporting import (
    ReportingBands,
    ftc_style_interval,
    implied_total,
    reporting_probability,
    reweight_for_reporting,
    scenario_grid,
)
from .severity import (
    SplicedSeverity,
    alpha_from_tail_mean,
    bootstrap_quantile_intervals,
    compare_families,
    fit_spliced,
)

__version__ = "0.1.0"

__all__ = [
    "CHANNELS",
    "DEFAULT_INTERVENTIONS",
    "HarmAssumptions",
    "HarmBreakdown",
    "InputDataError",
    "Intervention",
    "ReportingBands",
    "SplicedSeverity",
    "VictimProfile",
    "__version__",
    "alpha_from_tail_mean",
    "assess_payment",
    "bootstrap_quantile_intervals",
    "break_even_probability",
    "compare_families",
    "evaluate_intervention",
    "fit_spliced",
    "ftc_style_interval",
    "get_figure",
    "health_risk_band",
    "implied_total",
    "load_inputs",
    "rank_interventions",
    "reporting_probability",
    "retirement_shortfall",
    "reweight_for_reporting",
    "scenario_grid",
    "sensitivity_analysis",
    "targeting_grid",
]
