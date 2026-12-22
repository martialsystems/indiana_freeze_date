# Agent notes: indiana_freeze_date

Public GitHub. MITNC-1.0. Question: Does last year's first/last 32 °F date beat the 1991-2020 median date at held-out Indiana GHCND cores?

Live lock `28941fb`: last year is worse than the 1991-2020 median on both targets (11.7 vs 8.8 fall; 11.4 vs 8.2 spring). 7/24 is not the method. South Bend last spring 7.00 vs 7.17 is a wash. Evansville loses both. Valparaiso is fifth-only. Michigan City TMIN thin, drop. TMIN only. Pages stay off. Temp lane, not White River Q. 28 °F is a different tree. Do not put a frost date on the winter site. This tree is finished.

Do not edit `indiana_djf_snow_tercile`, `nwi_lake_effect_snow`, NWM trees, Calumet maps, or `indiana_wx_pages`. Do not read `p_sfha`, HAND, or White River 00060.

`freezeforge/` is the GraphForge pin.

Index: Temp lane on https://gist.github.com/martialsystems/66b896b0a4a0b8cba2b478aef64312f3 not White River Q.

## Verify

`python3 ~/agent_laws_verify_before_done/vbd_gate.py check --app-root . --claim-done`
