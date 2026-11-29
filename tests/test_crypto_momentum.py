"""Crypto momentum holds each coin whose past week's return is above zero (#825)."""

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.harness import strategy_policy
from open_familyoffice.strategies import targets_for

START = datetime(2024, 1, 1, tzinfo=UTC)  # 00:00 UTC, as Yahoo stamps a coin's day


def _held(btc_week, eth_week):
    """The shares after 30 days, where each coin's last 7 days moved by its ``*_week``."""
    registry = units.load()
    strategy = registry.strategies["crypto-momentum"]
    records = {}
    for ticker, week in (("BTC-USD", btc_week), ("ETH-USD", eth_week)):
        lines = []
        for d in range(30):
            t = START + timedelta(days=d)
            close = 100.0 * (1 + week) ** (max(d - 22, 0) / 7)
            lines.append({"time": t.isoformat(), "values": {"Close": close},
                          "seen_at": (t + timedelta(hours=1)).isoformat()})  # fmt: skip
        records[registry.tickers[ticker].sources[0]] = lines
    now = START + timedelta(days=30)
    return strategy_policy(registry, strategy, records, targets_for(strategy))(now, {})


def test_the_registered_strategy_is_weekly_long_only_on_two_coins():
    strategy = units.load().strategies["crypto-momentum"]
    assert (strategy.horizon, strategy.status) == ("weekly", "prelive")
    assert strategy.tickers == ("BTC-USD", "ETH-USD")
    assert strategy.parameters == {"lookback": 7, "zero": 0}


@pytest.mark.parametrize(
    ("btc", "eth", "want"),
    [
        (0.05, 0.03, {"BTC-USD": 0.5, "ETH-USD": 0.5}),
        (0.05, -0.03, {"BTC-USD": 1.0}),
        (-0.05, -0.03, {}),
        (0.0, 0.03, {"ETH-USD": 1.0}),  # a flat week isn't above zero
    ],
)
def test_it_holds_each_coin_that_rose_over_the_week(btc, eth, want):
    assert _held(btc, eth) == pytest.approx(want)
