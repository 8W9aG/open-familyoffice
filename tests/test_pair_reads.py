"""The ``ticker`` input: another ticker's close, on the reading ticker's bars (#1188)."""

from datetime import UTC, datetime

import pytest

from open_familyoffice import expr, pair_reads, spec
from open_familyoffice.interpreter import Context, Short, interpret, value
from open_familyoffice.interpreter_context import clock_of
from open_familyoffice.store import Bar

SLV = {"ticker": {"id": "SLV"}}
P = {"w": 2}
T0 = datetime(2025, 1, 1, tzinfo=UTC)


def _bars(points):
    """Bars at each (day, close), with one bar that has no close first."""
    out = [Bar("2024-01-01T00:00:00+00:00", {"Volume": 1.0})]
    return out + [Bar(f"2024-01-{d:02d}T00:00:00+00:00", {"Close": c}) for d, c in points]


class Feed:
    """Two tickers' daily bars, as the harness's feed shows them up to now."""

    series: dict = {}  # noqa: RUF012 (a fake's empty feed)

    def __init__(self, **bars):
        self.bars = {t: _bars(p) for t, p in bars.items()}

    def ticker(self, ticker):
        return self.bars[ticker]


GLD = [(2, 200.0), (3, 202.0), (4, 204.0), (5, 206.0), (8, 210.0)]


def _read(node, feed, back=0, reading="GLD"):
    return value(node, Context(feed, ("GLD", "SLV"), P, reading), back)


def test_each_bar_reads_the_other_ticker_s_last_close_at_or_before_it():
    # SLV lists a day later, misses day 5 and has a bar on day 6 that GLD hasn't.
    feed = Feed(GLD=GLD, SLV=[(3, 20.0), (4, 21.0), (6, 22.0), (8, 23.0)])
    xs, n = pair_reads.aligned(Context(feed, ("GLD", "SLV"), P, "GLD"), "SLV")
    assert (xs, n) == ([20.0, 21.0, 21.0, 23.0], 4)  # GLD's days 3, 4, 5 and 8
    assert _read(SLV, feed) == 23.0 and _read(SLV, feed, 2) == 21.0
    with pytest.raises(Short):
        _read(SLV, feed, 4)  # GLD's day 2: SLV has no close yet
    ratio = {"ratio": {"a": {"price": {}}, "b": SLV}}
    assert _read(ratio, feed) == pytest.approx(210.0 / 23.0)


def test_a_close_after_the_last_bar_is_never_read():
    later = Feed(GLD=GLD[:3], SLV=[(2, 20.0), (3, 21.0), (4, 22.0), (5, 99.0)])
    assert _read(SLV, later) == 22.0  # GLD's last bar is day 4: SLV's day 5 is later


def test_the_reading_is_cached_per_ticker_and_counts_bars_like_price():
    feed = Feed(GLD=GLD, SLV=[(2, 20.0), (8, 23.0)])
    ctx = Context(feed, ("GLD", "SLV"), P, "GLD")
    first = pair_reads.aligned(ctx, "SLV")
    feed.bars["SLV"] = _bars([(2, 99.0)])  # the cache is per reading: this one isn't seen
    assert pair_reads.aligned(ctx, "SLV") == first
    assert clock_of(SLV, {}) == "bars"
    mean = {"mean": {"of": SLV, "window": "w"}}
    spec.node(mean, P, "test")
    assert _read(mean, Feed(GLD=GLD, SLV=[(2, 20.0), (8, 23.0)])) == pytest.approx(21.5)


def test_the_text_form_and_the_check_of_the_strategy_s_tickers():
    rule = expr.compile_rule({"score": "ratio(price, ticker(SLV))",
                              "sizing": {"weights": "equal", "side": "long"}})  # fmt: skip
    assert rule["score"] == {"ratio": {"a": {"price": {}}, "b": SLV}}
    assert spec.check(rule, {}, ("GLD", "SLV")) == rule
    assert spec.check(rule, {}) == rule  # no tickers given: names unchecked
    with pytest.raises(spec.SpecError, match=r"^rule: ticker\(SLV\) isn't one of the strategy"):
        spec.check(rule, {}, ("GLD",))
    nested = {"and": {"of": [{"gt": {"a": SLV, "b": {"ticker": {"id": "PPLT"}}}}]}}
    assert spec.named_tickers({"when": nested, "x": [1, "a"]}) == ["SLV", "PPLT"]
    assert spec.named_tickers({"ticker": "SLV"}) == []  # not a node: a field named ticker


def test_a_gold_silver_ratio_rule_holds_gold_when_the_ratio_is_high():
    rule = {"score": {"price": {}},
            "when": {"gt": {"a": {"ratio": {"a": {"price": {}}, "b": SLV}},
                            "b": {"value": {"name": "w"}}}},
            "sizing": {"weights": "equal", "side": "long"}}  # fmt: skip
    spec.check(rule, P, ("GLD", "SLV"))
    targets = interpret(rule, ("GLD",), P)
    assert targets(Feed(GLD=GLD, SLV=[(2, 60.0), (8, 70.0)]), T0) == {
        "GLD": 1.0
    }  # 210/70 = 3, over 2
    assert targets(Feed(GLD=GLD, SLV=[(2, 60.0), (8, 105.0)]), T0) == {}  # 210/105 = 2, not over 2


def test_two_other_tickers_in_one_reading_each_keep_their_own_closes():
    feed = Feed(GLD=GLD, SLV=[(2, 20.0)], PPLT=[(2, 900.0)])
    ctx = Context(feed, ("GLD", "SLV", "PPLT"), P, "GLD")
    assert pair_reads.aligned(ctx, "SLV")[0][-1] == 20.0
    assert pair_reads.aligned(ctx, "PPLT")[0][-1] == 900.0
