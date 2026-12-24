"""Tests of the second rating design of the OpenSkill paper (#3761)."""

from __future__ import annotations

import math
import random
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import skill_rating_measures as sm  # noqa: E402
import skill_rating_neutral as sn  # noqa: E402
import skill_rating_neutral_polymarket as snp  # noqa: E402
import skill_rating_polymarket as sp  # noqa: E402
import skill_rating_simulation as ss  # noqa: E402
import wallet_copy_measures as wm  # noqa: E402

from open_familyoffice.betting.event_contracts import Contract, Trade  # noqa: E402

T0 = datetime(2025, 3, 1, tzinfo=UTC)
H = timedelta(hours=1)
D = timedelta(days=1)


# --- skill_rating_neutral -------------------------------------------------------------------


def test_one_update_a_game_is_the_package_update():
    rng = random.Random(1)
    old, new = sm.Rated(), sn.Grouped(grouped=False)
    for _ in range(300):
        p = rng.uniform(0.0, 1.0)
        won = rng.random() < p
        old.play(0, p, won)
        new.play(0, [(p, won)])
    assert new.of(0) == pytest.approx(old.of(0), rel=1e-12)
    assert new.chance(0, 0.3) == pytest.approx(sm.win_chance(*old.of(0), 0.3), rel=1e-12)


def test_a_group_counts_as_its_effective_games():
    one, four = sn.Grouped(), sn.Grouped()
    one.play("a", [(0.3, True)])
    four.play("a", [(0.3, True)] * 4)
    assert four.of("a") == pytest.approx(one.of("a"))  # rho 1: four copies are one game
    free = sn.Grouped(rho=0.0)
    free.play("a", [(0.3, True)] * 4)
    mu0, sigma0 = sn.PACKAGE.mu, sn.PACKAGE.sigma
    assert free.of("a")[0] - mu0 == pytest.approx(4 * (one.of("a")[0] - mu0))
    assert free.of("a")[1] < one.of("a")[1] < sigma0
    half = sn.Grouped(rho=0.5)
    half.play("a", [(0.3, True)] * 3)  # weight 1 / (1 + 2 * 0.5) = 1 / 2
    assert half.of("a")[0] - mu0 == pytest.approx(1.5 * (one.of("a")[0] - mu0))
    assert four.prices["a"] == (pytest.approx(1.2), 4) and four.band("a") == 1


def test_the_rule_of_weng_and_lin_shrinks_sigma_more():
    package, exact = sn.Grouped(grouped=False), sn.Grouped(sn.Rule(tau=0.0, gamma_one=True))
    for _ in range(50):
        package.play(0, [(0.5, True)])
        exact.play(0, [(0.5, True)])
    assert exact.of(0)[1] < package.of(0)[1]
    still = sn.update(sn.Rule(tau=0.0), 25.0, 0.0, [(0.5, True)])
    assert still == (25.0, 0.0)  # no variance: nothing moves
    floor = sn.update(sn.Rule(tau=0.0, gamma_one=True), 25.0, 1e3, [(0.5, False)] * 99)
    assert floor[1] == pytest.approx(1e3 * math.sqrt(sn.KAPPA))


@pytest.mark.parametrize("p", [0.0, 0.05, 0.5, 0.95, 1.0])
def test_chance_at_the_prior_mean_is_the_price(p):
    clipped = min(max(p, sm.CLIP), 1 - sm.CLIP)
    assert sn.chance(sn.PACKAGE, sn.PACKAGE.mu, 3.0, p) == pytest.approx(clipped)
    assert sn.chance(sn.PACKAGE, sn.PACKAGE.mu + 5, 3.0, p) > clipped


def test_neutral_score_band_and_banded_share():
    assert sn.neutral(sn.PACKAGE, sn.PACKAGE.mu + 4, 2.0) == 2.0
    assert [sn.band(x) for x in (0.0, 0.19, 0.2, 0.5, 0.99, 1.0)] == [0, 0, 1, 2, 4, 4]
    got = sn.banded({"a": 1.0, "b": 2.0, "c": 2.0, "d": 3.0, "e": -9.0},
                    {"a": 0, "b": 0, "c": 0, "d": 0, "e": 4})  # fmt: skip
    assert got == {"a": 0.0, "b": 0.5, "c": 0.5, "d": 1.0, "e": 0.5}


def test_top_shares_split_ties_at_the_edge():
    got = sn.top_shares([5.0, 3.0, 3.0, 3.0, 1.0], ["x", "x", "y", "y", "y"], 2)
    assert got == pytest.approx({"x": 0.5 + 1 / 6, "y": 1 / 3})
    assert sn.top_shares([1.0, 2.0], ["x", "y"], 1) == {"x": 0.0, "y": 1.0}


def _players(rng, count, sd, groups, size, copies=False):
    out = []
    for _ in range(count):
        d = rng.gauss(0.0, sd)
        mine = []
        for _ in range(groups):
            g = []
            for _ in range(size):
                p = rng.uniform(0.2, 0.8)
                chance = 1 / (1 + math.exp(-(math.log(p / (1 - p)) + d)))
                g.append((p, rng.random() < chance))
            mine.append([g[0]] * size if copies else g)
        out.append(mine)
    return out


def test_fitted_sigma_recovers_a_planted_spread():
    got = sn.fitted_sigma(_players(random.Random(2), 3000, 0.5, 30, 1))
    assert got["players"] == 3000 and got["var"] == pytest.approx(0.25, abs=0.04)
    k = sm.OPPONENT_SIGMA**2 + 2 * sn.PACKAGE.tau**2 + 2 * sn.PACKAGE.beta**2
    assert got["sigma"] == pytest.approx(math.sqrt(got["var"] * k / (1 - got["var"])))
    copied = sn.fitted_sigma(_players(random.Random(2), 3000, 0.5, 30, 4, copies=True))
    assert copied["var"] == pytest.approx(0.25, abs=0.04)  # copies within a group don't enter
    assert sn.fitted_sigma([[[(0.5, True)]]]) == {"players": 0, "var": None, "sigma": None}
    flat = sn.fitted_sigma([[[(0.5, True)], [(0.5, False)]]])
    assert flat["var"] < 0 and flat["sigma"] is None


def test_fitted_rho_tells_copies_from_independent_games():
    copies = sn.fitted_rho(_players(random.Random(3), 500, 0.0, 10, 4, copies=True))
    assert copies["rho"] == pytest.approx(1.0, abs=0.05) and copies["pairs"] == 500 * 10 * 6
    free = sn.fitted_rho(_players(random.Random(3), 500, 0.0, 10, 4))
    assert free["rho"] == pytest.approx(0.0, abs=0.05)
    assert sn.fitted_rho([[[(0.5, True)]]]) == {"pairs": 0, "rho": None}


# --- skill_rating_simulation ----------------------------------------------------------------


def test_neutral_no_skill_gives_each_price_its_share_when_banded():
    rows = ss.neutral_no_skill(7, 200, 25, (0.1, 0.5, 0.9))
    banded = [r for r in rows if r["score"] == "neutral, ranked within price bands"]
    assert len(rows) == 12 and len(banded) == 3
    assert all(abs(r["share of top"] - r["fair share"]) < 2 * r["se"] for r in banded)
    cautious = {r["price"]: r["share of top"] for r in rows
                if r["score"] == "OpenSkill, price as opponent"}  # fmt: skip
    assert cautious[0.5] > 0.5 > cautious[0.9]
    assert ss.score_test([(0.5, True, 1.0), (0.5, False, -1.0)]) == 0.0


def test_neutral_planted_recovers_skill():
    rows = ss.neutral_planted(11, 300, 50)
    assert [r["score"] for r in rows] == ["neutral (mu - mu0) / sigma",
                                          "neutral, ranked within price bands"]  # fmt: skip
    assert all(r["spearman"] > 0.4 for r in rows)


def test_event_results_move_together():
    rng = random.Random(4)
    same = [ss.event(rng, 0.0, 4, 1.0) for _ in range(300)]
    # With rho 1, one latent sets every game, so a game at a higher price wins whenever one at
    # a lower price wins.
    assert all(won or not w2 or p2 > p for g in same for p, won in g for p2, w2 in g)
    mixed = sum(len({won for _, won in g}) > 1 for g in same)
    free = sum(len({won for _, won in g}) > 1 for g in (ss.event(rng, 0.0, 4, 0.0)
                                                         for _ in range(300)))  # fmt: skip
    assert mixed < free


def test_rating_of_fits_what_it_is_asked():
    history = _players(random.Random(5), 1000, 0.5, 20, 2)
    plain, none = ss.rating_of(sn.PACKAGE, True, "", history)
    assert none == {"fitted sigma": None, "fitted rho": None} and plain.rule == sn.PACKAGE
    fit, got = ss.rating_of(sn.PACKAGE, True, "sigma", history)
    assert fit.rule.sigma == got["fitted sigma"] and got["fitted rho"] is None and fit.rho == 1
    both, got = ss.rating_of(sn.PACKAGE, True, "sigma and rho", history)
    assert both.rho == got["fitted rho"] < 0.2
    empty, got = ss.rating_of(sn.PACKAGE, True, "sigma and rho", [])
    assert empty.rule == sn.PACKAGE and empty.rho == 1.0 and got["fitted sigma"] is None


def test_calibration_sim_gives_one_row_a_variant():
    rows = ss.calibration_sim(6, 200, 10, 4, 0.5, 0.5)
    assert [r["variant"] for r in rows] == [v[0] for v in ss.VARIANTS]
    assert all(r["slope"] is not None and r["se"] > 0 for r in rows)
    assert rows[-1]["fitted rho"] is not None and rows[0]["fitted sigma"] is None


# --- skill_rating_neutral_polymarket --------------------------------------------------------


def _markets(count, rng, per_day=2):
    """Markets of one day settle together. Wallet w wins with a chance that rises with w."""
    contracts = []
    for k in range(count):
        day = k // per_day
        trades = []
        for w in range(1, 31):
            yes = rng.random() < 0.5
            price = 0.3 if w % 3 else 0.85
            trades.append(Trade(T0 + day * D + H, price, 1.0 + w, yes, float(w)))
        payout = 1.0 if rng.random() < 0.5 else 0.0
        contracts.append(Contract(f"m{k:03}", "s", T0 + day * D, T0 + day * D + 2 * H,
                                  tuple(trades), payout, T0 + day * D + 3 * H))  # fmt: skip
    return contracts


def test_groups_of_joins_markets_that_settle_together():
    wide = [sp.Played("a", "s", T0, {1.0: (0.1, 0.4, True), 2.0: (0.0, 0.5, None)}, 0),
            sp.Played("b", "s", T0, {1.0: (0.1, 0.6, False)}, 0),
            sp.Played("c", "s", T0 + D, {2.0: (0.1, 0.5, True)}, 0)]  # fmt: skip
    groups = snp.groups_of(wide)
    assert groups == [(T0, {1.0: [(0.4, True), (0.6, False)]}), (T0 + D, {2.0: [(0.5, True)]})]
    assert snp.history(groups, T0) == [[[(0.4, True), (0.6, False)]]]
    assert len(snp.history(groups, T0 + D)) == 2


def test_rank_puts_a_wallet_with_no_game_in_the_middle_band():
    rated = sn.Grouped()
    for w, p in ((1.0, 0.1), (2.0, 0.1), (3.0, 0.9), (4.0, 0.9)):
        rated.play(w, [(p, w in (2.0, 4.0))])
    got = snp.rank(rated, [1.0, 2.0, 3.0, 4.0, 5.0])
    assert got[2.0] > got[1.0] and got[4.0] > got[3.0]
    assert set(got) == {1.0, 2.0, 3.0, 4.0, 5.0}


def test_persistence_ranks_each_variant_and_keeps_the_t_statistic():
    contracts = _markets(80, random.Random(5))
    narrow = wm.settled_markets(contracts)
    wide = sp.played_markets(contracts)
    cutoffs = [T0 + 15 * D, T0 + 30 * D]
    rows, points, fits = snp.persistence(narrow, wide, cutoffs, min_markets=5)
    same = wm.persistence(narrow, cutoffs, 5, ranked_on=narrow, same_wallets=True)
    assert rows[snp.T_SAME] == same
    assert set(points) == set(fits) == {v[0] for v in ss.VARIANTS}
    assert all(len(rows[n]) == 2 * wm.DECILES for n in points)
    assert all(points[n] for n in points)
    none = snp.persistence(narrow, wide, cutoffs, min_markets=500)[0]
    assert all(v == [] for v in none.values())


def test_calibration_reads_only_the_window():
    rated = sn.Grouped()
    rated.play(1.0, [(0.4, True)])
    later = [sp.Played("n", "s", T0 + D, {1.0: (0.1, 0.5, False), 9.0: (0.1, 0.5, True),
                                          2.0: (0.0, 0.5, None)}, 0),
             sp.Played("o", "s", T0 + 40 * D, {1.0: (0.1, 0.5, True)}, 0)]  # fmt: skip
    got = snp.calibration(later, rated, T0)
    assert len(got) == 1 and got[0][0] == T0 + D and got[0][1] > 0 and got[0][2] == -0.5


def test_leaders_keep_the_top_of_each_band():
    rated = sn.Grouped()
    keep = snp.Leaders(rated, top=2)
    for w in (1.0, 2.0, 3.0):
        rated.play(w, [(0.1, w > 1.0)])
    for w in (4.0, 5.0):
        rated.play(w, [(0.9, w > 4.0)])
    keep.changed([1.0, 2.0, 3.0, 4.0, 5.0])
    assert keep.size == {0: 3, 4: 2}
    assert keep.leaders() == {2.0, 5.0}  # the top of each band
    for _ in range(6):
        rated.play(4.0, [(0.5, True)])  # moves to the middle band, alone
    keep.changed([4.0])
    assert keep.size == {0: 3, 2: 1, 4: 1} and keep.where[4.0] == 2
    assert keep.best[4] == [5.0] and keep.best[2] == [4.0]
    assert keep.leaders() == {2.0, 4.0}  # a band of one has the share 0.5; then by score


def test_follow_and_lines():
    contracts = _markets(40, random.Random(9))
    wide = sp.played_markets(contracts)
    found = snp.follow(contracts, wide, lambda c, t, p: 0.0, sn.Grouped(), top=3)
    assert found and {g for g, _ in found} == {f"top 20 by {snp.PRIMARY}"}
    more = _markets(80, random.Random(9))
    lines = snp.lines(more[:60], more[60:], [T0 + 14 * D], lambda c, t, p: 0.0)
    kinds = {x["experiment"] for x in lines}
    assert {"deciles", "paired", "calibration", "latency", "groups"} <= kinds
    groups = next(x for x in lines if x["experiment"] == "groups")
    assert groups["largest"] == 2 and groups["in a group of 2 or more"] == groups["games"]
