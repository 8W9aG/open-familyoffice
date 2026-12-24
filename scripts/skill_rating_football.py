"""The football part of the paper on OpenSkill ratings of trader skill (#3709).

Teams are the players here, which is the use closest to the package's purpose. The divisions
are those of ``football-pi-ratings``. Three ratings read the same matches in date order:

- **Elo:** the goal-based Elo of ``football-elo-disagreement`` (Hvattum & Arntzen, 2010).
- **Pi-ratings:** the ratings of ``football-pi-ratings`` (Constantinou & Fenton, 2013).
- **OpenSkill:** each team is a player of its division. A home-advantage player of the
  division joins the home team, so the model learns the advantage. It starts at mu 0, because
  the model adds the mus of a team's players. A draw is a tie.

Each rating gives one number for each match. The same causal ordered logit maps that number
to the chances of a home win, a draw and an away win. Each division refits it every 7 days,
as ``football-pi-ratings`` does. The first fit needs 300 matches in which both teams had 20
rated matches.
OpenSkill's own chances (``predict_win`` and ``predict_draw``) are scored too. Each forecast
reads only the matches of earlier dates.

The forecasts are scored by log loss beside the closing odds, with the margin taken out
(:func:`open_familyoffice.betting.betting._closing_probs`). Then a pooled ordered logit on the
closing odds alone is set beside one on the odds and a rating. This asks whether the rating adds
information to the odds.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from itertools import groupby
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))

import skill_rating_measures as sm  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice.betting import betting  # noqa: E402
from open_familyoffice.strategies.football.pricing import football_elo_disagreement as elo  # noqa: E402
from open_familyoffice.strategies.football.pricing import football_pi_ratings as pi  # noqa: E402

DIVISIONS = ("E0", "E1", "E3", "D2", "F2")  # the divisions of football-pi-ratings
HOME = "home advantage"  # the name of each division's home-advantage player
RATINGS = ("Elo", "pi-ratings", "OpenSkill")  # the ratings that go through the ordered logit
NATIVE = "OpenSkill, own chances"  # OpenSkill's predict_win and predict_draw
MARKET = "closing odds"
EPS = 1e-12  # the floor of a chance in a log loss
BLEND_LEAST = 1000  # the fewest earlier matches of a pooled fit on the closing odds


@dataclass
class Fitted:
    """One rating's causal ordered logit in one division.

    Attributes:
        xs: The rating's number in each earlier ready match.
        ys: Each one's outcome: 0 home, 1 draw, 2 away.
        theta: The last fit, or None before the first.
        last: The day of the last fit.
    """

    xs: list[float] = field(default_factory=list)
    ys: list[int] = field(default_factory=list)
    theta: tuple[float, float, float] | None = None
    last: date | None = None

    def chances(self, x: float, day: date) -> tuple[float, float, float] | None:
        """The chances of a match on ``day``, after a refit when one is due.

        Args:
            x: The rating's number for the match.
            day: The day of the match.

        Returns:
            ``(home, draw, away)``, or None before the first fit.
        """
        due = self.last is None or (day - self.last).days >= pi.REFIT_DAYS
        if len(self.xs) >= pi.MIN_FIT and due:
            self.theta = pi.fit_ordered_logit(self.xs, self.ys, self.theta)
            self.last = day
        return None if self.theta is None else pi.predict_probs(self.theta, x)


@dataclass
class Teams:
    """The OpenSkill ratings of each division's teams and its home-advantage player.

    Attributes:
        ratings: Each ``(division, player)``'s ``(mu, sigma)``.
    """

    ratings: dict[tuple[str, str], tuple[float, float]] = field(default_factory=dict)

    def sides(self, match: betting.Match) -> list[list[Any]]:
        """The two teams of a match as the model's ratings: the home team with its advantage.

        Args:
            match: The match.

        Returns:
            ``[[home, advantage], [away]]``.
        """

        def one(name: str) -> Any:
            """One player's rating in the match's division.

            Args:
                name: The team, or :data:`HOME`.

            Returns:
                The model's rating, at the prior when the player has no game.
            """
            prior = (0.0 if name == HOME else sm.MODEL.mu, sm.MODEL.sigma)  # a team sums its mus
            mu, sigma = self.ratings.get((match.division, name), prior)
            return sm.MODEL.rating(mu=mu, sigma=sigma)

        return [[one(match.home), one(HOME)], [one(match.away)]]

    def gap(self, match: betting.Match) -> float:
        """The home side's mu less the away team's, over the model's scale ``beta``.

        Args:
            match: The match.

        Returns:
            ``(mu_home + mu_advantage - mu_away) / beta``.
        """
        [[h, a], [b]] = self.sides(match)
        return (h.mu + a.mu - b.mu) / sm.MODEL.beta

    def chances(self, match: betting.Match) -> tuple[float, float, float]:
        """The model's own chances of a home win, a draw and an away win.

        Args:
            match: The match.

        Returns:
            ``((1 - d) w, d, (1 - d)(1 - w))``, with ``w`` from ``predict_win`` and ``d``
            from ``predict_draw``.
        """
        teams = self.sides(match)
        w = sm.MODEL.predict_win(teams)[0]
        d = sm.MODEL.predict_draw(teams)
        return (1.0 - d) * w, d, (1.0 - d) * (1.0 - w)

    def update(self, match: betting.Match) -> None:
        """Rate one played match.

        Args:
            match: The match, with its result.
        """
        result = match.outcome
        ranks = [0, 0] if result == 1 else [0, 1] if result == 0 else [1, 0]
        [[h, a], [b]] = sm.MODEL.rate(self.sides(match), ranks=ranks)
        for name, r in ((match.home, h), (HOME, a), (match.away, b)):
            self.ratings[(match.division, name)] = (r.mu, r.sigma)


def log_loss(chances: Sequence[float], outcome: int) -> float:
    """The log loss of one forecast.

    Args:
        chances: ``(home, draw, away)``.
        outcome: The result's index.

    Returns:
        ``-log`` of the result's chance.
    """
    return -math.log(max(chances[outcome], EPS))


def forecasts(matches: Sequence[betting.Match]) -> list[dict[str, Any]]:
    """Each rating's forecast of each match whose teams are ready, from earlier dates only.

    Args:
        matches: The played matches, in date order.

    Returns:
        One row a ready match: its date, division, outcome, each rating's number, and the
        chances of each forecast that has one, with the closing odds' when they exist.
    """
    elos = elo.Ratings()
    pis: dict[str, pi.DivisionState] = {}
    teams = Teams()
    fits: dict[tuple[str, str], Fitted] = {}
    rows: list[dict[str, Any]] = []
    progress = Progress("match days rated", len({m.played for m in matches}))
    for day, group in groupby(matches, key=lambda m: m.played):
        progress.step()
        today = list(group)
        learned: list[tuple[Fitted, float, int]] = []  # added once the day's results are known
        for m in today:
            state = pis.setdefault(m.division, pi.DivisionState())
            if not state.ready(m.home, m.away, pi.MIN_MATCHES) or m.outcome is None:
                continue
            xs = {"Elo": sm.logit(elos.expected(m)), "pi-ratings": state.diff(m.home, m.away),
                  "OpenSkill": teams.gap(m)}  # fmt: skip
            row: dict[str, Any] = {"day": day.isoformat(), "division": m.division,
                                   "outcome": m.outcome, "x": xs,
                                   NATIVE: teams.chances(m),
                                   MARKET: betting._closing_probs(m)}  # fmt: skip
            for name, x in xs.items():
                fit = fits.setdefault((m.division, name), Fitted())
                row[name] = fit.chances(x, day)
                learned.append((fit, x, m.outcome))
            rows.append(row)
        for fit, x, y in learned:
            fit.xs.append(x)
            fit.ys.append(y)
        for m in today:
            pis.setdefault(m.division, pi.DivisionState()).update(m, pi.Params())
            elos.update(m, elo.K0)
            teams.update(m)
    return rows


def _nll(theta: np.ndarray, x: np.ndarray, y: np.ndarray) -> tuple[float, np.ndarray]:
    """The mean negative log-likelihood of an ordered logit on several numbers, and its gradient.

    Args:
        theta: ``(alpha_1, log_gap, beta_1, ..., beta_k)``.
        x: The numbers, one row a match.
        y: The outcomes: 0 home, 1 draw, 2 away.

    Returns:
        ``(mean_nll, gradient)``.
    """
    a1, gap, beta = float(theta[0]), math.exp(float(theta[1])), theta[2:]
    eta = x @ beta
    s1 = expit(a1 - eta)
    s2 = expit(a1 + gap - eta)
    away, draw, home = y == 2, y == 1, y == 0
    probs = np.where(away, s1, np.where(draw, s2 - s1, 1.0 - s2))
    nll = -float(np.mean(np.log(np.maximum(probs, EPS))))
    g1 = np.zeros(len(y))
    g2 = np.zeros(len(y))
    g1[away] = -(1.0 - s1[away])
    denom = np.maximum(s2[draw] - s1[draw], EPS)
    g1[draw] = s1[draw] * (1.0 - s1[draw]) / denom
    g2[draw] = -s2[draw] * (1.0 - s2[draw]) / denom
    g2[home] = s2[home]
    n = float(len(y))
    grad = np.concatenate([[float(np.sum(g1 + g2)) / n, gap * float(np.sum(g2)) / n],
                           -((g1 + g2) @ x) / n])  # fmt: skip
    return nll, grad


def fit(x: np.ndarray, y: np.ndarray, start: np.ndarray | None = None) -> np.ndarray:
    """Fit an ordered logit on several numbers by maximum likelihood.

    Args:
        x: The numbers, one row a match.
        y: The outcomes: 0 home, 1 draw, 2 away.
        start: A warm start, or None.

    Returns:
        ``(alpha_1, log_gap, beta_1, ..., beta_k)``.
    """
    init = start if start is not None else np.array([-0.8, 0.2, *([1.0] * x.shape[1])])
    return np.asarray(minimize(_nll, init, args=(x, y), jac=True, method="L-BFGS-B").x)


def predict(theta: np.ndarray, x: np.ndarray) -> tuple[float, float, float]:
    """The chances of one match from a fit of :func:`fit`.

    Args:
        theta: The fit.
        x: The match's numbers.

    Returns:
        ``(home, draw, away)``.
    """
    eta = float(x @ theta[2:])
    s1 = float(expit(theta[0] - eta))
    s2 = float(expit(theta[0] + math.exp(theta[1]) - eta))
    return 1.0 - s2, s2 - s1, s1


def market_number(chances: Sequence[float]) -> float:
    """The closing odds as one number: the log of the home win's chance over the away win's.

    Args:
        chances: The closing odds' ``(home, draw, away)``.

    Returns:
        ``log(home / away)``.
    """
    return math.log(max(chances[0], EPS) / max(chances[2], EPS))


def blended(rows: Sequence[Mapping[str, Any]], names: Sequence[str], least: int = 1000,
            days: int = pi.REFIT_DAYS) -> list[list[float] | None]:  # fmt: skip
    """Walk-forward chances of a pooled ordered logit on the closing odds and some ratings.

    The fit reads only the rows of earlier days, and is refit every ``days`` days once it has
    ``least`` rows.

    Args:
        rows: The scored rows, with closing odds, in date order.
        names: The ratings whose numbers join the closing odds' number. None: odds alone.
        least: The fewest earlier rows of a fit.
        days: The days between refits.

    Returns:
        Each row's chances, or None before the first fit.
    """
    x = np.array([[market_number(r[MARKET]), *(r["x"][n] for n in names)] for r in rows])
    y = np.array([r["outcome"] for r in rows])
    out: list[list[float] | None] = []
    theta, last, i = None, None, 0
    progress = Progress(f"blended forecasts with {', '.join(names) or 'no rating'}", len(rows))
    for k, r in enumerate(rows):
        progress.step()
        day = date.fromisoformat(r["day"])
        while i < k and rows[i]["day"] < r["day"]:
            i += 1
        if i >= least and (last is None or (day - last).days >= days):
            theta, last = fit(x[:i], y[:i], theta), day
        out.append(None if theta is None else list(predict(theta, x[k])))
    return out


def paired_by_day(rows: Sequence[Mapping[str, Any]], a: str, b: str) -> dict[str, Any]:
    """The mean log loss of ``a`` less that of ``b``, with errors clustered by day.

    Args:
        rows: The rows, each with both forecasts' log losses under ``loss``.
        a: One forecast.
        b: Another.

    Returns:
        :func:`skill_rating_measures.summary` of each day's mean difference, with ``matches``.
    """
    days: dict[str, list[float]] = {}
    for r in rows:
        days.setdefault(r["day"], []).append(r["loss"][a] - r["loss"][b])
    means = [sum(v) / len(v) for v in days.values()]
    return {**sm.summary(means), "matches": len(rows)}


def lines(rows: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """The football lines of the results.

    Args:
        rows: The rows of :func:`forecasts`.

    Returns:
        The log loss of each forecast on the matches that all of them forecast, the paired
        differences, and the test of whether each rating adds information to the odds.
    """
    forecast = (*RATINGS, NATIVE, MARKET)
    common = [r for r in rows if all(r[f] is not None for f in forecast)]
    for name, got in (("odds alone", blended(common, [], BLEND_LEAST)),
                      *((f"odds and {n}", blended(common, [n], BLEND_LEAST))
                        for n in RATINGS)):  # fmt: skip
        for r, g in zip(common, got, strict=True):
            r[name] = g
    blends = ("odds alone", *(f"odds and {n}" for n in RATINGS))
    scored = [r | {"loss": {f: log_loss(r[f], r["outcome"]) for f in (*forecast, *blends)}}
              for r in common if all(r[b] is not None for b in blends)]  # fmt: skip
    first = [r | {"loss": {f: log_loss(r[f], r["outcome"]) for f in forecast}} for r in common]
    out: list[dict[str, Any]] = [{
        "part": "football", "experiment": "sample", "rated": len(rows), "common": len(common),
        "blended": len(scored), "first": common[0]["day"] if common else None,
        "last": common[-1]["day"] if common else None,
        "divisions": {d: sum(r["division"] == d for r in common) for d in DIVISIONS},
    }]  # fmt: skip
    for f in forecast:
        out.append({"part": "football", "experiment": "log loss", "forecast": f,
                    "matches": len(first),
                    "mean": sum(r["loss"][f] for r in first) / len(first)})  # fmt: skip
        if f != MARKET:
            out.append({"part": "football", "experiment": "paired", "forecast": f,
                        "against": MARKET, **paired_by_day(first, f, MARKET)})  # fmt: skip
    for f in ("Elo", "pi-ratings", NATIVE):
        out.append({"part": "football", "experiment": "paired", "forecast": "OpenSkill",
                    "against": f, **paired_by_day(first, "OpenSkill", f)})  # fmt: skip
    for b in blends:
        out.append({"part": "football", "experiment": "blend log loss", "forecast": b,
                    "matches": len(scored),
                    "mean": sum(r["loss"][b] for r in scored) / len(scored)})  # fmt: skip
        if b != "odds alone":
            got = paired_by_day(scored, b, "odds alone")
            out.append({"part": "football", "experiment": "blend paired", "forecast": b,
                        "against": "odds alone", **got})  # fmt: skip
    out.append({"part": "football", "experiment": "blend paired", "forecast": "odds alone",
                "against": MARKET, **paired_by_day(scored, "odds alone", MARKET)})  # fmt: skip
    return out
