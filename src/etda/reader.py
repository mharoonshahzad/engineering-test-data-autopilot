from __future__ import annotations

import csv
from pathlib import Path

from etda.models import RawTable


def read_raw_csv(path: str | Path) -> RawTable:
    source = Path(path)
    lines = source.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    header_index = _find_header_index(lines)
    if header_index is None:
        raise ValueError(f"Could not find a usable CSV header in {source}.")

    sample = "\n".join(lines[header_index : header_index + 10])
    delimiter = _detect_delimiter(sample)
    reader = csv.DictReader(lines[header_index:], delimiter=delimiter)
    if reader.fieldnames is None:
        raise ValueError(f"{source} does not contain a header row.")

    headers = [_clean_header(header) for header in reader.fieldnames]
    reader.fieldnames = headers
    rows = [
        {key: (value or "").strip() for key, value in row.items() if key is not None}
        for row in reader
        if row and any(value not in (None, "") for value in row.values())
    ]
    return RawTable(
        source=source,
        headers=headers,
        rows=rows,
        skipped_rows=header_index,
        delimiter=delimiter,
    )


def _find_header_index(lines: list[str]) -> int | None:
    for index, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        delimiter = _detect_delimiter(stripped)
        cells = [cell.strip() for cell in stripped.split(delimiter)]
        if len(cells) < 2:
            continue
        alpha_cells = sum(any(char.isalpha() for char in cell) for cell in cells)
        if alpha_cells >= 2:
            return index
    return None


def _detect_delimiter(sample: str) -> str:
    try:
        return csv.Sniffer().sniff(sample, delimiters=",;\t").delimiter
    except csv.Error:
        return "," if sample.count(",") >= sample.count("\t") else "\t"


def _clean_header(header: str) -> str:
    return " ".join(header.strip().split())
