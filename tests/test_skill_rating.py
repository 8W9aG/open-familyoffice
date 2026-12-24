"""Tests of the measures of the paper on OpenSkill ratings of trader skill (#3709)."""

from __future__ import annotations

import math
import random
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import skill_rating_football as sb  # noqa: E402
import skill_rating_fund as sf  # noqa: E402
import skill_rating_measures as sm  # noqa: E402
import skill_rating_polymarket as sp  # noqa: E402
import skill_rating_simulation as ss  # noqa: E402
import wallet_copy_measures as wm  # noqa: E402

from open_familyoffice.betting.event_contracts import Contract, Trade  # noqa: E402
from open_familyoffice.sports.matches import Match  # noqa: E402

T0 = datetime(2025, 3, 1, tzinfo=UTC)
H = timedelta(hours=1)
D = timedelta(days=1)


def _contract(market, trades, payout=1.0, settled=T0 + 24 * H, series="s"):
    return Contract(market, series, T0, T0 + 23 * H, tuple(trades), payout, settled)


# --- skill_rating_measures ------------------------------------------------------------------


@pytest.mark.parametrize("p", [0.02, 0.1, 0.5, 0.9, 0.99])
@pytest.mark.parametrize("sigma", [sm.MODEL.sigma, 1.0])
def test_price_opponent_gives_no_expected_change_with_no_skill(p, sigma):
    won, lost = sm.Rated({0: (sm.MODEL.mu, sigma)}), sm.Rated({0: (sm.MODEL.mu, sigma)})
    won.play(0, p, True)
    lost.play(0, p, False)
    up, down = won.of(0)[0] - sm.MODEL.mu, lost.of(0)[0] - sm.MODEL.mu
    assert up > 0 > down
    assert p * up + (1 - p) * down == pytest.approx(0.0, abs=1e-9)
    assert sm.win_chance(sm.MODEL.mu, sigma, p) == pytest.approx(p)


def test_win_chance_rises_with_mu_and_clips_the_price():
    assert sm.win_chance(sm.MODEL.mu + 5, 2.0, 0.5) > 0.5 > sm.win_chance(sm.MODEL.mu - 5, 2.0, 0.5)
    assert sm.opponent_mu(0.0, 2.0) == sm.opponent_mu(sm.CLIP, 2.0)
    assert sm.opponent_mu(1.0, 2.0) == sm.opponent_mu(1 - sm.CLIP, 2.0)
    assert sm.opponent_mu(0.9, 2.0) < sm.MODEL.mu < sm.opponent_mu(0.1, 2.0)


def test_rated_counts_games_and_scores_cautiously():
    rated = sm.Rated()
    assert rated.of("a") == (sm.MODEL.mu, sm.MODEL.sigma)
    assert rated.score("a") == pytest.approx(sm.MODEL.mu - 3 * sm.MODEL.sigma)
    rated.play("a", 0.5, True)
    rated.play("a", 0.5, True)
    mu, sigma = rated.of("a")
    assert rated.games["a"] == 2
    assert mu > sm.MODEL.mu and sigma < sm.MODEL.sigma
    assert rated.score("a") == pytest.approx(mu - sm.CAUTION * sigma)


def test_shrunk_weights_recent_results_and_shrinks_to_zero():
    s = sm.Shrunk(half_life=1.0, shrink=1.0)
    assert s.score("a", 0.0) == 0.0
    s.add("a", 1.0, 0.0)
    assert s.score("a", 0.0) == pytest.approx(0.5)  # 1 / (1 + 1)
    assert s.score("a", sm.DAY) == pytest.approx(0.5 / 1.5)  # both sums halve
    s.add("a", -1.0, sm.DAY)
    assert s.score("a", sm.DAY) == pytest.approx((0.5 - 1.0) / (1.5 + 1.0))


def test_spreads_and_paired():
    rows = [{"cutoff": "a", "decile": 10, "mean": 0.3}, {"cutoff": "a", "decile": 1, "mean": 0.1},
            {"cutoff": "b", "decile": 10, "mean": 0.5}, {"cutoff": "b", "decile": 1, "mean": None},
            {"cutoff": "c", "decile": 5, "mean": 0.0}, {"cutoff": "c", "decile": 10, "mean": 0.0},
            {"cutoff": "c", "decile": 1, "mean": -0.2}]  # fmt: skip
    got = sm.spreads(rows, 10)
    assert got == pytest.approx({"a": 0.2, "c": 0.2})
    p = sm.paired({"a": 0.5, "c": 0.1, "d": 9.0}, got)
    assert p["n"] == 2 and p["mean"] == pytest.approx(0.1)
    assert sm.summary([1.0])["se"] is None
    assert sm.summary([1.0, 1.0])["t"] is None


def test_slope_recovers_a_line_and_clusters():
    rng = random.Random(1)
    points = [(i % 7, x, 0.5 * x + rng.gauss(0, 0.01)) for i in range(200)
              for x in [rng.uniform(-1, 1)]]  # fmt: skip
    got = sm.slope(points)
    assert got["slope"] == pytest.approx(0.5, abs=0.01)
    assert got["clusters"] == 7 and got["t of slope - 1"] < -10
    flat = sm.slope([(0, 1.0, 2.0), (1, 1.0, 3.0)])
    assert flat["slope"] is None
    one = sm.slope([(0, 0.0, 0.0), (0, 1.0, 1.0)])
    assert one["slope"] == pytest.approx(1.0) and one["se"] is None


def test_ranks_and_spearman():
    assert ss.ranks([3.0, 1.0, 3.0, 2.0]) == [3.5, 1.0, 3.5, 2.0]
    assert ss.spearman([1, 2, 3], [10, 20, 30]) == pytest.approx(1.0)
    assert ss.spearman([1, 2, 3], [3, 2, 1]) == pytest.approx(-1.0)


def test_plain_game_favours_favourites_and_the_price_game_does_not():
    rows = ss.no_skill(7, 300, 25, (0.1, 0.9))
    share = {(r["score"], r["price"]): r["share of top"] for r in rows}
    assert share[("OpenSkill, plain win or loss", 0.9)] > 0.9
    mu = share[("OpenSkill mu, price as opponent", 0.9)]
    assert abs(mu - share[("OpenSkill mu, price as opponent", 0.1)]) < 0.2
    assert all(r["fair share"] == 0.5 for r in rows)


def test_planted_skill_is_recovered():
    rows = {r["score"]: r["spearman"] for r in ss.planted(3, 300, 100)}
    assert rows["OpenSkill, price as opponent"] > 0.5
    assert rows["t-statistic"] > 0.5


def test_simulated_trader_returns():
    got = ss.trader(random.Random(0), 0.25, 0.0, 50)
    assert {r for _, w, r in got} <= {3.0, -1.0}
    assert all((r > 0) == w for _, w, r in got)
    assert ss.t_stat([(0.5, True, 1.0), (0.5, False, -1.0)]) == 0.0
    assert ss.shrunk_mean([(0.5, True, 1.0)]) == pytest.approx(1 / 11)
    assert ss.rate_plain([(0.9, True, 0.1)]) == ss.rate_price([(0.5, True, 1.0)])
    assert ss.mu_price([(0.5, True, 1.0)]) > sm.MODEL.mu


# --- skill_rating_polymarket ----------------------------------------------------------------


def test_games_of_takes_the_main_side_and_its_price():
    trades = [Trade(T0, 0.4, 10.0, True, 1.0), Trade(T0, 0.6, 10.0, True, 1.0),
              Trade(T0, 0.4, 1.0, False, 1.0),  # no at 0.6: the minor side
              Trade(T0, 0.3, 5.0, False, 2.0), Trade(T0, 0.3, 1.0, True, None)]  # fmt: skip
    got = sp.games_of(_contract("m", trades, payout=1.0))
    r, p, won = got.games[1.0]
    assert p == pytest.approx(0.5) and won is True  # (4 + 6) / 20
    assert r == pytest.approx((10 * 0.6 + 10 * 0.4 - 0.6) / 10.6)
    assert got.games[2.0][1:] == (pytest.approx(0.7), False)
    assert got.both == 1 and set(got.games) == {1.0, 2.0}
    half = sp.games_of(_contract("h", trades, payout=0.5))
    assert half.games[1.0][2] is None
    assert sp.games_of(_contract("u", trades, payout=None, settled=None)) is None
    assert sp.games_of(_contract("z", [Trade(T0, 0.0, 1.0, True, 3.0)])).games == {}


def test_scores_skip_half_paid_games_and_give_each_kind():
    scores = sp.Scores.empty()
    scores.add(sp.Played("m", "s", T0, {1.0: (0.5, 0.4, True), 2.0: (0.0, 0.5, None)}, 0))
    assert 2.0 not in scores.rated.ratings and scores.records[2.0].n == 1
    assert scores.of("t", [1.0], T0) == {1.0: 0.0}
    assert scores.of("openskill", [1.0], T0)[1.0] == scores.rated.score(1.0)
    assert scores.of("shrunk", [1.0], T0)[1.0] == pytest.approx(0.5 / 11)


def _markets(count, rng):
    """Daily markets in which wallet w wins with a chance that rises with w."""
    contracts = []
    for k in range(count):
        trades = []
        for w in range(1, 31):
            yes = rng.random() < 0.5
            won = rng.random() < 0.3 + w / 50
            trades.append(Trade(T0 + k * D + H, 0.5, 1.0 + w, yes, float(w)))
            trades[-1] = trades[-1] if won == yes else Trade(T0 + k * D + H, 0.5, 1.0 + w, yes,
                                                             float(w))  # fmt: skip
        payout = 1.0 if rng.random() < 0.5 else 0.0
        contracts.append(Contract(f"m{k:03}", "s", T0 + k * D, T0 + k * D + 2 * H,
                                  tuple(trades), payout, T0 + k * D + 3 * H))  # fmt: skip
    return contracts


def test_persistence_ranks_by_each_score_and_matches_wallet_copy_measures():
    contracts = _markets(60, random.Random(5))
    narrow = wm.settled_markets(contracts)
    wide = sp.played_markets(contracts)
    cutoffs = [T0 + 20 * D, T0 + 40 * D]
    rows, points = sp.persistence(narrow, wide, cutoffs, min_markets=5)
    assert (
        wm.persistence(narrow, cutoffs, 5, ranked_on=narrow, same_wallets=True)
        == rows["t-statistic, same wallets"]
    )
    assert wm.persistence(narrow, cutoffs, 5) == rows["t-statistic, every wallet"]
    assert len(rows["OpenSkill, every wallet"]) == 2 * wm.DECILES
    assert points and all(-1 <= x <= 1 and -1 <= y <= 1 for _, x, y in points)
    none = sp.persistence(narrow, wide, cutoffs, min_markets=500)[0]
    assert none["t-statistic, same wallets"] == [] and none["OpenSkill, every wallet"]


def test_eligible_and_calibration():
    scores = sp.Scores.empty()
    scores.add(sp.Played("m", "s", T0, {1.0: (0.5, 0.4, True), 2.0: (0.5, 0.4, True)}, 0))
    assert sp.eligible(scores, {1.0: 3, 3.0: 9}, "t", True, 2) == [1.0]
    assert sp.eligible(scores, {}, "t", False, 2) == []
    assert sorted(sp.eligible(scores, {}, "openskill", False, 2)) == [1.0, 2.0]
    later = [sp.Played("n", "s", T0 + D, {1.0: (0.1, 0.5, False), 9.0: (0.1, 0.5, True),
                                          2.0: (0.0, 0.5, None)}, 0),
             sp.Played("o", "s", T0 + 40 * D, {1.0: (0.1, 0.5, True)}, 0)]  # fmt: skip
    got = sp.calibration(later, scores.rated, T0)
    assert len(got) == 1 and got[0][0] == T0 + D
    assert got[0][1] > 0 and got[0][2] == -0.5


def test_follow_rated_follows_only_the_top_wallets():
    contracts = _markets(30, random.Random(9))
    wide = sp.played_markets(contracts)
    found = sp.follow_rated(contracts, wide, lambda c, t, p: 0.0, top=3)
    assert found and {g for g, _ in found} == {sp.FOLLOWED}
    leaders = set()
    rated = sm.Rated()
    for m in wide[:-1]:
        for w, (_, p, won) in m.games.items():
            rated.play(w, p, won)
    leaders = {w for w in rated.ratings}
    assert leaders  # every wallet is rated once its first market settles
    lines = sp.lines(contracts[:15], contracts[15:], [T0 + 10 * D], lambda c, t, p: 0.0)
    kinds = {x["experiment"] for x in lines}
    assert {"deciles", "paired", "calibration", "latency", "sample"} <= kinds


# --- skill_rating_fund ----------------------------------------------------------------------


def _fund_rows():
    rng = random.Random(4)
    dates = {"A": [(date(2020, 1, 1) + i * D).isoformat() for i in range(400)]}
    rows = []
    for bar in range(0, 300, 3):
        for filer in range(1, 13):
            net = 1.0 if rng.random() < 0.6 else -1.0
            day = dates["A"][bar]
            rows.append({"ticker": "A", "bar": bar, "date": day, "month": day[:7],
                         "filer": filer, "net": net, "n": bar // 3, "t": rng.gauss(0, 1),
                         "x5": (filer - 6) / 100 * net + rng.gauss(0, 0.01),
                         "x2": 0.0})  # fmt: skip
    rows[-1]["x5"] = None
    return rows, dates


def test_fund_scores_read_only_ended_outcomes():
    rows, dates = _fund_rows()
    got = sf.scored(rows, dates, 5, "x5", 3, 0.5)
    first = [r for r in got if r["bar"] == 0]
    assert all(r["openskill"] == sm.MODEL.mu - 3 * sm.MODEL.sigma for r in first)
    assert all(not r["chosen openskill"] for r in first)
    late = [r for r in got if r["bar"] == 297]
    best = max(late, key=lambda r: r["openskill"])
    assert best["chosen openskill"] and best["chosen shrunk"]
    assert best["filer"] >= 8  # the filers with the best planted returns
    picks = sf.chosen(sm.Rated(), sm.Shrunk(), {1: 5, 2: 1}, "2020-01-02", 3, 1.0)
    assert picks == {"openskill": set(), "shrunk": set()}


def test_fund_lines_and_monthly_spreads():
    rows, dates = _fund_rows()
    spread = sf.monthly_spreads(rows, "x5", "t")
    assert spread and all(isinstance(v, float) for v in spread.values())
    assert sf.monthly_spreads(rows[:3], "x5", "t") == {}
    got = sf.lines(rows, dates, {"hold": 5, "least": 3, "share": 0.3}, ("x2", "x5"))
    kinds = [(x["experiment"], x.get("ranking") or x.get("group")) for x in got]
    assert ("paired", "OpenSkill") in kinds and ("follow", "shrunk mean") in kinds
    sample = got[-1]
    assert sample["events"] == len(rows) and sample["games"] == len(rows) - 1


# --- skill_rating_football ------------------------------------------------------------------


def _match(day, home, away, hg, ag, div="E0", odds=None):
    return Match(div, "2021", day, home, away, hg, ag, odds or {})


def test_teams_learn_the_home_advantage_and_score_draws():
    teams = sb.Teams()
    start = date(2021, 1, 1)
    m = _match(start, "A", "B", 1, 0)
    home, draw, away = teams.chances(m)
    assert home + draw + away == pytest.approx(1.0)
    assert home == pytest.approx(away)
    for k in range(20):
        teams.update(_match(start + k * D, "A" if k % 2 else "B", "B" if k % 2 else "A", 2, 0))
    assert teams.ratings[("E0", sb.HOME)][0] > 0.0
    assert teams.gap(m) > 0
    before = dict(teams.ratings)
    teams.update(_match(start, "A", "B", 1, 1))
    assert teams.ratings[("E0", "B")][0] > before[("E0", "B")][0]  # a draw away gains
    teams.update(_match(start, "A", "B", 0, 3))
    assert teams.ratings[("E0", "B")][0] > before[("E0", "B")][0]


def test_log_loss_and_ordered_logit_fit():
    assert sb.log_loss((0.5, 0.25, 0.25), 1) == pytest.approx(math.log(4))
    assert sb.log_loss((1.0, 0.0, 0.0), 2) == pytest.approx(-math.log(sb.EPS))
    rng = np.random.default_rng(0)
    x = rng.normal(size=(3000, 2))
    eta = 1.5 * x[:, 0]
    u = rng.logistic(size=3000)
    y = np.where(u < -0.5 - eta, 2, np.where(u < 0.3 - eta, 1, 0))
    theta = sb.fit(x, y)
    assert theta[2] == pytest.approx(1.5, abs=0.2) and abs(theta[3]) < 0.2
    h, d, a = sb.predict(theta, np.array([0.0, 0.0]))
    assert h + d + a == pytest.approx(1.0) and min(h, d, a) > 0
    assert sb.market_number((0.5, 0.3, 0.2)) == pytest.approx(math.log(2.5))


def _season(days):
    """A league of six teams, where lower letters win more at home, with closing odds."""
    rng = random.Random(2)
    teams = "ABCDEF"
    out = []
    for k in range(days):
        day = date(2000, 1, 1) + k * D
        order = rng.sample(teams, 6)
        for i in range(0, 6, 2):
            h, a = order[i], order[i + 1]
            edge = (teams.index(a) - teams.index(h)) * 0.1
            u = rng.random()
            hg, ag = (2, 0) if u < 0.45 + edge else (1, 1) if u < 0.7 + edge / 2 else (0, 1)
            odds = {"PS.closing.H": 2.2, "PS.closing.D": 3.4, "PS.closing.A": 3.6}
            out.append(_match(day, h, a, hg, ag, odds=odds))
    return out


def test_forecasts_and_lines(monkeypatch):
    monkeypatch.setattr(sb.pi, "MIN_FIT", 30)
    monkeypatch.setattr(sb.pi, "MIN_MATCHES", 5)
    monkeypatch.setattr(sb, "BLEND_LEAST", 60)
    rows = sb.forecasts(_season(140))
    assert rows and all(r["day"] > "2000-01-05" for r in rows)
    fitted = [r for r in rows if r["OpenSkill"] is not None]
    assert fitted and all(sum(r["Elo"]) == pytest.approx(1.0) for r in fitted)
    got = sb.lines(rows)
    kinds = {(x["experiment"], x.get("forecast")) for x in got}
    assert ("log loss", sb.MARKET) in kinds and ("blend paired", "odds and OpenSkill") in kinds
    assert got[0]["common"] == len(fitted)
    blend = sb.blended(fitted, ["OpenSkill"], least=10)
    assert blend[0] is None and blend[-1] is not None
    assert sb.paired_by_day([{"day": "a", "loss": {"x": 1.0, "y": 0.5}}], "x", "y")["mean"] == 0.5
