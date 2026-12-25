"""The climb: the pool score over every strategy, whatever its verdict label (#598).

The maintainer decided on 2026-11-28 that the project climbs a score, and publishes every
strategy, the failures included. The verdict's labels stay, and are shown, but no strategy
is left out of the climb for its label (``docs/soundness.md`` §6, S7).

- :func:`alone_runs` runs each strategy alone on one market of all their tickers, as
  ``portfolios.evaluate_portfolio`` does. :func:`members` turns the runs into the climb's
  members. :func:`members_of` takes them from a 1/N portfolio's simulate phase instead. That
  phase has run each strategy alone on the same market, so nothing runs again (#3199).
- :func:`run` climbs: the greedy selection of the pool score (``pool_score.select``) over
  every strategy. It returns a :class:`Climb`, with each candidate scored at each step.
- :class:`Climbs` keeps each climb in the store, ``climbs/<pool>.jsonl``, for the site.

Every candidate at every step is also a trial of the pool (``pool_score.record``). So the
whole climb deflates the pool's own evaluation.
"""

from __future__ import annotations

import contextlib
import math
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from open_familyoffice import backtests, portfolios
from open_familyoffice.evaluation import betas, crash, pool_score
from open_familyoffice.evaluation.harness import Records, Run, Settings, simulate, strategy_policy
from open_familyoffice.phases import judged
from open_familyoffice.phases.simulated import Simulated
from open_familyoffice.store.store import Store
from open_familyoffice.strategies import Targets
from open_familyoffice.units import Holding, Portfolio, Registry

CLIMBS = "climbs"  # the store's folder of each pool's climbs
UNEVALUATED = "unevaluated"  # the label of a strategy with no evaluation yet


@dataclass(frozen=True)
class Entry:
    """One candidate, scored at one step of a climb.

    Attributes:
        step: The step, from 0.
        strategy: The candidate's id.
        label: Its latest verdict label, or :data:`UNEVALUATED`.
        score: Its pool score at the step.
        se: The score's bootstrap error, or None.
        low: The score's 5% bootstrap quantile, or None.
        chosen: Whether it joined the pool at the step.
    """

    step: int
    strategy: str
    label: str
    score: float
    se: float | None
    low: float | None
    chosen: bool


@dataclass(frozen=True)
class Climb:
    """One climb of a pool.

    Attributes:
        pool: The pool's name.
        at: When it ran, as an ISO 8601 time.
        risk: The risk target, per period.
        cap: The cap on capital use.
        start: The pool's members at the start.
        entries: Every candidate at every step, in order.
    """

    pool: str
    at: str
    risk: float
    cap: float
    start: tuple[str, ...]
    entries: tuple[Entry, ...]

    @property
    def members(self) -> list[str]:
        """The pool at the end: its start, then each strategy chosen, in order.

        Returns:
            The members' ids.
        """
        return [*self.start, *(e.strategy for e in self.entries if e.chosen)]

    def to_dict(self) -> dict[str, Any]:
        """The climb as a JSON object.

        Returns:
            The object.
        """
        return asdict(self)  # JSON writes its tuples as lists

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Climb:
        """A climb from its JSON object (:meth:`to_dict`).

        Args:
            data: The object.

        Returns:
            The climb.
        """
        entries = tuple(Entry(**e) for e in data["entries"])
        return cls(data["pool"], data["at"], data["risk"], data["cap"], tuple(data["start"]),
                   entries)  # fmt: skip


def labels(store: Store, strategies: Sequence[str], registry: Registry,
           folder: Path = backtests.BACKTESTS) -> dict[str, str]:  # fmt: skip
    """Each strategy's verdict label, from the record that counts, or :data:`UNEVALUATED`.

    ``phases.judged.choose`` picks the record, as it does for the site (#3942).

    Args:
        store: The store with the evaluations.
        strategies: The strategies' ids.
        registry: The registry.
        folder: The folder of the recorded backtests. A machine with no such folder, as on
            Modal, uses the evaluations.

    Returns:
        Each label, by the strategy's id.
    """
    out = {}
    for s in strategies:
        found, unit = store.evaluations("strategies", s), registry.strategies[s]
        kept = backtests.load(unit, folder)
        record = judged.choose(found[-1] if found else None, kept, registry, unit).record
        repo = str(kept.record["verdict"]) if kept is not None else UNEVALUATED
        out[s] = record.verdict if record is not None else repo
    return out


def entries(steps: Sequence[pool_score.Step], label: Mapping[str, str]) -> tuple[Entry, ...]:
    """Every candidate at every step of a selection, with its label.

    Args:
        steps: The selection's steps.
        label: Each strategy's label. One with none is :data:`UNEVALUATED`.

    Returns:
        The entries, step by step, each step's candidates by id.
    """
    return tuple(
        Entry(k, s, label.get(s, UNEVALUATED), e.value, e.se, step.low[s], s == step.chosen)
        for k, step in enumerate(steps)
        for s, e in sorted(step.scores.items())
    )


def one_over_n(strategies: Sequence[str]) -> Portfolio:
    """The 1/N portfolio of the strategies, whose market the climb runs each strategy on.

    Args:
        strategies: The strategies' ids.

    Returns:
        A portfolio that holds each strategy with an equal weight, in the order given.
    """
    return Portfolio("equal-1-over-n", "Equal weight (1/N) baseline",
                     "1/N benchmark over the held #425 strategies.", "prelive",
                     tuple(Holding(s, None) for s in strategies), weighting="equal")  # fmt: skip


def alone_runs(registry: Registry, records: Records, strategies: Sequence[str],
               targets_of: Mapping[str, Targets], at: datetime,
               settings: Settings) -> dict[str, Run]:  # fmt: skip
    """Each strategy's run alone, on one market of all their tickers and the same times.

    The market is the 1/N portfolio's market (``portfolios.portfolio_market``). So each run
    is the run that the portfolio's simulate phase makes for the strategy (:func:`members_of`).
    Bad prints are dropped and futures pay their rolls, as in a strategy's own run.

    Args:
        registry: The registry.
        records: Each series' stored lines.
        strategies: The strategies' ids.
        targets_of: Each strategy's ``targets`` function, by its id.
        at: When the climb is made. Only what was known by then is used.
        settings: The venue, the tax regime, the capital and the feed.

    Returns:
        Each run, by the strategy's id.
    """
    m, records, _ = portfolios.portfolio_market(registry, records, one_over_n(strategies), at,
                                                settings)  # fmt: skip
    units = [registry.strategies[s] for s in strategies]
    return {u.id: simulate(m, strategy_policy(registry, u, records, targets_of[u.id],
                                              settings.feed), settings.venue, settings.capital,
                           u.horizon, max_gross=u.leverage)
            for u in units}  # fmt: skip


def members(runs: Mapping[str, Run]) -> dict[str, pool_score.Member]:
    """The climb's members from each strategy's run alone (:func:`alone_runs`).

    Args:
        runs: Each run, by the strategy's id.

    Returns:
        Each member (``pool_score.member``), by the strategy's id.
    """
    return {s: pool_score.member(r) for s, r in runs.items()}


def members_of(sim: Simulated) -> dict[str, pool_score.Member]:
    """The climb's members from a portfolio's simulate phase, with no run again (#3199).

    The phase ran each holding alone on the portfolio's market. Take the 1/N portfolio of
    the climb's strategies (:func:`one_over_n`), at the climb's time and settings. Then these
    are the members that :func:`members` makes from :func:`alone_runs`. Each run on one market
    earns the market's bill rate, so the portfolio's own bills are each holding's.

    Args:
        sim: The portfolio's bundle (``portfolios.simulated_portfolio``).

    Returns:
        Each member: its returns over the bills and its gross exposure, by the strategy's id.
    """
    bills = sim.run.bills or (0.0,) * len(sim.run.returns)
    return {s: pool_score.Member(tuple(r - b for r, b in zip(returns, bills, strict=True)),
                                 tuple(sim.exposure[s]))
            for s, returns in sim.members.items()}  # fmt: skip


def factor_returns(records: Records, at: datetime, times: Sequence[str]) -> list[float | None]:
    """The market factor's excess return on the members' periods, for the down beta (#609).

    A run keeps only each period's end. So a period starts at the end before it, and the
    first period, whose start isn't kept, has no factor return.

    Args:
        records: Each series' stored lines, the factor's among them.
        at: When the climb is made.
        times: The end of each period of the members, as ISO 8601 times.

    Returns:
        One return per period, or None where the factor isn't known.
    """
    ends = [datetime.fromisoformat(t) for t in times]
    return [None, *betas.market_returns(records, at, ends)] if ends else []


def tie_breaks(members: Mapping[str, pool_score.Member],
               factor: Sequence[float | None]) -> pool_score.Ties:  # fmt: skip
    """The climb's tie-breaks: crash correlation with the pool at the step, then down beta.

    They are #594's and #593's measures, passed step by step (#609).

    The pool's return is the mean of its members' returns over the bill rate, each period. The
    weights that the score solves for change with the candidate, so they give no one pool to
    compare candidates against. A value that can't be found ranks last (:data:`math.inf`). An
    empty pool, too few crash periods, or too few factor days on one side of 0 give none.

    Args:
        members: Every strategy's series (``pool_score.member``).
        factor: The market factor's excess return on the same periods (:func:`factor_returns`).

    Returns:
        The function that ``pool_score.select`` takes as ``ties``.
    """

    def ties(pool: Sequence[str], candidate: str) -> tuple[float, float]:
        """A candidate's crash correlation with the pool, then its down beta.

        Args:
            pool: The pool's members at the step.
            candidate: The candidate's id.

        Returns:
            The two values, each :data:`math.inf` when it can't be found.
        """
        mine = members[candidate].returns
        crashed = math.inf
        if pool:
            pooled = [statistics.fmean(members[s].returns[i] for s in pool)
                      for i in range(len(mine))]  # fmt: skip
            with contextlib.suppress(ValueError):  # statistics.StatisticsError is one
                crashed = crash.crash_correlation(mine, pooled)
        # The factor may be empty, so the lengths may differ. strict=None is the same.
        both = zip(mine, factor, strict=False)  # pragma: no mutate, equivalent: see above
        pairs = [(r, m) for r, m in both if m is not None]
        ms = [m for _, m in pairs]
        down = math.inf
        if sum(m < 0 for m in ms) >= 2 and sum(m > 0 for m in ms) >= 2:
            # Newey–West lags change only the error, not the beta, so none are asked for.
            down = betas.split([r for r, _ in pairs], ms, 0)[0].value
        return crashed, down

    return ties


def run(members: Mapping[str, pool_score.Member], pool: str, at: datetime, risk: float,
        cap: float, label: Mapping[str, str], start: Sequence[str] = (), *, reps: int = 1000,
        seed: int = 0,
        factor: Sequence[float | None] = ()) -> tuple[Climb, list[pool_score.Step]]:  # fmt: skip
    """Climb the pool score over every strategy's run, whatever its label.

    Args:
        members: Each strategy's member, on the same periods (:func:`members` or
            :func:`members_of`).
        pool: The pool's name.
        at: When the climb is made.
        risk: The risk target, per period.
        cap: The cap on capital use.
        label: Each strategy's verdict label (:func:`labels`).
        start: The pool's members at the start.
        reps: The bootstrap's draws.
        seed: The random seed.
        factor: The market factor's excess return on the members' periods
            (:func:`factor_returns`), for the down beta that breaks a tie. None of it leaves
            ties to the crash correlation.

    Returns:
        The climb, and the selection's steps for the ledger (``pool_score.record``).
    """
    steps = pool_score.select(members, start, risk, cap, reps=reps, seed=seed,
                              ties=tie_breaks(members, factor))  # fmt: skip
    climb = Climb(pool, at.isoformat(), risk, cap, tuple(start), entries(steps, label))
    return climb, steps


class Climbs(Store):
    """Each pool's climbs, kept in the store's root beside the evaluations."""

    def save(self, climb: Climb) -> None:
        """Keep one climb, after the pool's earlier ones.

        Args:
            climb: The climb.
        """
        self._append(Path(CLIMBS) / f"{climb.pool}.jsonl", climb.to_dict())

    def climbs(self, pool: str) -> list[Climb]:
        """Every climb of a pool, oldest first.

        Args:
            pool: The pool's name.

        Returns:
            The climbs. A pool that was never climbed has none.
        """
        return [Climb.from_dict(line) for line in self._lines(Path(CLIMBS) / f"{pool}.jsonl")]

    def scores(self) -> dict[str, float]:
        """Each strategy's score in the latest climb of each pool, at its last step.

        A strategy in more than one pool takes the latest climb's score.

        Returns:
            Each score, by the strategy's id.
        """
        folder = self.root / CLIMBS
        found = [self.climbs(p.stem) for p in sorted(folder.glob("*.jsonl"))]
        latest = [climbs[-1] for climbs in found if climbs]
        out: dict[str, tuple[str, float]] = {}
        for climb in latest:
            for e in climb.entries:
                if e.strategy not in out or climb.at >= out[e.strategy][0]:
                    out[e.strategy] = (climb.at, e.score)
        return {s: score for s, (_, score) in out.items()}
