# Copyright (c) 2026 Martial Systems LLC
"""Synthetic first/last 32 F dates. Does not rescue live skill."""

from __future__ import annotations

import numpy as np

from frzdate.config import (
    CORE_STATIONS,
    FALL_CONFIRM_YEAR,
    FIRST_FALL,
    LAST_SPRING,
    OPTIONAL_NWI,
    SPRING_CONFIRM_YEAR,
)
from frzdate.dates import date_from_noleap_doy
from frzdate.pack import DatePack

_COORDS = {
    "USW00014848": (41.71, -86.32, "South Bend"),
    "USW00014827": (41.12, -85.19, "Fort Wayne"),
    "USW00093819": (39.72, -86.29, "Indianapolis"),
    "USW00093817": (38.04, -87.53, "Evansville"),
    "USW00004846": (41.45, -87.00, "Valparaiso"),
}

# Typical noleap DOY: first fall (north earlier), last spring (north later).
_FALL_MEAN = {
    "USW00014848": 278,
    "USW00014827": 283,
    "USW00093819": 291,
    "USW00093817": 301,
    "USW00004846": 276,
}
_SPRING_MEAN = {
    "USW00014848": 115,
    "USW00014827": 110,
    "USW00093819": 102,
    "USW00093817": 87,
    "USW00004846": 116,
}


def _clamp_fall(doy: float) -> int:
    return int(min(365, max(244, round(doy))))


def _clamp_spring(doy: float) -> int:
    return int(min(151, max(1, round(doy))))


def build_fixture(*, seed: int = 7) -> DatePack:
    rng = np.random.default_rng(seed)
    stations = list(CORE_STATIONS) + [OPTIONAL_NWI[0]]
    rows: dict[str, list] = {
        "station_id": [],
        "name": [],
        "lat": [],
        "lon": [],
        "target": [],
        "season_year": [],
        "obs_date": [],
        "complete_frac": [],
    }
    fall_years = list(range(1991, FALL_CONFIRM_YEAR + 1))
    spring_years = list(range(1991, SPRING_CONFIRM_YEAR + 1))
    for sid, name in stations:
        lat, lon, label = _COORDS[sid]
        thin = sid == OPTIONAL_NWI[0][0]
        for y in fall_years:
            doy = _clamp_fall(_FALL_MEAN[sid] + rng.normal(0.0, 6.0))
            rows["station_id"].append(sid)
            rows["name"].append(label)
            rows["lat"].append(lat)
            rows["lon"].append(lon)
            rows["target"].append(FIRST_FALL)
            rows["season_year"].append(int(y))
            rows["obs_date"].append(date_from_noleap_doy(doy).replace(year=int(y)))
            rows["complete_frac"].append(0.45 if thin else 0.95)
        for y in spring_years:
            doy = _clamp_spring(_SPRING_MEAN[sid] + rng.normal(0.0, 6.0))
            rows["station_id"].append(sid)
            rows["name"].append(label)
            rows["lat"].append(lat)
            rows["lon"].append(lon)
            rows["target"].append(LAST_SPRING)
            rows["season_year"].append(int(y))
            rows["obs_date"].append(date_from_noleap_doy(doy).replace(year=int(y)))
            rows["complete_frac"].append(0.45 if thin else 0.95)
    # One core season under the floor: drop path.
    for i, (sid, tgt, y) in enumerate(zip(rows["station_id"], rows["target"], rows["season_year"])):
        if sid == "USW00093817" and tgt == FIRST_FALL and y == 2003:
            rows["complete_frac"][i] = 0.50
    pack = DatePack(
        station_id=np.array(rows["station_id"], dtype=object),
        name=np.array(rows["name"], dtype=object),
        lat=np.array(rows["lat"], dtype=float),
        lon=np.array(rows["lon"], dtype=float),
        target=np.array(rows["target"], dtype=object),
        season_year=np.array(rows["season_year"], dtype=int),
        obs_date=np.array(rows["obs_date"], dtype=object),
        complete_frac=np.array(rows["complete_frac"], dtype=float),
        source="fixture",
        extra={"planted": True, "thin_optional": OPTIONAL_NWI[0][0]},
    )
    return pack
