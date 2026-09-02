# Copyright (c) 2026 Martial Systems LLC
"""Locked first/last 32 F date vs 1991-2020 median and last year."""

from __future__ import annotations

from pathlib import Path

QUESTION = (
    "Does last year's first/last 32 °F date beat the 1991-2020 median date "
    "at held-out Indiana GHCND cores?"
)
USER_AGENT = "MartialSystemsResearch/indiana_freeze_date"
MAX_FIGURES = 2
THRESHOLD_F = 32.0
COMPLETE_FRAC = 0.80
INDEX_GIST = "https://gist.github.com/martialsystems/66b896b0a4a0b8cba2b478aef64312f3"

CORE_STATIONS = (
    ("USW00014848", "South Bend"),
    ("USW00014827", "Fort Wayne"),
    ("USW00093819", "Indianapolis"),
    ("USW00093817", "Evansville"),
)
CORE_IDS = tuple(s for s, _ in CORE_STATIONS)

# Optional fifth: one complete NWI USW/USC near Valpo / Michigan City / LaPorte.
# Dunes SNOW is not a freeze date. If TMIN is thin, log the hole and drop.
OPTIONAL_NWI = (
    ("USW00004846", "Valparaiso"),
    ("USC00125604", "Michigan City"),
    ("USC00124837", "LaPorte"),
)

FALL_START = (9, 1)
FALL_END = (12, 31)
SPRING_START = (1, 1)
SPRING_END = (5, 31)
FIRST_FALL = "first_fall"
LAST_SPRING = "last_spring"
TARGETS = (FIRST_FALL, LAST_SPRING)

# Train through 2018-19 (fall 2018 + spring 2019).
FALL_TRAIN_YEARS = tuple(range(1991, 2019))  # 1991..2018
SPRING_TRAIN_YEARS = tuple(range(1991, 2020))  # 1991..2019
# Hold out fall 2019 through spring 2025.
FALL_HOLDOUT_YEARS = tuple(range(2019, 2025))  # 2019..2024
SPRING_HOLDOUT_YEARS = tuple(range(2020, 2026))  # 2020..2025
FALL_CONFIRM_YEAR = 2025
SPRING_CONFIRM_YEAR = 2026
CLIMATE_FIRST = 1991
CLIMATE_LAST = 2020
MIN_TRAIN_SEASONS = 20

GHCND_STATION_URL = "https://www.ncei.noaa.gov/pub/data/ghcn/daily/by_station/{sid}.csv.gz"
GHCND_STATIONS_URL = "https://www.ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-stations.txt"
REPO_ROOT = Path(__file__).resolve().parents[2]

LIVE_SCATTER_SUBTITLE = (
    "Holdout day-of-year. Median and last year vs observed. Days of error, not a frost warning."
)
LIVE_BARS_SUBTITLE = "Holdout MAE in days. Median vs last year. Days of error, not a frost warning."
FIXTURE_SCATTER_SUBTITLE = "Fixture dates. Does not rescue live skill."
FIXTURE_BARS_SUBTITLE = "Fixture MAE in days. Does not rescue live skill."
