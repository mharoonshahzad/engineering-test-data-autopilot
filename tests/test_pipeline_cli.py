from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from etda.cli import main
from etda.pipeline import analyze_file

ROOT = Path(__file__).resolve().parents[1]


class PipelineCLITests(unittest.TestCase):
    def test_analyze_file_writes_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            _, artifacts = analyze_file(ROOT / "examples" / "messy_test_bench.csv", tmpdir)

            self.assertTrue(artifacts.cleaned_csv.exists())
            self.assertTrue(artifacts.summary_json.exists())
            self.assertTrue(artifacts.report_md.exists())
            self.assertTrue(artifacts.report_html.exists())

    def test_cli_inspect(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            status = main(["inspect", str(ROOT / "examples" / "messy_test_bench.csv")])

        self.assertEqual(status, 0)
        self.assertIn("Channels:", stdout.getvalue())

    def test_cli_analyze(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            stdout = io.StringIO()
            with redirect_stdout(stdout):
                status = main(
                    [
                        "analyze",
                        str(ROOT / "examples" / "messy_test_bench.csv"),
                        "--out",
                        tmpdir,
                    ]
                )

            self.assertEqual(status, 0)
            self.assertTrue((Path(tmpdir) / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
