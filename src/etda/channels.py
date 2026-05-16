from __future__ import annotations

import re

from etda.models import Channel, Dataset, RawTable

KIND_PATTERNS = {
    "time": ("time", "timestamp", "sec", "seconds", "elapsed"),
    "temperature": ("temp", "temperature", "thermocouple", "tc_"),
    "load": ("load", "force", "cell", "kn", "newton"),
    "vibration": ("accel", "acceleration", "vibration", "g rms", "g]"),
    "strain": ("strain", "microstrain", "gage", "gauge"),
    "pressure": ("pressure", "bar", "psi", "kpa", "mpa"),
    "speed": ("rpm", "speed", "velocity"),
    "voltage": ("volt", "voltage", "v]"),
}


def infer_dataset(table: RawTable) -> Dataset:
    numeric_columns = _numeric_columns(table)
    time_name = _detect_time_column(table.headers, numeric_columns)
    sample_count = len(table.rows)
    time = _build_time(table, time_name, sample_count)

    channels = []
    for header in table.headers:
        if header == time_name or header not in numeric_columns:
            continue
        values = numeric_columns[header]
        missing = sum(value is None for value in values)
        channels.append(
            Channel(
                name=header,
                normalized_name=normalize_name(header),
                kind=classify_channel(header),
                unit=extract_unit(header),
                values=values,
                sample_count=sample_count,
                missing_count=missing,
            )
        )

    return Dataset(
        source=table.source,
        time_name=time_name,
        time=time,
        channels=channels,
        metadata={
            "skipped_rows": table.skipped_rows,
            "delimiter": table.delimiter,
            "raw_headers": table.headers,
        },
    )


def normalize_name(name: str) -> str:
    normalized = re.sub(r"\[[^\]]+\]|\([^)]+\)", "", name)
    normalized = re.sub(r"[^a-zA-Z0-9]+", "_", normalized)
    return normalized.strip("_").casefold()


def extract_unit(name: str) -> str:
    match = re.search(r"\[([^\]]+)\]|\(([^)]+)\)", name)
    if not match:
        return ""
    return (match.group(1) or match.group(2) or "").strip()


def classify_channel(name: str) -> str:
    lowered = name.casefold()
    for kind, patterns in KIND_PATTERNS.items():
        if any(pattern in lowered for pattern in patterns):
            return kind
    return "measurement"


def _numeric_columns(table: RawTable) -> dict[str, list[float | None]]:
    columns: dict[str, list[float | None]] = {header: [] for header in table.headers}
    for row in table.rows:
        for header in table.headers:
            columns[header].append(_parse_float(row.get(header, "")))
    return {
        header: values
        for header, values in columns.items()
        if sum(value is not None for value in values) >= max(2, len(values) // 2)
    }


def _detect_time_column(
    headers: list[str],
    numeric_columns: dict[str, list[float | None]],
) -> str | None:
    candidates = []
    for header in headers:
        if header not in numeric_columns:
            continue
        values = [value for value in numeric_columns[header] if value is not None]
        monotonic = all(values[index] < values[index + 1] for index in range(len(values) - 1))
        if classify_channel(header) == "time" and monotonic:
            return header
        if monotonic:
            candidates.append(header)
    return candidates[0] if candidates else None


def _build_time(table: RawTable, time_name: str | None, sample_count: int) -> list[float]:
    if time_name is None:
        return [float(index) for index in range(sample_count)]
    values = []
    for row in table.rows:
        parsed = _parse_float(row.get(time_name, ""))
        values.append(parsed if parsed is not None else float(len(values)))
    return values


def _parse_float(value: str | None) -> float | None:
    if value is None:
        return None
    text = value.strip().replace(",", "")
    if text in ("", "NA", "N/A", "nan", "NaN", "--"):
        return None
    try:
        return float(text)
    except ValueError:
        return None
