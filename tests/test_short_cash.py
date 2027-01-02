"""The cash from a short sale earns no interest in an account of USD 100,000 (#5183)."""

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.costs import cash
from open_familyoffice.evaluation.harness import Market, simulate
from tests.test_harness import FREE

DAYS = [datetime(2024, 2, 1, 21, tzinfo=UTC) + timedelta(days=i) for i in range(3)]


@pytest.mark.parametrize(("funded", "owed", "expected"), [
    ({}, 0.0, 0.01),  # all cash
    ({"A": 0.6}, 0.0, 0.004),  # long only, as before
    ({"A": 0.6}, 0.1, 0.003),  # a dividend not yet paid earns nothing
    ({"A": -0.5}, 0.0, 0.01),  # the sale's cash adds nothing
    ({"A": 0.5, "B": -0.5}, 0.0, 0.005),  # half the capital is in the long
    ({"A": 1.0, "B": -1.0}, 0.0, 0.0),
    ({"A": 1.3, "B": -0.5}, 0.0, 0.0),  # none earned, and none borrowed
    ({"A": 1.3, "B": -0.1}, 0.0, -0.002),  # borrows the weight over 1
    ({"A": 1.0}, 0.1, -0.001),
])  # fmt: skip
def test_only_the_account_s_own_cash_earns_the_bill_rate(funded, owed, expected):
    assert cash.interest(funded, owed, 0.01) == pytest.approx(expected)


@pytest.mark.parametrize(("weights", "expected"), [
    ({"A": 0.5, "B": -0.5}, 0.005), ({"A": -1.0}, 0.01), ({"A": 0.4}, 0.006),
])  # fmt: skip
def test_a_run_of_flat_prices_earns_only_that_interest(weights, expected):
    flat = dict.fromkeys(DAYS, 100.0)
    m = Market(DAYS, {"A": flat, "B": flat}, {"A": {}, "B": {}}, {"A": {}, "B": {}},
               cash=dict.fromkeys(DAYS[1:], 0.01))  # fmt: skip
    run = simulate(m, lambda _n, _w: weights, FREE, 1000.0)
    assert run.returns[0] == pytest.approx(expected)
