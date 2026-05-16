from __future__ import annotations

from etda.models import RainflowBin


def count_rainflow(channel: str, values: list[float]) -> list[RainflowBin]:
    reversals = _reversals(values)
    if len(reversals) < 3:
        return []

    stack: list[float] = []
    cycles: list[tuple[float, float, float]] = []
    for point in reversals:
        stack.append(point)
        while len(stack) >= 3:
            x = abs(stack[-2] - stack[-3])
            y = abs(stack[-1] - stack[-2])
            if y < x:
                break
            range_value = x
            mean_value = (stack[-3] + stack[-2]) / 2.0
            count = 0.5 if len(stack) == 3 else 1.0
            cycles.append((range_value, mean_value, count))
            if len(stack) == 3:
                stack.pop(0)
            else:
                last = stack.pop()
                stack.pop()
                stack.pop()
                stack.append(last)

    for index in range(len(stack) - 1):
        range_value = abs(stack[index + 1] - stack[index])
        mean_value = (stack[index + 1] + stack[index]) / 2.0
        cycles.append((range_value, mean_value, 0.5))

    return [
        RainflowBin(channel=channel, range_value=range_value, mean_value=mean_value, count=count)
        for range_value, mean_value, count in cycles
        if range_value > 0
    ]


def _reversals(values: list[float]) -> list[float]:
    if len(values) < 3:
        return list(values)
    reversals = [values[0]]
    previous_slope = 0.0
    for index in range(1, len(values)):
        slope = values[index] - values[index - 1]
        if slope == 0:
            continue
        if previous_slope != 0 and slope * previous_slope < 0:
            reversals.append(values[index - 1])
        previous_slope = slope
    reversals.append(values[-1])
    return reversals
