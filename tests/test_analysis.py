from __future__ import annotations

import unittest
from pathlib import Path

from etda.pipeline import inspect_file

ROOT = Path(__file__).resolve().parents[1]


class AnalysisTests(unittest.TestCase):
    def test_analyzes_demo_data(self) -> None:
        result = inspect_file(ROOT / "examples" / "messy_test_bench.csv")

        self.assertEqual(len(result.stats), 4)
        actions = {action.action for action in result.cleaning_actions}
        self.assertIn("interpolate_missing", actions)
        self.assertIn("replace_spikes", actions)
        self.assertTrue(result.anomalies)
        self.assertTrue(result.frequency_peaks)
        self.assertTrue(result.rainflow_bins)


if __name__ == "__main__":
    unittest.main()
