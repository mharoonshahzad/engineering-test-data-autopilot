from __future__ import annotations

import importlib.util
from dataclasses import asdict, dataclass


@dataclass
class DependencyStatus:
    name: str
    available: bool
    purpose: str

    def as_dict(self):
        return asdict(self)


def check_dependencies() -> list[DependencyStatus]:
    return [
        _module("numpy", "Fast numerical arrays and FFT acceleration"),
        _module("pandas", "Large CSV ingestion and data-frame workflows"),
        _module("scipy", "Advanced signal filtering and spectral analysis"),
        _module("rainflow", "Reference rainflow counting implementation"),
        _module("reportlab", "PDF report generation"),
    ]


def _module(name: str, purpose: str) -> DependencyStatus:
    return DependencyStatus(
        name=name,
        available=importlib.util.find_spec(name) is not None,
        purpose=purpose,
    )
