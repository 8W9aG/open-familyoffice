"""The replay of a rule that buys paintings at their offerings (#1710)."""

import statistics
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice.art import replay as r
from open_familyoffice.costs.matching import PREDICTION, Payoff
from open_familyoffice.evaluation.harness import CAPITAL
from open_familyoffice.evaluation.harness_checks import after_tax_cash
from open_familyoffice.evaluation.verdict import Case
from open_familyoffice.store.store import Bar

START = datetime(2024, 1, 1, 15, tzinfo=UTC)
END = datetime(2024, 1, 11, tzinfo=UTC)


def day(n, hour=0):
    return datetime(2024, 1, n, hour, tzinfo=UTC)


def _painting(name="MW-001", **change):
    return replace(r.Painting(name, START, 20.0, 1_000_000.0), **change)


SOLD = _painting(values=((day(4, 12), 22.0),), sold=day(6, 9), paid=30.0, stated_return=0.4)


def _all(share):
    return lambda _at, _p: share


# A painting from its bars


def _bar(n, **values):
    return Bar(day(n).isoformat(), values)


def test_a_painting_takes_its_terms_its_values_and_its_sale_from_the_bars():
    bars = [
        _bar(1, offer_price=20.0, raised=1e6, artwork_cost=9e5), _bar(3, nav=21.0),
        _bar(5, nav=23.0), _bar(6, rolled_up=1.0), _bar(8, distribution=30.0, net_return=0.4),
        _bar(9, distribution=31.0, net_return=0.5),
    ]  # fmt: skip
    assert r.painting("MW-001", bars) == r.Painting(
        "MW-001", day(1), 20.0, 1e6, 9e5, ((day(3), 21.0), (day(5), 23.0)), day(8), 30.0, 0.4
    )


def test_the_terms_are_the_last_ones_before_the_first_value_from_when_they_were_first_public():
    old, new = {"offer_price": 20.0, "raised": 5e5}, {"offer_price": 20.0, "raised": 1e6}
    bars = [_bar(1, **old), _bar(2, **new), _bar(3, **new), _bar(4, nav=20.0), _bar(5, **old)]
    found = r.painting("A", bars)
    assert (found.raised, found.offered, found.cost) == (1e6, day(2), None)
    # With no terms before the first value, the last terms stand.
    late = r.painting("A", [_bar(1, nav=20.0), _bar(2, **old), _bar(3, **new)])
    assert (late.raised, late.offered) == (1e6, day(3))
    # A circular at the time of the first value is not before it.
    same = r.painting("A", [_bar(1, **old), _bar(2, nav=20.0), _bar(2, **new)])
    assert same.raised == 5e5
    assert r.painting("A", [_bar(1, **old)]).sold is None


def test_no_terms_give_no_painting():
    assert r.painting("A", [_bar(1, nav=21.0)]) is None


# What is known at a time


def test_a_value_or_a_sale_is_known_from_its_time():
    early = SOLD.known(day(4, 11))
    assert early == _painting()
    assert SOLD.known(day(4, 12)).values == SOLD.values
    before = SOLD.known(day(6, 8))
    assert (before.sold, before.paid, before.stated_return) == (None, None, None)
    assert SOLD.known(day(6, 9)) == SOLD
    late = replace(SOLD, values=(*SOLD.values, (day(9), 31.0)))
    assert late.known(day(6, 9)) == SOLD  # a value from after the sale isn't known at the sale


def test_the_marks_of_an_unsold_painting():
    assert SOLD.mark(day(4), r.STATED) == 20.0  # no value yet: the price
    assert SOLD.mark(day(4), r.HAIRCUT) == 20.0
    assert SOLD.mark(day(4, 12), r.STATED) == 22.0
    assert SOLD.mark(day(4, 12), r.HAIRCUT) == pytest.approx(22.0 * 0.8)
    assert SOLD.mark(day(5), r.COST) == 20.0
    two = replace(SOLD, values=((day(2), 25.0), (day(3), 18.0)))
    assert two.mark(day(5), r.STATED) == 18.0


# The replay


def test_one_painting_is_bought_marked_and_paid():
    rep = r.replay([SOLD], _all(0.5), END, capital=1000.0)
    assert rep.times[0] == "2024-01-03T00:00:00+00:00" and rep.times[-1] == END.isoformat()
    # Bought on the 2nd with 500 of 1,000: 25 shares. 22.0 on the 5th, 30.0 paid on the 7th.
    assert rep.returns == pytest.approx([0, 0, 0.05, 0, 1250 / 1050 - 1, 0, 0, 0, 0])
    assert rep.exposures == pytest.approx([0.5, 0.5, 0.5, 550 / 1050, 550 / 1050, 0, 0, 0, 0])
    assert rep.payoffs == (Payoff(date(2024, 1, 7), 250.0, PREDICTION),)
    assert (rep.bought, rep.missed, rep.caught, rep.bills) == (1, 0, True, ())


@pytest.mark.parametrize(("how", "worth"), [
    (r.COST, 1000.0), (r.STATED, 1050.0), (r.HAIRCUT, 500 + 25 * 22 * 0.8)])  # fmt: skip
def test_an_unsold_painting_stays_in_the_result_at_its_mark(how, worth):
    unsold = replace(SOLD, sold=None, paid=None)
    rep = r.replay([unsold], _all(0.5), END, capital=1000.0, how=how)
    total = 1.0
    for x in rep.returns:
        total *= 1 + x
    assert total * 1000 == pytest.approx(worth)
    assert rep.payoffs == () and rep.exposures[-1] > 0


def test_an_order_that_the_cash_can_not_pay_is_missed():
    three = [_painting(f"MW-00{n}") for n in (1, 2, 3)]
    rep = r.replay(three, _all(0.5), END, capital=1000.0)
    assert (rep.bought, rep.missed) == (2, 1)  # the second takes all the cash, to the cent
    assert r.replay(three, _all(0.6), END, capital=1000.0).missed == 2
    tiny = r.replay(three, _all(0.0005), END, capital=1000.0)  # a stake of half a dollar
    assert (tiny.bought, tiny.missed) == (3, 0)
    none = r.replay(three, _all(0.0), END, capital=1000.0)
    assert (none.bought, none.missed) == (0, 0)


def test_a_payment_at_midnight_counts_on_that_day_with_every_other_one():
    two = [_painting(n, sold=day(6), paid=paid) for n, paid in (("A", 30.0), ("B", 10.0))]
    rep = r.replay(two, _all(0.25), END, capital=1000.0)
    assert [p.day for p in rep.payoffs] == [date(2024, 1, 6)] * 2
    assert [p.amount for p in rep.payoffs] == [125.0, -125.0]
    assert rep.returns == pytest.approx([0.0] * 9) and rep.exposures[-1] == 0


def test_an_offer_at_the_end_is_the_last_one_bought():
    last = _painting("Z", offered=END)
    assert r.replay([SOLD, last], _all(0.1), END).bought == 2


def test_what_is_public_at_the_time_of_the_offer_is_no_look_ahead():
    """A sale or a value at the very time of the decision was known by then."""
    first = _painting("A")  # it starts the replay, so the next offer is decided at its own time
    sold = _painting("B", offered=day(4), sold=day(4), paid=30.0)
    valued = _painting("B", offered=day(4), values=((day(4), 21.0),))
    for p in (sold, valued):
        assert r.replay([first, p], _all(0.1), END, feed=lambda q, _at: q).caught


def test_paintings_are_bought_in_the_order_of_their_offers_from_the_next_midnight():
    seen = []

    def choose(at, p):
        seen.append((at, p.id))
        return 0.1

    late = _painting("A", offered=day(5, 1))
    midnight = _painting("B", offered=day(4))
    future = _painting("C", offered=END + timedelta(seconds=1))
    r.replay([late, SOLD, midnight, future], choose, END)
    assert seen == [(day(2), "MW-001"), (day(4), "B"), (day(6), "A")]


def test_idle_cash_earns_the_bill_rate():
    # DTB3 at 3.6% known from 2023: 0.01% a day of the cash alone.
    bills = [{"time": "2023-12-01T00:00:00+00:00", "values": {"value": 3.6},
              "seen_at": "2023-12-02T00:00:00+00:00"}]  # fmt: skip
    rep = r.replay([_painting()], _all(0.5), END, bills, capital=1000.0)
    assert len(rep.bills) == len(rep.returns) and rep.bills[0] == pytest.approx(1e-4)
    assert rep.returns[0] == pytest.approx(0.5e-4)


def test_a_rule_that_is_given_the_future_is_caught():
    assert not r.replay([SOLD], _all(0.1), END, feed=lambda p, _at: p).caught
    value = replace(SOLD, sold=None, paid=None)
    assert not r.replay([value], _all(0.1), END, feed=lambda p, _at: p).caught
    # One look ahead is enough, though a later painting shows none.
    plain = _painting("Z", offered=day(3))
    assert not r.replay([SOLD, plain], _all(0.1), END, feed=lambda p, _at: p).caught


def test_the_replay_refuses_a_wrong_mark_or_too_few_days():
    with pytest.raises(ValueError, match="'market' is not one of cost, stated, haircut"):
        r.replay([SOLD], _all(0.1), END, how="market")
    with pytest.raises(ValueError, match=r"2 day\(s\)"):
        r.replay([SOLD], _all(0.1), day(3))
    assert len(r.replay([SOLD], _all(0.1), day(4)).returns) == 2
    with pytest.raises(ValueError, match="at least 2 periods"):
        r.replay([], _all(0.1), END)


def test_the_judge_reads_the_replay():
    end = START + timedelta(days=400)
    paid = [_painting(f"MW-{n:03d}", offered=START + timedelta(days=n), paid=20.0 + n % 3,
                      sold=START + timedelta(days=150 + 7 * n)) for n in range(30)]  # fmt: skip
    rep = r.replay(paid, _all(0.02), end)
    ev = r.evaluate("every", rep, end)
    assert (ev.kind, ev.unit, ev.at) == ("strategies", "every", end.isoformat())
    assert (ev.start, ev.end, ev.trials) == (rep.times[0], rep.times[-1], 1)
    mean, sd = statistics.fmean(rep.returns), statistics.stdev(rep.returns)
    assert ev.metrics["sharpe"].value == pytest.approx(mean / sd, rel=0.01)
    checks = {c.name: c for c in ev.checks}
    assert "30 bet(s)" in checks["position"].reason and checks["look-ahead oracle"].passed
    assert ev.verdict == "paper trade"
    # A chargeable gain, matched in currency: 1.0 on a share of 20.0, for 2% of the bankroll.
    assert rep.payoffs[1].amount == pytest.approx(0.02 * CAPITAL / 20)
    peeked = r.evaluate("every", replace(rep, caught=False), end)
    assert peeked.verdict == "rejected"


BILLS = [{"time": "2023-12-01T00:00:00+00:00", "values": {"value": 3.6},
          "seen_at": "2023-12-02T00:00:00+00:00"}]  # fmt: skip


@pytest.mark.parametrize(("end", "size"), [(day(4), 1), (day(9), 5), (END, 5)])
def test_the_judge_gets_the_replays_case(monkeypatch, end, size):
    rep = r.replay([replace(SOLD, sold=day(3), paid=30.0)], _all(0.5), end, BILLS)
    cases = []
    monkeypatch.setattr(r, "judge", cases.append)
    monkeypatch.setattr(r, "cash_gap_test", lambda *given: given)
    r.evaluate("every", rep, end, 5000.0, "us", 7)
    excess, gap = after_tax_cash(rep.times, rep.returns, rep.bills, rep.payoffs, "us", 5000.0)
    test = (rep.times, rep.returns, rep.bills, rep.payoffs, "us", 5000.0, 7)
    assert cases == [Case(
        "strategies", "every", end.isoformat(), rep.times[0], rep.times[-1], [list(rep.returns)],
        0, 0.0, rep.bills, excess, True, block=size, lags=size, seed=7,
        exposure=statistics.fmean(rep.exposures), cash_benchmark=True, bills=rep.bills,
        sharpe_gap=gap, bets=1, times=rep.times, gap_test=test)]  # fmt: skip
    r.evaluate("every", replace(rep, bills=()), end)
    assert (cases[1].benchmark, cases[1].seed) == ((0.0,) * len(rep.returns), 0)
