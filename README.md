# Indiana first/last 32 °F dates vs 1991-2020 median

Does last year's first/last 32 °F date beat the 1991-2020 median date at held-out Indiana GHCND cores?

No. Locked `28941fb`. Last year is worse than the 1991-2020 median on both targets (11.7 vs 8.8 fall; 11.4 vs 8.2 spring). Counts of seasons where last year had the smaller absolute error (7/24 fall, 10/24 spring) are not the method. South Bend last spring 7.00 vs 7.17 is a wash on six seasons, not a northern win. Evansville loses both. Those rows stay in the station table.

[![Open the research console](https://img.shields.io/badge/Open_the_research_console-2e7d32?style=for-the-badge)](https://martialsystems.github.io/indiana_wx_pages/)

Holdout n=24 station-seasons per target on the four cores (fall 2019-2024, spring 2020-2025). Train: fall 1991-2018 and spring 1991-2019. Confirmation fall 2025 / spring 2026 is out of train and out of the median.

![Figure 1. Holdout scatter](logs/in_live/scatter.png)

Figure 1. Holdout day-of-year. Median and last year vs observed. Days of error, not a frost warning.

![Figure 2. Per-station MAE bars](logs/in_live/mae_bars.png)

Figure 2. Holdout MAE in days. Median vs last year. Days of error, not a frost warning.

## Live skill (held-out seasons)

Locked from `logs/in_live/stage_c_report.json`. Days. Four cores.

| Target | Median MAE | Last year MAE | Median RMSE | Last year RMSE |
|--------|-----------:|--------------:|------------:|---------------:|
| First fall 32 °F | 8.75 | 11.67 | 11.46 | 13.24 |
| Last spring 32 °F | 8.21 | 11.38 | 10.55 | 15.68 |

### Per station

| Station | Target | Median MAE | Last year MAE |
|---------|--------|-----------:|--------------:|
| South Bend `USW00014848` | First fall | 8.67 | 10.50 |
| South Bend `USW00014848` | Last spring | 7.17 | 7.00 |
| Fort Wayne `USW00014827` | First fall | 5.33 | 10.00 |
| Fort Wayne `USW00014827` | Last spring | 6.33 | 11.00 |
| Indianapolis `USW00093819` | First fall | 11.33 | 15.17 |
| Indianapolis `USW00093819` | Last spring | 10.17 | 14.00 |
| Evansville `USW00093817` | First fall | 9.67 | 11.00 |
| Evansville `USW00093817` | Last spring | 9.17 | 13.50 |

Train-era median dates (month-day): South Bend 17 Oct / 28 Apr, Fort Wayne 17 Oct / 24 Apr, Indianapolis 22 Oct / 14 Apr, Evansville 27 Oct / 5 Apr.

Valparaiso `USW00004846` TMIN cleared the 80% floor (train n=21 fall, 22 spring). Extra row, not averaged into the four-core lead: first fall MAE 5.67 median vs 9.50 last year; last spring 5.83 vs 10.67. Michigan City `USC00125604` TMIN is thin (0 complete train seasons) and is dropped. LaPorte `USC00124837` TMIN is complete; the fifth slot is Valparaiso.

Confirmation fall 2025 / spring 2026 last year MAE 14.00 vs median 7.25 (fall) and 16.00 vs 11.75 (spring) does not reopen a page. Fixture skill does not rescue live.

## Stage 0

Synthetic first/last 32 °F dates at the four cores. A thin Valparaiso row is dropped under the 80% floor. Fixture skill does not rescue live.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src:. python3 scripts/run_fixture.py logs/stage0_fixture
.venv/bin/python -m pytest tests -q
PYTHONPATH=src:. python3 scripts/run_live.py logs/in_live data/raw
```

Empty GHCND TMIN for a required core stops (`run_live.py` exit 2). Two figures max.

| File | Role |
|------|------|
| [METHODOLOGY.md](METHODOLOGY.md) | Locked contract |
| [AGENTS.md](AGENTS.md) | Agent rules |
| [CHECKLIST.md](CHECKLIST.md) | Operator list |
| `src/frzdate/` | GHCND TMIN, first/last 32 °F, median, last year, figures |
| `freezeforge/` | GraphForge pin |
