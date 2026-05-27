from __future__ import annotations


def cm(value) -> float | None:
    if value is None:
        return None
    return round(value.cm, 2)


def pt(value) -> float | None:
    if value is None:
        return None
    return round(value.pt, 2)


def close(actual: float | None, expected: float, tolerance: float = 0.08) -> bool:
    return actual is not None and abs(actual - expected) <= tolerance
