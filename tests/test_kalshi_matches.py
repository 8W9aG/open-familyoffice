"""Tests for Kalshi's quotes on football matches (#3719)."""

# Reads data: units

from __future__ import annotations

import json
import sys
import urllib.error
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from open_familyoffice import autoeval, tick, units
from open_familyoffice.betting import betting
from open_familyoffice.data import kalshi_matches as km
from open_familyoffice.data.markets import football
from open_familyoffice.store.store import Store

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import kalshi_matches_pull as puller  # noqa: E402

KICKOFF = datetime(2026, 12, 19, 17, 30, tzinfo=UTC)  # a Saturday
NOW = datetime(2026, 12, 20, tzinfo=UTC)


def _row(home: str = "RB Leipzig", away: str = "Dortmund", day: str = "2026-12-19",
         kickoff: str | None = "2026-12-19T17:30:00+00:00") -> dict[str, Any]:  # fmt: skip
    return {"division": "D1", "season": "2627", "date": day, "kickoff": kickoff, "home": home,
            "away": away, "home_goals": 2, "away_goals": 0,
            "odds": {"Avg.pre.H": 2.0, "Avg.pre.D": 4.0, "Avg.pre.A": 4.0}}  # fmt: skip


def _leg(side: str, name: str, value: float = 0.0, day: str = "26DEC19",
         **more: Any) -> dict[str, Any]:  # fmt: skip
    event = f"KXBUNDESLIGAGAME-{day}RBLBVB"
    return {"ticker": f"{event}-{side}", "event_ticker": event, "yes_sub_title": name,
            "open_time": "2026-12-05T00:34:00Z", "settlement_ts": "2026-12-19T19:25:03Z",
            "settlement_value_dollars": f"{value:.4f}", **more}  # fmt: skip


def _legs(day: str = "26DEC19") -> list[dict[str, Any]]:
    return [_leg("BVB", "Dortmund wins", day=day), _leg("RBL", "Leipzig wins", 1.0, day=day),
            _leg("TIE", "Tie", day=day)]  # fmt: skip


def _candle(end: datetime, bid: float, ask: float, volume: float, live: bool = True) -> Any:
    suffix, count = ("_dollars", "volume_fp") if live else ("", "volume")
    return {"end_period_ts": int(end.timestamp()), count: str(volume),
            "yes_bid": {f"close{suffix}": str(bid)},
            "yes_ask": {f"close{suffix}": str(ask)}}  # fmt: skip


@pytest.mark.parametrize(
    ("kickoff", "expected"),
    [
        # Saturday, Sunday and Monday matches: the Friday before, at 17:00 in London.
        ("2026-12-19T17:30", "2026-12-18T17:00"),
        ("2026-12-20T14:00", "2026-12-18T17:00"),
        ("2026-12-21T20:00", "2026-12-18T17:00"),
        # Tuesday, Wednesday and Thursday matches: the Tuesday.
        ("2026-12-15T19:45", "2026-12-15T17:00"),
        ("2026-12-16T19:45", "2026-12-15T17:00"),
        ("2026-12-17T19:45", "2026-12-15T17:00"),
        # A Friday match at 19:30 is decided at 17:00, and one at 17:30 an hour before it.
        ("2026-12-18T19:30", "2026-12-18T17:00"),
        ("2026-12-18T17:30", "2026-12-18T16:30"),
        # In summer, 17:00 in London is 16:00 UTC.
        ("2026-08-22T14:00", "2026-08-21T16:00"),
        # 23:30 UTC on a Thursday in summer is Friday in London, so it is not a midweek match.
        ("2026-08-20T23:30", "2026-08-20T22:30"),
    ],
)
def test_the_decision_is_when_football_data_takes_its_odds(kickoff: str, expected: str) -> None:
    at = datetime.fromisoformat(kickoff).replace(tzinfo=UTC)
    # The result is in UTC whatever the zone of the kick-off or of the machine.
    for kicked in (at, at.astimezone(football.UK)):
        found = km.decision(kicked)
        assert found == datetime.fromisoformat(expected).replace(tzinfo=UTC)
        assert found.tzinfo is UTC


def test_an_event_ticker_gives_its_date() -> None:
    assert km.event_day("KXBUNDESLIGAGAME-25AUG22BMURBL") == date(2025, 8, 22)
    with pytest.raises(ValueError, match="'KXFED' has no date"):
        km.event_day("KXFED")


def test_a_club_gets_football_datas_name_and_an_unknown_one_stops_the_join() -> None:
    known = {"RB Leipzig", "Dortmund"}
    assert km.team(_leg("RBL", "Leipzig wins"), known) == "RB Leipzig"
    assert km.team(_leg("BVB", "Dortmund"), known) == "Dortmund"
    assert km.team(_leg("TIE", "Tie"), known) == "Tie"
    with pytest.raises(ValueError, match="club 'Elversberg' of .*-ELV is not in"):
        km.team(_leg("ELV", "Elversberg"), known)


def test_each_contract_joins_the_side_of_its_match() -> None:
    joined, refused = km.join(_legs(), [_row()])
    assert refused == {}
    (event,) = joined
    assert event.ticker == "KXBUNDESLIGAGAME-26DEC19RBLBVB"
    assert event.row == _row()
    sides = {o: m["ticker"].rsplit("-", 1)[1] for o, m in event.markets.items()}
    assert sides == {"H": "RBL", "D": "TIE", "A": "BVB"}


@pytest.mark.parametrize("day", ["2026-12-18", "2026-12-20"])
def test_a_match_a_day_from_its_event_joins(day: str) -> None:
    joined, _ = km.join(_legs(), [_row(day=day)])
    assert [e.row["date"] for e in joined] == [day]


@pytest.mark.parametrize(
    ("legs", "rows", "why"),
    [
        (_legs(), [_row(day="2026-12-21")], "no match row"),
        (_legs(), [_row(day="2026-12-17")], "no match row"),
        (_legs(), [_row(kickoff=None)], "no match row"),
        (_legs(), [_row(), _row(day="2026-12-20")], "no match row"),
        (_legs()[:2], [_row()], "not three contracts"),
        ([*_legs(), _leg("X", "Tie")], [_row()], "not three contracts"),
        (
            [
                _leg("BVB", "Dortmund", 0.3),
                _leg("RBL", "Leipzig", 0.4),
                _leg("TIE", "Tie", 0.3),
            ],
            [_row()],
            "settled at a fair price",
        ),
    ],
)
def test_an_event_that_is_not_one_played_match_is_refused(
    legs: list[dict[str, Any]], rows: list[dict[str, Any]], why: str
) -> None:
    joined, refused = km.join(legs, rows)
    assert joined == []
    assert refused == {"KXBUNDESLIGAGAME-26DEC19RBLBVB": why}


def test_an_open_event_is_neither_joined_nor_refused() -> None:
    legs = _legs()
    legs[0]["settlement_ts"] = None
    assert km.join(legs, [_row()]) == ([], {})


def test_candles_come_from_the_tier_that_has_the_market() -> None:
    asked = []

    def read(url: str) -> Any:
        asked.append(url)
        if "/historical/" in url:
            raise urllib.error.HTTPError(url, 404, "", None, None)  # type: ignore[arg-type]
        return {"candlesticks": [{"end_period_ts": 1}]}

    leg = _leg("RBL", "Leipzig")
    assert km.candles(leg, KICKOFF, read) == [{"end_period_ts": 1}]
    start = int(datetime(2026, 12, 5, 0, 34, tzinfo=UTC).timestamp())
    query = f"start_ts={start}&end_ts={int(KICKOFF.timestamp())}&period_interval=60"
    base = "https://api.elections.kalshi.com/trade-api/v2"
    ticker = leg["ticker"]
    assert asked == [
        f"{base}/historical/markets/{ticker}/candlesticks?{query}",
        f"{base}/series/KXBUNDESLIGAGAME/markets/{ticker}/candlesticks?{query}",
    ]


@pytest.mark.parametrize("late", [timedelta(0), timedelta(minutes=6)])
def test_a_market_listed_at_or_after_kick_off_has_no_candles_and_no_request(
    late: timedelta,
) -> None:
    def read(url: str) -> Any:
        raise AssertionError(f"no request is needed: {url}")

    opened = (KICKOFF + late).isoformat()
    assert km.candles(_leg("RBL", "Leipzig", open_time=opened), KICKOFF, read) == []


def test_a_market_that_opened_just_before_kick_off_is_read() -> None:
    opened = (KICKOFF - timedelta(seconds=1)).isoformat()
    leg = _leg("RBL", "Leipzig", open_time=opened)
    assert km.candles(leg, KICKOFF, lambda _url: {"candlesticks": [{"x": 1}]}) == [{"x": 1}]


def test_candles_are_none_when_no_tier_has_the_market_and_another_error_stops() -> None:
    def failing(code: int) -> Any:
        def read(url: str) -> Any:
            raise urllib.error.HTTPError(url, code, "", None, None)  # type: ignore[arg-type]

        return read

    assert km.candles(_leg("RBL", "Leipzig"), KICKOFF, failing(404)) == []
    with pytest.raises(urllib.error.HTTPError):
        km.candles(_leg("RBL", "Leipzig"), KICKOFF, failing(500))


@pytest.mark.parametrize("live", [True, False])
def test_a_quote_is_the_last_candle_that_ended_by_the_time(live: bool) -> None:
    at = KICKOFF
    found = [
        _candle(at - timedelta(hours=1), 0.40, 0.42, 10, live),
        _candle(at, 0.41, 0.44, 5, live),
        _candle(at + timedelta(seconds=1), 0.90, 0.95, 1000, live),
    ]
    assert km.quote(found, at) == {"bid": 0.41, "ask": 0.44, "traded": 15.0}
    assert km.quote(found, at - timedelta(minutes=1)) == {"bid": 0.40, "ask": 0.42, "traded": 10.0}


def test_there_is_no_quote_before_the_first_candle_or_with_one_side_missing() -> None:
    at = KICKOFF
    assert km.quote([_candle(at, 0.4, 0.5, 1)], at - timedelta(hours=1)) is None
    for side in ("yes_bid", "yes_ask"):
        assert km.quote([{**_candle(at, 0.4, 0.5, 1), side: {}}], at) is None
        assert km.quote([{**_candle(at, 0.4, 0.5, 1), side: None}], at) is None
    quiet = {**_candle(at, 0.4, 0.5, 1), "volume_fp": None}
    assert km.quote([quiet], at) == {"bid": 0.4, "ask": 0.5, "traded": 0.0}


def _event() -> km.Event:
    return km.join(_legs(), [_row()])[0][0]


def test_a_row_has_each_quote_at_the_decision_and_at_kick_off() -> None:
    taken = datetime(2026, 12, 18, 17, tzinfo=UTC)
    found = {
        o: [_candle(taken, ask - 0.01, ask, 5), _candle(KICKOFF, ask, ask + 0.02, 7)]
        for o, ask in (("H", 0.5), ("D", 0.25), ("A", 0.3))
    }
    row = km.row_of(_event(), found)
    assert row["event"] == "KXBUNDESLIGAGAME-26DEC19RBLBVB"
    assert row["decided"] == "2026-12-18T17:00:00+00:00"
    assert (row["division"], row["season"], row["date"]) == ("D1", "2627", "2026-12-19")
    assert (row["home"], row["away"]) == ("RB Leipzig", "Dortmund")
    assert row["kickoff"] == "2026-12-19T17:30:00+00:00"
    assert row["quotes"]["pre"]["H"] == {"bid": 0.49, "ask": 0.5, "traded": 5.0}
    assert row["quotes"]["closing"]["A"] == {"bid": 0.3, "ask": 0.32, "traded": 12.0}


def test_net_odds_take_off_the_taker_fee_and_refuse_an_empty_side() -> None:
    # 0.07 x 0.5 x 0.5 = 0.0175 a contract, so one dollar costs 0.5175.
    assert km.net_odds(0.5) == pytest.approx(1 / 0.5175)
    assert km.net_odds(0.2) == pytest.approx(1 / (0.2 + 0.07 * 0.2 * 0.8))
    assert km.net_odds(0.0) is None
    assert km.net_odds(1.0) is None


def _quotes(h: dict[str, float] | None) -> dict[str, Any]:
    side = {"bid": 0.2, "ask": 0.25, "traded": 1.0}
    return {"date": "2026-12-19", "home": "RB Leipzig", "away": "Dortmund",
            "quotes": {"pre": {"H": h, "D": side, "A": side},
                       "closing": {"H": side, "D": side, "A": side}}}  # fmt: skip


def test_quotes_become_one_more_bookmakers_odds() -> None:
    other = _row(day="2026-05-01")
    rows = [_row(), other]
    out = km.with_prices(rows, [_quotes({"bid": 0.48, "ask": 0.5, "traded": 9.0})])
    assert out[0]["odds"]["KALSHI.pre.H"] == pytest.approx(1 / 0.5175)
    assert out[0]["odds"]["KALSHI.closing.A"] == pytest.approx(1 / (0.25 + 0.07 * 0.25 * 0.75))
    assert out[0]["odds"]["Avg.pre.H"] == 2.0
    assert out[1] == other
    assert "KALSHI.pre.H" not in rows[0]["odds"]  # the rows given are not changed


@pytest.mark.parametrize("h", [None, {"bid": 0.0, "ask": 1.0, "traded": 0.0}])
def test_an_outcome_with_no_offer_gets_no_price(h: dict[str, float] | None) -> None:
    (out,) = km.with_prices([_row()], [_quotes(h)])
    assert "KALSHI.pre.H" not in out["odds"]
    assert "KALSHI.pre.D" in out["odds"]


def test_the_matches_of_a_store_with_quotes_have_kalshis_odds(tmp_path: Path) -> None:
    football.save(tmp_path, "D1", [_row()], NOW - timedelta(hours=1))
    assert km.read(tmp_path, "D1") == []
    (bare,) = betting.load_matches(tmp_path, ["D1"], NOW)
    assert bare.three_way(km.BOOK, football.PRE) is None
    quotes = _quotes({"bid": 0.48, "ask": 0.5, "traded": 9.0})
    assert km.save(tmp_path, "D1", [quotes]) == 1
    assert km.save(tmp_path / "new" / "store", "D1", [quotes]) == 1  # it makes the folders
    assert km.read(tmp_path, "D1") == [quotes]
    (priced,) = betting.load_matches(tmp_path, ["D1"], NOW)
    offers = priced.three_way(km.BOOK, football.PRE)
    assert offers is not None
    assert offers[0] == pytest.approx(1 / 0.5175)
    # The closing price is not in what a rule sees before the match.
    assert not any("closing" in k for k in priced.blind().odds)


def test_the_pull_saves_each_division_and_reads_a_cached_market_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    root = tmp_path / "store"
    football.save(root, "D1", [_row()], NOW - timedelta(hours=1))
    play_off = _legs(day="26MAY25")
    asked = []

    def read(url: str) -> Any:
        asked.append(url)
        if "candlesticks" in url:
            return {"candlesticks": [_candle(datetime(2026, 12, 18, 16, tzinfo=UTC), 0.4, 0.5, 2)]}
        return {"markets": [*_legs(), *play_off] if "/historical/" in url else [], "cursor": ""}

    cache = tmp_path / "candles"
    saved, refused = puller.pull(root, "D1", cache, NOW, read)
    assert saved == 1
    assert refused == {"KXBUNDESLIGAGAME-26MAY25RBLBVB": "no match row"}
    assert km.read(root, "D1")[0]["quotes"]["pre"]["H"]["ask"] == 0.5
    assert sum("candlesticks" in u for u in asked) == 3
    assert len(list(cache.glob("*.json"))) == 3
    puller.pull(root, "D1", cache, NOW, read)
    assert sum("candlesticks" in u for u in asked) == 3  # the second pull read the cache

    monkeypatch.setattr(puller, "pull", lambda r, d, c, n: (1, {f"{d}-x": f"{r.name} {c.name}"}))
    puller.main(["D1", "--root", str(root)])
    out = capsys.readouterr().out
    assert "D1: 1 matches, refused {'store store-candles': 1}" in out
    assert "D1-x: store store-candles" in out


def test_the_pull_needs_the_match_rows_first(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="D1"):
        puller.pull(tmp_path, "D1", tmp_path / "c", NOW, lambda _url: json.loads("{}"))


def test_the_tick_never_pulls_the_quotes_of_a_strategy_that_reads_them() -> None:
    registry = units.load()
    unit = registry.strategies["football-odds-dispersion-kalshi"]
    assert {d.dataset for d in unit.datasets} == {km.DATASET}
    needed = tick._active_needs(registry, {unit.status})
    assert needed
    assert km.DATASET not in {source.dataset for source, _ in needed}


def test_the_tick_waits_for_the_quotes_before_it_evaluates_the_strategy(tmp_path: Path) -> None:
    registry, store = units.load(), Store(tmp_path)
    unit = registry.strategies["football-odds-dispersion-kalshi"]
    for division in unit.tickers:
        football.save(tmp_path, division, [_row()], NOW)
    absent = autoeval.missing(registry, store, unit)
    assert absent == [f"kalshi-matches/{d}" for d in unit.tickers]
    for division in unit.tickers[1:]:
        km.save(tmp_path, division, [_quotes(None)])
    assert autoeval.missing(registry, store, unit) == [f"kalshi-matches/{unit.tickers[0]}"]
    km.save(tmp_path, unit.tickers[0], [_quotes(None)])
    assert autoeval.missing(registry, store, unit) == []
    # A betting strategy that reads no quotes doesn't wait for them.
    other = registry.strategies["football-odds-dispersion-named-books"]
    assert autoeval.missing(registry, Store(tmp_path), other) == []


def test_a_strategy_still_waits_for_its_match_rows(tmp_path: Path) -> None:
    registry = units.load()
    unit = registry.strategies["football-odds-dispersion-named-books"]
    absent = autoeval.missing(registry, Store(tmp_path), unit)
    assert absent == [f"football-data/{d}" for d in unit.tickers]


def test_a_market_s_candles_stay_in_their_folder(tmp_path: Path) -> None:
    cache = tmp_path / "candles"
    cache.mkdir()
    (cache / "..%2Fout.json").write_text("[1]", encoding="utf-8")
    found = puller.cached(cache, {"ticker": "../out"}, NOW, lambda _: pytest.fail("a request"))
    assert found == [1]
