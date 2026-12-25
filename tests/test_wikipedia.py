"""Daily page views of each ticker's Wikipedia article (#964)."""

# Reads data: units

import io
import tomllib
import urllib.error
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest

from open_familyoffice import __version__, tick, units
from open_familyoffice.data.macro import wikipedia
from open_familyoffice.data.markets import web
from open_familyoffice.data.markets.fetchers import BACKFILL, FETCHERS
from open_familyoffice.fields import RegistryError, title
from open_familyoffice.store.store import Bar
from open_familyoffice.units import Source
from tests.test_units import _write, root  # noqa: F401  (root is a fixture)

TODAY = date(2026, 12, 1)


@pytest.fixture(autouse=True)
def rested():
    """Each test starts with the API not throttled."""
    wikipedia._resting.clear()
    yield
    wikipedia._resting.clear()


def _items(*days):
    return {"items": [{"timestamp": f"{d:%Y%m%d}00", "views": 100 + i} for i, d in enumerate(days)]}


def test_a_day_s_views_sit_at_the_end_of_its_utc_day():
    found = wikipedia.bars(_items(date(2026, 11, 29), date(2026, 11, 30))["items"])
    assert found == [Bar("2026-11-30T00:00:00+00:00", {"views": 100.0}),
                     Bar("2026-12-01T00:00:00+00:00", {"views": 101.0})]  # fmt: skip


def test_a_first_pull_reads_from_the_api_s_start_to_yesterday():
    seen = []

    def read(url):
        seen.append(url)
        return _items(TODAY)

    got = wikipedia.fetch("Apple Inc.", "daily", None, read, TODAY)
    assert seen == [f"{wikipedia.URL}/Apple_Inc./daily/2015070100/2026113000"]
    assert got == [Bar("2026-12-02T00:00:00+00:00", {"views": 100.0})]


def test_a_later_pull_starts_a_week_before_the_last_bar_and_quotes_the_title():
    seen = []
    wikipedia.fetch("AT&T", "daily", "2026-11-20T00:00:00+00:00",
                    lambda url: seen.append(url) or {"items": []}, TODAY)  # fmt: skip
    assert seen == [f"{wikipedia.URL}/AT%26T/daily/2026111300/2026113000"]
    early = []
    wikipedia.fetch("X", "daily", "2015-07-03T00:00:00+00:00",
                    lambda url: early.append(url) or {}, TODAY)  # fmt: skip
    assert early == [f"{wikipedia.URL}/X/daily/2015070100/2026113000"]  # never before the start


def test_nothing_is_read_before_a_whole_day_has_passed():
    def fail(url):
        raise AssertionError(url)

    assert wikipedia.fetch("X", "daily", "2026-12-08T00:00:00+00:00", fail, TODAY) == []
    seen = []
    wikipedia.fetch("X", "daily", "2026-12-07T00:00:00+00:00",
                    lambda url: seen.append(url) or {}, TODAY)  # fmt: skip
    assert seen == [f"{wikipedia.URL}/X/daily/2026113000/2026113000"]  # one day, the last whole


def _refuse(code):
    def read(url):
        raise urllib.error.HTTPError(url, code, "no", {}, io.BytesIO())  # type: ignore[arg-type]

    return read


def test_an_unknown_title_or_a_range_with_no_views_has_no_bars_and_other_errors_raise():
    assert wikipedia.fetch("Nothing_here", "daily", None, _refuse(404), TODAY) == []
    with pytest.raises(urllib.error.HTTPError):
        wikipedia.fetch("X", "daily", None, _refuse(500), TODAY)


def test_the_fetcher_is_registered_and_a_back_filled_day_is_known_a_day_late():
    assert FETCHERS[wikipedia.DATASET] is wikipedia.fetch
    assert BACKFILL[wikipedia.DATASET].days == 1
    assert wikipedia.DATASET in units.load().datasets


def test_a_ticker_names_its_article_with_underscores(tmp_path):
    assert title(tmp_path, "  Apple Inc. ") == "Apple_Inc."
    for bad in ("", "  ", 3, None):
        with pytest.raises(RegistryError, match="must be an article's title$"):
            title(tmp_path, bad)


def test_the_tick_pulls_each_named_article_once_a_day(root):  # noqa: F811
    path = root / "tickers" / "AAA.yaml"
    path.write_text(path.read_text() + "wikipedia: A company\n")
    registry = units.load(root)
    assert registry.tickers["AAA"].wikipedia == "A_company"
    assert registry.tickers["BBB"].wikipedia is None
    needed = tick.needs(registry, graphs=[])
    assert needed[Source(wikipedia.DATASET, "A_company"), "daily"] == "daily"
    assert [s for s, _ in needed if s.dataset == wikipedia.DATASET] == [
        Source(wikipedia.DATASET, "A_company")
    ]


def test_a_read_pauses_first_sends_the_agent_with_its_contact_and_parses_the_json(monkeypatch):
    slept, sent = [], []

    def urlopen(request, timeout):
        sent.append((request.full_url, request.get_header("User-agent"), timeout))
        return io.BytesIO(b'{"items": []}')

    monkeypatch.setattr(wikipedia.time, "sleep", slept.append)
    monkeypatch.setattr(wikipedia.urllib.request, "urlopen", urlopen)
    assert wikipedia.get("https://wikimedia.org/x") == {"items": []}
    assert slept == [1.0] and wikipedia.GAP == 1.0
    agent = f"open-familyoffice/{__version__} (https://github.com/8W9aG/open-familyoffice)"
    assert sent == [("https://wikimedia.org/x", agent, 60)]  # a contact, as Wikimedia asks (#2426)


def test_the_contact_is_the_repository_url_in_pyproject():
    project = tomllib.loads((Path(__file__).parents[1] / "pyproject.toml").read_text())
    assert project["project"]["urls"]["Repository"] == web.REPOSITORY


def test_a_429_stops_every_pull_for_a_while_then_they_ask_again():
    before = datetime.now(UTC)
    with pytest.raises(wikipedia.Throttled, match="^AAA: the API answered 429$"):
        wikipedia.fetch("AAA", "daily", None, _refuse(429), TODAY)
    refused = wikipedia._resting["until"] - wikipedia.REST
    assert before <= refused <= datetime.now(UTC)
    assert timedelta(minutes=30) == wikipedia.REST

    def fail(url):
        raise AssertionError(url)

    with pytest.raises(
        wikipedia.Throttled, match="^BBB: the API answered 429, so pulls wait until "
    ):
        wikipedia.fetch("BBB", "daily", None, fail, TODAY)
    wikipedia._resting["until"] = datetime.now(UTC) - timedelta(seconds=1)
    assert wikipedia.fetch("BBB", "daily", None, lambda url: {}, TODAY) == []


def test_a_bad_title_or_tradable_flag_names_its_ticker_file(root):  # noqa: F811
    path = root / "tickers" / "AAA.yaml"
    text = path.read_text()
    path.write_text(text + "wikipedia: 3\n")
    with pytest.raises(RegistryError, match=r"AAA\.yaml: wikipedia 3 must be an article's title$"):
        units.load(root)
    path.write_text(text + "tradable: maybe\n")
    with pytest.raises(RegistryError, match=r"AAA\.yaml: tradable"):
        units.load(root)


def test_a_slash_in_a_title_is_quoted_and_a_read_names_its_url(monkeypatch):
    seen = []
    wikipedia.fetch("AC/DC", "daily", None, lambda url: seen.append(url) or {}, TODAY)
    assert seen == [f"{wikipedia.URL}/AC%2FDC/daily/2015070100/2026113000"]
    named = []
    monkeypatch.setattr(wikipedia.time, "sleep", lambda gap: None)
    monkeypatch.setattr(wikipedia.urllib.request, "urlopen", lambda r, timeout: io.BytesIO(b"{}"))
    monkeypatch.setattr(wikipedia.web, "read", lambda response, what: named.append(what) or b"{}")
    wikipedia.get("https://wikimedia.org/y")
    assert named == ["https://wikimedia.org/y"]
