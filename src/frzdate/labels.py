# Copyright (c) 2026 Martial Systems LLC
"""First fall / last spring 32 F from daily TMIN. Windows are pinned."""

from __future__ import annotations

from datetime import date
from typing import Iterable

from frzdate.config import (
    COMPLETE_FRAC,
    FALL_END,
    FALL_START,
    FIRST_FALL,
    LAST_SPRING,
    SPRING_END,
    SPRING_START,
    THRESHOLD_F,
)

Daily = list[tuple[date, float]]


def tmin_tenths_c_to_f(raw: float) -> float:
    return (float(raw) / 10.0) * 9.0 / 5.0 + 32.0


def window_bounds(target: str, year: int) -> tuple[date, date]:
    if target == FIRST_FALL:
        return date(year, *FALL_START), date(year, *FALL_END)
    if target == LAST_SPRING:
        return date(year, *SPRING_START), date(year, *SPRING_END)
    raise ValueError(f"unknown target {target}")


def window_len(target: str, year: int) -> int:
    a, b = window_bounds(target, year)
    return (b - a).days + 1


def _min_by_day(days: Iterable[tuple[date, float]]) -> dict[date, float]:
    out: dict[date, float] = {}
    for d, t in days:
        prev = out.get(d)
        out[d] = t if prev is None else min(prev, t)
    return out


def freeze_date(
    days: Daily,
    *,
    target: str,
    year: int,
    floor: float = COMPLETE_FRAC,
    threshold_f: float = THRESHOLD_F,
) -> tuple[date | None, float, str]:
    """Return (date or None, completeness, reason). July is never searched."""
    start, end = window_bounds(target, year)
    expected = (end - start).days + 1
    by_day = _min_by_day((d, t) for d, t in days if start <= d <= end)
    frac = len(by_day) / float(expected) if expected else 0.0
    if frac < floor:
        return None, frac, "incomplete"
    hits = [d for d, t in sorted(by_day.items()) if t <= threshold_f]
    if not hits:
        return None, frac, "no_freeze_in_window"
    if target == FIRST_FALL:
        return hits[0], frac, "ok"
    return hits[-1], frac, "ok"


def season_years_in(days: Daily, target: str) -> set[int]:
    years: set[int] = set()
    for d, _ in days:
        if target == FIRST_FALL and d.month >= FALL_START[0]:
            years.add(d.year)
        elif target == LAST_SPRING and d.month <= SPRING_END[0]:
            years.add(d.year)
    return years
