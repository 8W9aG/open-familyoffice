"""Tests of the measures of the paper on ``football-odds-dispersion-named-books`` (#3466)."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import odds_named_books_measures as nm  # noqa: E402

from open_familyoffice import betting  # noqa: E402

DAY = date(2010, 1, 4)


def _match(season="0910", goals=(0, 1), **prices):
    odds = {}
    for name, (stage, triple) in prices.items():
        for o, price in zip("HDA", triple, strict=True):
            odds[f"{name.replace('_', '')}.{stage}.{o}"] = price
    return betting.Match("D2", season, DAY, "Aue", "Fürth", goals[0], goals[1], odds)


def _placed(odds=3.0, won=True, best_any=2.8, closing=None, closing_own=None, **kw):
    base = {"played": DAY, "season": "0910", "division": "D2",
            "key": ("2010-01-04", "Aue", "Fürth", 2), "book": "IW", "odds": odds, "won": won,
            "consensus": 0.4, "consensus_fair": 0.38, "book_fair": 0.32, "book_margin": 0.1,
            "best_any": best_any, "average": 2.5, "closing": closing, "closing_best": None,
            "closing_own": closing_own}  # fmt: skip
    return nm.Placed(**{**base, **kw})


def test_placed_reads_the_consensus_the_bookmakers_line_and_the_other_prices():
    m = _match(Avg=("pre", (2.0, 3.5, 4.0)), Max=("pre", (2.2, 3.8, 4.4)),
               IW=("pre", (1.8, 3.2, 5.0)), IW_=("closing", (1.9, 3.3, 4.6)),
               B365=("closing", (2.0, 3.4, 4.8)))  # fmt: skip
    p = nm.placed(m, betting.Bet(2, 1.0, "IW", 5.0), (0.5, 0.27, 0.23))
    mean_sum = 1 / 2.0 + 1 / 3.5 + 1 / 4.0
    own_sum = 1 / 1.8 + 1 / 3.2 + 1 / 5.0
    assert (p.division, p.book, p.odds, p.won, p.key[3]) == ("D2", "IW", 5.0, True, 2)
    assert p.consensus == pytest.approx(0.25)
    assert p.consensus_fair == pytest.approx(0.25 / mean_sum)
    assert p.book_fair == pytest.approx(0.2 / own_sum)
    assert p.book_margin == pytest.approx(own_sum - 1)
    assert (p.best_any, p.average, p.closing) == (4.4, 4.0, 0.23)
    assert (p.closing_best, p.closing_own) == (4.8, 4.6)
    assert p.above_max


def test_placed_without_max_or_closing_prices_has_none():
    m = _match(Avg=("pre", (2.0, 3.5, 4.0)), IW=("pre", (1.8, 3.2, 5.0)))
    p = nm.placed(m, betting.Bet(0, 1.0, "IW", 1.8), None)
    assert (p.best_any, p.closing, p.closing_best, p.closing_own) == (None, None, None, None)
    assert not p.won
    assert not p.above_max


def test_placed_refuses_a_match_without_the_mean_or_the_bookmakers_prices():
    with pytest.raises(ValueError, match="no mean price"):
        nm.placed(_match(IW=("pre", (1.8, 3.2, 5.0))), betting.Bet(0, 1.0, "IW", 1.8), None)
    with pytest.raises(ValueError, match="of IW"):
        nm.placed(_match(Avg=("pre", (2.0, 3.5, 4.0))), betting.Bet(0, 1.0, "IW", 1.8), None)


def test_pnl_clv_and_era_read_the_bet():
    assert _placed(3.0, won=True).pnl == pytest.approx(2.0)
    assert _placed(3.0, won=False).pnl == -1.0
    assert _placed(3.0, closing=0.4).clv == pytest.approx(0.2)
    assert _placed().clv is None
    assert _placed().era == "Betbrain"
    assert _placed(season="1920").era == "Oddsportal"
    assert _placed(season="1819").era == "Betbrain"


def test_above_max_needs_a_max_price_below_the_odds():
    assert _placed(3.0, best_any=2.8).above_max
    assert not _placed(3.0, best_any=3.0).above_max
    assert not _placed(3.0, best_any=None).above_max


def test_group_adds_the_share_that_won_and_the_mean_price():
    line = nm.group("IW", [_placed(3.0, won=True), _placed(2.0, won=False)], "book")
    assert (line["experiment"], line["group"], line["count"]) == ("book", "IW", 2)
    assert line["roi"] == pytest.approx(0.5)
    assert (line["won_share"], line["mean_odds"]) == (0.5, 2.5)
    empty = nm.group("none", [])
    assert (empty["count"], empty["won_share"], empty["mean_odds"]) == (0, None, None)


def test_at_price_settles_the_bets_that_have_the_other_price():
    bets = [_placed(3.0, won=True), _placed(3.0, won=False, average=None)]
    assert nm.at_price(bets, lambda b: b.average) == [pytest.approx(1.5)]


def test_capped_cuts_the_price_to_max_only_where_max_is_lower():
    assert nm.capped(_placed(3.0, best_any=2.8)) == 2.8
    assert nm.capped(_placed(2.5, best_any=2.8)) == 2.5
    assert nm.capped(_placed(3.0, best_any=None)) == 3.0


def test_overlap_counts_the_shared_match_and_outcome():
    ours = [_placed(), _placed(key=("2010-01-04", "Aue", "Fürth", 0))]
    theirs = [("2010-01-04", "Aue", "Fürth", 2), ("2010-01-04", "Aue", "Fürth", 1)]
    assert nm.overlap(ours, theirs) == 1


def test_medians_read_the_gap_the_margin_and_the_price_over_max():
    bets = [_placed(3.0, best_any=2.5, book_fair=0.30),
            _placed(2.0, best_any=2.5, book_fair=0.36, book_margin=0.06),
            _placed(4.0, best_any=3.2, book_fair=0.33, book_margin=0.2)]  # fmt: skip
    line = nm.medians(bets)
    assert (line["count"], line["above"]) == (3, 2)
    assert line["gap"] == pytest.approx(0.05)
    assert line["margin"] == pytest.approx(0.1)
    assert line["over_max"] == pytest.approx((0.2 + 0.25) / 2)
    assert nm.medians([_placed(2.0)])["over_max"] is None


def test_held_reads_the_bets_with_their_own_bookmakers_close():
    bets = [_placed(3.0, won=True, closing_own=3.0), _placed(3.0, won=False, closing_own=2.5),
            _placed(3.0, won=True)]  # fmt: skip
    line = nm.held(bets)
    assert (line["count"], line["same"], line["lower"]) == (2, 0.5, 0.5)
    assert line["taken"]["roi"] == pytest.approx(0.5)
    assert line["at_close"]["roi"] == pytest.approx(0.5)
    none = nm.held([_placed()])
    assert (none["count"], none["same"], none["lower"]) == (0, None, None)
    assert none["at_close"]["count"] == 0
