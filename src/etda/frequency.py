from __future__ import annotations

import cmath
import math

from etda.models import FrequencyPeak


def dominant_frequency_peaks(
    channel: str,
    time: list[float],
    values: list[float],
    *,
    max_peaks: int = 3,
) -> list[FrequencyPeak]:
    if len(values) < 8 or len(time) != len(values):
        return []
    sample_rate = _sample_rate(time)
    if sample_rate is None or sample_rate <= 0:
        return []

    centered = _center(values)
    spectrum = _dft_amplitudes(centered, sample_rate)
    ordered = sorted(spectrum, key=lambda item: item[1], reverse=True)
    return [
        FrequencyPeak(channel=channel, frequency_hz=freq, amplitude=amp)
        for freq, amp in ordered[:max_peaks]
        if freq > 0 and amp > 0
    ]


def _sample_rate(time: list[float]) -> float | None:
    deltas = [
        time[index + 1] - time[index]
        for index in range(len(time) - 1)
        if time[index + 1] > time[index]
    ]
    if not deltas:
        return None
    avg_delta = sum(deltas) / len(deltas)
    max_delta = max(deltas)
    min_delta = min(deltas)
    if min_delta <= 0 or max_delta / min_delta > 1.2:
        return None
    return 1.0 / avg_delta


def _center(values: list[float]) -> list[float]:
    avg = sum(values) / len(values)
    return [value - avg for value in values]


def _dft_amplitudes(values: list[float], sample_rate: float) -> list[tuple[float, float]]:
    count = len(values)
    half = count // 2
    amplitudes = []
    for k in range(1, half + 1):
        total = 0j
        for n, value in enumerate(values):
            angle = -2.0 * math.pi * k * n / count
            total += value * cmath.exp(1j * angle)
        frequency = k * sample_rate / count
        amplitude = abs(total) * 2.0 / count
        amplitudes.append((frequency, amplitude))
    return amplitudes
