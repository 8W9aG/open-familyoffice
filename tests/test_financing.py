"""Financing in the simulator: the margin spread on borrowed cash, a borrow fee on shorts (#554).

Its records also test `open_familyoffice.evaluation.harness_checks.with_checks`: the
financing metric, as a share of capital, and the survivorship check's wording.
"""

from dataclasses import replace

import pytest

from open_familyoffice.costs import cash
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.evaluation.harness import Settings, evaluate, simulate
from open_familyoffice.units import Source
from tests.test_cash import _market
from tests.test_harness import AT, FREE, _registry, _walk

# A free venue that charges a 1.5% margin spread and a 0.2% borrow fee, over 360 days.
PRICED = replace(FREE, margin_spread=0.015, borrow_fee=0.002, days_in_year=360)


@pytest.mark.parametrize(
    ("target", "borrowed", "shorts"),
    [
        ({"A": 1.0}, 0.0, 0.0),  # fully invested, nothing to finance
        ({"A": 0.5}, 0.0, 0.0),  # half in cash
        ({"A": 1.5}, 0.5, 0.0),  # leveraged: half the capital borrowed
        ({"A": 1.0, "B": -0.5}, 0.0, 0.5),  # the short's proceeds fund nothing extra
        ({"A": 2.0, "B": -0.5}, 0.5, 0.5),  # both
    ],
)
def test_financing_charges_the_spread_on_borrowed_cash_and_the_fee_on_shorts(
    target, borrowed, shorts
):
    days = 36.0
    want = borrowed * 0.015 * days / 360 + shorts * 0.002 * days / 360
    assert cash.financing(target, days, PRICED) == pytest.approx(want)
    assert cash.financing(target, days, FREE) == 0.0  # a venue with no rates charges nothing


def test_the_simulator_charges_financing_and_reports_its_total():
    m, times = _market({})
    levered = simulate(m, lambda _n, _d: {"A": 1.5}, PRICED, 100_000.0)
    free = simulate(m, lambda _n, _d: {"A": 1.5}, FREE, 100_000.0)
    first = 0.5 * 0.015 * 1 / 360  # half the capital borrowed for one day
    assert free.returns[0] - levered.returns[0] == pytest.approx(first)
    after_first = 100_000.0 * 1.15 - 100_000.0 * first  # the price rose 10%, at 1.5 times
    assert levered.financing == pytest.approx(100_000.0 * first + after_first * first)
    assert free.financing == 0.0


def test_a_fully_invested_long_run_is_unchanged():
    m, _ = _market({})
    assert simulate(m, lambda _n, _d: {"A": 1.0}, PRICED, 1.0) == simulate(
        m, lambda _n, _d: {"A": 1.0}, FREE, 1.0
    )


def _half_short(data, now):
    return {"AAA": 0.5, "BBB": -0.5}


def _long(data, now):
    return {"AAA": 1.0}


def test_the_record_reports_financing_and_warns_that_the_borrow_fee_is_a_default():
    registry, strategy = _registry(["AAA", "BBB"])
    records = {Source("prices", "AAA"): _walk(120, 1), Source("prices", "BBB"): _walk(120, 2)}
    short = evaluate(registry, records, strategy, _half_short, AT, Settings(PRICED))
    flag = next(c for c in short.checks if c.name == "borrow fee")
    assert not flag.passed and flag.reason == ("a warning that doesn't change the verdict "
                                               "(#554): shorts pay a default fee of 0.20% a year,"
                                               " not each stock's own rate")  # fmt: skip
    assert 0 < short.metrics["financing"].value < 1e-3  # a share of capital: a small fee
    survivorship = next(c for c in short.checks if c.name == "survivorship")
    assert survivorship.reason == ("a warning that doesn't change the verdict (#231): its data "
                                   "keep delisted assets")  # fmt: skip
    long = evaluate(registry, records, strategy, _long, AT, Settings(PRICED))
    assert long.metrics["financing"].value == 0.0
    assert not any(c.name == "borrow fee" for c in long.checks)


def test_the_ibkr_venue_charges_its_margin_spread_and_a_default_borrow_fee():
    ibkr = VENUES["ibkr-us-stocks"]
    assert (ibkr.margin_spread, ibkr.borrow_fee, ibkr.days_in_year) == (0.015, 0.002, 360)
    assert "default of 0.20% a year" in ibkr.notes


def test_the_total_tax_carries_a_year_s_losses_into_the_next():
    from datetime import date

    from open_familyoffice.costs import dividend_tax
    from open_familyoffice.costs.matching import Trade
    from open_familyoffice.costs.tax import after_tax

    trades = [
        Trade("A", date(2020, 1, 2), 1000, 100.0, 0.0),
        Trade("A", date(2020, 6, 1), -1000, 50.0, 0.0),  # a loss of 50,000
        Trade("B", date(2021, 1, 4), 1000, 50.0, 0.0),
        Trade("B", date(2021, 6, 1), -1000, 110.0, 0.0),  # a gain of 60,000 the next year
    ]
    first = after_tax("uk", trades, [], date(2020, 6, 1))
    second = after_tax("uk", trades, [], date(2021, 6, 1), carried=first.carried)
    assert first.carried > 0 and dividend_tax.total("uk", trades, ()) == pytest.approx(
        first.tax + second.tax
    )
    assert second.tax < after_tax("uk", trades, [], date(2021, 6, 1)).tax  # the carry lowers it
