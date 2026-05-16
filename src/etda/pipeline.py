from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path

from etda.analysis import analyze_dataset
from etda.channels import infer_dataset
from etda.models import AnalysisResult, Artifacts
from etda.reader import read_raw_csv
from etda.report import write_reports


def analyze_file(
    input_file: str | Path,
    output_dir: str | Path,
    *,
    pdf: bool = False,
    overwrite: bool = False,
) -> tuple[AnalysisResult, Artifacts]:
    output = Path(output_dir)
    if output.exists() and overwrite:
        shutil.rmtree(output)
    output.mkdir(parents=True, exist_ok=True)

    table = read_raw_csv(input_file)
    dataset = infer_dataset(table)
    result = analyze_dataset(dataset)

    cleaned_csv = output / "cleaned.csv"
    summary_json = output / "summary.json"
    _write_cleaned_csv(result, cleaned_csv)
    summary_json.write_text(json.dumps(result.as_dict(), indent=2), encoding="utf-8")
    report_md, report_html, report_pdf = write_reports(result, output, pdf=pdf)

    return result, Artifacts(
        output_dir=output,
        cleaned_csv=cleaned_csv,
        summary_json=summary_json,
        report_md=report_md,
        report_html=report_html,
        report_pdf=report_pdf,
    )


def inspect_file(input_file: str | Path) -> AnalysisResult:
    table = read_raw_csv(input_file)
    dataset = infer_dataset(table)
    return analyze_dataset(dataset)


def _write_cleaned_csv(result: AnalysisResult, output_file: Path) -> None:
    fieldnames = ["time", *result.cleaned_channels.keys()]
    with output_file.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for index, time_value in enumerate(result.dataset.time):
            row = {"time": time_value}
            for channel, values in result.cleaned_channels.items():
                row[channel] = values[index]
            writer.writerow(row)
