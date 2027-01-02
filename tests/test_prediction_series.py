"""A prediction market's series: listing its markets, and its membership at each time (#1495).

The Kalshi and Polymarket responses are cut from ones the two APIs returned on 2026-12-03
(``tests/fixtures/prediction_series/``). The Polymarket trades keep only the fields the
fetcher reads.
"""

# Reads data: tests/fixtures, units

import gzip
import io
import json
import urllib.error
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from open_familyoffice import tick
from open_familyoffice.betting import prediction_series
from open_familyoffice.betting.prediction_series import Listed, Member, members, membership, patient
from open_familyoffice.costs import costs
from open_familyoffice.data.markets import (
    fetchers,
    kalshi,
    polymarket,
    polymarket_prices,
    polymarket_wallets,
    web,
)
from open_familyoffice.schedule import DAILY, HOURLY
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import PREDICTION, Source, load

FIXTURES = Path(__file__).parent / "fixtures" / "prediction_series"
KALSHI = json.loads((FIXTURES / "kalshi.json").read_text())
POLY = json.loads((FIXTURES / "polymarket.json").read_text())
NOW = datetime(2026, 12, 3, 12, tzinfo=UTC)
T525, T500, APR = "KXFED-26SEP-T5.25", "KXFED-26SEP-T5.00", "KXFED-27APR-T6.00"
UP15 = "0x72997442e76dfc8ce295a8ff2de65e7fdc219f6ab72b6103147a35451ca55352"
UP16 = "0x0ecdbc27eda94366284bf4c8e990017491d57f95c53dcd2353d6104ff7cb9e54"


def _error(code):
    return urllib.error.HTTPError("https://x", code, "no", None, None)  # type: ignore[arg-type]


def _at(text):
    return datetime.fromisoformat(text)


# Waiting after a 429


def test_a_429_is_tried_again_after_each_wait():
    answers, slept = [_error(429), _error(429), {"ok": 1}], []

    def read(url):
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    assert patient(read, (3, 5, 7), slept.append)("u") == {"ok": 1}
    assert slept == [3, 5]


def test_another_error_is_raised_at_once_and_a_429_after_the_last_wait():
    slept, asked = [], []

    def refused(url):
        asked.append(url)
        raise _error(404)

    with pytest.raises(urllib.error.HTTPError) as caught:
        patient(refused, (3,), slept.append)("u")
    assert caught.value.code == 404 and slept == [] and asked == ["u"]

    def busy(url):
        asked.append(url)
        raise _error(429)

    asked.clear()
    with pytest.raises(urllib.error.HTTPError) as caught:
        patient(busy, (3, 5), slept.append)("u")
    assert caught.value.code == 429 and slept == [3, 5] and len(asked) == 3


def test_the_default_pause_is_time_sleep_looked_up_when_it_pauses(monkeypatch):
    slept, answers = [], [_error(429), {"ok": 1}]
    monkeypatch.setattr(prediction_series.time, "sleep", slept.append)

    def read(url):
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    assert patient(read)("u") == {"ok": 1}
    assert slept == [prediction_series.WAITS[0]]


@pytest.mark.parametrize("module", [kalshi, polymarket])
def test_each_venue_waits_after_a_429(monkeypatch, module):
    slept, answers = [], [_error(429), io.BytesIO(b'{"ok": 1}')]
    monkeypatch.setattr(prediction_series.time, "sleep", slept.append)

    def urlopen(request, timeout):
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    monkeypatch.setattr(module.urllib.request, "urlopen", urlopen)
    assert module.get("https://example.org/x") == {"ok": 1}
    assert slept == [1]


def test_polymarket_asks_for_gzip_and_reads_it(monkeypatch):
    seen = []

    def urlopen(request, timeout):
        seen.append(request.get_header("Accept-encoding"))
        return io.BytesIO(gzip.compress(b'{"events": []}'))

    monkeypatch.setattr(polymarket.urllib.request, "urlopen", urlopen)
    assert polymarket.get("https://example.org/x") == {"events": []}
    assert seen == ["gzip"]
    monkeypatch.setattr(web, "MAX_BYTES", 20)
    big = gzip.compress(b'{"x": "' + b"a" * 100 + b'"}')
    monkeypatch.setattr(polymarket.urllib.request, "urlopen", lambda r, timeout: io.BytesIO(big))
    with pytest.raises(ValueError, match="example.org/big"):
        polymarket.get("https://example.org/big")


# Membership


def test_markets_that_open_together_share_one_bar_in_time_order():
    later, first = _at("2026-02-01T00:00:00+00:00"), _at("2026-01-01T00:00:00+00:00")
    closes = _at("2026-03-01T00:00:00+00:00")
    got = membership([Listed("b", later, closes), Listed("a", first, closes),
                      Listed("c", later, closes + timedelta(seconds=1))])  # fmt: skip
    assert got == [Bar(first.isoformat(), {"a": closes.timestamp()}),
                   Bar(later.isoformat(), {"b": closes.timestamp(),
                                           "c": closes.timestamp() + 1})]  # fmt: skip


def test_a_market_is_settled_at_its_payout_bar():
    assert prediction_series.settled([Bar("2026-01-01T00:00:00+00:00", {"price": 0.5})]) is None
    bars = [Bar("2026-01-01T00:00:00+00:00", {"price": 0.5}),
            Bar("2026-01-02T00:00:00+00:00", {"payout": 1.0})]  # fmt: skip
    assert prediction_series.settled(bars) == _at("2026-01-02T00:00:00+00:00")


def _store_with_series(tmp_path):
    store = Store(tmp_path)
    opened = _at("2026-01-01T00:00:00+00:00")
    later = _at("2026-02-01T00:00:00+00:00")
    closes = _at("2026-01-10T00:00:00+00:00")
    store.record(Source("kalshi", "S"), membership([Listed("A", opened, closes),
                                                    Listed("B", later, closes)]), NOW)  # fmt: skip
    store.record(Source("kalshi", "A"), [Bar("2026-01-11T00:00:00+00:00", {"payout": 1.0})], NOW)
    return store


def test_members_are_the_markets_open_by_then_with_their_settlement_by_then(tmp_path):
    store = _store_with_series(tmp_path)
    source = Source("kalshi", "S")
    closes = _at("2026-01-10T00:00:00+00:00")
    assert members(store, source, _at("2025-12-31T23:59:59+00:00")) == []
    opened = _at("2026-01-01T00:00:00+00:00")
    assert members(store, source, opened) == [Member("A", opened, closes, None)]
    before = _at("2026-01-10T23:59:59+00:00")
    assert members(store, source, before)[0].settled is None
    paid = _at("2026-01-11T00:00:00+00:00")
    assert members(store, source, paid) == [Member("A", opened, closes, paid)]
    late = members(store, source, _at("2026-02-01T00:00:00+00:00"))
    assert [m.market for m in late] == ["A", "B"] and late[1].settled is None
    assert late[0].closes.tzinfo == UTC
    assert members(store, source, NOW, HOURLY) == []  # an hourly series is a file of its own


def test_a_pull_needs_the_store_root():
    with pytest.raises(ValueError, match="no store root: a kalshi series"):
        prediction_series.pull(None, "kalshi", [], lambda m, last: [])


def test_a_pull_records_each_unsettled_market_from_its_last_bar(tmp_path):
    store = _store_with_series(tmp_path)
    store.record(Source("kalshi", "B"), [Bar("2026-02-02T00:00:00+00:00", {"price": 0.4})], NOW,
                 HOURLY)  # fmt: skip
    listed = [
        Listed("A", _at("2026-01-01T00:00:00+00:00"), _at("2026-01-10T00:00:00+00:00")),
        Listed("B", _at("2026-02-01T00:00:00+00:00"), _at("2026-03-01T00:00:00+00:00")),
        Listed("C", _at("2026-02-01T00:00:00+00:00"), _at("2026-03-01T00:00:00+00:00")),
    ]
    asked = []

    def read(market, last):
        asked.append((market, last))
        return [Bar("2026-02-03T00:00:00+00:00", {"price": 0.6})]

    got = prediction_series.pull(tmp_path, "kalshi", listed, read, HOURLY, NOW)
    assert got == membership(listed)
    assert asked == [("A", None), ("B", "2026-02-02T00:00:00+00:00"), ("C", None)]
    asked.clear()
    prediction_series.pull(tmp_path, "kalshi", listed, read, DAILY, NOW)
    assert asked == [("B", None), ("C", None)]  # A's daily series has its payout
    record = store.records(Source("kalshi", "C"), HOURLY)[0]
    assert record["seen_at"] == NOW.isoformat()


def test_a_pull_with_no_time_sees_the_bars_now(tmp_path):
    listed = [Listed("A", _at("2026-01-01T00:00:00+00:00"), _at("2026-01-10T00:00:00+00:00"))]
    before = datetime.now(UTC)
    prediction_series.pull(
        tmp_path,
        "kalshi",
        listed,
        lambda m, last: [Bar("2026-01-02T00:00:00+00:00", {"price": 0.5})],
    )
    seen = _at(Store(tmp_path).records(Source("kalshi", "A"))[0]["seen_at"])
    assert before <= seen <= datetime.now(UTC)


# Kalshi


def _kalshi_reader(pages=None):
    asked = []
    pages = pages or {}

    def read(url):
        asked.append(url)
        historical = "/historical/" in url
        if "/trades?" in url:
            trades = KALSHI["historical_trades" if historical else "live_trades"]
            ticker = trades["trades"][0]["ticker"]
            return trades if f"ticker={ticker}" in url else {"trades": [], "cursor": ""}
        key = "historical_markets" if historical else "live_markets"
        if key in pages:
            return pages[key].pop(0)
        return KALSHI[key]

    return read, asked


def test_a_kalshi_series_has_no_hyphen():
    assert kalshi.is_series("KXFED") and not kalshi.is_series(T525)


def test_a_kalshi_series_lists_both_tiers_and_each_page():
    more = {"markets": [KALSHI["historical_markets"]["markets"][0]], "cursor": "c1"}
    rest = {"markets": KALSHI["historical_markets"]["markets"][1:], "cursor": ""}
    read, asked = _kalshi_reader({"historical_markets": [more, rest]})
    got = kalshi.series_markets("KXFED", read)
    assert list(got) == [T525, T500, APR]
    assert asked[0] == f"{kalshi.URL}/historical/markets?series_ticker=KXFED&limit=1000"
    assert asked[1].endswith("&cursor=c1") and asked[2].startswith(f"{kalshi.URL}/markets?")
    newer = KALSHI["live_markets"]["markets"][0] | {"ticker": T525, "status": "active"}
    read, _ = _kalshi_reader({"live_markets": [{"markets": [newer], "cursor": None}]})
    assert kalshi.series_markets("KXFED", read)[T525]["status"] == "active"  # live wins


def test_a_kalshi_series_listing_stops_after_the_most_pages(monkeypatch):
    monkeypatch.setattr(web, "MAX_PAGES", 2)
    with pytest.raises(RuntimeError, match="^Kalshi KXFED/historical markets: no short page"):
        kalshi.series_markets("KXFED", lambda url: {"markets": [], "cursor": "again"})
    with pytest.raises(RuntimeError, match="^Kalshi KXFED live markets: no short page"):
        kalshi.series_markets("KXFED", lambda url: {"markets": [], "cursor": "/historical/" not in
                                                    url and "on"})  # fmt: skip


def test_a_kalshi_series_records_each_market_and_returns_its_membership(tmp_path):
    read, asked = _kalshi_reader()
    got = kalshi.fetch("KXFED", DAILY, None, read, root=tmp_path)
    sep, apr = _at("2025-08-06T14:30:00+00:00"), _at("2026-09-18T15:00:00+00:00")
    sep_close = _at("2026-09-16T17:55:00+00:00").timestamp()
    assert got == [
        Bar(sep.isoformat(), {T525: sep_close, T500: sep_close}),
        Bar(apr.isoformat(), {APR: _at("2027-04-28T17:55:00+00:00").timestamp()}),
    ]
    store = Store(tmp_path)
    t525 = store.bars(Source("kalshi", T525))
    assert [list(b.values) for b in t525] == [
        ["rules"],
        ["price", "size", "yes taker"],
        ["price", "size", "yes taker"],
        ["price", "size", "yes taker"],
        ["payout"],
    ]
    assert [list(b.values) for b in store.bars(Source("kalshi", T500))] == [["rules"], ["payout"]]
    assert len(store.bars(Source("kalshi", APR))) == 3  # rules and two trades, not settled
    assert not any("/markets/KX" in url for url in asked)  # the listing's records serve
    store.record(Source("kalshi", "KXFED"), got, NOW)
    assert {m.market for m in members(store, Source("kalshi", "KXFED"), sep)} == {T525, T500}
    asked.clear()
    kalshi.fetch("KXFED", DAILY, None, read, root=tmp_path)
    traded = [url for url in asked if "/trades?" in url]
    assert traded and all(f"ticker={APR}" in url for url in traded)
    last = store.bars(Source("kalshi", APR))[-1].time
    week = int((_at(last) - kalshi.OVERLAP).timestamp())
    assert f"min_ts={week}" in traded[0]


def test_a_kalshi_series_keeps_hourly_markets_apart(tmp_path):
    read, _ = _kalshi_reader()
    kalshi.fetch("KXFED", HOURLY, None, read, root=tmp_path)
    assert Store(tmp_path).bars(Source("kalshi", APR)) == []
    assert Store(tmp_path).bars(Source("kalshi", APR), HOURLY)


def test_a_kalshi_market_is_read_alone_with_or_without_a_root(tmp_path):
    read, asked = _kalshi_reader()

    def market_too(url):
        if url.endswith(f"/markets/{APR}"):
            return {"market": KALSHI["live_markets"]["markets"][0]}
        return read(url)

    got = kalshi.fetch(APR, DAILY, None, market_too, root=tmp_path)
    assert len(got) == 3 and not (tmp_path / "observations").exists()


# Polymarket


def _poly_reader(pages=None):
    asked = []
    pages = pages or {}

    def read(url):
        asked.append(url)
        if url.startswith(polymarket.SERIES_URL):
            return POLY["series"] if "slug=btc-up-or-down-daily" in url else []
        if url.startswith(polymarket.EVENTS_URL):
            if "closed=true" in url:
                return pages["closed"].pop(0) if "closed" in pages else POLY["events"]
            return pages["open"].pop(0) if "open" in pages else {"events": []}
        if "/resolutions?" in url:
            return POLY["resolutions"] if UP15 in url else {"data": []}
        if "/trades?" in url:
            return POLY["trades"] if UP15 in url else {"data": [], "pagination": {}}
        raise AssertionError(url)

    return read, asked


def test_a_polymarket_series_is_a_series_slug_or_a_tag():
    read, asked = _poly_reader()
    assert polymarket.series_filter("series:btc-up-or-down-daily", read) == ("series_id", "41")
    assert asked == [f"{polymarket.SERIES_URL}?slug=btc-up-or-down-daily"]
    asked.clear()
    assert polymarket.series_filter("tag:us-elections", read) == ("tag_slug", "us-elections")
    assert polymarket.series_filter(UP15, read) is None
    assert polymarket.series_filter("slug:x", read) is None
    assert asked == []
    with pytest.raises(ValueError, match="Polymarket has no series 'nothing'"):
        polymarket.series_filter("series:nothing", read)


def test_a_polymarket_series_lists_closed_then_open_events_by_page():
    first, second = POLY["events"]["events"]
    bare = second | {"markets": [second["markets"][0] | {"startDate": None, "endDate": ""}]}
    pages = {
        "closed": [{"events": [first], "next_cursor": "k1"}, {"events": [bare]}],
        "open": [{"events": [{"id": "9", "slug": "none"}], "next_cursor": None}],
    }
    read, asked = _poly_reader(pages)
    got = polymarket.series_markets("series_id", "41", read)
    assert list(got) == [UP15, UP16]
    assert got[UP16]["startDate"] == second["startDate"]  # the event's dates fill the market's
    assert got[UP16]["endDate"] == second["endDate"]
    assert got[UP15]["startDate"] == first["markets"][0]["startDate"]
    assert asked[0] == f"{polymarket.EVENTS_URL}?series_id=41&limit=500&closed=true"
    assert asked[1].endswith("&after_cursor=k1") and "closed=false" in asked[2]


def test_a_polymarket_series_leaves_out_a_market_with_no_condition_id():
    first = POLY["events"]["events"][0]
    blank = first["markets"][0] | {"conditionId": ""}
    unset = {k: v for k, v in first["markets"][0].items() if k != "conditionId"}
    event = first | {"markets": [blank, *first["markets"], unset]}
    pages = {"closed": [{"events": [event]}], "open": [{"events": []}]}
    read, _ = _poly_reader(pages)
    assert list(polymarket.series_markets("series_id", "41", read)) == [UP15]


def test_a_polymarket_series_listing_stops_after_the_most_pages(monkeypatch):
    monkeypatch.setattr(web, "MAX_PAGES", 2)
    with pytest.raises(RuntimeError, match="^Polymarket tag_slug=x events: no short page"):
        polymarket.series_markets("tag_slug", "x", lambda url: {"events": [], "next_cursor": "a"})


def test_a_polymarket_series_records_each_market_and_returns_its_membership(tmp_path):
    read, asked = _poly_reader()
    got = polymarket.fetch("series:btc-up-or-down-daily", DAILY, None, read, root=tmp_path)
    first, second = POLY["events"]["events"]
    assert got == membership([
        Listed(UP15, _at(first["markets"][0]["startDate"]), _at(first["markets"][0]["endDate"])),
        Listed(UP16, _at(second["markets"][0]["startDate"]),
               _at(second["markets"][0]["endDate"]))])  # fmt: skip
    store = Store(tmp_path)
    up15 = store.bars(Source("polymarket", UP15))
    assert [list(b.values) for b in up15][0] == ["rules"]
    assert up15[-1].values == {"payout": 0.0, "disputed": 0.0}
    assert sum("price" in b.values for b in up15) == 3
    assert [list(b.values) for b in store.bars(Source("polymarket", UP16))] == [["rules"]]
    assert not any(url.startswith(polymarket.GAMMA_URL) for url in asked)
    asked.clear()
    polymarket.fetch("series:btc-up-or-down-daily", DAILY, None, read, root=tmp_path)
    assert not any(UP15 in url for url in asked)  # settled: not read again
    assert any(f"condition={UP16}" in url for url in asked)


def test_a_failed_proposal_lookup_records_no_market_and_the_next_pull_asks_again(tmp_path):
    """A payout bar with no proposed bar would stop each later pull from asking (#5220)."""
    read, _ = _poly_reader()
    store, asked = Store(tmp_path), []

    def pull(fails):
        def lookup(found):
            asked.append(found is not None)  # only UP15 has a resolution
            if fails(found):
                raise RuntimeError("no result")
            return datetime(2025, 3, 15, tzinfo=UTC) if found else None

        return polymarket.fetch("series:btc-up-or-down-daily", DAILY, None, read,
                                root=tmp_path, lookup=lookup)  # fmt: skip

    def fields(market):
        return {name for b in store.bars(Source("polymarket", market)) for name in b.values}

    with pytest.raises(RuntimeError, match="no result"):
        pull(lambda found: found is not None)
    assert asked == [True] and fields(UP15) == set()
    with pytest.raises(RuntimeError, match="no result"):
        pull(lambda found: found is None)
    assert {"proposed", "payout"} <= fields(UP15) and fields(UP16) == set()
    asked.clear()
    pull(lambda found: False)
    assert asked == [False] and fields(UP16) == {"rules"}  # UP15 is settled, so not read again


def test_a_polymarket_series_reads_an_open_market_from_its_last_bar(tmp_path, monkeypatch):
    seen = {}

    def market_bars(condition, market, last, read, values, listed, lookup=None):
        seen[condition] = last
        return []

    monkeypatch.setattr(polymarket, "_market_bars", market_bars)
    store, when = Store(tmp_path), datetime(2025, 3, 14, tzinfo=UTC)
    store.record(Source("polymarket", UP16), [Bar(when.isoformat(), {"price": 0.5})], when)
    read, _ = _poly_reader()
    polymarket.fetch("series:btc-up-or-down-daily", DAILY, None, read, root=tmp_path)
    assert seen == {UP15: None, UP16: when.isoformat()}


def test_a_polymarket_market_with_no_dates_is_left_out(tmp_path):
    event = POLY["events"]["events"][0]
    undated = event | {"startDate": None, "endDate": None,
                       "markets": [event["markets"][0] | {"endDate": None}]}  # fmt: skip
    read, _ = _poly_reader({"closed": [{"events": [undated]}]})
    assert polymarket.fetch("tag:x", DAILY, None, read, root=tmp_path) == []
    nostart = event | {"startDate": None, "markets": [event["markets"][0] | {"startDate": None}]}
    read, _ = _poly_reader({"closed": [{"events": [nostart]}]})
    assert polymarket.fetch("tag:x", DAILY, None, read, root=tmp_path) == []


def test_a_polymarket_time_with_no_zone_is_utc():
    assert polymarket._at("2024-11-05") == datetime(2024, 11, 5, tzinfo=UTC)
    assert polymarket._at("2024-11-05T12:00:00+01:00").utcoffset() == timedelta(hours=1)


# The registry, the fetchers and the tick


def test_both_venues_get_the_root():
    assert {kalshi.DATASET, polymarket.DATASET} <= fetchers.ROOTED
    assert fetchers.FETCHERS[kalshi.DATASET] is kalshi.fetch


def test_each_registered_prediction_series_is_a_series_with_its_venue_fees():
    registry = load()
    found = [t for t in registry.tickers.values() if t.market == PREDICTION]
    assert len(found) >= 4
    for t in found:
        assert t.fees in costs.VENUES, t.id
        (source,) = t.sources
        if source.dataset == kalshi.DATASET:
            assert kalshi.is_series(source.symbol) and t.regulated, t.id
            assert t.fees == "kalshi"
        else:
            assert source.dataset in (
                polymarket.DATASET,
                polymarket_prices.DATASET,
                polymarket_wallets.DATASET,
            ), t.id
            assert source.symbol.partition(":")[0] in polymarket.SERIES, t.id
            assert not t.regulated and t.currency == "USDC", t.id


def test_the_tick_pulls_each_prediction_series_daily_unless_an_hourly_strategy_reads_it():
    registry = load()
    needed = tick.needs(registry, graphs=[])
    hourly = {x for s in registry.strategies.values()
              if s.status in tick.ACTIVE and s.horizon == HOURLY
              for t in s.tickers for x in registry.tickers[t].sources}  # fmt: skip
    for t in registry.tickers.values():
        if t.market == PREDICTION:
            want = HOURLY if t.sources[0] in hourly else DAILY
            assert needed[(t.sources[0], DAILY)] == want, t.id
    assert (Source(kalshi.DATASET, "KXFED"), HOURLY) not in needed


def test_the_tick_gives_a_series_the_root(tmp_path):
    seen = {}

    def fetch(symbol, horizon, last, root=None):
        seen[symbol] = root
        return [Bar("2026-01-01T00:00:00+00:00", {"A": 1.0})]

    store = Store(tmp_path)
    statuses = tick.pull(store, {"kalshi": fetch}, {(Source("kalshi", "KXFED"), DAILY): DAILY}, NOW)
    assert statuses == {"kalshi/KXFED": "ok"} and seen == {"KXFED": tmp_path}


def test_an_hourly_strategy_pulls_its_prediction_series_each_hour_with_daily_bars():
    import dataclasses

    registry = load()
    base = next(iter(registry.strategies.values()))
    hourly = dataclasses.replace(
        base, id="hourly-contracts", horizon=HOURLY, status="prelive",
        tickers=("KALSHI-FED", "SPY"), datasets=(),
    )  # fmt: skip
    daily = dataclasses.replace(hourly, id="daily-contracts", horizon=DAILY,
                                tickers=("KALSHI-CPI",))  # fmt: skip
    registry = dataclasses.replace(registry, strategies={hourly.id: hourly, daily.id: daily})
    needed = tick.needs(registry, graphs=[])
    fed = registry.tickers["KALSHI-FED"].sources[0]
    assert needed[(fed, DAILY)] == HOURLY  # its bars stay daily, but it is due each hour (#1812)
    assert (fed, HOURLY) not in needed
    assert needed[(registry.tickers["KALSHI-CPI"].sources[0], DAILY)] == DAILY
    assert needed[(registry.tickers["SPY"].sources[0], HOURLY)] == HOURLY
