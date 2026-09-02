# Copyright (c) 2026 Martial Systems LLC
"""Refuse laws. Verify-before-done is the finish gate."""

from __future__ import annotations

from typing import Any


def laws() -> list[dict[str, Any]]:
    from freezeforge.graphs.claim_bans import build_graph as claim_bans
    from freezeforge.graphs.completeness import build_graph as completeness
    from freezeforge.graphs.no_hydro import build_graph as no_hydro
    from freezeforge.graphs.pages import build_graph as pages
    from freezeforge.graphs.temporal_split import build_graph as temporal_split
    from freezeforge.graphs.tmin_only import build_graph as tmin_only

    return [
        {
            "id": "freeze.no_hydro",
            "build": no_hydro,
            "state": {
                "p_sfha_feature": False,
                "p_sfha_label": False,
                "hand_feature": False,
                "nora_q": False,
                "nwm_file": False,
            },
            "allow_decisions": ["allow"],
        },
        {
            "id": "freeze.tmin_only",
            "build": tmin_only,
            "state": {"tmin_only": True, "snow_as_tmin": False, "prcp_as_tmin": False},
            "allow_decisions": ["allow"],
        },
        {
            "id": "freeze.completeness",
            "build": completeness,
            "state": {
                "floor_ok": True,
                "thin_kept": False,
                "optional_thin": False,
                "optional_dropped": True,
            },
            "allow_decisions": ["allow"],
        },
        {
            "id": "freeze.temporal_split",
            "build": temporal_split,
            "state": {
                "temporal_ok": True,
                "confirm_in_train": False,
                "confirm_in_median": False,
                "random_split": False,
            },
            "allow_decisions": ["allow"],
        },
        {
            "id": "freeze.claim_bans",
            "build": claim_bans,
            "state": {
                "frost_warning": False,
                "freeze_warning": False,
                "insurance": False,
                "will_freeze": False,
                "p_sfha": False,
                "hand_wet": False,
                "n_figures": 2,
            },
            "allow_decisions": ["allow"],
        },
        {
            "id": "freeze.pages",
            "build": pages,
            "state": {
                "page_in_scope": False,
                "last_year_beats_median": False,
                "readme_states_no": True,
            },
            "allow_decisions": ["allow"],
        },
    ]
