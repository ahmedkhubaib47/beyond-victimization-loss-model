"""Bank example: friction decision for one flagged payment.

A $75,000 wire flagged as a possible government-impersonation scam for a
78-year-old customer. Shows harm breakdown and intervention ranking with
break-even scam probabilities. Run:
    PYTHONPATH=src python examples/bank_friction_threshold.py
"""

import json

from beyond_victimization import VictimProfile, assess_payment, rank_interventions

if __name__ == "__main__":
    profile = VictimProfile(age=78, liquid_wealth=90_000.0, annual_income=38_000.0)
    harm = assess_payment(
        75_000.0, channel="wire",
        scam_type="government_impersonation", profile=profile,
    )
    print(json.dumps(harm.to_dict(), indent=2))
    ranked = rank_interventions(
        75_000.0, p_scam=0.10, channel="wire",
        scam_type="government_impersonation", profile=profile,
    )
    print(ranked[["intervention", "expected_harm_averted",
                  "expected_net_benefit", "break_even_p_scam"]].to_string(index=False))
