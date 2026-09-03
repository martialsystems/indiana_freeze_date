# Copyright (c) 2026 Martial Systems LLC

from pathlib import Path

from frzdate.config import QUESTION
from frzdate.errors import FigureCapError
from frzdate.figure import _cap
from frzdate.pipeline import stage0_fixture


def test_fixture_two_figures(tmp_path: Path) -> None:
    report = stage0_fixture(tmp_path)
    assert report["question"] == QUESTION
    assert report["figures"] == ["scatter.png", "mae_bars.png"]
    assert (tmp_path / "scatter.png").is_file()
    assert (tmp_path / "mae_bars.png").is_file()
    assert report["p_sfha_feature"] is False
    assert report["nwm_file"] is False
    assert report["snow_as_tmin"] is False
    assert report["page_in_scope"] is False
    assert report["element"] == "TMIN"
    assert report["n_dropped_incomplete"] >= 1
    cores = report["holdout_cores"]["by_station"]
    assert "USW00014848" in cores
    assert "USW00093817" in cores
    assert "USW00004846" not in cores
    by_tgt = report["holdout_cores"]["by_target"]
    assert by_tgt["first_fall"]["n"] > 0
    assert by_tgt["last_spring"]["n"] > 0
    assert report["confirm_in_train"] is False
    assert report["confirm_in_median"] is False
    assert report["fall_holdout_years"] == [2019, 2020, 2021, 2022, 2023, 2024]
    assert report["spring_holdout_years"] == [2020, 2021, 2022, 2023, 2024, 2025]


def test_live_holdout_keeps_page_closed() -> None:
    import json

    path = Path(__file__).resolve().parents[1] / "logs" / "in_live" / "stage_c_report.json"
    live = json.loads(path.read_text(encoding="utf-8"))
    assert live["page_in_scope"] is False
    assert live["last_year_loses_both"] is True
    fall = live["holdout_cores"]["by_target"]["first_fall"]
    spring = live["holdout_cores"]["by_target"]["last_spring"]
    assert fall["last_year"]["mae_days"] > fall["median"]["mae_days"]
    assert spring["last_year"]["mae_days"] > spring["median"]["mae_days"]
    assert live["used_optional"] == "USW00004846"
    assert "USW00014848" in live["holdout_cores"]["by_station"]
    assert live["confirm_in_median"] is False
    assert live["element"] == "TMIN"


def test_third_figure_refused() -> None:
    try:
        _cap(3)
        raise AssertionError("cap allowed 3")
    except FigureCapError:
        pass


def test_bar_labels_are_city_names_and_do_not_overlap() -> None:
    import json

    from frzdate.config import CORE_STATIONS, LIVE_BARS_SUBTITLE
    from frzdate.figure import bar_station_labels, draw_bars

    live = Path(__file__).resolve().parents[1] / "logs" / "in_live" / "stage_c_report.json"
    fit = json.loads(live.read_text(encoding="utf-8"))
    order, labels = bar_station_labels(fit["holdout_cores"]["by_station"])
    cities = [name for sid, name in CORE_STATIONS if sid in order]
    assert labels == cities
    assert labels == ["South Bend", "Fort Wayne", "Indianapolis", "Evansville"]
    assert "INTL AP" not in " ".join(labels)
    assert "S BEND" not in " ".join(labels)
    fig = draw_bars(
        fit, title="Per-station holdout MAE", subtitle=LIVE_BARS_SUBTITLE
    )
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for ax in fig.axes:
        boxes = [t.get_window_extent(renderer=renderer) for t in ax.get_xticklabels()]
        assert len(boxes) == 4
        for left, right in zip(boxes, boxes[1:]):
            assert not left.overlaps(right), (left, right)
    import matplotlib.pyplot as plt

    plt.close(fig)
