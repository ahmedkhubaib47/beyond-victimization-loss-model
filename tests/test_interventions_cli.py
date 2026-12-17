import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from beyond_victimization.cli import main
from beyond_victimization.inputs import InputDataError, get_figure, load_inputs
from beyond_victimization.interventions import (
    Intervention,
    break_even_probability,
    evaluate_intervention,
    rank_interventions,
    targeting_grid,
)
from beyond_victimization.report import build_report


class InterventionTests(unittest.TestCase):
    def test_break_even_falls_with_harm(self):
        hold = Intervention("hold", 0.7, 40.0, 120.0)
        self.assertLess(
            break_even_probability(hold, 100_000.0),
            break_even_probability(hold, 1_000.0),
        )

    def test_net_benefit_sign_flips_at_break_even(self):
        iv = Intervention("hold", 0.7, 40.0, 120.0)
        p_star = break_even_probability(iv, 50_000.0)
        below = evaluate_intervention(iv, p_star / 2, 50_000.0)
        above = evaluate_intervention(iv, min(p_star * 2, 1.0), 50_000.0)
        self.assertLess(below["expected_net_benefit"], 0)
        self.assertGreater(above["expected_net_benefit"], 0)

    def test_ranking_sorted_and_complete(self):
        frame = rank_interventions(50_000.0, 0.05)
        benefits = frame["expected_net_benefit"].tolist()
        self.assertEqual(benefits, sorted(benefits, reverse=True))
        self.assertEqual(len(frame), 6)

    def test_large_irreversible_payment_favors_strong_intervention(self):
        frame = rank_interventions(200_000.0, 0.20, channel="crypto")
        self.assertNotEqual(frame.iloc[0]["intervention"], "warning_banner")
        self.assertGreater(frame.iloc[0]["expected_net_benefit"], 0)

    def test_targeting_grid_shape(self):
        grid = targeting_grid()
        self.assertEqual(len(grid), 24)
        self.assertIn("any_positive_net_benefit", grid.columns)

    def test_invalid_intervention(self):
        with self.assertRaises(ValueError):
            Intervention("bad", 1.5, 0.0, 0.0)
        with self.assertRaises(ValueError):
            evaluate_intervention(Intervention("x", 0.5, 1, 1), 1.5, 100.0)


class InputTests(unittest.TestCase):
    def test_inputs_load_with_provenance(self):
        figures = load_inputs()
        self.assertGreaterEqual(len(figures), 10)
        for row in figures:
            self.assertTrue(row["url"].startswith("https://"))
            self.assertTrue(row["definition"])
        ftc = get_figure(figures, "ftc_2024_tail_share_dollars")
        self.assertAlmostEqual(ftc["value"], 0.68)

    def test_unknown_figure_raises(self):
        with self.assertRaises(InputDataError):
            get_figure(load_inputs(), "nope")

    def test_bank_multiplier_warning_present(self):
        row = get_figure(load_inputs(), "lexisnexis_bank_cost_multiplier")
        self.assertIn("never be applied", row["notes"])


class CliAndReportTests(unittest.TestCase):
    def run_cli(self, argv):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = main(argv)
        return code, buffer.getvalue()

    def test_cli_assess_json(self):
        code, out = self.run_cli(["assess", "--amount", "50000", "--channel", "crypto"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["channel"], "crypto")
        self.assertGreater(payload["total_harm"]["base"], 0)

    def test_cli_rank_and_grid_and_inputs(self):
        for argv in (["rank", "--amount", "10000"], ["grid"], ["inputs"]):
            code, out = self.run_cli(argv)
            self.assertEqual(code, 0)
            self.assertTrue(out.strip())

    def test_cli_invalid_amount_returns_2(self):
        code, _ = self.run_cli(["assess", "--amount", "-5"])
        self.assertEqual(code, 2)

    def test_cli_sensitivity_json(self):
        code, out = self.run_cli(["sensitivity", "--amount", "50000"])
        self.assertEqual(code, 0)
        rows = json.loads(out)
        self.assertEqual(len(rows), 5)
        self.assertIn("not a confidence interval", rows[0]["basis"])

    def test_report_bundle_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = build_report(tmp, amount=25_000.0, seed=99)
            for path in paths.values():
                self.assertTrue(Path(path).exists(), path)
            summary = json.loads(Path(paths["summary.json"]).read_text())
            self.assertIn("caveats", summary)
            self.assertTrue(
                any("never summed" in c for c in summary["caveats"])
            )
            markdown = Path(paths["summary.md"]).read_text()
            self.assertIn("not empirical estimates", markdown)
            self.assertIn("non-monetized", markdown)

    def test_report_reproducible_same_seed(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            build_report(a, seed=42)
            build_report(b, seed=42)
            self.assertEqual(
                Path(a, "summary.json").read_text(),
                Path(b, "summary.json").read_text(),
            )


if __name__ == "__main__":
    unittest.main()
