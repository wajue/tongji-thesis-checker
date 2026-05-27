from __future__ import annotations

import re
from collections.abc import Iterable

CHINESE_DIGITS = {
    "零": 0,
    "一": 1,
    "二": 2,
    "两": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
}


def chinese_to_int(value: str) -> int | None:
    value = value.strip()
    if value.isdigit():
        return int(value)
    if not value:
        return None
    if value == "十":
        return 10
    if "十" in value:
        left, _, right = value.partition("十")
        tens = CHINESE_DIGITS.get(left, 1) if left else 1
        ones = CHINESE_DIGITS.get(right, 0) if right else 0
        return tens * 10 + ones
    return CHINESE_DIGITS.get(value)


def expand_reference_numbers(raw: str) -> set[int]:
    numbers: set[int] = set()
    for part in re.split(r"[,，、;；]\s*", raw):
        part = part.strip()
        if not part:
            continue
        if "-" in part or "–" in part:
            sep = "-" if "-" in part else "–"
            start, _, end = part.partition(sep)
            if start.strip().isdigit() and end.strip().isdigit():
                numbers.update(range(int(start), int(end) + 1))
            continue
        if part.isdigit():
            numbers.add(int(part))
    return numbers


def duplicates(values: Iterable[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    return {value: count for value, count in counts.items() if count > 1}


def expected_sequence(numbers: list[int]) -> list[int]:
    if not numbers:
        return []
    return list(range(1, max(numbers) + 1))
