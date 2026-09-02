# Copyright (c) 2026 Martial Systems LLC
"""Median (train-era 1991-2020) vs last year. MAE in days leads."""

from __future__ import annotations

from collections import defaultdict
from datetime import date
from typing import Any

import numpy as np

from frzdate.config import (
    CLIMATE_FIRST,
    CLIMATE_LAST,
    COMPLETE_FRAC,
    CORE_IDS,
    FIRST_FALL,
    LAST_SPRING,
    TARGETS,
)
from frzdate.dates import date_from_noleap_doy, error_days, iso, noleap_doy, yday
from frzdate.pack import DatePack
from frzdate.split import CONFIRM, HOLDOUT, TRAIN, assert_split, role


def _keep_complete(pack: DatePack) -> np.ndarray:
    return np.asarray(pack.complete_frac, dtype=float) >= COMPLETE_FRAC


def _median_dates(pack: DatePack, keep: np.ndarray) -> dict[tuple[str, str], date]:
    buckets: dict[tuple[str, str], list[int]] = defaultdict(list)
    for i in np.flatnonzero(keep):
        sid = str(pack.station_id[i])
        tgt = str(pack.target[i])
        year = int(pack.season_year[i])
        if role(tgt, year) != TRAIN:
            continue
        if year < CLIMATE_FIRST or year > CLIMATE_LAST:
            continue
        buckets[(sid, tgt)].append(noleap_doy(pack.obs_date[i]))
    out: dict[tuple[str, str], date] = {}
    for key, vals in buckets.items():
        if not vals:
            continue
        out[key] = date_from_noleap_doy(float(np.median(np.asarray(vals, dtype=float))))
    return out


def _lookup(pack: DatePack, keep: np.ndarray) -> dict[tuple[str, str, int], date]:
    out: dict[tuple[str, str, int], date] = {}
    for i in np.flatnonzero(keep):
        out[(str(pack.station_id[i]), str(pack.target[i]), int(pack.season_year[i]))] = pack.obs_date[i]
    return out


def _stats(err: list[int]) -> dict[str, float]:
    a = np.asarray(err, dtype=float)
    if a.size == 0:
        return {"n": 0, "mae_days": float("nan"), "rmse_days": float("nan"), "bias_days": float("nan")}
    return {
        "n": int(a.size),
        "mae_days": float(np.mean(np.abs(a))),
        "rmse_days": float(np.sqrt(np.mean(a * a))),
        "bias_days": float(np.mean(a)),
    }


def _row_payload(
    *,
    pack: DatePack,
    i: int,
    median: date,
    last: date,
    split: str,
) -> dict[str, Any]:
    obs = pack.obs_date[i]
    e_med = error_days(median, obs)
    e_ly = error_days(last, obs)
    return {
        "station_id": str(pack.station_id[i]),
        "name": str(pack.name[i]),
        "lat": float(pack.lat[i]),
        "lon": float(pack.lon[i]),
        "target": str(pack.target[i]),
        "season_year": int(pack.season_year[i]),
        "split": split,
        "obs": iso(obs),
        "obs_yday": yday(obs),
        "median": f"{median.month:02d}-{median.day:02d}",
        "median_noleap_doy": noleap_doy(median),
        "last_year": iso(last),
        "last_year_noleap_doy": noleap_doy(last),
        "err_median_days": int(e_med),
        "err_last_year_days": int(e_ly),
        "last_year_beats_median": abs(e_ly) < abs(e_med),
        "complete_frac": float(pack.complete_frac[i]),
        "_median_date": median,
        "_last_date": last,
        "_obs_date": obs,
    }


def score_pack(pack: DatePack) -> dict[str, Any]:
    keep = _keep_complete(pack)
    dropped = int((~keep).sum())
    medians = _median_dates(pack, keep)
    lookup = _lookup(pack, keep)
    assert_split(confirm_in_train=False, confirm_in_median=False, random_split=False)

    hold_rows: list[dict[str, Any]] = []
    conf_rows: list[dict[str, Any]] = []
    skipped_no_last: list[dict[str, Any]] = []
    for i in np.flatnonzero(keep):
        sid = str(pack.station_id[i])
        tgt = str(pack.target[i])
        year = int(pack.season_year[i])
        r = role(tgt, year)
        if r not in {HOLDOUT, CONFIRM}:
            continue
        med = medians.get((sid, tgt))
        last = lookup.get((sid, tgt, year - 1))
        if med is None:
            continue
        if last is None:
            skipped_no_last.append({"station_id": sid, "target": tgt, "season_year": year, "split": r})
            continue
        payload = _row_payload(pack=pack, i=i, median=med, last=last, split=r)
        if r == HOLDOUT:
            hold_rows.append(payload)
        else:
            conf_rows.append(payload)

    def _block(rows: list[dict[str, Any]], *, cores_only: bool) -> dict[str, Any]:
        use = [x for x in rows if (x["station_id"] in CORE_IDS) or not cores_only]
        by_tgt: dict[str, dict[str, Any]] = {}
        for tgt in TARGETS:
            sub = [x for x in use if x["target"] == tgt]
            by_tgt[tgt] = {
                "median": _stats([x["err_median_days"] for x in sub]),
                "last_year": _stats([x["err_last_year_days"] for x in sub]),
                "n_last_year_beats": int(sum(1 for x in sub if x["last_year_beats_median"])),
                "n": len(sub),
            }
        by_st: dict[str, dict[str, Any]] = {}
        for sid in sorted({x["station_id"] for x in use}):
            name = next(x["name"] for x in use if x["station_id"] == sid)
            cell: dict[str, Any] = {"name": name, "station_id": sid}
            for tgt in TARGETS:
                sub = [x for x in use if x["station_id"] == sid and x["target"] == tgt]
                cell[tgt] = {
                    "median": _stats([x["err_median_days"] for x in sub]),
                    "last_year": _stats([x["err_last_year_days"] for x in sub]),
                    "n_last_year_beats": int(sum(1 for x in sub if x["last_year_beats_median"])),
                    "n": len(sub),
                }
            by_st[sid] = cell
        last_year_beats_both = all(
            by_tgt[t]["last_year"]["mae_days"] < by_tgt[t]["median"]["mae_days"]
            for t in TARGETS
            if by_tgt[t]["n"]
        )
        last_year_loses_both = all(
            by_tgt[t]["last_year"]["mae_days"] >= by_tgt[t]["median"]["mae_days"]
            for t in TARGETS
            if by_tgt[t]["n"]
        )
        return {
            "by_target": by_tgt,
            "by_station": by_st,
            "last_year_beats_both": last_year_beats_both,
            "last_year_loses_both": last_year_loses_both,
            "n": len(use),
        }

    cores = _block(hold_rows, cores_only=True)
    all_st = _block(hold_rows, cores_only=False)
    north_ids = {"USW00014848", "USW00004846", "USC00125604", "USC00124837"}
    north_rows = [x for x in hold_rows if x["station_id"] in north_ids]
    south_rows = [x for x in hold_rows if x["station_id"] == "USW00093817"]
    north = _block(north_rows, cores_only=False) if north_rows else None
    south = _block(south_rows, cores_only=False) if south_rows else None

    n_train = int(sum(1 for i in np.flatnonzero(keep) if role(str(pack.target[i]), int(pack.season_year[i])) == TRAIN))
    return {
        "n_rows": pack.n_rows,
        "n_kept": int(keep.sum()),
        "n_dropped_incomplete": dropped,
        "n_train": n_train,
        "n_holdout": len(hold_rows),
        "n_confirm": len(conf_rows),
        "n_skipped_no_last_year": len(skipped_no_last),
        "skipped_no_last_year": skipped_no_last,
        "holdout_cores": cores,
        "holdout_all": all_st,
        "holdout_north": north,
        "holdout_south": south,
        "confirm": _block(conf_rows, cores_only=True) if conf_rows else None,
        "holdout_rows": hold_rows,
        "confirm_rows": conf_rows,
        "medians": {f"{k[0]}|{k[1]}": iso(v) for k, v in medians.items()},
        "confirm_in_train": False,
        "confirm_in_median": False,
        "random_split": False,
        "last_year_beats_median": bool(cores["last_year_beats_both"]),
        "last_year_loses_both": bool(cores["last_year_loses_both"]),
        "page_in_scope": False,
        "units": "days",
        "threshold_f": 32.0,
        "fall_holdout_years": list(range(2019, 2025)),
        "spring_holdout_years": list(range(2020, 2026)),
        "fall_train_years": "1991-2018",
        "spring_train_years": "1991-2019",
        "confirm_years": {"first_fall": 2025, "last_spring": 2026},
        "targets": [FIRST_FALL, LAST_SPRING],
    }
