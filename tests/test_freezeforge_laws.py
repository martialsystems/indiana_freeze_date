# Copyright (c) 2026 Martial Systems LLC

import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from freezeforge._bootstrap import ensure_paths

ensure_paths()

from graphforge.product_law import LawBlockedError

from freezeforge.gate import (
    require_claims,
    require_completeness,
    require_no_hydro,
    require_pages,
    require_split,
    require_tmin,
)
from freezeforge.product_laws import laws


def test_laws() -> None:
    require_no_hydro(thread_id="t.h.ok")
    with pytest.raises(LawBlockedError):
        require_no_hydro(p_sfha_feature=True, thread_id="t.h.p")
    with pytest.raises(LawBlockedError):
        require_no_hydro(nwm_file=True, thread_id="t.h.nwm")
    require_tmin(tmin_only=True, thread_id="t.t.ok")
    with pytest.raises(LawBlockedError):
        require_tmin(tmin_only=True, snow_as_tmin=True, thread_id="t.t.snow")
    require_completeness(floor_ok=True, optional_thin=True, optional_dropped=True, thread_id="t.c.ok")
    with pytest.raises(LawBlockedError):
        require_completeness(floor_ok=True, optional_thin=True, optional_dropped=False, thread_id="t.c.thin")
    require_split(thread_id="t.s.ok")
    with pytest.raises(LawBlockedError):
        require_split(confirm_in_median=True, thread_id="t.s.med")
    require_claims(n_figures=2, thread_id="t.k.ok")
    with pytest.raises(LawBlockedError):
        require_claims(n_figures=3, thread_id="t.k.fig")
    require_pages(page_in_scope=False, readme_states_no=True, thread_id="t.p.ok")
    with pytest.raises(LawBlockedError):
        require_pages(page_in_scope=True, last_year_beats_median=False, readme_states_no=False, thread_id="t.p.bad")
    assert {row["id"] for row in laws()} == {
        "freeze.no_hydro",
        "freeze.tmin_only",
        "freeze.completeness",
        "freeze.temporal_split",
        "freeze.claim_bans",
        "freeze.pages",
    }
