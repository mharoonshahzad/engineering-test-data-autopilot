from __future__ import annotations

import unittest

from etda.rainflow import count_rainflow


class RainflowTests(unittest.TestCase):
    def test_counts_reversal_cycles(self) -> None:
        cycles = count_rainflow("load", [0.0, 10.0, -5.0, 8.0, -2.0, 0.0])

        self.assertTrue(cycles)
        self.assertGreater(sum(cycle.count for cycle in cycles), 0)
        self.assertTrue(all(cycle.range_value > 0 for cycle in cycles))


if __name__ == "__main__":
    unittest.main()
