"""Tests for the wallet-copy family on Polymarket's daily Bitcoin markets (#3041)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SETTLED, YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket import (
    polymarket_btc_daily_wallet_copy_consensus as consensus,
)
from open_familyoffice.strategies.polymarket import (
    polymarket_btc_daily_wallet_copy_random as control,
)
from open_familyoffice.strategies.polymarket import polymarket_btc_daily_wallet_copy_top as top
from open_familyoffice.strategies.polymarket import wallet_book
from open_familyoffice.strategies.polymarket.wallet_book import (
    Book,
    Record,
    chosen,
    follow,
    hashed_rank,
    skill_rank,
)

T0 = datetime(2026, 4, 1, tzinfo=UTC)
HOUR = timedelta(hours=1)


def _at(hours: float) -> datetime:
    return T0 + hours * HOUR


def _c(market: str, trades: list[Trade]) -> Contract:
    return Contract(market, "S", T0, _at(48), tuple(trades), None, None)


def _record(*returns: float) -> Record:
    r = Record()
    for x in returns:
        r.add(x)
    return r


def test_a_record_s_t_statistic():
    assert _record().t() == 0.0 and _record(0.5).t() == 0.0  # fewer than 2 markets
    # mean 0.2, sample sd 0.1, n 3: t = 0.2 / (0.1 / sqrt(3))
    assert _record(0.1, 0.2, 0.3).t() == pytest.approx(0.2 / (0.1 / math.sqrt(3)))
    assert _record(-0.1, -0.2, -0.3).t() < 0
    assert _record(0.2, 0.2).t() == math.inf and _record(-0.2, -0.2).t() == -math.inf
    assert _record(0.0, 0.0).t() == 0.0


def test_the_book_scores_a_wallet_s_profit_per_dollar_once_the_market_settles():
    book = Book()
    trades = [
        Trade(_at(1), 0.40, 10.0, True, 1.0),  # wallet 1 buys 10 yes at 0.40: pays 4
        Trade(_at(2), 0.70, 10.0, False, 1.0),  # wallet 1 buys 10 no at 0.30: pays 3
        Trade(_at(3), 0.50, 4.0, False, 2.0),  # wallet 2 buys 4 no at 0.50: pays 2
        Trade(_at(3.5), 0.50, 99.0, True, None),  # no wallet: skipped
    ]
    book.read([_c("M", trades[:2])], _at(2), HOUR * 10)
    book.read([_c("M", trades)], _at(3.5), HOUR * 10)  # reads only the new trades
    assert book.seen == {"M": 4}
    assert book.flows["M"][1.0] == pytest.approx([0.0, -3.0, 7.0])
    book.settle({"M": 1.0})  # yes won: wallet 1 made 10 - 7 = 3 on 7, wallet 2 lost 2 on 2
    assert book.records[1.0].total == pytest.approx(3 / 7)
    assert book.records[2.0].total == pytest.approx(-1.0)
    assert "M" not in book.flows and "M" not in book.recent and book.scored == 1
    book.settle({"M": 1.0})  # a market is scored once
    assert book.records[1.0].n == 1
    assert book.eligible(1).keys() == {1.0, 2.0} and book.eligible(2) == {}


def test_the_book_gives_no_record_to_a_wallet_that_paid_nothing():
    book = Book()
    book.read([_c("M", [Trade(_at(1), 1.0, 5.0, False, 3.0)])], _at(1), HOUR)  # no at 0
    book.settle({"M": 0.0})
    assert 3.0 not in book.records and book.scored == 1


def test_the_book_keeps_only_the_window_s_recent_trades():
    book = Book()
    trades = [Trade(_at(1), 0.4, 10.0, True, 1.0), Trade(_at(2), 0.4, 5.0, False, 1.0),
              Trade(_at(2.5), 0.4, 5.0, True, 2.0)]  # fmt: skip
    book.read([_c("M", trades)], _at(3), HOUR)
    # The trade at hour 2 is exactly one window old, so it is gone.
    assert [t for t, _, _ in book.recent["M"]] == [_at(2.5)]
    assert book.net("M", frozenset({2.0})) == {2.0: pytest.approx(2.0)}
    assert book.net("M", frozenset({1.0})) == {} and book.net("X", frozenset({1.0})) == {}


def test_the_ranks():
    eligible = {1.0: _record(0.1, 0.3), 2.0: _record(0.2, 0.25), 3.0: _record(-0.1, 0.0),
                4.0: _record(0.2, 0.25)}  # fmt: skip
    assert skill_rank(eligible, 2) == {2.0, 4.0}  # the highest t; 3 has t below 0
    assert skill_rank(eligible, 9) == {1.0, 2.0, 4.0}
    assert skill_rank({5.0: _record(0.2, 0.25), 4.0: _record(0.2, 0.25)}, 1) == {4.0}  # a tie
    picked = hashed_rank(eligible, 2)
    assert len(picked) == 2 and picked == hashed_rank(dict(reversed(eligible.items())), 2)
    frac = sorted(eligible, key=lambda w: (w * wallet_book.GOLDEN) % 1.0)
    assert picked == set(frac[:2])
    assert hashed_rank({}, 3) == frozenset()


def test_the_side_chosen():
    assert chosen({1.0: 5.0, 2.0: -3.0}, 1) == YES
    assert chosen({1.0: -5.0, 2.0: 3.0}, 1) == NO
    assert chosen({1.0: 5.0, 2.0: -5.0}, 1) is None and chosen({}, 0) is None
    assert chosen({1.0: 1.0, 2.0: 1.0, 3.0: 1.0}, 3) == YES
    assert chosen({1.0: -1.0, 2.0: -1.0, 3.0: -1.0}, 3) == NO
    assert chosen({1.0: 1.0, 2.0: 1.0, 3.0: 1.0, 4.0: -1.0}, 3) is None  # one disagrees
    assert chosen({1.0: -1.0, 2.0: -1.0, 3.0: -1.0, 4.0: 1.0}, 3) is None
    assert chosen({1.0: 1.0, 2.0: 1.0}, 3) is None and chosen({1.0: -1.0, 2.0: -1.0}, 3) is None
    assert chosen({1.0: 1.0, 2.0: 1.0, 3.0: 0.0}, 2) == YES  # a flat wallet is on no side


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


PARAMS = {"min_markets": 2, "top": 1, "window": 1, "low": 0.05, "high": 0.95, "stake": 0.1}


def test_follow_buys_the_side_the_best_wallet_bought_in_the_last_hour():
    old, settled = _history()
    _, book = follow(_at(1.5), old, PARAMS, None, skill_rank)  # nothing has settled yet
    assert book.ranked == frozenset()
    now = _c("N", [Trade(_at(9.5), 0.3, 10.0, False, 1.0), Trade(_at(9.6), 0.3, 10.0, True, 2.0)])
    orders, book = follow(_at(10), [now], PARAMS | {SETTLED: settled}, book, skill_rank)
    assert book.ranked == {1.0} and orders == [Order("N", NO, 0.1)]
    # The ranking is kept until another market settles.
    book.ranked = frozenset({2.0})
    orders, _ = follow(_at(10), [now], PARAMS | {SETTLED: settled}, book, skill_rank)
    assert orders == [Order("N", YES, 0.1)]


def test_follow_buys_nothing_outside_the_band_or_with_no_trade():
    old, settled = _history()
    _, book = follow(_at(1.5), old, PARAMS, None, skill_rank)
    cheap = _c("N", [Trade(_at(9.5), 0.97, 10.0, False, 1.0)])  # no at 3c
    params = PARAMS | {SETTLED: settled}
    assert follow(_at(10), [cheap, _c("E", [])], params, book, skill_rank)[0] == []
    edge = _c("N", [Trade(_at(9.5), 0.95, 10.0, False, 1.0)])  # no at 5c: in the band
    assert follow(_at(10), [edge], params, book, skill_rank)[0] == [Order("N", NO, 0.1)]


def test_the_members_use_their_defaults_and_their_ranks():
    old, settled = _history()
    now = _c("N", [Trade(_at(9.5), 0.3, 10.0, False, 1.0)])
    for member in (top, control, consensus):
        orders, book = member.step(_at(1.5), old, {})
        assert orders == [] and isinstance(book, Book)
        orders, _ = member.step(_at(10), [now], {SETTLED: settled}, book)
        assert orders == []  # 2 settled markets: none has wallet_book.MIN_MARKETS
    assert wallet_book.MIN_MARKETS == 25 and consensus.T_MIN == 3.0
    _, book = top.step(_at(1.5), old, PARAMS)
    assert top.step(_at(10), [now], PARAMS | {SETTLED: settled}, book)[0] == [Order("N", NO, 0.1)]
    _, book = control.step(_at(1.5), old, PARAMS | {"top": 3})
    got, book = control.step(_at(10), [now], PARAMS | {"top": 3, SETTLED: settled}, book)
    assert book.ranked == {1.0, 2.0, 3.0} and got == [Order("N", NO, 0.1)]
    agree = PARAMS | {"agree": 1, "t_min": 5.0}
    _, book = consensus.step(_at(1.5), old, agree)
    got, book = consensus.step(_at(10), [now], agree | {SETTLED: settled}, book)
    assert book.ranked == {1.0} and got == [Order("N", NO, 0.1)]  # wallet 1: t about 5.05
    _, book = consensus.step(_at(1.5), old, agree | {"t_min": 0.0, "agree": 2})
    got, book = consensus.step(_at(10), [now], agree | {"t_min": 0.0, "agree": 2,
                                                       SETTLED: settled}, book)  # fmt: skip
    assert book.ranked == {1.0, 3.0} and got == []  # one skilled wallet traded: 2 needed


def test_follow_reads_its_window_and_its_band_from_the_params():
    old, settled = _history()
    _, book = follow(_at(1.5), old, PARAMS, None, skill_rank)
    params = PARAMS | {SETTLED: settled}
    earlier = _c("N", [Trade(_at(7.5), 0.3, 10.0, False, 1.0)])  # 2.5 hours before
    assert follow(_at(10), [earlier], params, book, skill_rank)[0] == []
    wide = params | {"window": 3}
    book3 = follow(_at(1.5), old, PARAMS, None, skill_rank)[1]
    assert follow(_at(10), [earlier], wide, book3, skill_rank)[0] == [Order("N", NO, 0.1)]
    dear = _c("D", [Trade(_at(9.5), 0.3, 10.0, False, 1.0)])  # no at 70c
    assert follow(_at(10), [dear], params | {"high": 0.6}, book, skill_rank)[0] == []


def test_follow_skips_a_contract_with_no_trade_and_reads_the_next():
    old, settled = _history()
    _, book = follow(_at(1.5), old, PARAMS, None, skill_rank)
    now = _c("N", [Trade(_at(9.5), 0.3, 10.0, False, 1.0)])
    orders, _ = follow(_at(10), [_c("E", []), now], PARAMS | {SETTLED: settled}, book, skill_rank)
    assert orders == [Order("N", NO, 0.1)]


def test_the_book_settles_a_market_that_it_never_read():
    book = Book()
    book.settle({"X": 1.0})
    assert book.records == {} and book.scored == 1


def test_net_sums_a_wallets_trades_and_follow_keeps_only_the_top():
    book = Book()
    trades = [Trade(_at(9.2), 0.5, 10.0, True, 1.0), Trade(_at(9.4), 0.5, 4.0, True, 1.0),
              Trade(_at(9.6), 0.5, 2.0, False, 2.0)]  # fmt: skip
    book.read([_c("N", trades)], _at(10), HOUR)
    assert book.net("N", frozenset({1.0, 2.0})) == {1.0: 7.0, 2.0: -1.0}
    ranked = Book(records={1.0: _record(0.5, 0.6), 2.0: _record(0.1, 0.3)})
    _, ranked = follow(_at(10), [], PARAMS | {"min_markets": 2, "top": 1}, ranked, skill_rank)
    assert ranked.ranked == {1.0}
