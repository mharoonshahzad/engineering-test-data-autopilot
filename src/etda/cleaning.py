from __future__ import annotations

from etda.models import Channel, CleaningAction, Dataset
from etda.stats import mad, median


def clean_dataset(dataset: Dataset) -> tuple[dict[str, list[float]], list[CleaningAction]]:
    cleaned: dict[str, list[float]] = {}
    actions: list[CleaningAction] = []

    for channel in dataset.channels:
        interpolated, missing_count = _interpolate_missing(channel.values)
        if missing_count:
            actions.append(
                CleaningAction(
                    channel=channel.name,
                    action="interpolate_missing",
                    count=missing_count,
                    detail="Linear interpolation with edge fill.",
                )
            )

        despiked, spike_count = _replace_spikes(interpolated)
        if spike_count:
            actions.append(
                CleaningAction(
                    channel=channel.name,
                    action="replace_spikes",
                    count=spike_count,
                    detail="Robust MAD threshold with neighbor interpolation.",
                )
            )

        cleaned[channel.name] = _smooth_if_needed(channel, despiked)
    return cleaned, actions


def _interpolate_missing(values: list[float | None]) -> tuple[list[float], int]:
    numeric = [value for value in values if value is not None]
    fallback = numeric[0] if numeric else 0.0
    result = [fallback if value is None else value for value in values]
    missing_count = sum(value is None for value in values)

    for index, value in enumerate(values):
        if value is not None:
            continue
        left = _nearest_left(result, values, index)
        right = _nearest_right(result, values, index)
        if left is not None and right is not None:
            left_index, left_value = left
            right_index, right_value = right
            fraction = (index - left_index) / (right_index - left_index)
            result[index] = left_value + fraction * (right_value - left_value)
        elif left is not None:
            result[index] = left[1]
        elif right is not None:
            result[index] = right[1]
    return result, missing_count


def _replace_spikes(values: list[float]) -> tuple[list[float], int]:
    if len(values) < 5:
        return list(values), 0
    center = median(values) or 0.0
    scale = mad(values)
    if scale == 0:
        return list(values), 0

    threshold = 8.0 * 1.4826 * scale
    result = list(values)
    count = 0
    for index, value in enumerate(values):
        if abs(value - center) <= threshold:
            continue
        left = result[index - 1] if index > 0 else value
        right = result[index + 1] if index < len(values) - 1 else left
        result[index] = (left + right) / 2.0
        count += 1
    return result, count


def _smooth_if_needed(channel: Channel, values: list[float]) -> list[float]:
    if channel.kind not in {"temperature", "pressure"} or len(values) < 5:
        return values
    return _moving_average(values, window=3)


def _moving_average(values: list[float], window: int) -> list[float]:
    half = window // 2
    result = []
    for index in range(len(values)):
        start = max(0, index - half)
        end = min(len(values), index + half + 1)
        result.append(sum(values[start:end]) / (end - start))
    return result


def _nearest_left(
    result: list[float],
    raw: list[float | None],
    index: int,
) -> tuple[int, float] | None:
    for probe in range(index - 1, -1, -1):
        if raw[probe] is not None:
            return probe, result[probe]
    return None


def _nearest_right(
    result: list[float],
    raw: list[float | None],
    index: int,
) -> tuple[int, float] | None:
    for probe in range(index + 1, len(raw)):
        if raw[probe] is not None:
            return probe, result[probe]
    return None
