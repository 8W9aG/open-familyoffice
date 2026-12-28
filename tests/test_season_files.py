"""The daily pull of each registered football division's current season (#2612)."""

from __future__ import annotations

import urllib.error
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import tick
from open_familyoffice.data.markets import football
from open_familyoffice.sports import season_files
from open_familyoffice.store.store import Store
from open_familyoffice.units import Registry, Source, Ticker

T0 = datetime(2026, 12, 28, 7, 7, tzinfo=UTC)
DAY = timedelta(days=1)
TEXT = "Div,Date,HomeTeam,AwayTeam,FTHG,FTAG\nP1,22/12/2026,Sp Lisbon,Estoril,3,1\n"
P1, E0 = "football-data/P1", "football-data/E0"


def _ticker(name, *sources):
    return Ticker(name, name, "sports betting", "venue", True, "EUR", sources)


def _registry(*names):
    tickers = {n: _ticker(n, Source("football-data", n), Source("kalshi-matches", f"K{n}"))
               for n in names}  # fmt: skip
    tickers["AFL"] = _ticker("AFL", Source("afl-tables", "AFL"))
    return Registry({}, tickers, {}, {})


class Files:
    """A fake of ``football.fetch``, which keeps what it was asked for."""

    def __init__(self, error=None):
        self.error, self.asked = error, []

    def __call__(self, division, season):
        self.asked.append((division, season))
        if self.error:
            raise self.error
        return TEXT


def _missing(code):
    return urllib.error.HTTPError("https://x", code, "gone", {}, None)


def _pull(root, files, now=T0, names=("P1",), before=None):
    return season_files.pull(_registry(*names), Store(root), now, files, before or {})


def test_only_the_divisions_of_football_data_count_in_order():
    assert season_files.divisions(_registry("P1", "E0")) == ["E0", "P1"]


def test_each_division_is_pulled_once_a_day_and_its_rows_are_kept(tmp_path):
    files = Files()
    assert _pull(tmp_path, files, names=("P1", "E0")) == {E0: "ok", P1: "ok"}
    assert files.asked == [("E0", "2627"), ("P1", "2627")]
    row = football.read(tmp_path, "P1", T0)[0]
    assert (row["division"], row["season"], row["home"]) == ("P1", "2627", "Sp Lisbon")
    assert row["pulled"] == T0.isoformat()
    assert football.read(tmp_path, "E0", T0)[0]["division"] == "E0"
    logged = Store(tmp_path).pulls()[-1]
    assert (logged["dataset"], logged["symbol"], logged["status"]) == ("football-data", "P1", "ok")
    assert _pull(tmp_path, files, T0 + timedelta(hours=1)) == {P1: "not due"}
    assert len(files.asked) == 2
    assert _pull(tmp_path, files, T0 + DAY) == {P1: "ok"}


def test_a_division_that_the_live_pull_just_read_keeps_that_status(tmp_path):
    Store(tmp_path).pulled(Source("football-data", "P1"), T0)
    files = Files()
    assert _pull(tmp_path, files, before={P1: "error: late"}) == {P1: "error: late"}
    assert files.asked == []


def test_a_failed_pull_is_logged_waits_for_a_day_and_stops_no_other(tmp_path):
    files = Files(OSError("late"))
    late = "error: OSError: late"
    assert _pull(tmp_path, files, names=("P1", "E0")) == {E0: late, P1: late}
    assert Store(tmp_path).pulls()[-1]["status"] == late
    assert _pull(tmp_path, files, T0 + timedelta(hours=1)) == {P1: "not due"}


@pytest.mark.parametrize(("month", "code", "passes"), [
    (6, 404, False),
    (7, 404, True),
    (8, 404, True),
    (9, 404, False),
    (8, 503, False),
])  # fmt: skip
def test_only_a_season_that_is_not_open_yet_can_have_no_file(tmp_path, month, code, passes):
    files = Files(_missing(code))
    status = _pull(tmp_path, files, datetime(2027, month, 1, tzinfo=UTC))[P1]
    assert status == ("ok" if passes else f"error: HTTPError: HTTP Error {code}: gone")
    assert files.asked == [("P1", "2627" if month == 6 else "2728")]
    assert football.read(tmp_path, "P1", T0 + 365 * DAY) == []


def test_the_tick_pulls_a_division_that_no_strategy_holds(tmp_path):
    files, registry, store = Files(), _registry("P1"), Store(tmp_path)
    assert tick.run(registry, store, T0, {}, files=files).pulls == {P1: "ok"}
    assert files.asked == [("P1", "2627")]
    assert tick.run(registry, store, T0, {}, files=files).pulls == {P1: "not due"}
    assert len(files.asked) == 1
