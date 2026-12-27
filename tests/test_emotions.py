"""Each ticker's emotions in the news, by day, from the gdelt counts (#965)."""

# Reads data: site, tests/fixtures

import re
from datetime import UTC, datetime
from pathlib import Path

import pytest
from labinacan.site import build as site_build

from open_familyoffice import units
from open_familyoffice.data.macro import emotions, gdelt
from open_familyoffice.schedule import HOURLY
from open_familyoffice.site import site
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.units import Source
from tests.test_units import root  # noqa: F401  (a fixture)

DOC = Path(__file__).parents[1] / "docs" / "emotions.md"
TEMPLATES = Path(__file__).parents[1] / "templates"


def _bar(day, hour, mentions=2.0, words=1000.0, **counts):
    values = {"mentions": mentions, "words": words, KNOWN: 0.0}
    values |= {k.replace("_", " ").replace("negative fear", "negative-fear"): v
               for k, v in counts.items()}  # fmt: skip
    return Bar(datetime(2026, 12, day, hour, tzinfo=UTC).isoformat(), values)


def test_the_map_is_the_definitions_file_and_uses_only_kept_dimensions():
    text = DOC.read_text(encoding="utf-8")
    for emotion, dimensions in emotions.EMOTIONS.items():
        section = text.split(f"### {emotion.capitalize()}\n")[1].split("\n### ")[0]
        listed = re.findall(r"`([a-z]+ [a-z-]+)`", section.split("**Examples:**")[0])
        assert sorted(listed) == sorted(dimensions), emotion
        assert len(section.split("**Examples:**")[1].split("\n")[0].split(",")) == 10
        assert set(dimensions) <= set(gdelt.DIMENSIONS)
    assert "### Trust" in text and "trust" not in emotions.EMOTIONS


def test_a_day_s_score_is_its_words_per_thousand_known_the_next_day():
    bars = [_bar(1, 0, wna_anger=3.0, liwc_anger=1.0, wna_joy=5.0),
            _bar(1, 12, wna_negative_fear=2.0, wna_panic=1.0, liwc_anxiety=1.0),
            _bar(3, 9, mentions=1.0, words=500.0, wna_sadness=2.0)]  # fmt: skip
    days = emotions.daily(bars)
    assert [d.time for d in days] == ["2026-12-01T00:00:00+00:00", "2026-12-03T00:00:00+00:00"]
    first = days[0].values
    assert (first["mentions"], first["words"]) == (4.0, 2000.0)
    assert first["anger"] == pytest.approx(2.0) and first["joy"] == pytest.approx(2.5)
    assert first["fear"] == pytest.approx(2.0) and first["surprise"] == 0.0
    assert first[KNOWN] == datetime(2026, 12, 2, tzinfo=UTC).timestamp()
    assert days[1].values["sadness"] == pytest.approx(4.0)


def test_no_mention_means_no_score_and_no_words_means_no_emotion():
    days = emotions.daily([_bar(1, 0, mentions=0.0, wna_joy=3.0), _bar(2, 0, words=0.0)])
    assert [d.time[:10] for d in days] == ["2026-12-02"]
    assert set(days[0].values) == {"mentions", "words", KNOWN}  # mentioned, but no words


def test_the_chart_needs_two_scored_days():
    one = emotions.daily([_bar(1, 0, wna_joy=1.0)])
    assert emotions.chart(one, "Nvidia") is None
    two = emotions.daily([_bar(1, 0, wna_joy=1.0), _bar(2, 0, wna_anger=2.0)])
    svg = str(emotions.chart(two, "Nvidia"))
    assert "Emotions in the news about Nvidia, 2026-12-01 to 2026-12-02" in svg
    assert all(e in svg for e in emotions.EMOTIONS)
    flat = emotions.daily([_bar(1, 0), _bar(2, 0)])  # every score 0
    assert emotions.chart(flat, "Nvidia") is not None


def _page(root, tmp_path, store):  # noqa: F811
    section = site.units_section(root, store, tmp_path / "backtests")
    site_build.build(tmp_path / "dist", templates=TEMPLATES, sections=(section,))
    return (tmp_path / "dist" / "tickers" / "AAA.html").read_text()


def test_an_equity_s_page_shows_its_emotions_or_says_there_are_none(root, tmp_path):  # noqa: F811
    assert units.load(root).tickers["AAA"].market == "equities"
    page = _page(root, tmp_path, None)
    assert "Emotions in the news" in page and "No news counts yet" in page
    store = Store(tmp_path / "store")
    store.record(Source("gdelt", "AAA"), [_bar(1, 0, wna_joy=3.0), _bar(2, 0, wna_anger=2.0)],
                 datetime(2026, 12, 3, tzinfo=UTC), HOURLY)  # fmt: skip
    page = _page(root, tmp_path, tmp_path / "store")
    assert "No news counts yet" not in page and "<svg" in page
    assert "2026-12-02" in page and ">2.0<" in page  # anger on the second day, per 1,000


def test_news_is_for_a_property_fund_too_but_not_for_homes():
    fund = units.Ticker("X", "X", "real estate", "V", True, "USD", ())
    assert emotions.news("tickers", fund, None)["days"] == []
    homes = units.Ticker("X", "X", "real estate", "V", False, "USD", (), tradable=False)
    assert emotions.news("tickers", homes, None) is None


def test_news_is_for_equities_only():
    other = units.Ticker("X", "X", "bonds", "V", True, "USD", ())
    assert emotions.news("tickers", other, None) is None
    assert emotions.news("strategies", other, None) is None


FIXTURE = Path(__file__).parent / "fixtures" / "emotions" / "chart.svg"


def test_the_chart_is_drawn_as_recorded():
    """The chart for a fixed input, against its recorded SVG. Rerun with RECORD=1 to update."""
    import os

    days = emotions.daily([_bar(d, 0, wna_joy=float(d), wna_anger=2.0, liwc_anxiety=1.0)
                           for d in (1, 2, 3)])  # fmt: skip
    svg = str(emotions.chart(days, "Nvidia"))
    if os.environ.get("RECORD"):
        FIXTURE.write_text(svg, encoding="utf-8")
    assert svg == FIXTURE.read_text(encoding="utf-8")


def test_a_bar_with_no_word_count_or_one_word():
    one = emotions.daily([_bar(1, 0, words=1.0, wna_joy=1.0)])
    assert one[0].values["joy"] == pytest.approx(1000.0)  # one word in one: a score
    bare = Bar(datetime(2026, 12, 2, tzinfo=UTC).isoformat(), {"mentions": 1.0, "wna joy": 1.0})
    assert set(emotions.daily([bare])[0].values) == {"mentions", "words", KNOWN}


def test_the_page_shows_the_last_seven_days(root, tmp_path):  # noqa: F811
    store = Store(tmp_path / "store")
    store.record(Source("gdelt", "AAA"), [_bar(d, 0, wna_joy=1.0) for d in range(1, 10)],
                 datetime(2026, 12, 11, tzinfo=UTC), HOURLY)  # fmt: skip
    found = emotions.news("tickers", units.load(root).tickers["AAA"], tmp_path / "store")
    assert [d.time[:10] for d in found["days"]] == [f"2026-12-0{d}" for d in range(3, 10)]
    name = units.load(root).tickers["AAA"].name
    assert f"Emotions in the news about {name}," in str(found["chart"])  # titled by its name
