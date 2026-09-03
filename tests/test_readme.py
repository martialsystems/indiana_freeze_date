# Copyright (c) 2026 Martial Systems LLC

from pathlib import Path

from frzdate.claims import scan_text
from frzdate.config import QUESTION

REPO = Path(__file__).resolve().parents[1]


def test_readme_opens_with_the_question() -> None:
    text = (REPO / "README.md").read_text(encoding="utf-8")
    body = "\n".join(text.splitlines()[1:]).lstrip()
    assert body.startswith(QUESTION)
    assert "1991-2020" in text
    assert "`28941fb`" in text
    assert "11.7 vs 8.8" in text
    assert "11.4 vs 8.2" in text
    assert "7.00" in text
    assert "7.17" in text
    assert "wash on six seasons" in text
    assert "not a northern win" in text
    assert "Evansville loses both" in text
    assert "not the method" in text
    assert "Last year better" not in text
    assert "USW00014848" in text
    assert "USW00004846" in text
    assert "USC00125604" in text
    assert "Research index: https://gist.github.com/martialsystems/66b896b0a4a0b8cba2b478aef64312f3" in text
    assert "Open_the_research_console" not in text
    assert "66b896b0a4a0b8cba2b478aef64312f3" in text
    assert "scatter.png" in text
    assert "mae_bars.png" in text
    assert scan_text(text) == []
    assert "\u2014" not in text
    assert "What it is not" not in text
    assert "frost outlook" not in text.lower()
    assert "Indiana will freeze on" not in text
