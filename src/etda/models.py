from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class RawTable:
    source: Path
    headers: list[str]
    rows: list[dict[str, str]]
    skipped_rows: int
    delimiter: str


@dataclass
class Channel:
    name: str
    normalized_name: str
    kind: str
    unit: str
    values: list[float | None]
    sample_count: int
    missing_count: int

    def numeric_values(self) -> list[float]:
        return [value for value in self.values if value is not None]

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Dataset:
    source: Path
    time_name: str | None
    time: list[float]
    channels: list[Channel]
    metadata: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {
            "source": str(self.source),
            "time_name": self.time_name,
            "sample_count": len(self.time),
            "channels": [channel.as_dict() for channel in self.channels],
            "metadata": self.metadata,
        }


@dataclass
class CleaningAction:
    channel: str
    action: str
    count: int
    detail: str

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ChannelStats:
    channel: str
    kind: str
    unit: str
    minimum: float | None
    maximum: float | None
    mean: float | None
    rms: float | None
    drift: float | None
    std_dev: float | None
    missing_count: int
    anomaly_count: int
    dominant_frequency_hz: float | None
    rainflow_cycle_count: float | None

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class FrequencyPeak:
    channel: str
    frequency_hz: float
    amplitude: float

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Anomaly:
    channel: str
    index: int
    time: float
    value: float
    score: float
    reason: str

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class RainflowBin:
    channel: str
    range_value: float
    mean_value: float
    count: float

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class AnalysisResult:
    dataset: Dataset
    cleaned_channels: dict[str, list[float]]
    cleaning_actions: list[CleaningAction]
    stats: list[ChannelStats]
    frequency_peaks: list[FrequencyPeak]
    anomalies: list[Anomaly]
    rainflow_bins: list[RainflowBin]
    warnings: list[str]

    def as_dict(self) -> dict[str, Any]:
        return {
            "dataset": self.dataset.as_dict(),
            "cleaning_actions": [action.as_dict() for action in self.cleaning_actions],
            "stats": [stat.as_dict() for stat in self.stats],
            "frequency_peaks": [peak.as_dict() for peak in self.frequency_peaks],
            "anomalies": [anomaly.as_dict() for anomaly in self.anomalies],
            "rainflow_bins": [cycle.as_dict() for cycle in self.rainflow_bins],
            "warnings": self.warnings,
        }


@dataclass
class Artifacts:
    output_dir: Path
    cleaned_csv: Path
    summary_json: Path
    report_md: Path
    report_html: Path
    report_pdf: Path | None

    def as_dict(self) -> dict[str, str | None]:
        return {
            "output_dir": str(self.output_dir),
            "cleaned_csv": str(self.cleaned_csv),
            "summary_json": str(self.summary_json),
            "report_md": str(self.report_md),
            "report_html": str(self.report_html),
            "report_pdf": str(self.report_pdf) if self.report_pdf else None,
        }
