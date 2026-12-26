"""Tests for pre-release Kalshi economic forecasts and surprises (#1405)."""

from __future__ import annotations

import io
from datetime import UTC, datetime, timedelta
from urllib.error import HTTPError

import pytest

from open_familyoffice.data.macro import release_forecasts as rf
from open_familyoffice.store.store import KNOWN


def _http_error(code: int) -> HTTPError:
    return HTTPError("https://example.test", code, "err", {}, io.BytesIO(b""))


def test_median_discrete_and_interpolated():
    listed = [0.1, 0.2, 0.3, 0.4]
    assert rf.median(listed, {0.1: 0.9, 0.2: 0.6, 0.3: 0.4, 0.4: 0.1}, discrete=True) == 0.3
    assert rf.median(listed, {0.2: 0.5, 0.3: 0.2}, discrete=True) is None
    assert rf.median(listed, {0.2: 0.7, 0.3: 0.5}, discrete=True) == 0.3
    assert rf.median(listed, {0.1: 0.8, 0.3: 0.2}, discrete=True) is None
    assert rf.median(listed, {0.2: 0.4, 0.3: 0.6}, discrete=True) is None
    assert rf.median(listed, {0.1: 0.9, 0.2: 0.8}, discrete=True) is None
    assert rf.median([100.0, 200.0], {100.0: 0.75, 200.0: 0.25}, discrete=False) == 150.0
    assert rf.median([100.0, 200.0], {100.0: 0.8, 200.0: 0.5}, discrete=False) == 200.0
    assert rf.median([0.0, 1.0], {0.0: 0.7, 1.0: 0.1}, discrete=False) == 0.333333


def test_parse_actual_numeric_and_discrete_fallback():
    listed = [3.5, 3.75, 4.0]
    numeric = [
        {
            "floor_strike": 3.5,
            "result": "yes",
            "settlement_ts": "2026-09-16T18:20:00Z",
            "expiration_value": "3.75%",
        },
        {
            "floor_strike": 3.75,
            "result": "no",
            "settlement_ts": "2026-09-16T18:20:00Z",
            "expiration_value": "3.75",
        },
    ]
    assert rf.parse_actual(numeric, listed, discrete=True) == 3.75
    assert rf.parse_actual(numeric, listed, discrete=False) == 3.75
    no_ts = [{"floor_strike": 3.5, "result": "yes", "expiration_value": "3.75"}]
    assert rf.parse_actual(no_ts, listed, discrete=True) is None
    bad_suffix = [
        {
            "floor_strike": 3.5,
            "result": "yes",
            "settlement_ts": "2026-09-16T18:20:00Z",
            "expiration_value": "3.75X",
        }
    ]
    assert rf.parse_actual(bad_suffix, listed, discrete=False) is None
    commas = [
        {
            "floor_strike": 100000,
            "result": "yes",
            "settlement_ts": "2026-05-08T14:00:00Z",
            "expiration_value": "115,000",
        }
    ]
    assert rf.parse_actual(commas, [100000.0], discrete=False) == 115000.0
    mixed = [
        {
            "floor_strike": 3.5,
            "result": "yes",
            "settlement_ts": "2026-03-18T18:13:00Z",
            "expiration_value": "3.75",
        },
        {
            "floor_strike": 3.75,
            "result": "no",
            "settlement_ts": "2026-03-18T18:13:00Z",
            "expiration_value": "",
        },
    ]
    assert rf.parse_actual(mixed, listed, discrete=False) is None
    assert rf.parse_actual(mixed, listed, discrete=True) == 3.75
    free_text = [
        {
            "floor_strike": 3.5,
            "result": "yes",
            "settlement_ts": "2026-03-18T18:13:00Z",
            "expiration_value": "Yes",
        },
        {
            "floor_strike": 3.75,
            "result": "no",
            "settlement_ts": "2026-03-18T18:13:00Z",
            "expiration_value": "Yes",
        },
    ]
    assert rf.parse_actual(free_text, listed, discrete=True) == 3.75
    assert rf.parse_actual(free_text, listed, discrete=False) is None
    gapped = [
        {
            "floor_strike": 3.5,
            "result": "yes",
            "settlement_ts": "2026-03-18T18:13:00Z",
            "expiration_value": "",
        },
        {
            "floor_strike": 4.0,
            "result": "no",
            "settlement_ts": "2026-03-18T18:13:00Z",
            "expiration_value": "",
        },
    ]
    assert rf.parse_actual(gapped, listed, discrete=True) is None
    assert rf.parse_actual([], listed, discrete=True) is None
    non_finite = [
        {
            "floor_strike": 3.5,
            "result": "yes",
            "settlement_ts": "2026-03-18T18:13:00Z",
            "expiration_value": "nan",
        }
    ]
    assert rf.parse_actual(non_finite, listed, discrete=True) is None
    disagree = [
        {
            "floor_strike": 3.5,
            "result": "yes",
            "settlement_ts": "2026-03-18T18:13:00Z",
            "expiration_value": "3.75",
        },
        {
            "floor_strike": 3.75,
            "result": "no",
            "settlement_ts": "2026-03-18T18:13:00Z",
            "expiration_value": "4.00",
        },
    ]
    assert rf.parse_actual(disagree, listed, discrete=False) is None


def test_event_cutoff_enforces_pre_release_buffer():
    late_gdp = [{"close_time": "2026-10-29T15:13:19Z"}]
    assert rf.event_cutoff(late_gdp, 8, 30) == datetime(2026, 10, 29, 12, 0, tzinfo=UTC)
    early_close = [{"close_time": "2026-10-29T11:30:00Z"}]
    assert rf.event_cutoff(early_close, 8, 30) == datetime(2026, 10, 29, 11, 30, tzinfo=UTC)
    winter_fomc = [{"close_time": "2026-12-09T18:55:00Z"}]
    assert rf.event_cutoff(winter_fomc, 14, 0) == datetime(2026, 12, 9, 18, 30, tzinfo=UTC)


def test_event_prices_live_batch_and_historical_fallback():
    cutoff = datetime(2026, 10, 14, 12, 0, tzinfo=UTC)
    end = int(cutoff.timestamp())
    start = int((cutoff - rf.WINDOW).timestamp())

    def fake_read(url: str):
        if "/markets/candlesticks?" in url:
            assert f"start_ts={start}&end_ts={end}&period_interval=60" in url
            if "LIVE-1" in url:
                assert "market_tickers=LIVE-1,EMPTY-1,HIST%201,MISS-1&" in url
            return {
                "markets": [
                    {
                        "market_ticker": "LIVE-1",
                        "candlesticks": [
                            {
                                "end_period_ts": start,
                                "volume_fp": "10",
                                "price": {"close_dollars": "0.99"},
                            },
                            {
                                "end_period_ts": end - 3600,
                                "volume_fp": "0",
                                "price": {"close_dollars": "0.10"},
                            },
                            {
                                "end_period_ts": end - 2400,
                                "volume_fp": "3",
                                "price": {},
                            },
                            {
                                "end_period_ts": end - 1800,
                                "volume_fp": "1",
                                "price": {"close_dollars": "1.00"},
                            },
                            {
                                "end_period_ts": end,
                                "volume_fp": "2",
                                "price": {"close_dollars": "1.50"},
                            },
                            {
                                "end_period_ts": end + 60,
                                "volume_fp": "8",
                                "price": {"close_dollars": "0.20"},
                            },
                        ],
                    },
                    {"market_ticker": "EMPTY-1", "candlesticks": []},
                ]
            }
        if "/historical/markets/HIST%201/" in url:
            return {
                "candlesticks": [
                    {"end_period_ts": end - 600, "volume": 1, "price": {"close": "0.41"}},
                ]
            }
        if "/historical/markets/MISS-1/" in url:
            raise _http_error(404)
        raise _http_error(500)

    got = rf.event_prices(["LIVE-1", "EMPTY-1", "HIST 1", "MISS-1"], cutoff, fake_read)
    assert got == {"LIVE-1": 1.0, "HIST 1": 0.41}
    with pytest.raises(HTTPError):
        rf.event_prices(["BOOM-1"], cutoff, fake_read)


def test_fetch_forecast_surprise_and_incremental():
    c_early = datetime(2026, 9, 11, 12, 0, tzinfo=UTC)
    c_late = datetime(2026, 10, 14, 12, 0, tzinfo=UTC)
    future = (datetime.now(UTC) + timedelta(days=5)).isoformat()
    markets = [
        {
            "ticker": "KXCPI-26JUL-T0.2",
            "event_ticker": "KXCPI-26JUL",
            "strike_type": "greater",
            "floor_strike": 0.2,
            "close_time": "2026-08-12T12:25:00Z",
        },
        {
            "ticker": "KXCPI-26AUG-T0.2",
            "event_ticker": "KXCPI-26AUG",
            "strike_type": "between",
            "floor_strike": 0.2,
            "close_time": "2026-09-11T12:25:00Z",
        },
        {
            "ticker": "KXCPI-26EARLY-T0.2",
            "event_ticker": "KXCPI-26EARLY",
            "strike_type": "greater",
            "floor_strike": 0.2,
            "close_time": "2026-09-11T12:25:00Z",
            "settlement_ts": "2026-10-14T15:00:00Z",
            "expiration_value": "Yes",
            "result": "yes",
        },
        {
            "ticker": "KXCPI-26EARLY-T0.3",
            "event_ticker": "KXCPI-26EARLY",
            "strike_type": "greater",
            "floor_strike": 0.3,
            "close_time": "2026-09-11T12:25:00Z",
            "settlement_ts": "2026-10-14T15:00:00Z",
            "expiration_value": "Yes",
            "result": "no",
        },
        {
            "ticker": "KXCPI-26SEP-T0.2",
            "event_ticker": "KXCPI-26SEP",
            "strike_type": "greater",
            "floor_strike": 0.2,
            "close_time": "2026-10-14T12:29:00Z",
            "settlement_ts": "2026-10-14T13:10:00Z",
            "expiration_value": "0.4",
            "result": "yes",
        },
        {
            "ticker": "KXCPI-26SEP-T0.3",
            "event_ticker": "KXCPI-26SEP",
            "strike_type": "greater",
            "floor_strike": 0.3,
            "close_time": "2026-10-14T12:29:00Z",
            "settlement_ts": "2026-10-14T13:10:00Z",
            "expiration_value": "0.4",
            "result": "yes",
        },
        {
            "ticker": "KXCPI-26OCT-T0.2",
            "event_ticker": "KXCPI-26OCT",
            "strike_type": "greater",
            "floor_strike": 0.2,
            "close_time": future,
        },
    ]

    def fake_read(url: str):
        assert "KXCPI-26AUG" not in url
        if "/historical/markets?" in url:
            assert "series_ticker=KXCPI" in url
            return {"markets": [], "cursor": ""}
        if "/markets?" in url:
            assert "series_ticker=KXCPI" in url
            return {"markets": markets, "cursor": ""}
        if "KXCPI-26EARLY-T0.2" in url:
            ts = int(c_early.timestamp())
            return {
                "markets": [
                    {
                        "market_ticker": "KXCPI-26EARLY-T0.2",
                        "candlesticks": [
                            {
                                "end_period_ts": ts,
                                "volume_fp": "10",
                                "price": {"close_dollars": "0.70"},
                            }
                        ],
                    },
                    {
                        "market_ticker": "KXCPI-26EARLY-T0.3",
                        "candlesticks": [
                            {
                                "end_period_ts": ts,
                                "volume_fp": "10",
                                "price": {"close_dollars": "0.35"},
                            }
                        ],
                    },
                ]
            }
        if "KXCPI-26SEP-T0.2" in url:
            ts = int(c_late.timestamp())
            return {
                "markets": [
                    {
                        "market_ticker": "KXCPI-26SEP-T0.2",
                        "candlesticks": [
                            {
                                "end_period_ts": ts,
                                "volume_fp": "10",
                                "price": {"close_dollars": "0.70"},
                            }
                        ],
                    },
                    {
                        "market_ticker": "KXCPI-26SEP-T0.3",
                        "candlesticks": [
                            {
                                "end_period_ts": ts,
                                "volume_fp": "10",
                                "price": {"close_dollars": "0.35"},
                            }
                        ],
                    },
                ]
            }
        if "/historical/markets/" in url:
            return {"candlesticks": []}
        return {"markets": []}

    forecasts = rf.fetch("cpi.forecast", "daily", None, read=fake_read)
    assert [b.time for b in forecasts] == [c_early.isoformat(), c_late.isoformat()]
    assert forecasts[1].values == {
        "forecast": 0.3,
        "forecast_time": c_late.timestamp(),
        KNOWN: c_late.timestamp(),
    }

    asked = []

    def on_time(release: int) -> list[str]:
        asked.append(release)
        return ["2026-09-11", "2026-10-14"]

    surprises = rf.fetch("cpi.surprise", "daily", None, read=fake_read, listed=on_time)
    assert asked == [10]
    s_sep = datetime(2026, 10, 14, 13, 10, tzinfo=UTC)
    s_early = datetime(2026, 10, 14, 15, 0, tzinfo=UTC)
    assert [b.time for b in surprises] == [s_sep.isoformat(), s_early.isoformat()]
    assert surprises[0].values == {
        "forecast": 0.3,
        "forecast_time": c_late.timestamp(),
        KNOWN: s_sep.timestamp(),
        "actual": 0.4,
        "surprise": 0.1,
    }

    assert rf.fetch("cpi.forecast", "daily", c_late.isoformat(), read=fake_read) == []
    # With no new event, FRED isn't asked.
    last = s_early.isoformat()
    assert rf.fetch("cpi.surprise", "daily", last, read=fake_read, listed=on_time) == []
    assert asked == [10]
    # The day of the settlement has a release, and the day of its forecast has none (#4342).
    late = rf.fetch("cpi.surprise", "daily", None, fake_read, listed=lambda _: ["2026-10-14"])
    assert late == surprises[:1]
    with pytest.raises(ValueError, match="unknown release forecast series"):
        rf.fetch("bogus.forecast", "daily", None, read=fake_read)
    with pytest.raises(ValueError, match="unknown release forecast series"):
        rf.fetch("cpi.bogus", "daily", None, read=fake_read)


def test_a_settlement_in_the_future_is_left_out_and_the_other_events_stay(caplog):  # #3846
    now = datetime(2026, 11, 1, tzinfo=UTC)

    def event(name: str, settled: datetime) -> dict[str, dict]:
        market = {
            "event_ticker": name,
            "strike_type": "greater",
            "floor_strike": 0.2,
            "close_time": "2026-10-14T12:25:00Z",
            "settlement_ts": settled.isoformat(),
            "expiration_value": "0.3",
            "result": "yes",
        }
        return {name: market}

    edge = now + rf.FUTURE_GRACE
    late = edge + timedelta(seconds=1)
    markets = event("LATE", late) | event("EDGE", edge) | event("PAST", now - timedelta(days=1))
    found = rf._collect_candidates(markets, rf.SURPRISE, 8, 30, True, None, now)
    assert [c[3][0]["event_ticker"] for c in found] == ["PAST", "EDGE"]
    assert caplog.messages == [f"Kalshi: LATE settled in the future, at {late.isoformat()}"]
    # A forecast is known at its cutoff, so a bad settlement time doesn't matter to it.
    assert len(rf._collect_candidates(markets, rf.FORECAST, 8, 30, True, None, now)) == 3


def _settled_event(series: str, closed: str, settled: str) -> list[dict]:
    """Two markets of one event, whose strikes 1 and 2 bracket the median, settled at 2."""
    return [
        {
            "ticker": f"{series}-T{strike}",
            "event_ticker": series,
            "strike_type": "greater",
            "floor_strike": strike,
            "close_time": closed,
            "settlement_ts": settled,
            "expiration_value": "2",
            "result": result,
        }
        for strike, result in ((1, "yes"), (2, "no"))
    ]


def _reader(markets: list[dict]):
    """A fake Kalshi that lists ``markets``, each with one trade a day before its close."""

    def read(url: str):
        if "candlesticks" not in url:
            return {"markets": [] if "/historical/" in url else markets, "cursor": ""}
        rows = []
        for market in markets:
            ts = int(datetime.fromisoformat(market["close_time"]).timestamp()) - 86400
            price = "0.70" if market["floor_strike"] == 1 else "0.30"
            candle = {"end_period_ts": ts, "volume_fp": "1", "price": {"close_dollars": price}}
            rows.append({"market_ticker": market["ticker"], "candlesticks": [candle]})
        return {"markets": rows}

    return read


# The day in New York is the day before the UTC day at each close: 02:00 UTC is 22:00 there.
@pytest.mark.parametrize(
    ("family", "series", "release"),
    [("cpi", "KXCPI", 10), ("payrolls", "KXPAYROLLS", 50), ("gdp", "KXGDP", 53)],
)
def test_a_surprise_needs_a_release_on_the_new_york_day_of_its_forecast(
    caplog, family, series, release
):  # #4342
    read = _reader(_settled_event(series, "2025-10-04T02:00:00Z", "2025-11-20T14:48:11Z"))
    asked = []

    def listed(days: list[str]):
        return lambda wanted: asked.append(wanted) or days

    symbol = f"{family}.surprise"
    assert len(rf.fetch(symbol, "daily", None, read, listed(["2025-10-03"]))) == 1
    assert caplog.messages == []
    for days in ([], ["2025-10-04", "2025-11-20"]):
        assert rf.fetch(symbol, "daily", None, read, listed(days)) == []
        assert caplog.messages == [
            f"Kalshi: {series} has a forecast of 2025-10-03, a day with no release"
        ]
        caplog.clear()
    assert asked == [release] * 3


def test_a_lapsed_event_with_one_market_is_left_out_and_named(caplog):  # #4342
    read = _reader(_settled_event("KXCPI", "2025-10-15T12:25:00Z", "2025-10-24T13:20:42Z")[:1])
    assert rf.fetch("cpi.surprise", "daily", None, read, lambda _: ["2025-10-24"]) == []
    assert caplog.messages == ["Kalshi: KXCPI has a forecast of 2025-10-15, a day with no release"]


@pytest.mark.parametrize(
    ("symbol", "series"), [("payrolls.forecast", "KXPAYROLLS"), ("fed.surprise", "KXFED")]
)
def test_a_forecast_and_a_fed_surprise_ask_for_no_calendar(symbol, series):  # #4342
    def listed(release: int) -> list[str]:
        raise AssertionError(f"asked FRED for release {release}")

    read = _reader(_settled_event(series, "2025-10-03T12:25:00Z", "2025-11-20T14:48:11Z"))
    assert len(rf.fetch(symbol, "daily", None, read, listed)) == 1


def test_the_calendar_names_each_family_s_own_release():  # #4342
    names = {family: rf.releases.RELEASES[i].name for family, i in rf.CALENDAR.items()}
    assert names == {
        "cpi": "Consumer Price Index",
        "payrolls": "Employment Situation",
        "gdp": "Gross Domestic Product",
    }
