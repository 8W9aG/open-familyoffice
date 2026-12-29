"""The ``listing`` operator and its fees (#4865), on made-up new stocks and prices."""

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import numpy as np
import pytest

from open_familyoffice.costs import offer_fees
from open_familyoffice.evaluation.survivorship import changing, stock
from open_familyoffice.grammar import listings
from open_familyoffice.grammar.offerings import Offer
from open_familyoffice.rules import expr, spec
from open_familyoffice.rules.interpreter import Context, Short, interpret, value
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.own import filed
from open_familyoffice.units import Source

DAY = timedelta(days=1)
MON = datetime(2024, 1, 1, tzinfo=UTC)  # a Monday
SPAN = [MON + k * DAY for k in range(260) if (MON + k * DAY).weekday() < 5]
FEES = "alpha-vantage-listing-fees"
P = {"until": 150, "most": 0.2, "slots": 2, "share": 0.2, "samples": 40, "few": 30, "span": 5,
     "fee": 0.01, "low": 5, "gross": 1.0}  # fmt: skip
SOURCE = "listing(price, [ticker(IWM), ticker(QQQ)], price > $low, until, most, slots, share, samples, few, span, fee)"  # fmt: skip  # noqa: E501
NODE = expr.parse(SOURCE)
RULE = {"score": NODE, "sizing": {"weights": "share", "side": "sign", "gross": "gross"}}


def _path(moves):
    return (10 * np.exp(np.cumsum(moves))).tolist()


def _prices():
    """Two funds, two new stocks that follow them, and one that moves against them."""
    draw = np.random.default_rng(2)
    iwm, qqq = draw.normal(0, 0.01, (2, len(SPAN)))
    return {"IWM": _path(iwm), "QQQ": _path(qqq), "A": _path(0.5 * iwm + 0.25 * qqq),
            "B": _path(0.75 * iwm), "C": _path(-iwm)}  # fmt: skip


def _fee(day, fee=0.05, listed=0):
    """A stock's bar on a session, with its listing on another."""
    return Bar(SPAN[day].isoformat(), {"fee": fee, "listed": SPAN[listed].timestamp()})


class Feed:
    """The bars before ``now``, and the fees known by then."""

    splits = None

    def __init__(self, fees, now, prices=None):
        prices = prices or _prices()
        self.bars = {t: [Bar(d.isoformat(), {"Close": x}) for d, x in zip(SPAN, xs, strict=True)
                         if d < now] for t, xs in prices.items()}  # fmt: skip
        self.series = {Source(FEES, t): [b] if datetime.fromisoformat(b.time) + DAY <= now else []
                       for t, b in fees.items()}  # fmt: skip
        self.registry = SimpleNamespace(tickers={
            t: SimpleNamespace(sources=[Source(FEES, t)] if t in fees else []) for t in prices
        })  # fmt: skip

    def ticker(self, ticker):
        return self.bars[ticker]


def held(fees, day, rule=RULE, prices=None, **more):
    now = SPAN[day] if isinstance(day, int) else day
    parameters = P | more
    spec.check(rule, parameters)
    feed = Feed(fees, now, prices)
    return interpret(rule, tuple(feed.bars), parameters)(feed, now)


def test_a_short_opens_at_the_next_session_and_closes_at_the_end_day():
    # Day 150 from Monday 1 January is Thursday 30 May, session 108.
    assert SPAN[108] == MON + 150 * DAY
    days = [d for d in range(68, 112) if "A" in held({"A": _fee(70)}, d)]
    assert days == list(range(71, 108))


def test_an_end_on_a_weekend_moves_to_monday():
    listed = MON.timestamp()
    at = _fee(70)
    span = listings.offer("A", SPAN[70].timestamp(), at.values, 152)  # a Saturday
    monday = int((MON + 154 * DAY).timestamp() / 86_400)
    assert span == Offer("A", int(SPAN[70].timestamp() / 86_400), monday)
    assert listings.offer("A", listed, at.values, 151).expiry == monday - 3  # the Friday


def test_a_position_that_drifts_moves_with_its_price():
    rule = RULE | {"score": expr.parse(SOURCE[:-1] + ", drift)")}
    prices = _prices()
    fees = {"A": _fee(70)}
    opened = held(fees, 71, rule)
    assert opened == pytest.approx(held(fees, 71))
    # The short opens at the close of session 71, so its share moves from that close on.
    assert held(fees, 72, rule) == pytest.approx(held(fees, 72))
    for day in (73, 100):
        now, fixed = held(fees, day, rule), held(fees, day)
        assert set(now) == set(fixed) == {"A", "IWM", "QQQ"}
        for name, share in fixed.items():
            moved = prices[name][day - 1] / prices[name][71]
            assert moved != pytest.approx(1)
            assert now[name] == pytest.approx(share * moved)


def test_a_position_stays_at_its_share_with_a_fixed_size():
    rule = RULE | {"score": expr.parse(SOURCE[:-1] + ", fixed)")}
    assert held({"A": _fee(70)}, 100, rule) == held({"A": _fee(70)}, 100)


def test_a_size_that_is_not_known_is_refused():
    node = expr.parse(SOURCE[:-1] + ", grown)")
    with pytest.raises(spec.SpecError, match=r"^r\.listing\.size: one of fixed, drift$"):
        spec.node(node, P, "r")


def test_a_fee_over_the_limit_leaves_the_stock_out():
    assert "A" in held({"A": _fee(70, 0.2)}, 80)
    assert held({"A": _fee(70, 0.21)}, 80) == {}


def test_the_hedge_has_the_sizes_of_the_regression():
    shares = held({"A": _fee(70)}, 80)
    assert shares["A"] == pytest.approx(-0.2)
    assert shares["IWM"] == pytest.approx(0.1)
    assert shares["QQQ"] == pytest.approx(0.05)


def test_a_hedge_is_never_short():
    assert set(held({"C": _fee(70)}, 80)) == {"C"}


def test_the_mean_of_the_changes_does_not_change_the_hedge():
    prices = _prices()
    prices["A"] = [x * 1.02**k for k, x in enumerate(prices["A"])]
    prices["IWM"] = [x * 0.99**k for k, x in enumerate(prices["IWM"])]
    shares = held({"A": _fee(70)}, 80, prices=prices)
    assert shares["IWM"] == pytest.approx(0.1)
    assert shares["QQQ"] == pytest.approx(0.05)


def test_the_hedge_reads_samples_changes_that_overlap(monkeypatch):
    read, rows = [], []
    real = listings.nnls
    monkeypatch.setattr(listings, "nnls", lambda x, y: rows.append((x, y)) or real(x, y))
    ctx = _ctx({"A": _fee(70)}, 71)

    def spy(node, at, back):
        read.append(back)
        return value(node, at, back)

    assert listings.hedge(NODE["listing"], ctx, 0, spy) == pytest.approx([0.5, 0.25])
    assert max(read) == 44  # 40 changes over 5 bars
    assert rows[0][0].shape == (40, 2)
    prices = _prices()
    fund = np.log(prices["IWM"][:71])[::-1]
    moves = (fund[:-5] - fund[5:])[:40]
    assert rows[0][0][:, 0] == pytest.approx(moves - moves.mean())


def test_a_hedge_needs_few_changes():
    # At session 71 the stock has 71 bars, which hold 66 changes over 5 bars.
    assert "A" in held({"A": _fee(70)}, 71, samples=90, few=66)
    assert held({"A": _fee(70)}, 71, samples=90, few=67) == {}


def test_a_stock_that_fails_its_condition_is_left_out():
    assert held({"A": _fee(70)}, 80, low=50) == {}
    long = expr.parse(SOURCE.replace("price > $low", "mean(price, many) > $low"))
    assert held({"A": _fee(70)}, 80, RULE | {"score": long}, many=90) == {}


def test_a_full_book_leaves_a_later_stock_out():
    fees = {"A": _fee(70), "B": _fee(72), "C": _fee(74)}
    assert {"A", "B"} == set(held(fees, 80)) - {"IWM", "QQQ"}
    assert {"A", "B", "C"} == set(held(fees, 80, slots=3)) - {"IWM", "QQQ"}


def _ctx(fees, day, ticker="A"):
    now = SPAN[day]
    feed = Feed(fees, now)
    return Context(feed, tuple(feed.bars), P, ticker, now=now)


def test_the_book_is_read_only_at_the_newest_bar():
    ctx = _ctx({"A": _fee(70)}, 80)
    assert value(NODE, ctx) == pytest.approx(-0.2)
    with pytest.raises(Short):
        value(NODE, ctx, 1)


@pytest.mark.parametrize(("change", "message"), [
    ({"slots": 0}, "slots: a whole number, at least 1"),
    ({"until": 150.5}, "until: a whole number, at least 1"),
    ({"until": 100}, "until: after day 100"),
    ({"most": 0}, "most: above 0"),
    ({"few": 41}, "few: at most samples"),
    ({"fee": 0}, "fee: above 0"),
])  # fmt: skip
def test_a_wrong_number_is_refused(change, message):
    with pytest.raises(spec.SpecError, match=rf"^r\.listing\.{message}$"):
        spec.node(NODE, P | change, "r")


def test_the_limits_of_the_numbers_are_allowed():
    spec.node(NODE, P | {"until": 101, "slots": 1, "samples": 1, "few": 1, "span": 1}, "r")


# The registry, the fees and the survivorship check


def _strategy(rule=RULE, **more):
    return SimpleNamespace(rule=rule, parameters=P | more, tickers=("IWM", "A", "B"), datasets=(),
                           id="s")  # fmt: skip


def _line(bar, seen="2026-01-01T00:00:00+00:00"):
    return {"time": bar.time, "seen_at": seen, "values": bar.values}


def test_a_rule_reads_the_fee_of_each_new_stock():
    registry = Feed({"A": _fee(70), "B": _fee(72)}, SPAN[80]).registry
    assert set(filed(registry, _strategy())) == {Source(FEES, "A"), Source(FEES, "B")}


def test_each_new_stock_pays_its_own_fee_and_at_least_the_floor():
    fees = {"A": _fee(70, 0.15), "B": _fee(72, -0.03)}
    registry = Feed(fees, SPAN[80]).registry
    records = {Source(FEES, t): [_line(b)] for t, b in fees.items()}
    records[Source("prices", "A")] = []
    at = datetime(2026, 1, 2, tzinfo=UTC)
    first = [int(SPAN[d].timestamp() / 86_400) for d in (70, 72)]
    last = int(SPAN[108].timestamp() / 86_400)
    want = {"A": [(first[0], last, 0.15)], "B": [(first[1], last, 0.01)]}
    assert offer_fees.loans(registry, records, [_strategy()], at) == want
    # Only what was public by then counts.
    early = SPAN[71] + DAY
    assert set(offer_fees.loans(registry, records, [_strategy()], early)) == {"A"}
    plain = _strategy({"score": {"price": {}}, "sizing": RULE["sizing"]})
    assert offer_fees.loans(registry, records, [plain], at) == {}


def test_new_listings_are_a_universe_that_changes():
    assert changing(RULE["score"])
    ticker = SimpleNamespace(sources=[Source(FEES, "A")], a_share=None, uk_reit=False)
    fund = SimpleNamespace(sources=[Source("prices", "IWM")], a_share=None, uk_reit=False)
    registry = SimpleNamespace(tickers={"A": ticker, "IWM": fund}, baskets={})
    assert stock(registry, "A")
    assert not stock(registry, "IWM")
