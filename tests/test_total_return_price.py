"""A rule's price with its dividends reinvested on their ex-dates (#1251)."""

import math
from datetime import UTC, datetime

import pytest

from open_familyoffice.data.markets.actions import total_index, total_returns
from open_familyoffice.rules import interpreter
from open_familyoffice.rules.spec import SpecError, check
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source


def test_the_index_moves_by_each_bar_s_total_return():
    assert total_index([], []) == []
    assert total_index([100.0, 99.0, 99.5], [0.0, 1.0, 0.0]) == pytest.approx(
        [100.0, 100.0, 100.0 * 99.5 / 99.0])  # fmt: skip


def test_the_index_compounds_the_returns_the_harness_charges(tmp_path):
    store, source = Store(tmp_path), Source("prices", "A")
    store.record(source, [Bar("2024-01-02T21:00:00+00:00", {"Close": 50.0}),
                          Bar("2024-01-03T21:00:00+00:00", {"Close": 49.0, "Dividends": 1.5}),
                          Bar("2024-01-04T21:00:00+00:00", {"Close": 51.0})],
                 datetime(2024, 2, 1, tzinfo=UTC))  # fmt: skip
    returns = [r for _, r in total_returns(store.records(source), datetime(2024, 2, 1, tzinfo=UTC))]
    levels = total_index([50.0, 49.0, 51.0], [0.0, 1.5, 0.0])
    assert len(returns) == 2
    assert levels[-1] / levels[0] == pytest.approx(math.prod(1 + r for r in returns))


def test_an_extension_matches_a_rebuild_and_a_longer_earlier_is_not_reused():
    closes, dividends = [10.0, 11.0, 10.5], [0.0, 0.0, 0.5]
    earlier = total_index(closes[:2], dividends[:2])
    extended = total_index(closes, dividends, earlier)
    assert extended is earlier and extended == total_index(closes, dividends)  # in place
    assert total_index(closes[:1], dividends[:1], [1.0, 2.0, 3.0]) == [10.0]
    assert total_index(closes, dividends, extended) is extended  # nothing new: the same list


def _bars():
    return [Bar("2024-01-05T00:00:00+00:00", {"Close": 10.0}),  # a Friday
            Bar("2024-01-06T00:00:00+00:00", {"Close": 9.0, "Dividends": 1.0}),  # a Saturday
            Bar("2024-01-08T00:00:00+00:00", {"Close": 9.5})]  # fmt: skip


def _context(bars, history):
    class FeedStub:
        series: dict = {}  # noqa: RUF012

        def ticker(self, _t):
            return bars

    return interpreter.Context(FeedStub(), ("A",), {}, ticker="A", history=history)


def test_a_rule_reads_the_reinvested_price_and_its_weekday_bars():
    bars, history = _bars(), {}
    ctx = _context(bars, history)
    assert ctx.values("price", {}) == [10.0, 9.0, 9.5]  # the close, as before
    assert ctx.values("price", {"dividends": "reinvested"}) == pytest.approx(
        [10.0, 10.0, 10.0 * 9.5 / 9.0]
    )
    assert ctx.values("price", {"dividends": "excluded"}) == [10.0, 9.0, 9.5]
    weekdays = ctx.values("price", {"days": "weekdays", "dividends": "reinvested"})
    assert weekdays == pytest.approx([10.0, 9.5])  # Saturday's bar and its dividend are left out


def test_the_reinvested_price_extends_across_rebalances_without_a_rebuild():
    bars, history = _bars(), {}
    first = _context(bars, history).values("price", {"dividends": "reinvested"})
    bars.append(Bar("2024-01-09T00:00:00+00:00", {"Close": 9.5, "Dividends": 0.5}))
    second = _context(bars, history).values("price", {"dividends": "reinvested"})
    assert second is first  # the same list, extended in place
    assert second == pytest.approx(total_index([10.0, 9.0, 9.5, 9.5], [0.0, 1.0, 0.0, 0.5]))


def test_the_grammar_takes_only_excluded_or_reinvested():
    rule = {"score": {"price": {"dividends": "reinvested"}},
            "sizing": {"weights": "equal", "side": "long"}}  # fmt: skip
    check(rule, {})
    rule["score"]["price"]["dividends"] = "kept"
    with pytest.raises(SpecError, match=r"price\.dividends: one of excluded, reinvested$"):
        check(rule, {})
