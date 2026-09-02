# Copyright (c) 2026 Martial Systems LLC

from pathlib import Path

from frzdate.claims import scan_text
from frzdate.config import INDEX_GIST, QUESTION

REPO = Path(__file__).resolve().parents[1]


def test_readme_opens_with_the_question() -> None:
    text = (REPO / "README.md").read_text(encoding="utf-8")
    body = "\n".join(text.splitlines()[1:]).lstrip()
    assert body.startswith(QUESTION)
    assert "1991-2020" in text
    assert "11.67" in text
    assert "8.75" in text
    assert "11.38" in text
    assert "8.21" in text
    assert "7.00" in text
    assert "7.17" in text
    assert "USW00014848" in text
    assert "USW00004846" in text
    assert "USC00125604" in text
    assert INDEX_GIST.split("/")[-1] in text
    assert "scatter.png" in text
    assert "mae_bars.png" in text
    assert scan_text(text) == []
    assert "\u2014" not in text
    assert "What it is not" not in text
    assert "frost outlook" not in text.lower()
    assert "Indiana will freeze on" not in text
