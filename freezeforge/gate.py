# Copyright (c) 2026 Martial Systems LLC
"""Call sites for refuse laws."""

from __future__ import annotations

from typing import Any

from freezeforge._bootstrap import ensure_paths

ensure_paths()

from graphforge.product_law import require_law

from freezeforge.graphs.claim_bans import build_graph as build_claims
from freezeforge.graphs.completeness import build_graph as build_complete
from freezeforge.graphs.no_hydro import build_graph as build_hydro
from freezeforge.graphs.pages import build_graph as build_pages
from freezeforge.graphs.temporal_split import build_graph as build_split
from freezeforge.graphs.tmin_only import build_graph as build_tmin


def require_no_hydro(**flags: Any) -> None:
    thread_id = str(flags.pop("thread_id", "freeze_hydro"))
    state = {
        "p_sfha_feature": False,
        "p_sfha_label": False,
        "hand_feature": False,
        "nora_q": False,
        "nwm_file": False,
    }
    state.update(flags)
    require_law(build_hydro(), state, allow_decisions=["allow"], law_id="freeze.no_hydro", thread_id=thread_id, raise_error=True)


def require_tmin(**flags: Any) -> None:
    thread_id = str(flags.pop("thread_id", "freeze_tmin"))
    state = {"tmin_only": False, "snow_as_tmin": False, "prcp_as_tmin": False}
    state.update(flags)
    require_law(build_tmin(), state, allow_decisions=["allow"], law_id="freeze.tmin_only", thread_id=thread_id, raise_error=True)


def require_completeness(**flags: Any) -> None:
    thread_id = str(flags.pop("thread_id", "freeze_complete"))
    state = {
        "floor_ok": False,
        "thin_kept": False,
        "optional_thin": False,
        "optional_dropped": False,
    }
    state.update(flags)
    require_law(
        build_complete(),
        state,
        allow_decisions=["allow"],
        law_id="freeze.completeness",
        thread_id=thread_id,
        raise_error=True,
    )


def require_split(**flags: Any) -> None:
    thread_id = str(flags.pop("thread_id", "freeze_split"))
    state = {
        "temporal_ok": True,
        "confirm_in_train": False,
        "confirm_in_median": False,
        "random_split": False,
    }
    state.update(flags)
    require_law(
        build_split(),
        state,
        allow_decisions=["allow"],
        law_id="freeze.temporal_split",
        thread_id=thread_id,
        raise_error=True,
    )


def require_claims(**flags: Any) -> None:
    thread_id = str(flags.pop("thread_id", "freeze_claims"))
    state = {
        "frost_warning": False,
        "freeze_warning": False,
        "insurance": False,
        "will_freeze": False,
        "p_sfha": False,
        "hand_wet": False,
        "n_figures": 2,
    }
    state.update(flags)
    require_law(
        build_claims(),
        state,
        allow_decisions=["allow"],
        law_id="freeze.claim_bans",
        thread_id=thread_id,
        raise_error=True,
    )


def require_pages(**flags: Any) -> None:
    thread_id = str(flags.pop("thread_id", "freeze_pages"))
    state = {
        "page_in_scope": False,
        "last_year_beats_median": False,
        "readme_states_no": False,
    }
    state.update(flags)
    require_law(build_pages(), state, allow_decisions=["allow"], law_id="freeze.pages", thread_id=thread_id, raise_error=True)
