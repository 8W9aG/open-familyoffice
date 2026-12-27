"""The markets whose tickers get no research draw (#1710, #1711)."""

import random
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest

from open_familyoffice.research import draws


def _choose(*markets):
    tickers = {m: SimpleNamespace(id=m, market=m, sources=[]) for m in markets}
    registry = SimpleNamespace(tickers=tickers, strategies={})
    now = datetime(2026, 12, 27, tzinfo=UTC)
    return draws.choose(random.Random(0), registry, now, {}, set(), 0.5)


@pytest.mark.parametrize("market", ["art", "nft"])
def test_a_ticker_with_no_price_to_trade_at_is_never_drawn(market):
    assert _choose(market) is None
    assert _choose("equities", market) == ("equities", "explore", "equities")
