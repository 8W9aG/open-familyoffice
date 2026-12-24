"""Tests for the fade of the least skilled wallets in Polymarket's daily Bitcoin markets."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SETTLED, YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket import polymarket_btc_daily_wallet_fade_bottom as m
from open_familyoffice.strategies.polymarket.wallet_book import Book, Record

T0 = datetime(2026, 4, 1, tzinfo=UTC)
HOUR = timedelta(hours=1)
PARAMS = {"min_markets": 2, "bottom": 1, "window": 1, "low": 0.05, "high": 0.95, "stake": 0.1}


def _at(hours: float) -> datetime:
    return T0 + hours * HOUR


def _c(market: str, trades: list[Trade]) -> Contract:
    return Contract(market, "S", T0, _at(48), tuple(trades), None, None)


def _record(*returns: float) -> Record:
    r = Record()
    for x in returns:
        r.add(x)
    return r


def _history() -> tuple[list[Contract], dict[str, float]]:
    """Two settled markets: wallet 1 won both, wallet 2 lost both, wallet 3 won one."""
    old = []
    for k, payout in enumerate((1.0, 0.0)):
        yes = payout == 1.0
        old.append(_c(f"S{k}", [
            Trade(_at(k), 0.5, 10.0, yes, 1.0), Trade(_at(k + 0.1), 0.4, 10.0, yes, 1.0),
            Trade(_at(k), 0.5, 10.0, not yes, 2.0), Trade(_at(k + 0.1), 0.6, 10.0, not yes, 2.0),
            Trade(_at(k), 0.5, 10.0, True, 3.0),
        ]))  # fmt: skip
    return old, {"S0": 1.0, "S1": 0.0}


def _book(params: dict) -> Book:
    old, _ = _history()
    return m.step(_at(1.5), old, params)[1]


def test_the_worst_rank_takes_the_lowest_t_below_zero():
    eligible = {1.0: _record(-0.1, -0.3), 2.0: _record(-0.2, -0.25), 3.0: _record(0.1, 0.0),
                4.0: _record(-0.2, -0.25)}  # fmt: skip
    assert m.worst_rank(eligible, 2) == {2.0, 4.0}  # the lowest t; 3 has t above 0
    assert m.worst_rank(eligible, 9) == {1.0, 2.0, 4.0}
    assert m.worst_rank({5.0: _record(-0.2, -0.25), 4.0: _record(-0.2, -0.25)}, 1) == {4.0}
    assert m.worst_rank({6.0: _record(0.0, 0.0)}, 1) == frozenset()  # t of 0 is not below 0


def test_it_buys_the_side_opposite_to_the_worst_wallet():
    _, settled = _history()
    params = PARAMS | {SETTLED: settled}
    bought_no = _c("N", [Trade(_at(9.5), 0.3, 10.0, False, 2.0)])  # wallet 2 buys no at 70c
    orders, book = m.step(_at(10), [bought_no], params, _book(PARAMS))
    assert book.ranked == {2.0} and orders == [Order("N", YES, 0.1)]
    bought_yes = _c("Y", [Trade(_at(9.5), 0.3, 10.0, True, 2.0)])  # wallet 2 buys yes at 30c
    assert m.step(_at(10), [bought_yes], params, _book(PARAMS))[0] == [Order("Y", NO, 0.1)]
    # The best wallet's trade is not faded.
    best = _c("B", [Trade(_at(9.5), 0.3, 10.0, True, 1.0)])
    assert m.step(_at(10), [best, _c("E", [])], params, _book(PARAMS))[0] == []


def test_the_band_is_on_the_side_bought_not_the_side_faded():
    _, settled = _history()
    params = PARAMS | {SETTLED: settled}
    # Wallet 2 buys no at 97c, so yes last traded at 3c: outside the band.
    cheap = _c("N", [Trade(_at(9.5), 0.03, 10.0, False, 2.0)])
    assert m.step(_at(10), [cheap], params, _book(PARAMS))[0] == []
    # Wallet 2 buys no at 3c, outside the band. Yes at 97c is in a band to 0.97.
    dear = _c("D", [Trade(_at(9.5), 0.97, 10.0, False, 2.0)])
    wide = params | {"high": 0.97}
    assert m.step(_at(10), [dear], wide, _book(PARAMS))[0] == [Order("D", YES, 0.1)]
    assert m.step(_at(10), [dear], params, _book(PARAMS))[0] == []
    edge = _c("E", [Trade(_at(9.5), 0.05, 10.0, False, 2.0)])  # yes at 5c: in the band
    assert m.step(_at(10), [edge], params, _book(PARAMS))[0] == [Order("E", YES, 0.1)]


def test_it_reads_its_count_and_its_window_and_has_defaults():
    _, settled = _history()
    now = _c("N", [Trade(_at(9.5), 0.3, 10.0, False, 2.0)])
    # By default a wallet needs 25 settled markets, so none is ranked on 2.
    orders, book = m.step(_at(10), [now], {SETTLED: settled}, _book({}))
    assert orders == [] and book.ranked == frozenset()
    # With bottom 2, wallets 2 and 3 (t of 0 is not below 0) give only wallet 2.
    two = PARAMS | {"bottom": 2, SETTLED: settled}
    assert m.step(_at(10), [now], two, _book(PARAMS))[1].ranked == {2.0}
    earlier = _c("N", [Trade(_at(7.5), 0.3, 10.0, False, 2.0)])  # 2.5 hours before
    params = PARAMS | {SETTLED: settled}
    assert m.step(_at(10), [earlier], params, _book(PARAMS))[0] == []
    wide = params | {"window": 3}
    assert m.step(_at(10), [earlier], wide, _book(PARAMS | {"window": 3}))[0] == [
        Order("N", YES, 0.1)
    ]


def test_it_reads_its_low_and_passes_every_price_of_the_bought_side_to_follow():
    _, settled = _history()
    params = PARAMS | {SETTLED: settled}
    now = _c("N", [Trade(_at(9.5), 0.3, 10.0, False, 2.0)])  # yes last at 30c
    assert m.step(_at(10), [now], params | {"low": 0.4}, _book(PARAMS))[0] == []
    # Wallet 2 buys no at 99c, above any band of the side it bought. Yes at 1c is in a band
    # from 0.01, so the fade buys it.
    long_shot = _c("L", [Trade(_at(9.5), 0.01, 10.0, False, 2.0)])
    got = m.step(_at(10), [long_shot], params | {"low": 0.01}, _book(PARAMS))[0]
    assert got == [Order("L", YES, 0.1)]


def test_it_fades_only_the_bottom_count():
    settled = {"S0": 1.0, "S1": 0.0}
    old = []
    for k, payout in enumerate((1.0, 0.0)):
        yes = payout == 1.0
        # Wallets 2 and 4 lose all they paid in both markets, so each t is minus infinity.
        old.append(_c(f"S{k}", [
            Trade(_at(k), 0.5, 10.0, not yes, 2.0), Trade(_at(k + 0.1), 0.6, 10.0, not yes, 2.0),
            Trade(_at(k), 0.9, 10.0, not yes, 4.0), Trade(_at(k + 0.1), 0.8, 10.0, not yes, 4.0),
        ]))  # fmt: skip
    _, book = m.step(_at(1.5), old, PARAMS)
    now = _c("N", [Trade(_at(9.5), 0.3, 10.0, False, 4.0)])  # wallet 4 buys no
    got, book = m.step(_at(10), [now], PARAMS | {SETTLED: settled}, book)
    assert book.ranked == {2.0} and got == []  # a tie goes to the lower id, so 4 is not faded
    _, book2 = m.step(_at(1.5), old, PARAMS | {"bottom": 2})
    got, book2 = m.step(_at(10), [now], PARAMS | {"bottom": 2, SETTLED: settled}, book2)
    assert book2.ranked == {2.0, 4.0} and got == [Order("N", YES, 0.1)]
