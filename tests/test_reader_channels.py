from __future__ import annotations

import unittest
from pathlib import Path

from etda.channels import infer_dataset
from etda.reader import read_raw_csv

ROOT = Path(__file__).resolve().parents[1]


class ReaderChannelTests(unittest.TestCase):
    def test_reads_messy_csv_and_infers_channels(self) -> None:
        table = read_raw_csv(ROOT / "examples" / "messy_test_bench.csv")
        dataset = infer_dataset(table)

        self.assertEqual(table.skipped_rows, 3)
        self.assertEqual(dataset.time_name, "Time [s]")
        kinds = {channel.name: channel.kind for channel in dataset.channels}
        self.assertEqual(kinds["Temp_A [C]"], "temperature")
        self.assertEqual(kinds["Load Cell [N]"], "load")
        self.assertEqual(kinds["Accel_Z [g]"], "vibration")
        self.assertEqual(kinds["Strain_1 [microstrain]"], "strain")


if __name__ == "__main__":
    unittest.main()
