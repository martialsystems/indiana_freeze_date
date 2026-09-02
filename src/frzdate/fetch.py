# Copyright (c) 2026 Martial Systems LLC
"""Live GHCND TMIN. Empty core stops. Thin optional NWI is logged and dropped."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

import numpy as np

from frzdate.config import (
    COMPLETE_FRAC,
    CORE_IDS,
    CORE_STATIONS,
    FIRST_FALL,
    LAST_SPRING,
    MIN_TRAIN_SEASONS,
    OPTIONAL_NWI,
    TARGETS,
)
from frzdate.errors import FetchError
from frzdate.ghcnd import load_station_inventory, load_station_tmin
from frzdate.http import get_bytes
from frzdate.labels import freeze_date, season_years_in
from frzdate.pack import DatePack
from frzdate.split import TRAIN, role


def _meta_for(sid: str, inventory: dict[str, dict[str, Any]], fallback_name: str) -> dict[str, Any]:
    rec = inventory.get(sid) or {}
    return {
        "station_id": sid,
        "name": rec.get("name") or fallback_name,
        "lat": float(rec.get("lat") or 0.0),
        "lon": float(rec.get("lon") or 0.0),
    }


def _rows_for_station(
    *,
    sid: str,
    name: str,
    lat: float,
    lon: float,
    days: list,
    floor: float = COMPLETE_FRAC,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    holes: dict[str, Any] = {"station_id": sid, "incomplete": [], "no_freeze": []}
    rows: list[dict[str, Any]] = []
    for target in TARGETS:
        for year in sorted(season_years_in(days, target)):
            obs, frac, reason = freeze_date(days, target=target, year=int(year), floor=floor)
            if reason == "incomplete":
                holes["incomplete"].append({"target": target, "year": int(year), "complete_frac": frac})
                continue
            if reason == "no_freeze_in_window":
                holes["no_freeze"].append({"target": target, "year": int(year), "complete_frac": frac})
                continue
            rows.append(
                {
                    "station_id": sid,
                    "name": name,
                    "lat": lat,
                    "lon": lon,
                    "target": target,
                    "season_year": int(year),
                    "obs_date": obs,
                    "complete_frac": float(frac),
                }
            )
    return rows, holes


def _train_counts(rows: list[dict[str, Any]]) -> dict[str, int]:
    counts = {FIRST_FALL: 0, LAST_SPRING: 0}
    for r in rows:
        if role(r["target"], r["season_year"]) == TRAIN:
            counts[r["target"]] += 1
    return counts


def fetch_live(*, cache_dir: Path, getter: Callable[[str], bytes] = get_bytes) -> tuple[DatePack, dict[str, Any]]:
    cache_dir.mkdir(parents=True, exist_ok=True)
    inventory = load_station_inventory(cache_dir, getter=getter)
    all_rows: list[dict[str, Any]] = []
    holes: list[dict[str, Any]] = []
    used_optional: str | None = None

    for sid, name in CORE_STATIONS:
        try:
            days = load_station_tmin(sid, cache_dir, getter=getter)
        except FetchError:
            raise FetchError(f"empty GHCND TMIN for required core {sid}") from None
        meta = _meta_for(sid, inventory, name)
        rows, hole = _rows_for_station(sid=sid, name=meta["name"], lat=meta["lat"], lon=meta["lon"], days=days)
        counts = _train_counts(rows)
        if counts[FIRST_FALL] < MIN_TRAIN_SEASONS or counts[LAST_SPRING] < MIN_TRAIN_SEASONS:
            raise FetchError(
                f"core {sid} TMIN too thin for median: train n={counts}"
            )
        all_rows.extend(rows)
        holes.append(hole)

    for sid, name in OPTIONAL_NWI:
        try:
            days = load_station_tmin(sid, cache_dir, getter=getter)
        except FetchError as exc:
            holes.append({"station_id": sid, "dropped": True, "reason": str(exc)})
            continue
        meta = _meta_for(sid, inventory, name)
        rows, hole = _rows_for_station(sid=sid, name=meta["name"], lat=meta["lat"], lon=meta["lon"], days=days)
        counts = _train_counts(rows)
        hole["train_n"] = counts
        if counts[FIRST_FALL] < MIN_TRAIN_SEASONS or counts[LAST_SPRING] < MIN_TRAIN_SEASONS:
            hole["dropped"] = True
            hole["reason"] = "TMIN thin"
            holes.append(hole)
            continue
        if used_optional is None:
            all_rows.extend(rows)
            used_optional = sid
            hole["dropped"] = False
            holes.append(hole)
        else:
            hole["dropped"] = True
            hole["reason"] = f"already using {used_optional}"
            holes.append(hole)

    if not all_rows:
        raise FetchError("no complete station-seasons after TMIN QC")
    missing_cores = set(CORE_IDS) - {r["station_id"] for r in all_rows}
    if missing_cores:
        raise FetchError(f"required cores missing after QC: {sorted(missing_cores)}")

    pack = DatePack(
        station_id=np.array([r["station_id"] for r in all_rows], dtype=object),
        name=np.array([r["name"] for r in all_rows], dtype=object),
        lat=np.array([r["lat"] for r in all_rows], dtype=float),
        lon=np.array([r["lon"] for r in all_rows], dtype=float),
        target=np.array([r["target"] for r in all_rows], dtype=object),
        season_year=np.array([r["season_year"] for r in all_rows], dtype=int),
        obs_date=np.array([r["obs_date"] for r in all_rows], dtype=object),
        complete_frac=np.array([r["complete_frac"] for r in all_rows], dtype=float),
        source="live",
        extra={"used_optional": used_optional, "holes": holes, "element": "TMIN"},
    )
    meta = {
        "n_stations": pack.n_stations,
        "n_rows": pack.n_rows,
        "product": "GHCND TMIN",
        "units": "F",
        "threshold_f": 32.0,
        "used_optional": used_optional,
        "holes": holes,
        "cache_dir": str(cache_dir),
    }
    return pack, meta
