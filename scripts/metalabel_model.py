"""Size a strategy's trades by a calibrated probability that each one pays (#1430).

This is meta-labelling (López de Prado 2018, ``docs/literature/advances-in-financial-ml.md``).
The base rule picks each trade and its side. A second model forecasts whether the trade pays,
and the forecast sets the size.

:class:`Forecaster` wraps a strategy's ``targets`` function. At each decision it closes and opens
trades. It refits its model once a calendar quarter, on the trades closed by then. It reads only
the ``Data`` that the harness gives it at that time, so it can't see a later bar. The model is an
ensemble of LightGBM classifiers. The inductive Venn-Abers predictor (Vovk and Petej 2014)
turns its score into a pair of probabilities. :data:`SIZINGS` turn the forecast into a size.

``scripts/metalabel_study.py`` runs it. The settings below were fixed in the issue's plan
before any run.
"""

from __future__ import annotations

import bisect
import math
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any

import numpy as np

from open_familyoffice.data.markets.actions import CLOSE, DIVIDEND
from open_familyoffice.schedule import due
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies import Data, Targets

MIN_CLOSED = 150  # the closed trades that the first fit needs
CALIBRATION = 0.3  # the newest share of the closed trades, which calibrates the score
REFIT = "quarterly"  # the first decision of each calendar quarter refits the model
MEMBERS = 10  # the classifiers in the ensemble
TREES = 50
THREADS = 1  # a forecast is one row, so more threads cost more than they save
PENALTY = 10.0  # how much a wide Venn-Abers pair or a wide ensemble cuts the size
YEAR_BARS = 252
WINDOWS = (5, 21, 63, YEAR_BARS)  # the bars of each past return among the features
MODEL = {"objective": "binary", "num_leaves": 7, "min_data_in_leaf": 20, "learning_rate": 0.05,
         "verbosity": -1, "num_threads": THREADS, "deterministic": True,
         "force_row_wise": True}  # fmt: skip

Cost = Callable[[str, datetime], float]


@dataclass(frozen=True)
class Forecast:
    """What the model says of one trade at its entry.

    Attributes:
        p0: The calibrated probability of a win, if the trade were a loss in the calibration.
        p1: The same, if it were a win. It is never below ``p0``.
        score: The ensemble's mean probability, before the calibration.
        spread: The standard deviation of the members' probabilities.
        payoff: The mean win over the mean loss of the training trades, b.
        rate: The share of wins among the training and the calibration trades.
    """

    p0: float
    p1: float
    score: float
    spread: float
    payoff: float
    rate: float

    @property
    def p(self) -> float:
        """One probability from the pair: p1 / (1 − p0 + p1) (Vovk, Petej and Fedorova 2015)."""
        return self.p1 / (1 - self.p0 + self.p1)

    def edge(self, p: float) -> float:
        """Kelly's fraction for a win probability ``p``: (p·b − (1 − p)) / b.

        Args:
            p: The probability of a win.

        Returns:
            The fraction. It is 0 at the break-even probability 1 / (1 + b).
        """
        return (p * self.payoff - (1 - p)) / self.payoff


@dataclass(frozen=True)
class Trade:
    """One trade of the base rule in one ticker.

    Attributes:
        ticker: The ticker.
        side: 1 for a long trade, −1 for a short one.
        entry: The time of the decision that opened it.
        bar: The time of the last bar known at the entry, as the bar writes it.
        features: The model's inputs, known at the entry (:func:`features`).
        paid: The cost of the entry, as a share of the position.
        forecast: The model's forecast, or None before the first fit.
        exit: The time of the decision that closed it, or None while it is open.
        net: Its return after costs, or NaN while it is open.
    """

    ticker: str
    side: int
    entry: datetime
    bar: str
    features: tuple[float, ...]
    paid: float
    forecast: Forecast | None = None
    exit: datetime | None = None
    net: float = math.nan

    @property
    def win(self) -> int:
        """1 when the trade made money after its costs, else 0."""
        return int(self.net > 0)


Sizing = Callable[[Forecast], float]

# Each sizing gives the share of the base rule's weight to hold, from 0 to 1.
SIZINGS: dict[str, Sizing] = {
    "filter": lambda f: float(f.edge(f.p) > 0),
    "kelly": lambda f: max(0.0, f.edge(f.p0)) / 2,
    "venn-abers": lambda f: max(0.0, f.edge(f.p)) / (1 + PENALTY * (f.p1 - f.p0)),
    "epistemic": lambda f: max(0.0, f.edge(f.p)) / (1 + PENALTY * f.spread),
}


def isotonic_at(sums: np.ndarray, counts: np.ndarray, at: int) -> float:
    """The value at one score of the isotonic fit, by pooling adjacent violators.

    Args:
        sums: The sum of the labels at each distinct score, in rising order of the score.
        counts: The number of labels at each score.
        at: The index of the score whose value is wanted.

    Returns:
        The fitted value, the mean label of the pool that holds the score.

    Examples:
        >>> isotonic_at(np.array([1, 0, 1]), np.array([1, 1, 1]), 1)
        0.5
    """
    pools: list[list[float]] = []  # each pool's sum, count and last index
    for i in range(len(sums)):
        pool = [float(sums[i]), float(counts[i]), i]
        while pools and pools[-1][0] * pool[1] >= pool[0] * pools[-1][1]:
            before = pools.pop()
            pool = [before[0] + pool[0], before[1] + pool[1], i]
        pools.append(pool)
    return next(s / n for s, n, last in pools if last >= at)


def venn_abers(scores: Sequence[float], labels: Sequence[int], score: float) -> tuple[float, float]:
    """The inductive Venn-Abers pair of a new score (Vovk and Petej 2014).

    The new score joins the calibration set once with the label 0 and once with the label 1.
    Each time, an isotonic fit of the labels on the scores gives its probability.

    Args:
        scores: The calibration trades' scores.
        labels: Their outcomes, 0 or 1.
        score: The new trade's score.

    Returns:
        The probabilities (p0, p1), with p0 at most p1.

    Examples:
        >>> venn_abers([0.1, 0.2, 0.8, 0.9], [0, 0, 1, 1], 0.5)
        (0.0, 1.0)
    """
    _, where = np.unique(np.asarray([*scores, score]), return_inverse=True)
    counts = np.bincount(where)
    at = int(where[-1])
    p0, p1 = (isotonic_at(np.bincount(where, weights=[*labels, y]), counts, at) for y in (0, 1))
    return p0, p1


def features(closes: Sequence[float], weight: float) -> tuple[float, ...]:
    """The model's inputs for one trade, from the ticker's closes known at its entry.

    Args:
        closes: The closes, oldest first.
        weight: The base rule's weight in the ticker.

    Returns:
        The return over each of :data:`WINDOWS` over its volatility, the 21-bar volatility,
        its ratio to the 252-bar one, the distance from the 252-bar high over the
        volatility, and the weight's size. All but the last are NaN with under 253 closes,
        with a close at or below 0, or with no volatility.
    """
    missing = (math.nan,) * (len(WINDOWS) + 3)
    px = np.asarray(closes[-(YEAR_BARS + 1) :], dtype=float)
    if len(px) <= YEAR_BARS or bool(np.any(px <= 0)):
        return (*missing, abs(weight))
    moves = np.diff(np.log(px))
    vol, recent = float(np.std(moves)), float(np.std(moves[-21:]))
    if vol == 0:
        return (*missing, abs(weight))
    past = [float(np.log(px[-1] / px[-1 - k])) / (vol * math.sqrt(k)) for k in WINDOWS]
    high = float(np.log(px[-1] / px.max())) / (vol * math.sqrt(YEAR_BARS))
    return (*past, recent, recent / vol, high, abs(weight))


def held_return(bars: Sequence[Bar], since: str, side: int) -> float:
    """A position's return from one bar to the last one, with its dividends.

    Args:
        bars: The ticker's bars known at the exit, on the share basis of that time.
        since: The time of the bar that the position was opened at.
        side: 1 for a long position, −1 for a short one.

    Returns:
        The return before costs.
    """
    start = bisect.bisect_left(bars, since, key=lambda b: b.time)
    priced = [b for b in bars[start:] if CLOSE in b.values]
    first, last = priced[0].values[CLOSE], priced[-1].values[CLOSE]
    paid = sum(b.values.get(DIVIDEND, 0.0) for b in bars[start + 1 :])
    return side * ((last + paid) / first - 1)


def split(closed: Sequence[Trade]) -> tuple[list[Trade], list[Trade]]:
    """The closed trades as a training set and the calibration set that follows it.

    Args:
        closed: The closed trades, in the order of their exits.

    Returns:
        The training trades and the calibration trades. The calibration set is the newest
        :data:`CALIBRATION` of the trades. A training trade whose exit comes after the first
        calibration entry is purged, because its label spans that entry (#31).
    """
    cut = len(closed) - round(CALIBRATION * len(closed))
    calibration = list(closed[cut:])
    start = min(t.entry for t in calibration)
    return [t for t in closed[:cut] if t.exit is not None and t.exit <= start], calibration


class Model:
    """The fitted ensemble, its calibration trades' scores and its payoff ratio."""

    def __init__(self, closed: Sequence[Trade], seed: int) -> None:
        """Fit the ensemble on the training trades, and score the calibration trades.

        Args:
            closed: The closed trades, in the order of their exits.
            seed: The seed of the members' bootstrap samples.

        Raises:
            ValueError: The training trades are not some wins and some losses.
        """
        import lightgbm as lgb  # in the dev group only: the hourly tick never fits a model

        training, calibration = split(closed)
        wins = [t.net for t in training if t.win]
        losses = [-t.net for t in training if t.net < 0]
        if not wins or not losses:
            raise ValueError("the training trades are not some wins and some losses")
        self.payoff = statistics.fmean(wins) / statistics.fmean(losses)
        self.rate = statistics.fmean(t.win for t in [*training, *calibration])
        x, y = np.array([t.features for t in training]), np.array([t.win for t in training])
        rng = np.random.default_rng(seed)
        self.members = []
        for _ in range(MEMBERS):
            rows = rng.integers(0, len(x), len(x))
            data = lgb.Dataset(x[rows], label=y[rows], params={"verbosity": -1})
            self.members.append(lgb.train(dict(MODEL), data, num_boost_round=TREES))
        self.labels = [t.win for t in calibration]
        self.scores = self._raw([t.features for t in calibration]).mean(axis=0).tolist()

    def _raw(self, rows: Sequence[Sequence[float]]) -> np.ndarray:
        """Each member's probability of a win for each row of features.

        Args:
            rows: The rows.

        Returns:
            One row for each member, with one column for each row of features.
        """
        x = np.array(rows)
        return np.array([m.predict(x, num_threads=THREADS) for m in self.members])

    def forecast(self, row: Sequence[float]) -> Forecast:
        """The calibrated forecast for one trade.

        Args:
            row: The trade's features.

        Returns:
            The forecast.
        """
        votes = self._raw([row])[:, 0]
        score = float(votes.mean())
        p0, p1 = venn_abers(self.scores, self.labels, score)
        return Forecast(p0, p1, score, float(votes.std()), self.payoff, self.rate)


class Forecaster:
    """The base rule's trades with a walk-forward forecast for each, at each decision.

    Every sizing reads the same forecasts, so one forecaster serves them all. It keeps each
    decision by its time, and a second run over the same times fits nothing. New times must
    come in order.

    Attributes:
        closed: The closed trades, in the order of their exits.
        open: The open trade of each ticker.
    """

    def __init__(self, base: Targets, *, renew: bool, cost: Cost, seed: int = 0) -> None:
        """Wrap a base rule.

        Args:
            base: The strategy's ``targets`` function.
            renew: Whether each decision closes every trade and opens a new one, as a
                rebalance does. If False, a trade runs until the rule leaves the ticker.
            cost: The spread of a ticker at a time, as a share of its price. It must be known
                at that time.
            seed: The ensemble's seed.
        """
        self.base, self.renew, self.cost, self.seed = base, renew, cost, seed
        self.closed: list[Trade] = []
        self.open: dict[str, Trade] = {}
        self._model: Model | None = None
        self._fitted: datetime | None = None
        self._decisions: dict[datetime, dict[str, tuple[float, Forecast | None]]] = {}

    def decide(self, data: Data, now: datetime) -> dict[str, tuple[float, Forecast | None]]:
        """The base rule's weights at ``now``, each with its open trade's forecast.

        Args:
            data: The bars known at ``now``.
            now: The time of the decision.

        Returns:
            Each held ticker's weight and the forecast made at its trade's entry.

        Raises:
            ValueError: ``now`` is new, and is before a decision already made.
        """
        if now in self._decisions:
            return self._decisions[now]
        if self._decisions and now < next(reversed(self._decisions)):
            raise ValueError(f"the decision at {now} comes after a later one")
        shares = {t: w for t, w in self.base(data, now).items() if w}
        before = set(self.open)
        self._close(data, now, shares)
        self._refit(now)
        for ticker, weight in shares.items():
            if ticker not in self.open:
                self._enter(data, now, ticker, weight, fresh=ticker not in before)
        out = {t: (w, self.open[t].forecast) for t, w in shares.items()}
        self._decisions[now] = out
        return out

    def _close(self, data: Data, now: datetime, shares: Mapping[str, float]) -> None:
        """Close the trades that end at ``now``, and keep each one's return after costs.

        Args:
            data: The bars known at ``now``.
            now: The time of the decision.
            shares: The base rule's new weights.
        """
        for ticker, trade in list(self.open.items()):
            stays = shares.get(ticker, 0.0) * trade.side > 0
            if stays and not self.renew:
                continue
            del self.open[ticker]
            bars = data.series[data.registry.tickers[ticker].price_in(data.series)]
            paid = trade.paid + (0.0 if stays else self.cost(ticker, now) / 2)
            net = held_return(bars, trade.bar, trade.side) - paid
            self.closed.append(replace(trade, exit=now, net=net))

    def _refit(self, now: datetime) -> None:
        """Fit the model again at the first decision of a quarter, once enough trades closed.

        Args:
            now: The time of the decision.
        """
        if len(self.closed) < MIN_CLOSED or not due(self._fitted, REFIT, now):
            return
        self._model, self._fitted = Model(self.closed, self.seed), now

    def _enter(self, data: Data, now: datetime, ticker: str, weight: float, *,
               fresh: bool) -> None:  # fmt: skip
        """Open a trade, with its features and its forecast.

        Args:
            data: The bars known at ``now``.
            now: The time of the decision.
            ticker: The ticker.
            weight: The base rule's weight in it, not 0.
            fresh: Whether the ticker was not held before, so that the entry is a fill.
        """
        bars = [b for b in data.ticker(ticker) if CLOSE in b.values]
        row = features([b.values[CLOSE] for b in bars], weight)
        forecast = self._model.forecast(row) if self._model else None
        paid = self.cost(ticker, now) / 2 if fresh else 0.0
        side = 1 if weight > 0 else -1
        self.open[ticker] = Trade(ticker, side, now, bars[-1].time, row, paid, forecast)

    def sized(self, sizing: Sizing) -> Targets:
        """The base rule with each weight cut by a sizing of its trade's forecast.

        Args:
            sizing: One of :data:`SIZINGS`.

        Returns:
            A ``targets`` function for the harness. It holds the base rule's own weight
            before the first fit.
        """

        def targets(data: Data, now: datetime) -> dict[str, float]:
            """The sized weights at ``now``.

            Args:
                data: The bars known at ``now``.
                now: The time of the decision.

            Returns:
                Each ticker's weight, without those sized to 0.
            """
            made = self.decide(data, now)
            out = {t: w * (sizing(f) if f else 1.0) for t, (w, f) in made.items()}
            return {t: w for t, w in out.items() if w}

        return targets

    @property
    def first(self) -> datetime | None:
        """The time of the first decision after the first fit, or None before it."""
        return next((t for t, made in self._decisions.items()
                     if any(f for _, f in made.values())), None)  # fmt: skip

    def scored(self) -> list[tuple[Trade, Forecast]]:
        """The closed trades that had a forecast, in the order of their entries.

        Returns:
            Each trade and its forecast.
        """
        found: list[tuple[Any, Any]] = [(t, t.forecast) for t in self.closed if t.forecast]
        return sorted(found, key=lambda pair: (pair[0].entry, pair[0].ticker))
