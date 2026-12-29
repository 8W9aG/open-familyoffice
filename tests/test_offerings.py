"""The ``offering`` operator and the ``share`` weights (#4813), on made-up offers and prices."""

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import numpy as np
import pytest

from open_familyoffice.evaluation.survivorship import changing
from open_familyoffice.grammar import offerings
from open_familyoffice.grammar.offerings import Offer, entry, grouped, weekdays
from open_familyoffice.rules import expr, spec
from open_familyoffice.rules.interpreter import Context, Short, interpret, value
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.own import filed
from open_familyoffice.units import Source, load
from tests.test_units import _write, root  # noqa: F401  (a fixture)

DAY = timedelta(days=1)
MON = datetime(2024, 1, 1, tzinfo=UTC)  # a Monday
SPAN = [MON + k * DAY for k in range(120) if (MON + k * DAY).weekday() < 5]  # 24 weeks' sessions
AT = 60  # the session, a Monday, on whose day the test's offers are filed
P = {"wait": 2, "least": 3, "slots": 2, "share": 0.2, "samples": 8, "few": 6, "span": 5, "fee": 0.1,
     "one": 1, "zero": 0, "gross": 1.0, "low": 5}  # fmt: skip
SOURCE = "offering(price, [ticker(SPY), ticker(HYG)], price > $low, wait, least, slots, share, samples, few, span, fee)"  # fmt: skip  # noqa: E501
NODE = expr.parse(SOURCE)
RULE = {"score": NODE, "sizing": {"weights": "share", "side": "sign", "gross": "gross"}}


def _path(moves):
    return (10 * np.cumprod(1 + np.asarray(moves))).tolist()


def _prices():
    """Two funds, three issuers that follow them, and one issuer that follows neither."""
    draw = np.random.default_rng(1)
    spy, hyg = draw.normal(0, 0.01, (2, len(SPAN)))
    return {"SPY": _path(spy), "HYG": _path(hyg), "A": _path(0.5 * spy + 0.25 * hyg),
            "B": _path(0.75 * spy), "C": _path(0.5 * hyg), "D": _path(-spy)}  # fmt: skip


def _offer(cik, filed_on, record, expiry):
    """One prospectus, with its days as session numbers (or times)."""
    day = [SPAN[d] if isinstance(d, int) else d for d in (filed_on, record, expiry)]
    return Bar((day[0] + timedelta(hours=21)).isoformat(),
               {"filer": float(cik), "fund": 0.0, "record": day[1].timestamp(),
                "expiry": day[2].timestamp()})  # fmt: skip


CIKS = {"A": "1", "B": "2", "C": "3@..2030-01-01", "D": "4"}


class Feed:
    """The bars before ``now``, the prospectuses filed by then, and the issuers."""

    def __init__(self, prices, offers, now):
        self.bars = {t: [Bar(d.isoformat(), {"Close": x}) for d, x in zip(SPAN, xs, strict=True)
                         if d < now] for t, xs in prices.items()}  # fmt: skip
        seen = [b for b in offers if datetime.fromisoformat(b.time) < now]
        self.series = {Source("sec-edgar", "rights-offerings"): seen}
        self.registry = SimpleNamespace(tickers={
            t: SimpleNamespace(sources=[Source("sec-edgar", CIKS[t])] if t in CIKS else [])
            for t in prices})  # fmt: skip

    def ticker(self, ticker):
        return self.bars[ticker]


def held(offers, day, prices=None, rule=RULE, **more):
    """The shares that the rule holds from the close of a session."""
    prices, now = prices or _prices(), SPAN[day] if isinstance(day, int) else day
    parameters = P | more
    spec.check(rule, parameters)
    return interpret(rule, tuple(prices), parameters)(Feed(prices, offers, now), now)


def open_days(offers, ticker="A", **more):
    days = [d for d in range(AT - 5, AT + 20) if ticker in held(offers, d, **more)]
    return [d - AT for d in days]


def test_a_short_opens_at_the_second_session_and_closes_on_the_expiry():
    # Filed on Monday, so it opens at Wednesday's close. At the expiry's close, it is bought back.
    assert open_days([_offer(1, AT, AT - 1, AT + 7)]) == [2, 3, 4, 5, 6]


def test_the_record_date_counts_when_it_is_later_than_the_filing():
    assert open_days([_offer(1, AT, AT + 3, AT + 9)]) == [5, 6, 7, 8]


def test_an_expiry_on_a_weekend_closes_on_friday():
    saturday = SPAN[AT + 9] + DAY
    assert SPAN[AT + 9].weekday() == 4
    assert open_days([_offer(1, AT, AT, saturday)]) == [2, 3, 4, 5, 6, 7, 8]


def test_an_offer_needs_enough_sessions():
    assert open_days([_offer(1, AT, AT, AT + 5)]) == [2, 3, 4]
    assert open_days([_offer(1, AT, AT, AT + 4)]) == []


def test_the_hedge_has_the_sizes_of_the_regression():
    shares = held([_offer(1, AT, AT, AT + 9)], AT + 2)
    assert set(shares) == {"A", "SPY", "HYG"}
    assert shares["A"] == pytest.approx(-0.2)
    assert shares["SPY"] == pytest.approx(0.1, abs=0.004)
    assert shares["HYG"] == pytest.approx(0.05, abs=0.004)


def test_a_hedge_is_never_short_and_keeps_its_sizes():
    offers = [_offer(4, AT, AT, AT + 9)]  # it moves against SPY
    assert held(offers, AT + 2).get("SPY", 0.0) == 0
    one = [_offer(1, AT, AT, AT + 9)]
    assert held(one, AT + 2) == held(one, AT + 8)


def test_a_large_move_is_clipped_in_the_regression():
    prices = _prices()
    calm = held([_offer(2, AT, AT, AT + 9)], AT + 2, prices)["SPY"]
    jump = AT - 4  # B jumps in a week in which SPY rises or falls
    prices["B"] = prices["B"][:jump] + [x * 3 for x in prices["B"][jump:]]
    wide = held([_offer(2, AT, AT, AT + 9)], AT + 2, prices)["SPY"]
    prices["B"] = prices["B"][:jump] + [x * 2 for x in prices["B"][jump:]]
    assert held([_offer(2, AT, AT, AT + 9)], AT + 2, prices)["SPY"] == pytest.approx(wide)
    assert wide != pytest.approx(calm)


def test_a_large_fall_is_clipped_in_the_regression():
    prices, offers, sizes = _prices(), [_offer(2, AT, AT, AT + 9)], []
    whole = prices["B"]
    for part in (0.5, 0.3):
        prices["B"] = whole[: AT - 4] + [x * part for x in whole[AT - 4 :]]
        sizes.append(held(offers, AT + 2, prices, low=1))
    assert sizes[0] == pytest.approx(sizes[1])


def test_a_fund_can_have_an_offer_of_its_own(monkeypatch):
    monkeypatch.setitem(CIKS, "SPY", "9")
    offers = [_offer(1, AT, AT, AT + 9), _offer(9, AT + 1, AT, AT + 9)]
    assert held(offers, AT + 2)["SPY"] == pytest.approx(0.1, abs=0.004)
    # Its short of 0.2 is hedged with itself, so only the first hedge is left.
    assert held(offers, AT + 3)["SPY"] == pytest.approx(0.1, abs=0.004)


def test_with_no_clock_the_newest_bar_gives_the_day():
    prices, offers = _prices(), [_offer(1, AT, AT, AT + 9)]
    for last, share in ((AT + 8, -0.2), (AT + 9, 0.0)):
        ctx = Context(Feed(prices, offers, SPAN[last + 1]), tuple(prices), P, "A")
        assert value(NODE, ctx) == pytest.approx(share)


def test_two_offers_share_the_funds():
    offers = [_offer(1, AT, AT, AT + 9), _offer(3, AT, AT, AT + 9)]
    shares = held(offers, AT + 2)
    assert shares["A"] == shares["C"] == pytest.approx(-0.2)
    assert shares["HYG"] == pytest.approx(0.05 + 0.1, abs=0.006)


def test_a_full_book_leaves_out_the_next_offer():
    offers = [_offer(2, AT, AT, AT + 5), _offer(3, AT, AT, AT + 9), _offer(1, AT + 1, AT, AT + 9)]
    assert open_days(offers, "A") == []
    assert open_days(offers, "A", slots=3) == [3, 4, 5, 6, 7, 8]
    # On the day that B closes, there is a place again.
    offers[2] = _offer(1, AT + 3, AT, AT + 9)
    assert open_days(offers, "A") == [5, 6, 7, 8]


def test_a_short_with_one_session_left_still_takes_a_place():
    offers = [_offer(2, AT, AT, AT + 5), _offer(3, AT + 2, AT, AT + 12)]
    assert open_days(offers, "C", slots=1) == []


def test_an_offer_after_a_refused_one_can_still_open():
    offers = [_offer(2, AT, AT, AT + 5), _offer(3, AT + 1, AT, AT + 9),
              _offer(1, AT + 5, AT, AT + 12)]  # fmt: skip
    assert open_days(offers, "C", slots=1) == []
    assert open_days(offers, "A", slots=1) == [7, 8, 9, 10, 11]


def test_the_first_ticker_in_the_alphabet_gets_the_last_place():
    offers = [_offer(2, AT, AT, AT + 9), _offer(1, AT, AT, AT + 9)]
    assert open_days(offers, "A", slots=1) == [2, 3, 4, 5, 6, 7, 8]
    assert open_days(offers, "B", slots=1) == []


def test_an_offer_that_is_refused_takes_no_place():
    prices = _prices()
    prices["A"] = [x / 10 for x in prices["A"]]  # below the floor of the condition
    offers = [_offer(1, AT, AT, AT + 9), _offer(2, AT, AT, AT + 9)]
    assert open_days(offers, "A", prices=prices, slots=1) == []
    assert open_days(offers, "B", prices=prices, slots=1) == [2, 3, 4, 5, 6, 7, 8]


def test_the_condition_reads_the_bar_before_the_short_opens():
    prices, offers = _prices(), [_offer(1, AT, AT, AT + 9)]
    prices["A"] = [x if n <= AT + 1 else x / 10 for n, x in enumerate(prices["A"])]
    assert open_days(offers, prices=prices) == [2, 3, 4, 5, 6, 7, 8]
    prices["A"][AT + 1] /= 10
    assert open_days(offers, prices=prices) == []


def test_a_condition_with_no_value_refuses_the_offer():
    rule = {**RULE, "score": expr.parse(SOURCE.replace("price > $low", "mean(price, long) > $low"))}
    assert held([_offer(1, AT, AT, AT + 9)], AT + 2, rule=rule, long=AT + 3) == {}
    assert held([_offer(1, AT, AT, AT + 9)], AT + 2, rule=rule, long=AT + 2)


def test_a_short_history_refuses_the_offer():
    # At session 32 there are 31 bars before the acting one, which give 6 changes over 5 bars.
    assert held([_offer(1, 30, 30, 40)], 32)
    assert held([_offer(1, 29, 29, 40)], 31) != {}
    assert held([_offer(1, 28, 28, 40)], 30) == {}


def test_a_later_prospectus_extends_an_open_offer():
    first, second = _offer(1, AT, AT, AT + 6), _offer(1, AT + 5, AT, AT + 9)
    assert open_days([first, second]) == [2, 3, 4, 5, 6, 7, 8]


def test_a_prospectus_after_the_expiry_starts_a_new_offer():
    filings = [(5, 9, 9, 30), (1, 10, 9, 20), (1, 20, 9, 30), (1, 31, 25, 50)]
    assert grouped(filings, {1: "A"}) == [Offer("A", 10, 30), Offer("A", 31, 50)]


def test_the_days_and_the_sessions_are_counted():
    assert weekdays(4, 8) == 4  # Monday 5 January 1970 to Friday
    assert weekdays(8, 10) == 0 and weekdays(8, 11) == 1 and weekdays(9, 11) == 1
    assert weekdays(8, 1) <= 0


def test_the_entry_needs_a_bar_before_it():
    day = float(offerings.DAY)
    assert entry([0.0, day, 2 * day], 0, 2, 3) == (1, 2)
    assert entry([0.0, day], 0, 2, 3) == (1, 3)
    assert entry([0.0], 0, 2, 3) is None
    assert entry([5 * day], 0, 1, 6) is None  # its first bar
    assert entry([5 * day, 6 * day], 0, 2, 7) == (0, 6)


def test_the_book_is_read_only_at_the_newest_bar():
    prices, now = _prices(), SPAN[AT + 2]
    ctx = Context(Feed(prices, [_offer(1, AT, AT, AT + 9)], now), tuple(prices), P, "A", now=now)
    assert value(NODE, ctx) == pytest.approx(-0.2)
    with pytest.raises(Short):
        value(NODE, ctx, 1)


def test_two_books_in_one_rule_keep_their_own_shares_and_hedges():
    prices, now = _prices(), SPAN[AT + 2]
    ctx = Context(Feed(prices, [_offer(1, AT, AT, AT + 9)], now), tuple(prices), P, "SPY", now=now)
    swapped = SOURCE.replace("[ticker(SPY), ticker(HYG)]", "[ticker(HYG), ticker(SPY)]")
    other = expr.parse(swapped.replace("slots, share", "slots, one"))
    assert value(NODE, ctx) == pytest.approx(0.1, abs=0.004)
    assert value(other, ctx) == pytest.approx(0.5, abs=0.02)


def test_a_run_reads_each_prospectus_and_each_hedge_once(monkeypatch):
    prices, offers, asked = _prices(), [_offer(1, AT, AT, AT + 9)], []
    real = offerings.hedge
    monkeypatch.setattr(offerings, "hedge", lambda *a: asked.append(1) or real(*a))
    targets = interpret(RULE, tuple(prices), P)
    books = [targets(Feed(prices, offers, SPAN[d]), SPAN[d]) for d in range(AT, AT + 9)]
    assert [bool(book) for book in books] == [False] * 2 + [True] * 7
    assert len(asked) == 1


def test_the_prospectuses_have_their_own_place_in_the_history():
    prices, now = _prices(), SPAN[AT + 2]
    ctx = Context(Feed(prices, [_offer(1, AT, AT, AT + 9)], now), tuple(prices), P, "A", now=now)
    value(NODE, ctx)
    assert ("sec-edgar", "rights-offerings") in ctx.history


# The fields


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"slots": 0}, "slots: a whole number, at least 1"),
        ({"wait": 1.5}, "wait: a whole number, at least 1"),
        ({"share": 0}, "share: above 0, and at most 1"),
        ({"share": 1.01}, "share: above 0, and at most 1"),
        ({"few": 9}, "few: at most samples"),
        ({"fee": 0}, "fee: above 0"),
    ],
)
def test_a_wrong_number_is_refused(change, message):
    with pytest.raises(spec.SpecError, match=rf"^r\.offering\.{message}$"):
        spec.node(NODE, P | change, "r")


def test_the_limits_of_the_numbers_are_allowed():
    counts = dict.fromkeys(offerings.COUNTS, 1)
    spec.node(NODE, P | counts | {"share": 1}, "r")


def test_a_hedge_names_its_funds():
    node = expr.parse(SOURCE.replace("ticker(HYG)", "price"))
    with pytest.raises(spec.SpecError, match=r"^r\.offering\.to: name each fund as ticker\(ID\)$"):
        spec.node(node, P, "r")


@pytest.mark.parametrize("sizing", [{"side": "long"}, {"side": "sign", "top": "one"}])
def test_share_weights_need_the_sign_side_and_no_top(sizing):
    rule = {"score": NODE, "sizing": {"weights": "share", **sizing}}
    with pytest.raises(
        spec.SpecError, match=r"^rule\.sizing: weights: share needs side: sign, and no top$"
    ):
        spec.check(rule, P)


def test_share_weights_are_scaled_down_to_the_gross_and_never_up():
    offers = [_offer(1, AT, AT, AT + 9)]
    whole = held(offers, AT + 2)
    assert sum(map(abs, whole.values())) == pytest.approx(0.35, abs=0.01)
    small = held(offers, AT + 2, gross=0.1)
    assert sum(map(abs, small.values())) == pytest.approx(0.1)
    assert small["A"] / small["SPY"] == pytest.approx(whole["A"] / whole["SPY"])
    bare = {"score": NODE, "sizing": {"weights": "share", "side": "sign"}}
    assert held(offers, AT + 2, rule=bare) == whole  # the gross is 1 by default


def test_the_rule_reads_the_offers_and_chooses_its_universe(root):  # noqa: F811 (the fixture)
    assert changing(RULE)
    for name, score in (
        ("offers", SOURCE.replace("SPY", "AAA").replace("HYG", "AAA")),
        ("plain", "price"),
    ):
        _write(root, "strategies", name, "name: N\ndescription: D\nhorizon: daily\n"
               "status: prelive\ntickers: [AAA]\nparameters: {wait: 2, least: 3, slots: 5,"
               " share: 0.2, samples: 50, few: 24, span: 5, fee: 0.1, low: 3}\n"
               f'rule:\n  score: "{score}"\n'
               "  sizing: {weights: equal, side: long}\n")  # fmt: skip
    registry = load(root)
    want = [Source("sec-edgar", "rights-offerings")]
    assert filed(registry, registry.strategies["offers"]) == want
    assert filed(registry, registry.strategies["plain"]) == []
