from __future__ import annotations

from etda.anomalies import detect_anomalies
from etda.cleaning import clean_dataset
from etda.frequency import dominant_frequency_peaks
from etda.models import AnalysisResult, ChannelStats, Dataset
from etda.rainflow import count_rainflow
from etda.stats import mean, rms, std_dev

FATIGUE_KINDS = {"load", "vibration", "strain", "pressure"}


def analyze_dataset(dataset: Dataset) -> AnalysisResult:
    cleaned, actions = clean_dataset(dataset)
    warnings = _dataset_warnings(dataset)
    stats: list[ChannelStats] = []
    peaks = []
    anomalies = []
    rainflow_bins = []

    for channel in dataset.channels:
        values = cleaned[channel.name]
        screening_values = _fill_for_screening(channel.values)
        channel_anomalies = detect_anomalies(channel.name, dataset.time, screening_values)
        channel_peaks = dominant_frequency_peaks(channel.name, dataset.time, values)
        channel_cycles = (
            count_rainflow(channel.name, values) if channel.kind in FATIGUE_KINDS else []
        )

        anomalies.extend(channel_anomalies)
        peaks.extend(channel_peaks)
        rainflow_bins.extend(channel_cycles)
        stats.append(
            ChannelStats(
                channel=channel.name,
                kind=channel.kind,
                unit=channel.unit,
                minimum=min(values) if values else None,
                maximum=max(values) if values else None,
                mean=mean(values),
                rms=rms(values),
                drift=(values[-1] - values[0]) if len(values) >= 2 else None,
                std_dev=std_dev(values),
                missing_count=channel.missing_count,
                anomaly_count=len(channel_anomalies),
                dominant_frequency_hz=channel_peaks[0].frequency_hz if channel_peaks else None,
                rainflow_cycle_count=sum(cycle.count for cycle in channel_cycles) or None,
            )
        )

    return AnalysisResult(
        dataset=dataset,
        cleaned_channels=cleaned,
        cleaning_actions=actions,
        stats=stats,
        frequency_peaks=peaks,
        anomalies=anomalies,
        rainflow_bins=rainflow_bins,
        warnings=warnings,
    )


def _dataset_warnings(dataset: Dataset) -> list[str]:
    warnings = []
    if dataset.time_name is None:
        warnings.append("No explicit time channel found; sample index was used as time.")
    if not dataset.channels:
        warnings.append("No numeric sensor channels were detected.")
    if len(dataset.time) < 10:
        warnings.append("Dataset is short; frequency and fatigue results are low confidence.")
    return warnings


def _fill_for_screening(values: list[float | None]) -> list[float]:
    numeric = [value for value in values if value is not None]
    fallback = mean(numeric) or 0.0
    return [fallback if value is None else value for value in values]
