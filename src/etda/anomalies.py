from __future__ import annotations

from etda.models import Anomaly
from etda.stats import mad, median


def detect_anomalies(
    channel: str,
    time: list[float],
    values: list[float],
    *,
    threshold: float = 6.0,
) -> list[Anomaly]:
    if len(values) < 5:
        return []
    center = median(values)
    scale = mad(values)
    if center is None or scale == 0:
        return []
    robust_sigma = 1.4826 * scale
    anomalies = []
    for index, value in enumerate(values):
        score = abs(value - center) / robust_sigma
        if score >= threshold:
            anomalies.append(
                Anomaly(
                    channel=channel,
                    index=index,
                    time=time[index],
                    value=value,
                    score=score,
                    reason="robust_mad_outlier",
                )
            )
    return anomalies
