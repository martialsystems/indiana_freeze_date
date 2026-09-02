# Copyright (c) 2026 Martial Systems LLC

from datetime import date

from frzdate.labels import freeze_date, tmin_tenths_c_to_f


def test_32f_is_zero_c() -> None:
    assert tmin_tenths_c_to_f(0) == 32.0
    assert tmin_tenths_c_to_f(1) > 32.0
    assert tmin_tenths_c_to_f(-1) < 32.0


def test_first_fall_does_not_search_july() -> None:
    days = [
        (date(2018, 7, 4), 30.0),
        (date(2018, 8, 31), 31.0),
        (date(2018, 10, 12), 31.0),
        (date(2018, 10, 13), 28.0),
    ]
    days += [(date(2018, 9, 1) + __import__("datetime").timedelta(days=i), 50.0) for i in range(122)]
    days = [(d, 31.0 if d == date(2018, 10, 12) else t) for d, t in days]
    # Full Sep-Dec at 50 F except 12 Oct.
    start = date(2018, 9, 1)
    filled = []
    for i in range(122):
        d = start + __import__("datetime").timedelta(days=i)
        filled.append((d, 31.0 if d == date(2018, 10, 12) else 50.0))
    obs, frac, reason = freeze_date(filled, target="first_fall", year=2018)
    assert reason == "ok"
    assert obs == date(2018, 10, 12)
    assert frac >= 0.80


def test_august_freeze_is_ignored() -> None:
    start = date(2018, 9, 1)
    filled = [(date(2018, 8, 20), 28.0)]
    for i in range(122):
        d = start + __import__("datetime").timedelta(days=i)
        filled.append((d, 31.0 if d == date(2018, 11, 1) else 50.0))
    obs, _, reason = freeze_date(filled, target="first_fall", year=2018)
    assert reason == "ok"
    assert obs == date(2018, 11, 1)


def test_last_spring_is_last_hit_on_or_before_31_may() -> None:
    filled = []
    start = date(2019, 1, 1)
    end = date(2019, 5, 31)
    n = (end - start).days + 1
    for i in range(n):
        d = start + __import__("datetime").timedelta(days=i)
        t = 28.0 if d in {date(2019, 3, 1), date(2019, 4, 15), date(2019, 6, 1)} else 50.0
        filled.append((d, t))
    filled.append((date(2019, 6, 1), 28.0))
    obs, frac, reason = freeze_date(filled, target="last_spring", year=2019)
    assert reason == "ok"
    assert obs == date(2019, 4, 15)
    assert frac >= 0.80


def test_incomplete_window_drops() -> None:
    days = [(date(2018, 10, 1), 28.0)]
    obs, frac, reason = freeze_date(days, target="first_fall", year=2018)
    assert obs is None
    assert reason == "incomplete"
    assert frac < 0.80
