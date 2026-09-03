# Methodology: first/last 32 °F dates vs 1991-2020 median

Question: Does last year's first/last 32 °F date beat the 1991-2020 median date at held-out Indiana GHCND cores?

## Label

GHCND `TMIN` in °F. 32 °F is the lock.

| Target | Rule | Season year |
|--------|------|-------------|
| First fall 32 °F | First day with TMIN ≤ 32 °F on or after 1 Sep, through 31 Dec | year of that Sep |
| Last spring 32 °F | Last day with TMIN ≤ 32 °F on or before 31 May, from 1 Jan | year of that May |

July is not searched for a first freeze. Missing TMIN: drop that station-season if completeness is under 80% of days in the window. No freeze in the window is also a drop. Empty TMIN for a required core stops.

Skill uses day-of-year on a 365-day calendar so last year is not a leap artifact. Printed dates are the real calendar dates. Printed yday is that year's day-of-year (12 Oct is 285 or 286).

## Stations

Required cores: South Bend `USW00014848`, Fort Wayne `USW00014827`, Indianapolis `USW00093819`, Evansville `USW00093817`.

Optional fifth: one complete NWI USW or USC near Valparaiso / Michigan City / LaPorte. If TMIN is thin, log the hole and drop it.

## Bars

Bar A: 1991-2020 median first/last date at that station, computed on train-era seasons only (fall 1991-2018, spring 1991-2019). Holdout and confirmation do not set the median.

Bar B: last year's date at that station. A holdout row is scored only when last year is also complete.

No October+ENSO Ridge in this tree.

## Split

Rows: station × season × target.

Train: fall 2018 and spring 2019, back through 1991.

Holdout: fall 2019, 2020, 2021, 2022, 2023, 2024 and spring 2020, 2021, 2022, 2023, 2024, 2025.

Confirmation: fall 2025 and spring 2026, out of train and out of the median.

## Metrics

Lead with MAE in days vs the median. RMSE second. Per-station table required. A 7/24 last-year-better count is not the method.

## Figures

1. Holdout scatter: predicted vs observed day-of-year, 1:1, first-fall and last-spring as two panels.
2. Per-station MAE bars: median vs last year. Caption: days of error, not a frost warning.

## Live lock

Locked `28941fb`. Four cores, holdout n=24 per target. Last year is worse than the 1991-2020 median on both targets (11.7 vs 8.8 fall; 11.4 vs 8.2 spring). South Bend last spring 7.00 vs 7.17 is a wash on six seasons, not a northern win. Evansville loses both. Those rows stay in the station table. Confirmation fall 2025 / spring 2026 does not set the median. Valparaiso TMIN is the optional fifth. Michigan City TMIN is thin.
