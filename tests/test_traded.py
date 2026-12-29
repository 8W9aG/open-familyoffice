"""The close as it traded, with each later split undone (#4813)."""

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

from open_familyoffice.grammar.traded import undone
from open_familyoffice.rules import expr
from open_familyoffice.rules.interpreter import Context, value
from open_familyoffice.store.store import Bar
from open_familyoffice.units import Source

MON, DAY = datetime(2024, 1, 1, tzinfo=UTC), timedelta(days=1)
PRICE = Source("alpha-vantage-prices", "A")
SPLITS = [(MON + DAY, 0.01), (MON + 3 * DAY, 2.0)]  # 1 for 100, then 2 for 1


def _context(splits):
    bars = [Bar((MON + k * DAY).isoformat(), {"Close": x})
            for k, x in enumerate([200.0, 210.0, 220.0, 230.0])]  # fmt: skip
    ticker = SimpleNamespace(price_in=lambda series: next(iter(series)))
    data = SimpleNamespace(ticker=lambda t: bars, series={PRICE: bars}, splits=splits,
                           registry=SimpleNamespace(tickers={"A": ticker}))  # fmt: skip
    return Context(data, ("A",), {"floor": 3}, "A", now=MON + 4 * DAY)


def _values(text, splits):
    return [value(expr.parse(text), _context(splits), back) for back in (3, 2, 1, 0)]


def test_each_close_has_only_its_later_splits_undone():
    asked = []
    assert _values("traded", lambda s: asked.append(s) or SPLITS) == pytest.approx(
        [200 * 0.01 * 2, 210 * 2, 220 * 2, 230]
    )
    assert set(asked) == {PRICE}


def test_a_floor_in_dollars_leaves_out_a_stock_that_a_later_split_makes_dear():
    splits = [(MON + 2 * DAY, 0.01)]
    assert _values("traded >= $floor", lambda s: splits) == [False, False, True, True]
    assert _values("price >= $floor", lambda s: splits) == [True] * 4


def test_with_no_splits_it_is_the_close():
    assert _values("traded", None) == _values("price", None) == [200, 210, 220, 230]
    assert _values("traded", lambda s: ()) == [200, 210, 220, 230]


def test_the_closes_given_stay_as_they_are():
    closes = [200, 210]  # whole numbers, which a split can still make a fraction
    assert undone(closes, [0.0, 86_400.0], [(datetime(1970, 1, 2, tzinfo=UTC), 0.01)]) == [2, 210]
    assert closes == [200, 210]
