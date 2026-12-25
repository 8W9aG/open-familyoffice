"""A spot crypto pair pays its exchange's fee, whatever the run's venue (#1347).

The tests name ``open_familyoffice.fees.venues``.
"""

# Reads data: units

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.costs.costs import FX_VENUE, VENUES
from open_familyoffice.evaluation.harness import Market, simulate
from open_familyoffice.fees import venues as fee_venues

STOCKS, COINBASE = VENUES["ibkr-us-stocks"], VENUES["coinbase-advanced-us"]
CAPITAL = 1_000_000.0


def _market(fees, carry=None):
    times = [datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=d) for d in range(3)]
    prices = {"BTC-USD": 60_000.0, "BITO": 20.0, "EURUSD": 1.08}
    closes = {t: {when: p for when in times} for t, p in prices.items()}
    empty = {t: {} for t in prices}
    return Market(times, closes, empty, empty, carry=carry or {}, fees=fees)


def _fees(run):
    return {t.asset: t.costs for t in run.trades}


def test_the_registry_names_coinbase_for_spot_crypto_and_nothing_for_bito():
    registry = units.load()
    named = fee_venues.venues(registry, ["BTC-USD", "ETH-USD", "BITO", "SPY"])
    assert named == {"BTC-USD": "coinbase-advanced-us", "ETH-USD": "coinbase-advanced-us"}


def test_an_unknown_venue_is_refused():
    registry = units.load()
    btc = replace(registry.tickers["BTC-USD"], fees="no-such-venue")
    broken = replace(registry, tickers={**registry.tickers, "BTC-USD": btc})
    with pytest.raises(ValueError, match="^no such fee venue in costs.VENUES: BTC-USD: no-such"):
        fee_venues.venues(broken, ["BTC-USD", "SPY"])


def test_venued_sets_the_market_s_fees_from_the_registry():
    m = fee_venues.venued(_market({}), units.load())
    assert m.fees == {"BTC-USD": "coinbase-advanced-us"}  # BITO and EURUSD name none


def test_a_btc_fill_pays_coinbase_and_bito_the_run_s_stock_fee():
    m = _market({"BTC-USD": "coinbase-advanced-us"})
    fees = _fees(simulate(m, lambda _n, _d: {"BTC-USD": 0.5, "BITO": 0.4}, STOCKS, CAPITAL))
    # A taker pays 0.9% of the 500,000 of BTC: 4,500, not the stock fee's USD 1 minimum.
    assert fees["BTC-USD"] == pytest.approx(COINBASE.fee(60_000.0, 500_000.0 / 60_000.0, False))
    assert fees["BTC-USD"] == pytest.approx(4500.0)
    # BITO, an ETF on NYSE Arca, pays USD 0.005 on each of its 20,000 shares.
    assert fees["BITO"] == pytest.approx(STOCKS.fee(20.0, 20_000.0, False)) == pytest.approx(100.0)


def test_with_no_fee_venue_btc_pays_the_run_s_venue_and_a_pair_its_fx_venue():
    m = _market({}, carry={"EURUSD": {}})
    fees = _fees(simulate(m, lambda _n, _d: {"BTC-USD": 0.5, "EURUSD": 0.5}, STOCKS, CAPITAL))
    assert fees["BTC-USD"] == pytest.approx(STOCKS.fee(60_000.0, 500_000.0 / 60_000.0, False))
    assert fees["EURUSD"] == pytest.approx(VENUES[FX_VENUE].fee(1.08, 500_000.0 / 1.08, False))


def test_a_ticker_s_own_venue_comes_before_the_fx_rule():
    m = _market({"EURUSD": "coinbase-advanced-us"}, carry={"EURUSD": {}})
    fees = _fees(simulate(m, lambda _n, _d: {"EURUSD": 0.5}, STOCKS, CAPITAL))
    assert fees["EURUSD"] == pytest.approx(COINBASE.fee(1.08, 500_000.0 / 1.08, False))
