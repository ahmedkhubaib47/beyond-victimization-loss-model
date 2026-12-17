import unittest

import numpy as np

from beyond_victimization.harm import (
    HarmAssumptions,
    VictimProfile,
    assess_payment,
    health_risk_band,
    retirement_shortfall,
)
from beyond_victimization.reporting import (
    ReportingBands,
    ftc_style_interval,
    implied_total,
    reporting_probability,
    reweight_for_reporting,
    scenario_grid,
)


class ReportingTests(unittest.TestCase):
    def setUp(self):
        self.bands = ReportingBands(60e6, 400e6, 1_940e6)

    def test_ftc_interval_ordered_and_above_reported(self):
        interval = ftc_style_interval(self.bands)
        self.assertGreater(interval["implied_low"], interval["reported_total"])
        self.assertGreater(interval["implied_high"], interval["implied_low"])

    def test_implied_total_arithmetic(self):
        total = implied_total(ReportingBands(100, 200, 300), 0.5, 0.5, 1.0)
        self.assertAlmostEqual(total, 200 + 400 + 300)

    def test_scenario_grid_monotone_in_reporting(self):
        rows = {r["scenario"]: r["implied_total"] for r in scenario_grid(self.bands)}
        self.assertLess(rows["reported_only"], rows["high_reporting"])
        self.assertLess(rows["ftc_conservative"], rows["ftc_high"])

    def test_reporting_probability_rises_with_loss(self):
        probs = reporting_probability(np.array([100.0, 1_000.0, 10_000.0, 100_000.0]))
        self.assertTrue(np.all(np.diff(probs) > 0))
        self.assertTrue(np.all((probs > 0) & (probs <= 1)))

    def test_reweighting_inflates_count_more_than_mean(self):
        rng = np.random.default_rng(3)
        losses = rng.lognormal(7.0, 1.5, size=5_000)
        result = reweight_for_reporting(losses)
        self.assertGreater(result["implied_victim_count"], result["n_reported"])
        self.assertLess(result["implied_mean"], result["reported_mean"])
        self.assertLessEqual(result["effective_sample_size"], result["n_reported"])

    def test_invalid_rates_and_bands(self):
        with self.assertRaises(ValueError):
            implied_total(self.bands, 0.0, 0.5, 0.5)
        with self.assertRaises(ValueError):
            ReportingBands(-1, 0, 0)
        with self.assertRaises(ValueError):
            reporting_probability(np.array([0.0]))


class HarmTests(unittest.TestCase):
    def test_ranges_ordered(self):
        harm = assess_payment(50_000.0, "bank_transfer", "investment")
        for component in (
            harm.unrecovered_transfer, harm.downstream_financial,
            harm.repeat_expected, harm.family_time, harm.response_cost,
            harm.total_harm, harm.victim_harm, harm.social_resource_cost,
        ):
            self.assertLessEqual(component[0], component[1])
            self.assertLessEqual(component[1], component[2])

    def test_beyond_money_sent_exceeds_unrecovered(self):
        harm = assess_payment(50_000.0, "crypto", "investment")
        self.assertGreater(harm.total_harm[1], harm.unrecovered_transfer[1])
        self.assertGreater(harm.social_resource_cost[1], 0)

    def test_channel_reversibility_ordering(self):
        crypto = assess_payment(50_000.0, "crypto", "investment")
        card = assess_payment(50_000.0, "credit_card", "investment")
        self.assertGreater(
            crypto.unrecovered_transfer[1], card.unrecovered_transfer[1]
        )

    def test_repeat_factor_ordering(self):
        romance = assess_payment(20_000.0, "wire", "romance")
        emergency = assess_payment(20_000.0, "wire", "family_emergency")
        self.assertGreater(romance.repeat_expected[1], emergency.repeat_expected[1])

    def test_health_non_monetized_by_default(self):
        harm = assess_payment(50_000.0)
        self.assertIsNone(harm.health_monetized)
        self.assertIn(harm.health_band, ("low", "moderate", "high", "severe"))
        with_health = assess_payment(
            50_000.0,
            assumptions=HarmAssumptions(health_value_per_case=10_000.0),
        )
        self.assertIsNotNone(with_health.health_monetized)
        self.assertGreater(with_health.total_harm[1], harm.total_harm[1])

    def test_health_band_worsens_with_wealth_share(self):
        profile = VictimProfile(liquid_wealth=100_000.0)
        self.assertEqual(health_risk_band(500.0, profile), "low")
        self.assertEqual(health_risk_band(80_000.0, profile), "severe")

    def test_retirement_translation(self):
        profile = VictimProfile(annual_income=40_000.0, liquid_wealth=200_000.0)
        result = retirement_shortfall(80_000.0, profile)
        self.assertAlmostEqual(result["years_of_income_lost"], 2.0)
        self.assertAlmostEqual(result["share_of_liquid_wealth"], 0.4)
        self.assertGreater(result["annuity_equivalent_annual_loss"], 0)

    def test_fragility_bounds_and_direction(self):
        fragile = VictimProfile(age=88, liquid_wealth=5_000.0, annual_income=15_000.0)
        robust = VictimProfile(age=62, liquid_wealth=2_000_000.0, annual_income=200_000.0)
        self.assertTrue(0 <= robust.fragility < fragile.fragility <= 1)

    def test_amount_monotonicity(self):
        small = assess_payment(1_000.0, "bank_transfer", "investment")
        large = assess_payment(100_000.0, "bank_transfer", "investment")
        self.assertGreater(large.total_harm[1], small.total_harm[1])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            assess_payment(0.0)
        with self.assertRaises(ValueError):
            assess_payment(1_000.0, channel="carrier_pigeon")
        with self.assertRaises(ValueError):
            assess_payment(1_000.0, scam_type="unknown")
        with self.assertRaises(ValueError):
            VictimProfile(age=12)
        with self.assertRaises(ValueError):
            HarmAssumptions(recovery_rates={"x": (0.5, 0.4, 0.9)})

    def test_to_dict_carries_basis_label(self):
        payload = assess_payment(10_000.0).to_dict()
        self.assertIn("not empirical", payload["basis"])
        self.assertIn("health_band_non_monetized", payload)


if __name__ == "__main__":
    unittest.main()


class SensitivityTests(unittest.TestCase):
    def test_tornado_sorted_and_brackets_base(self):
        from beyond_victimization.harm import sensitivity_analysis

        rows = sensitivity_analysis(50_000, "bank_transfer", "investment")
        self.assertEqual(len(rows), 5)
        swings = [r["swing"] for r in rows]
        self.assertEqual(swings, sorted(swings, reverse=True))
        for row in rows:
            lo = min(row["total_harm_at_low"], row["total_harm_at_high"])
            hi = max(row["total_harm_at_low"], row["total_harm_at_high"])
            self.assertLessEqual(lo, row["total_harm_base"])
            self.assertLessEqual(row["total_harm_base"], hi)

    def test_recovery_low_parameter_means_higher_harm(self):
        from beyond_victimization.harm import sensitivity_analysis

        rows = sensitivity_analysis(50_000, "bank_transfer", "investment")
        recovery = next(r for r in rows if r["parameter"] == "channel_recovery_rate")
        self.assertGreater(recovery["total_harm_at_low"], recovery["total_harm_at_high"])

    def test_sensitivity_rejects_bad_amount(self):
        from beyond_victimization.harm import sensitivity_analysis

        with self.assertRaises(ValueError):
            sensitivity_analysis(-1)
