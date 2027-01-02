"""Tests for the causal quarterly Prelec probability-weighting football strategy."""

from __future__ import annotations

import math
from datetime import date, timedelta

import pytest

from open_familyoffice import betting
from open_familyoffice.strategies.football.calibration import football_prelec_calibration as fpc

Prices = tuple[float, float, float]
DAY = date(2024, 3, 10)
PARAMS = {"min_matches": 20, "refit_days": 60, "min_a": 0.65, "max_a": 1.35}


def _match(
    division: str = "P1",
    day: date = DAY,
    home: str = "A",
    away: str = "B",
    goals: tuple[int, int] | None = None,
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = {"B365": (1.5, 4.2, 7.0), "WH": (1.55, 4.0, 6.5)} if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match(division, "2324", day, home, away, h, a, odds)


def _synth_obs(true_a: float, n_each: int = 200) -> list[fpc.Obs]:
    """Build deterministic observations whose true outcome frequencies match Prelec(true_a)."""
    q = (0.70, 0.20, 0.10)
    p = fpc.prelec_probs(q, true_a)
    neg = (-math.log(q[0]), -math.log(q[1]), -math.log(q[2]))
    counts = [round(n_each * pk) for pk in p]
    return [(*neg, outcome) for outcome, count in enumerate(counts) for _ in range(count)]


def test_eligible_books_excludes_pinnacle_from_stale_date() -> None:
    assert "PS" in fpc.eligible_books(date(2025, 7, 22))
    assert "PS" not in fpc.eligible_books(date(2025, 7, 23))
    assert "B365" in fpc.eligible_books(date(2025, 7, 23))


def test_best_quotes_picks_highest_eligible_price_per_outcome() -> None:
    m = _match(
        books={
            "B365": (1.5, 4.2, 6.0),
            "WH": (1.6, 3.9, 7.5),
            "Avg": (9.0, 9.0, 9.0),
            "Max": (9.5, 9.5, 9.5),
            "BFE": (9.9, 9.9, 9.9),
        }
    )
    assert fpc.best_quotes(m) == (("WH", 1.6), ("B365", 4.2), ("WH", 7.5))


def test_best_quotes_ignores_pinnacle_on_and_after_stale_date() -> None:
    m_before = _match(day=date(2025, 7, 22), books={"B365": (1.5, 4.0, 6.0), "PS": (1.7, 4.2, 6.5)})
    m_stale = _match(day=date(2025, 7, 23), books={"B365": (1.5, 4.0, 6.0), "PS": (1.7, 4.2, 6.5)})
    assert fpc.best_quotes(m_before) == (("PS", 1.7), ("PS", 4.2), ("PS", 6.5))
    assert fpc.best_quotes(m_stale) == (("B365", 1.5), ("B365", 4.0), ("B365", 6.0))


def test_best_quotes_returns_none_when_no_eligible_book_quotes_all_three() -> None:
    assert fpc.best_quotes(_match(books={"Avg": (2.0, 3.5, 3.8)})) is None


def test_best_probs_and_booksum() -> None:
    best = (("WH", 2.0), ("B365", 4.0), ("WH", 4.0))
    probs, booksum = fpc.best_probs(best)
    assert booksum == pytest.approx(1.0)
    assert probs == pytest.approx((0.5, 0.25, 0.25))


def test_prelec_probs_identity_and_flb_direction() -> None:
    q = (0.70, 0.20, 0.10)
    assert fpc.prelec_probs(q, 1.0) == pytest.approx(q)
    flb = fpc.prelec_probs(q, 0.85)
    assert sum(flb) == pytest.approx(1.0)
    assert flb[0] > q[0]
    assert flb[2] < q[2]
    rev = fpc.prelec_probs(q, 1.15)
    assert sum(rev) == pytest.approx(1.0)
    assert rev[0] < q[0]
    assert rev[2] > q[2]
    # Extreme exponent where unshifted exp(logits) underflows to 0.0: log-sum-exp keeps stability.
    third = (1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0)
    assert fpc.prelec_probs(third, 0.01) == pytest.approx(third)


@pytest.mark.parametrize("true_a", [0.80, 1.0, 1.20])
def test_fit_exponent_recovers_known_prelec_parameter(true_a: float) -> None:
    obs = _synth_obs(true_a, n_each=1000)
    fitted = fpc.fit_exponent(obs, low=0.5, high=1.5)
    assert fitted == pytest.approx(true_a, abs=0.015)


def test_fit_exponent_respects_bounds_and_log_sum_exp_stability() -> None:
    # All outcomes are the favourite -> optimal a pushes to the lower bound.
    q = (0.70, 0.20, 0.10)
    neg = (-math.log(q[0]), -math.log(q[1]), -math.log(q[2]))
    assert fpc.fit_exponent([(*neg, 0)] * 50, low=0.6, high=1.4) == pytest.approx(0.6, abs=1e-5)
    # All outcomes are the longshot -> optimal a pushes to the upper bound.
    assert fpc.fit_exponent([(*neg, 2)] * 50, low=0.6, high=1.4) == pytest.approx(1.4, abs=1e-5)
    # Extreme exponent range where shifting logits by +peak instead of -peak overflows/underflows.
    neg_eq = (-math.log(1.0 / 3.0),) * 3
    extreme = [(*neg_eq, 0), (*neg_eq, 1), (*neg_eq, 2)]
    assert math.isfinite(fpc.fit_exponent(extreme, low=0.01, high=0.02))
    assert fpc._mean_log_loss(
        fpc.np.array([neg_eq]),
        fpc.np.array([0]),
        fpc.np.array([0]),
        0.01,
    ) == pytest.approx(math.log(3.0))


def test_forecast_skips_unpriced_and_holds_during_warmup_or_arb() -> None:
    assert fpc.forecast(_match(books={}), 0.85) is None
    # Warmup (exponent is None): forecast uses q, no bet.
    fair_match = _match(books={"B365": (1.5, 4.2, 7.0)})
    fc_warm = fpc.forecast(fair_match, None)
    assert fc_warm is not None
    assert fc_warm.match_key == fair_match.key
    assert fc_warm.bets == ()
    assert sum(fc_warm.probs) == pytest.approx(1.0)
    # Booksum < 1.0 (cross-book arb): excluded from betting even when exponent is fitted.
    arb = _match(books={"B365": (2.1, 4.0, 4.0), "WH": (1.9, 4.2, 4.5)})
    fc_arb = fpc.forecast(arb, 0.80)
    assert fc_arb is not None
    assert fc_arb.match_key == arb.key
    assert fc_arb.bets == ()
    # Booksum == 1.0 with a == 1.0 gives exact zero EV -> no bet, probs preserved.
    exact_one = _match(books={"B365": (2.0, 4.0, 4.0)})
    fc_zero_ev = fpc.forecast(exact_one, 1.0)
    assert fc_zero_ev is not None
    assert fc_zero_ev.match_key == exact_one.key
    assert fc_zero_ev.bets == ()
    assert fc_zero_ev.probs == pytest.approx((0.5, 0.25, 0.25))
    # Booksum == 1.0 with a < 1 lifts the favourite strictly above zero EV -> places a bet.
    fc_exact = fpc.forecast(exact_one, 0.85)
    assert fc_exact is not None
    assert fc_exact.match_key == exact_one.key
    assert len(fc_exact.bets) == 1
    assert fc_exact.bets[0] == betting.Bet(0, 1.0, "B365", 2.0)


def test_forecast_bets_single_highest_ev_outcome_only_when_positive() -> None:
    # With a = 1.0 and booksum > 1.0, EV is strictly negative on every outcome -> no bet.
    m = _match(books={"B365": (1.40, 4.40, 7.50), "WH": (1.42, 4.20, 7.00)})
    fc_no = fpc.forecast(m, 1.0)
    assert fc_no is not None
    assert fc_no.match_key == m.key
    assert fc_no.bets == ()
    assert sum(fc_no.probs) == pytest.approx(1.0)
    # With a = 0.75 (strong FLB), Home favourite clears booksum -> 1 bet on Home at WH 1.42.
    fc_yes = fpc.forecast(m, 0.75)
    assert fc_yes is not None
    assert len(fc_yes.bets) == 1
    assert fc_yes.bets[0] == betting.Bet(0, 1.0, "WH", 1.42)
    # With a = 1.35 (reverse FLB), Away longshot is lifted most -> 1 bet on Away at B365 7.50.
    fc_rev = fpc.forecast(m, 1.35)
    assert fc_rev is not None
    assert len(fc_rev.bets) == 1
    assert fc_rev.bets[0] == betting.Bet(2, 1.0, "B365", 7.50)


def test_step_warmup_quarterly_refit_and_division_isolation() -> None:
    # Build 20 completed P1 matches where the favourite always wins -> fitted a_P1 pushes to 0.5.
    start = date(2023, 8, 1)
    fav_books = {"B365": (1.45, 4.20, 7.00)}
    arb_books = {"B365": (2.20, 4.00, 4.00)}
    history: list[betting.Match] = [
        # Unplayed, unpriced, and arb (< 1.0 booksum) matches must be ignored by state.read.
        _match("P1", start, goals=None, books=fav_books),
        _match("P1", start, goals=(1, 0), books={"Avg": (1.5, 4.0, 6.0)}),
        _match("P1", start, goals=(1, 0), books=arb_books),
    ]
    for i in range(19):
        history.append(_match("P1", start + timedelta(days=i), f"H{i}", f"A{i}", (2, 0), fav_books))

    day1 = date(2024, 1, 1)
    upcoming_p1 = _match("P1", day1, "X", "Y", None, fav_books)
    upcoming_f2 = _match("F2", day1, "U", "V", None, fav_books)

    # 19 valid P1 matches < min_matches (20): still in warmup, no bets, no fit yet.
    fcs, state = fpc.step(history, [upcoming_p1, upcoming_f2], PARAMS, None)
    assert len(fcs) == 2
    assert all(fc.bets == () for fc in fcs)
    assert "P1" not in state.exponents

    # 20th valid P1 match reaches min_matches == 20 -> P1 fits and bets, F2 stays in warmup.
    history.append(_match("P1", start + timedelta(days=20), "H19", "A19", (2, 0), fav_books))
    fcs2, state = fpc.step(history, [upcoming_p1, upcoming_f2], PARAMS, state)
    assert len(fcs2[0].bets) == 1
    assert fcs2[0].bets[0].outcome == 0
    assert fcs2[1].bets == ()
    assert state.exponents["P1"] == pytest.approx(0.65, abs=1e-4)
    assert state.last_fit["P1"] == day1

    # Add 200 heavy longshot wins, then step 59 days later (< refit_days=60): must NOT refit yet.
    for i in range(200):
        day_i = day1 + timedelta(days=1 + (i % 50))
        history.append(_match("P1", day_i, f"L{i}", f"W{i}", (0, 2), fav_books))
    day59 = day1 + timedelta(days=59)
    next59 = [_match("P1", day59, "X", "Y", None, fav_books)]
    fcs59, state = fpc.step(history, next59, PARAMS, state)
    assert state.last_fit["P1"] == day1
    assert fcs59[0].bets[0].outcome == 0  # still using old a_P1 ≈ 0.65

    # Step 60 days after day1 (== refit_days): MUST refit now, hitting max_a=1.35 and betting Away!
    day60 = day1 + timedelta(days=60)
    next60 = [_match("P1", day60, "X", "Y", None, fav_books)]
    fcs60, state = fpc.step(history, next60, PARAMS, state)
    assert state.last_fit["P1"] == day60
    assert state.exponents["P1"] == pytest.approx(1.35, abs=1e-4)
    assert fcs60[0].bets[0].outcome == 2


def test_step_uses_default_params_and_skips_unpriced_upcoming() -> None:
    fcs, state = fpc.step([], [_match("P1", DAY, books={})], {}, None)
    assert fcs == []
    assert state.seen == 0
