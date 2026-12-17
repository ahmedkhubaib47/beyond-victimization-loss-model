import unittest

import numpy as np

from beyond_victimization.report import synthetic_demo_losses
from beyond_victimization.severity import (
    SplicedSeverity,
    alpha_from_tail_mean,
    bootstrap_quantile_intervals,
    compare_families,
    fit_spliced,
)


def make_model(body="lognormal", tail="pareto"):
    params = {
        "lognormal": {"mu": 7.0, "sigma": 1.5},
        "gamma": {"shape": 0.8, "scale": 3000.0},
        "weibull": {"shape": 0.7, "scale": 3000.0},
    }[body]
    tail_params = {"alpha": 1.5} if tail == "pareto" else {"xi": 0.5, "beta": 8000.0}
    return SplicedSeverity(body, params, 10_000.0, 0.08, tail, tail_params)


class SplicedMathTests(unittest.TestCase):
    def test_cdf_continuous_at_splice(self):
        for body in ("lognormal", "gamma", "weibull"):
            for tail in ("pareto", "gpd"):
                model = make_model(body, tail)
                self.assertAlmostEqual(float(model.cdf(10_000.0)), 0.92, places=10)
                self.assertAlmostEqual(
                    float(model.cdf(9_999.999)), 0.92, places=4
                )

    def test_cdf_monotone_and_bounded(self):
        model = make_model()
        grid = np.array([1, 100, 900, 5_000, 10_000, 50_000, 500_000], dtype=float)
        cdf = model.cdf(grid)
        self.assertTrue(np.all(np.diff(cdf) > 0))
        self.assertTrue(np.all((cdf >= 0) & (cdf <= 1)))

    def test_quantile_inverts_cdf(self):
        model = make_model()
        for p in (0.1, 0.5, 0.9, 0.95, 0.99):
            self.assertAlmostEqual(float(model.cdf(model.quantile(p))), p, places=6)

    def test_pdf_integrates_to_one(self):
        from scipy import integrate

        model = make_model()
        total, _ = integrate.quad(lambda x: float(model.pdf(x)), 0, np.inf, limit=200)
        self.assertAlmostEqual(total, 1.0, places=3)

    def test_pareto_tail_analytic_quantile(self):
        model = make_model()
        # p=0.96 is halfway through the 8% tail: u * (0.5)^(-1/1.5)
        expected = 10_000.0 * 0.5 ** (-1 / 1.5)
        self.assertAlmostEqual(model.quantile(0.96), expected, places=6)

    def test_expected_shortfall_exceeds_threshold_and_rises(self):
        model = make_model()
        es10 = model.expected_shortfall(10_000.0, wealth_cap=2_000_000.0)
        es100 = model.expected_shortfall(100_000.0, wealth_cap=2_000_000.0)
        self.assertGreater(es10, 10_000.0)
        self.assertGreater(es100, es10)

    def test_dollar_share_bounds_and_ordering(self):
        model = make_model()
        share10 = model.dollar_share_above(10_000.0, wealth_cap=2_000_000.0)
        share100 = model.dollar_share_above(100_000.0, wealth_cap=2_000_000.0)
        self.assertTrue(0 < share100 < share10 < 1)

    def test_wealth_cap_bounds_mean(self):
        model = SplicedSeverity(
            "lognormal", {"mu": 7.0, "sigma": 1.5}, 10_000.0, 0.08,
            "pareto", {"alpha": 0.8},
        )
        capped = model.mean(wealth_cap=500_000.0)
        self.assertTrue(np.isfinite(capped))
        self.assertLess(capped, 500_000.0)

    def test_summary_keys(self):
        row = make_model().summary()
        for key in ("median", "p99", "es_above_10000", "dollar_share_above_100000"):
            self.assertIn(key, row)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            SplicedSeverity("lognormal", {"mu": 7, "sigma": 1}, -1, 0.1,
                            "pareto", {"alpha": 1.5})
        with self.assertRaises(ValueError):
            SplicedSeverity("lognormal", {"mu": 7, "sigma": 1}, 10_000, 1.5,
                            "pareto", {"alpha": 1.5})
        with self.assertRaises(ValueError):
            make_model().quantile(1.0)
        with self.assertRaises(ValueError):
            alpha_from_tail_mean(5_000.0, 10_000.0)

    def test_alpha_identity_and_sensitivity(self):
        # alpha = m/(m-u); a 10% higher tail mean moves alpha materially,
        # which is exactly why it is not an estimate.
        self.assertAlmostEqual(alpha_from_tail_mean(310_000.0, 100_000.0),
                               310 / 210, places=10)
        self.assertLess(alpha_from_tail_mean(341_000.0, 100_000.0),
                        alpha_from_tail_mean(310_000.0, 100_000.0))


class FitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.losses = synthetic_demo_losses(n=20_000, seed=7)

    def test_fit_recovers_tail_share_roughly(self):
        model = fit_spliced(self.losses, 10_000.0)
        empirical = float(np.mean(self.losses >= 10_000.0))
        self.assertAlmostEqual(model.p_tail, empirical, places=10)

    def test_compare_families_all_rows_finite_aic(self):
        rows = compare_families(self.losses, 10_000.0)
        self.assertEqual(len(rows), 6)
        for row in rows:
            self.assertTrue(np.isfinite(row["aic"]))
            self.assertGreater(row["p99"], row["median"])

    def test_bootstrap_intervals_ordered_and_seeded(self):
        first = bootstrap_quantile_intervals(
            self.losses, n_bootstrap=40, seed=123
        )
        second = bootstrap_quantile_intervals(
            self.losses, n_bootstrap=40, seed=123
        )
        self.assertEqual(first, second)
        for interval in first.values():
            self.assertLessEqual(interval["low"], interval["median"])
            self.assertLessEqual(interval["median"], interval["high"])

    def test_fit_rejects_bad_data(self):
        with self.assertRaises(ValueError):
            fit_spliced(np.array([100.0] * 10))
        with self.assertRaises(ValueError):
            fit_spliced(np.concatenate([np.full(100, 100.0), [-5.0]]))


if __name__ == "__main__":
    unittest.main()
