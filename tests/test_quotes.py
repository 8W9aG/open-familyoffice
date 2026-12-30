"""A ticker's quoted spread replaces the estimate from its ``since`` (#841)."""

# Reads data: units

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from open_familyoffice import units
from open_familyoffice.backtests import context_fingerprint
from open_familyoffice.costs import quotes
from open_familyoffice.costs.quotes import Spread, hourly_key, own_spreads, quoted, spread, traded
from open_familyoffice.fields import RegistryError

PATH = Path("registry/tickers/X.yaml")
BLOCK = {"bps": 1, "since": date(2001, 4, 9), "source": "https://example.org/x",
         "checked": "2026-11-29"}  # fmt: skip


def test_a_spread_block_is_read_and_checked():
    s = spread(PATH, BLOCK)
    assert s == Spread(1.0, date(2001, 4, 9), "https://example.org/x", date(2026, 11, 29))
    with pytest.raises(RegistryError, match=r"spread.bps 0 is not a number above 0"):
        spread(PATH, {**BLOCK, "bps": 0})
    with pytest.raises(RegistryError, match=r"must start with https://"):
        spread(PATH, {**BLOCK, "source": "http://example.org"})
    with pytest.raises(RegistryError, match=r"spread.since 'soon' is not a date"):
        spread(PATH, {**BLOCK, "since": "soon"})
    with pytest.raises(RegistryError, match=r"spread.checked 'x' is not a date"):
        spread(PATH, {**BLOCK, "checked": "x"})
    with pytest.raises(RegistryError, match=r"missing"):
        spread(PATH, {"bps": 1})


def test_the_quote_holds_from_its_since_and_the_estimate_before():
    estimated = {"2001-02": 0.003, "2001-03": 0.004, "2001-04": 0.005, "2001-05": 0.006}
    months = ["2001-02", "2001-03", "2001-04", "2001-05", "2001-06"]
    quote = Spread(1.0, date(2001, 4, 9), "https://example.org", date(2026, 11, 29))
    assert quoted(estimated, quote, months) == {
        "2001-02": 0.003, "2001-03": 0.004, "2001-04": 0.0001, "2001-05": 0.0001,
        "2001-06": 0.0001}  # fmt: skip
    assert quoted(estimated, None, months) == estimated


def test_the_registered_funds_have_their_quoted_spreads():
    reg = units.load()
    bps = {t: reg.tickers[t].spread.bps for t in ("SPY", "IWM", "EEM", "TLT")}
    assert bps == {"SPY": 1.0, "IWM": 1.0, "EEM": 2.0, "TLT": 1.0}
    assert reg.tickers["QQQ"].spread is None  # no published figure was readable


def test_the_funds_of_1175_have_their_quoted_spreads_from_2024():
    reg = units.load()
    quotes = {t: reg.tickers[t].spread for t in ("GLD", "SLV", "HYG", "SPYD")}
    assert {t: q.bps for t, q in quotes.items()} == {
        "GLD": 1.0, "SLV": 2.0, "HYG": 1.0, "SPYD": 2.0}  # fmt: skip
    assert {q.since for q in quotes.values()} == {date(2024, 1, 1)}
    assert reg.tickers["SMH"].spread is None  # no published figure was readable


def test_vnq_has_its_quoted_spread_from_inception():
    quote = units.load().tickers["VNQ"].spread
    assert quote is not None
    assert quote.bps == 1.0
    assert quote.since == date(2004, 9, 23)
    assert urlsplit(quote.source).hostname == "investor.vanguard.com"


def test_the_commodity_funds_of_4485_have_a_spread_from_2024():
    reg = units.load()
    quotes = {t: reg.tickers[t].spread for t in ("USO", "DBA", "DBB", "DBE")}
    assert {t: q.bps for t, q in quotes.items()} == {
        "USO": 9.13, "DBA": 4.0, "DBB": 5.0, "DBE": 24.0}  # fmt: skip
    assert {q.since for q in quotes.values()} == {date(2024, 1, 1)}
    # USO's is the stand-in of a stock with no quote (#2302), and the others are the issuer's.
    assert quotes["USO"].source == reg.tickers["AVGO"].spread.source
    assert {urlsplit(quotes[t].source).hostname for t in ("DBA", "DBB", "DBE")} == {
        "www.invesco.com"
    }


def test_every_held_tradable_currency_pair_has_a_quoted_spread():
    # The range estimate on a pair is its bars' volatility, not its spread (#1175).
    reg = units.load()
    held = {t for s in reg.strategies.values() for t in s.tickers}
    pairs = [t for t in held if reg.tickers[t].market == "fx" and reg.tickers[t].tradable]
    assert pairs
    assert [t for t in pairs if reg.tickers[t].spread is None] == []


def _pairs():
    """Each tradable currency pair of the registry, by id."""
    return {i: t for i, t in units.load().tickers.items() if t.market == "fx" and t.tradable}


def test_a_fill_of_every_daily_pair_pays_a_spread_in_every_period():
    # Yahoo's daily bars of a pair have no high or low after 2010-08-03 (#933). So a month with
    # no quoted spread is charged nothing (#1358). These bars cover both sides of that date.
    from open_familyoffice.evaluation.harness import market, simulate
    from tests.test_harness import FREE

    pairs = _pairs()
    assert {"EURUSD", "GBPUSD", "USDJPY", "USDCHF", "USDCAD", "AUDUSD", "NZDUSD"} <= set(pairs)
    lines, close = [], 1.0
    for i in range(900):
        day = datetime(2010, 5, 1, tzinfo=UTC) + timedelta(days=i)
        opened, close = close, 1.0 + 0.01 * (i % 3)
        values = {"Close": close}
        if day.date() <= date(2010, 8, 3):  # each close is well off its day's mid-range
            values |= {"High": max(opened, close), "Low": min(opened, close)}
        lines.append({"time": day.isoformat(), "seen_at": day.isoformat(), "values": values})
    for name, ticker in pairs.items():
        m = market({name: lines}, datetime(2026, 1, 1, tzinfo=UTC), None, {name: ticker.spread})
        m = replace(m, times=[t for t in m.times if t >= datetime(2010, 6, 1, tzinfo=UTC)])
        run = simulate(m, lambda now, held, p=name: {} if held else {p: 1.0}, FREE, 1000.0)
        assert len(run.trades) == len(m.times) - 1, name
        assert min(t.costs for t in run.trades) > 0, name


def test_every_tradable_pair_s_spread_holds_from_its_first_month_with_no_estimate():
    assert {i: t.spread.since for i, t in _pairs().items()} == dict.fromkeys(
        _pairs(), date(2010, 9, 1)
    )


def test_the_harness_charges_the_quoted_spread():
    from open_familyoffice.evaluation.harness import market
    from tests.test_harness import AT, _walk

    lines = _walk(120, seed=3)
    quote = Spread(1.0, date(2000, 1, 1), "https://example.org", date(2026, 11, 29))
    plain, cheap = market({"AAA": lines}, AT), market({"AAA": lines}, AT, None, {"AAA": quote})
    assert any(v > 0.0001 for v in plain.spreads["AAA"].values())
    assert set(cheap.spreads["AAA"].values()) == {0.0001}
    assert set(cheap.spreads["AAA"]) >= {t.strftime("%Y-%m") for t in cheap.times}


QUOTE = Spread(1.0, date(2024, 1, 1), "https://example.org", date(2026, 12, 1))
HOUR = datetime(2010, 3, 1, 21, tzinfo=UTC)


def _hourly(spreads, close=2.0):
    """Hourly stored lines from HOUR on, one for each quoted spread (None for no quote)."""
    return [{"time": (HOUR + timedelta(hours=i)).isoformat(),
             "seen_at": (HOUR + timedelta(hours=i + 1)).isoformat(),
             "values": {"Close": close, "High": close * 1.01, "Low": close * 0.99}
             | ({} if s is None else {"Spread": s})} for i, s in enumerate(spreads)]  # fmt: skip


def test_a_bar_s_own_quote_is_charged_when_it_is_wider_than_the_registry_s():
    bars = [(HOUR + timedelta(hours=i), v) for i, v in enumerate([
        {"Close": 2.0, "Spread": 0.001},  # 5 bp, wider than the registry's 1
        {"Close": 2.0, "Spread": 0.0001},  # 0.5 bp, a bank's price that a client doesn't get
        {"Close": 2.0, "Spread": -0.001},  # a crossed quote
        {"Close": 2.0}, {"Close": 0.0, "Spread": 0.001}, {"Spread": 0.001},
        {"Close": 0.5, "Spread": 0.001},  # 20 bp
    ])]  # fmt: skip
    times = [t for t, _ in bars]
    found = own_spreads(bars, QUOTE)
    assert found == pytest.approx(
        {times[0]: 0.0005, times[1]: 0.0001, times[2]: 0.0001, times[6]: 0.002}
    )
    assert own_spreads(bars, None) == {}  # the bank's quote alone is only a lower bound


def test_a_fill_pays_its_own_bar_s_quote_and_the_month_s_spread_without_one():
    from open_familyoffice.evaluation.harness import market

    end = datetime(2026, 1, 1, tzinfo=UTC)
    m = market({"P": _hourly([0.002, None, 0.004, 0.00001])}, end, None, {"P": QUOTE})
    m = replace(m, spreads={"P": {"2010-03": 0.03}})
    paid = [m.spread("P", HOUR + timedelta(hours=i)) for i in range(4)]
    assert paid == pytest.approx([0.001, 0.03, 0.002, 0.0001])  # from before the quote's since
    assert m.spread("P", datetime(2010, 4, 1, tzinfo=UTC)) == 0.0  # no estimate yet
    assert market({"P": _hourly([0.002, 0.002])}, end).bar_spreads == {"P": {}}


def test_the_simulation_charges_each_fill_its_bar_s_quote():
    from open_familyoffice.evaluation.harness import market, simulate
    from tests.test_harness import FREE

    end = datetime(2026, 1, 1, tzinfo=UTC)
    m = market({"P": _hourly([0.002, 0.02, 0.002])}, end, None, {"P": QUOTE})
    weights = iter([{"P": 1.0}, {}])
    run = simulate(m, lambda now, held: next(weights), FREE, 1000.0)
    # Half of 10 bp on the way in. Half of 100 bp on the way out, on what is left.
    assert [t.costs for t in run.trades] == pytest.approx([0.5, 5.0], rel=1e-3)


def test_a_dealer_s_own_volume_is_not_the_market_s():
    bars = [(HOUR + timedelta(hours=i), v) for i, v in enumerate([
        {"Close": 2.0, "Volume": 10.0, "Spread": 0.001}, {"Close": 2.0, "Volume": 10.0},
        {"Close": 2.0}, {"Close": 2.0, "Volume": 0.0},
    ])]  # fmt: skip
    assert traded(bars) == {bars[1][0]: 10.0, bars[3][0]: 0.0}


def test_a_dealer_s_volume_never_caps_a_fill():
    from open_familyoffice.evaluation.harness import market, simulate
    from tests.test_harness import FREE

    def held(spread):
        """The weight held in the first period, on bars that report 10 units an hour."""
        lines = _hourly([spread] * 3)
        for line in lines:
            line["values"]["Volume"] = 10.0
        m = market({"P": lines}, datetime(2026, 1, 1, tzinfo=UTC), None, {"P": QUOTE})
        m = replace(m, spreads={"P": {}}, bar_spreads={})
        run = simulate(m, lambda now, held: {"P": 1.0}, FREE, 1000.0)
        return run.held[0]["P"], run.capped

    assert held(0.002) == (pytest.approx(1.0), 0)  # 500 units fill at once (#3910)
    weight, capped = held(None)
    assert weight == pytest.approx(0.002) and capped > 0  # 10% of 10 units, at 2.0 each


def test_the_datasets_marked_as_quoting_are_those_whose_pairs_hash_it():
    assert (
        hourly_key(units.Source("dukascopy", "EURUSD"), QUOTE)
        == "dukascopy/EURUSD at its quotes uncapped"
    )
    assert hourly_key(units.Source("dukascopy", "EURUSD"), None) == "dukascopy/EURUSD uncapped"
    spy = units.Source("alpha-vantage-intraday", "SPY")
    assert hourly_key(spy, QUOTE) == "alpha-vantage-intraday/SPY"


def test_only_an_hourly_record_on_quoting_bars_hashes_the_new_cost(monkeypatch):
    reg = units.load()

    def contexts():
        ids = ("eurusd-us-hours", "pre-fomc-drift-hourly", "fx-majors-tsmom")
        return {s: context_fingerprint(reg, reg.strategies[s]) for s in ids}

    now = contexts()
    monkeypatch.setattr(quotes, "QUOTING", frozenset())
    before = contexts()
    assert [s for s in now if now[s] != before[s]] == ["eurusd-us-hours"]
