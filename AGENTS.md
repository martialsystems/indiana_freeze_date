# Agent notes: indiana_freeze_date

Public GitHub. MIT. Question: Does last year's first/last 32 °F date beat the 1991-2020 median date at held-out Indiana GHCND cores?

Do not edit `indiana_djf_snow_tercile`, `nwi_lake_effect_snow`, NWM trees, Calumet maps, or `indiana_wx_pages`. Do not read `p_sfha`, HAND, or White River 00060. TMIN only. 32 °F is the lock. 28 °F is a later tree.

`freezeforge/` is the GraphForge pin.

Index: Temp lane on https://gist.github.com/martialsystems/66b896b0a4a0b8cba2b478aef64312f3 not White River Q.

Pages freeze-date hero is refused until last year beats the median on holdout MAE, or the README states that no.

## Verify

`python3 ~/agent_laws_verify_before_done/vbd_gate.py check --app-root . --claim-done`
