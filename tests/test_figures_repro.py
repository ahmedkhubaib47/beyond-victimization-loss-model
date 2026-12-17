"""Figure generation and reproducibility tests."""

import hashlib
import tempfile
import unittest
from pathlib import Path

from beyond_victimization.figures import make_figures


def _hashes(paths):
    return {k: hashlib.sha256(Path(v).read_bytes()).hexdigest()
            for k, v in paths.items()}


class TestFigures(unittest.TestCase):
    def test_figures_generated_and_deterministic(self):
        with tempfile.TemporaryDirectory() as a, \
                tempfile.TemporaryDirectory() as b:
            first = make_figures(a, seed=20261217)
            second = make_figures(b, seed=20261217)
            self.assertEqual(len(first), 4)
            for path in first.values():
                text = Path(path).read_text(encoding="utf-8")
                self.assertIn("<svg", text)
                self.assertGreater(len(text), 1000)
            self.assertEqual(_hashes(first), _hashes(second))

    def test_figure_titles_carry_scenario_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = make_figures(tmp, seed=20261217)
            joined = " ".join(
                Path(p).read_text(encoding="utf-8") for p in paths.values())
            self.assertIn("synthetic", joined.lower())
            self.assertIn("scenario", joined.lower())


if __name__ == "__main__":
    unittest.main()
