"""The fee to borrow a share while its issuer sells rights (#4813)."""

from dataclasses import replace
from datetime import timedelta

import pytest

from open_familyoffice.costs import fxcarry, offer_fees
from open_familyoffice.evaluation.harness import Settings, evaluate, strategy_market
from open_familyoffice.portfolios import portfolio_market
from open_familyoffice.rules import expr
from open_familyoffice.units import Holding, Portfolio, Source
from tests.test_harness import AT, FREE, T0, _registry, _walk

SERIES = Source("sec-edgar", "rights-offerings")
RULE = {
    "score": expr.parse("offering(price, [ticker(AAA)], price > $low, one, one, one, share, many,"
                        " many, one, fee)"),
    "sizing": {"weights": "share", "side": "sign"},
}  # fmt: skip
NUMBERS = {"one": 1, "many": 5, "low": 1, "share": 0.5, "fee": 0.2}
PRICED = replace(FREE, borrow_fee=0.002, days_in_year=360)


def _filed(cik, day, record, expiry):
    """A stored line of one prospectus, with its days counted from the first bar's."""
    at = [T0 + timedelta(days=d) for d in (day, record, expiry)]
    # The first pull of the whole history came later than each offer.
    return {"time": at[0].isoformat(), "seen_at": (AT + timedelta(days=9)).isoformat(),
            "values": {"filer": float(cik), "fund": 0.0, "record": at[1].timestamp(),
                       "expiry": at[2].timestamp()}}  # fmt: skip


def _setup(offers, rule=RULE):
    registry, strategy = _registry(["AAA", "BBB"])
    registry.datasets["sec-edgar"] = replace(registry.datasets["prices"], id="sec-edgar")
    issuer = registry.tickers["BBB"]
    registry.tickers["BBB"] = replace(issuer, sources=(*issuer.sources, Source("sec-edgar", "7")))
    strategy = replace(strategy, rule=rule, parameters=NUMBERS, datasets=(SERIES,))
    registry.strategies["s"] = strategy
    records = {Source("prices", "AAA"): _walk(120, 1), Source("prices", "BBB"): _walk(120, 2),
               SERIES: offers}  # fmt: skip
    return registry, strategy, records


def _day(n):
    return int((T0 + timedelta(days=n)).timestamp() // 86_400)


def test_each_offer_known_by_then_makes_a_loan_dear():
    late = (AT - T0).days + 1
    offers = [_filed(7, 50, 52, 70), _filed(7, 20, 18, 30), _filed(8, 20, 18, 30),
              _filed(7, late, late, late + 9)]  # fmt: skip
    registry, strategy, records = _setup(offers)
    want = [(_day(20), _day(30), 0.2), (_day(52), _day(70), 0.2)]
    assert offer_fees.loans(registry, records, [strategy], AT) == {"BBB": want}
    # A second strategy adds its own fee. One that reads no offers adds nothing.
    dear = replace(strategy, parameters=NUMBERS | {"fee": 0.4})
    plain = replace(strategy, rule={"score": {"price": {}}, "sizing": RULE["sizing"]})
    both = offer_fees.loans(registry, records, [strategy, dear, plain], AT)["BBB"]
    assert both == want + [(first, last, 0.4) for first, last, _ in want]
    assert offer_fees.loans(registry, {}, [plain, replace(plain, rule=None)], AT) == {}


def test_a_ticker_pays_the_highest_fee_of_the_day():
    hard = {"A": [(1, 3, 0.4), (2, 5, 0.2)]}
    paid = [offer_fees.fees({}, hard, T0.replace(year=1970, month=1, day=1 + d)) for d in range(7)]
    assert [p.get("A") for p in paid] == [None, 0.4, 0.4, 0.4, 0.2, 0.2, None]


def test_the_fee_leaves_the_ticker_s_own_one_as_it_is():
    own = {"A": 0.01}
    assert offer_fees.fees(own, {"A": [(0, 10**6, 0.2)]}, T0) == {"A": 0.2}
    assert own == {"A": 0.01}


def test_a_short_pays_the_fee_in_the_offer_only():
    registry, strategy, records = _setup([_filed(7, 50, 50, 59)])

    records[Source("prices", "BBB")] = _walk(120, 2, vol=0)  # so the capital doesn't move

    def short(data, now):
        return {"BBB": -0.5}

    def paid(offers):
        run = evaluate(registry, records | {SERIES: offers}, strategy, short, AT, Settings(PRICED))
        return run.metrics["financing"].value

    # Ten days of the offer cost 0.2 a year, and not the venue's 0.002.
    more = paid([_filed(7, 50, 50, 59)]) - paid([])
    assert more == pytest.approx(0.5 * (0.2 - 0.002) * 10 / 360, rel=0.05)


def test_a_strategy_and_a_portfolio_trade_on_the_same_loans():
    registry, strategy, records = _setup([_filed(7, 50, 50, 59)])
    want = {"BBB": [(_day(50), _day(59), 0.2)]}
    assert strategy_market(registry, records, strategy, AT, Settings(FREE)).loans == want
    book = Portfolio("p", "P", "D", "prelive", (Holding("s", 1.0),))
    assert portfolio_market(registry, records, book, AT, Settings(FREE))[0].loans == want


def test_a_portfolio_s_currency_pairs_read_their_carry_from_the_records(monkeypatch):
    registry, _, records = _setup([_filed(7, 50, 50, 59)])
    read = []
    monkeypatch.setattr(fxcarry, "carried", lambda m, _, found: read.append(found) or m)
    book = Portfolio("p", "P", "D", "prelive", (Holding("s", 1.0),))
    portfolio_market(registry, records, book, AT, Settings(FREE))
    assert SERIES in read[0]
