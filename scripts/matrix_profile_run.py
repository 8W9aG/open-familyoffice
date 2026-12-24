"""The runs of the matrix-profile study (#3782): each strategy's novelty gates, saved.

This part reads the local store and runs the harness, so the tests don't reach it. It reads
the stores that the regime study filled (``<strategy>--regime-a`` and ``--regime-d``) and
pulls nothing. Each strategy's runs go to ``<cache>/<strategy>.json``, so a stopped run
starts where it stopped.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, NamedTuple

import matrix_profile_model as mp
import numpy as np
import regime_random as rr
import regime_random_run as rrr
import regime_study as rs
from regime_conditions import Reading, factor_rows, read_at, readings
from regime_study_stats import drawdown, per_year, sharpe

NOW = datetime(2026, 12, 7, tzinfo=UTC)  # the end of the regime study's stores
MARKET = {"M": 0, "V": 1}  # the market's gates, by their place in a factor row's output
OWN = {"O": 0, "S": 1}  # the strategy's own gates, by their column in :func:`own_ranks`


def market_rows(lines: np.ndarray) -> list[tuple[float, float]]:
    """The novelty's rank and the VIX's rank at each factor row.

    The VIX's rank starts with the novelty's, so both gates cover the same time.

    Args:
        lines: The rows: the VIX and the 10-year less the 2-year yield.

    Returns:
        The two ranks of each row, NaN before the first.
    """
    x = np.column_stack([np.log(lines[:, 0]), lines[:, 1]])
    new = mp.past_rank(mp.novelty(x))
    level = mp.past_rank(x[:, 0])
    return list(zip(new, np.where(np.isnan(new), np.nan, level), strict=True))


def own_ranks(returns: np.ndarray) -> np.ndarray:
    """The rank of a strategy's own novelty, and of its volatility, after each period.

    Args:
        returns: Its returns.

    Returns:
        One row per period, NaN before the first rank of the novelty.
    """
    x = mp.own_state(returns)
    new = mp.past_rank(mp.novelty(x))
    level = mp.past_rank(x[:, 0])
    return np.column_stack([new, np.where(np.isnan(new), np.nan, level)])


def market_readings() -> list[Reading]:  # pragma: no cover (reads the store)
    """The factor rows as a rule reads them over time, with :func:`market_rows` as the model.

    Returns:
        The readings of ``regime_conditions.readings``.
    """
    from open_familyoffice.data.markets.fetchers import BACKFILL
    from open_familyoffice.evaluation import conditions
    from open_familyoffice.store import vintages
    from open_familyoffice.store.pullcache import CACHE
    from open_familyoffice.store.store import Store

    store = Store(Path(CACHE) / "shared")
    lines = [store.records(s) for s in conditions.FACTORS]
    released = [vintages.released(ls, BACKFILL.get(s.dataset), False,
                                  s.dataset in vintages.ESTIMATED)
                for ls, s in zip(lines, conditions.FACTORS, strict=True)]  # fmt: skip
    known, rows = factor_rows(lines, released)
    return readings(known, rows, lambda kept: market_rows(np.array(kept)))


def _load(base_id: str, letter: str) -> tuple[Any, rrr.Wrapped, Any]:  # pragma: no cover
    """A variant's market and wrapped targets, from the store that the regime study filled.

    Args:
        base_id: The strategy's id.
        letter: A or D.

    Returns:
        The market, the wrapped variant and the harness's settings.
    """
    from open_familyoffice.evaluation.harness import strategy_market
    from open_familyoffice.storage import bad_prints
    from open_familyoffice.store.pullcache import CACHE
    from open_familyoffice.store.store import Store
    from open_familyoffice.strategies import records

    registry, base, margin, _, settings = rrr._setup(base_id)
    unit = rs._unit(base, letter, rs.variants(base.rule, margin)[letter], margin)
    registry.strategies[unit.id] = unit
    data = records(registry, Store(Path(CACHE) / unit.id), [unit])
    data, _ = bad_prints.cleaned(data, {t: registry.tickers[t].price_in(data)
                                        for t in unit.tickers})  # fmt: skip
    m = strategy_market(registry, data, unit, NOW, settings)
    return m, rrr.Wrapped(registry, unit, data, settings), settings


class Returns(NamedTuple):
    """What a run is kept for. A whole run also holds each period's weights and its trades.

    Hundreds of whole runs would take several GB.
    """

    times: tuple[str, ...]
    returns: tuple[float, ...]
    bills: tuple[float, ...]


class Gated:  # pragma: no cover (harness)
    """A strategy as it is (A), and with any gate on it."""

    def __init__(self, base_id: str) -> None:
        """Load the strategy, and run it as it is.

        Args:
            base_id: The strategy's id.
        """
        self.m, self.w, self.settings = _load(base_id, "A")
        self.starts = list(self.m.times[:-1])
        self.done: dict[tuple[Any, ...], Returns] = {}
        self.free = self.run([None] * len(self.starts))
        self.targets = [self.w.kept.get(t) for t in self.starts]
        # Each decision's targets are kept now. The policy holds the raw records, which take
        # several GB for the S&P 100, and no later run calls it.
        self.w.policy = None

    def run(self, states: Sequence[float | None]) -> Returns:
        """One run of the harness with a gate.

        The run reads the gate only where the strategy decides and has targets. So two gates
        that are closed at the same of those times give the same run, and it is kept. A
        monthly rule has few of them, and most of its shifts share a run with another.

        Args:
            states: The gate's state at each decision time (``mp.closed``).

        Returns:
            The run's returns.
        """
        open_ = dict(zip(self.starts, mp.flags(states), strict=True))
        # The first run, with no gate, fills the wrapper's targets at each decision.
        key = tuple(t for t, targets in self.w.kept.items() if targets and not open_[t])
        if key not in self.done:
            policy = self.w.policy_with(rr.gated, open_)
            run = rrr._simulate(self.m, policy, self.w.unit, self.settings)
            self.done[key] = Returns(run.times, run.returns, run.bills)
        return self.done[key]

    def exposure(self, states: Sequence[float | None]) -> float:
        """The share of the decisions with a holding at which the gate keeps it.

        Args:
            states: The gate's states.

        Returns:
            The share.
        """
        return rr.in_market(self.targets, mp.flags(states))


def _target(base_id: str) -> Returns:  # pragma: no cover (harness)
    """The strategy with its volatility target (D), run as it is.

    Its records are dropped when this returns, before those of A are read.

    Args:
        base_id: The strategy's id.

    Returns:
        The run's returns.
    """
    m, w, settings = _load(base_id, "D")
    run = rrr._simulate(m, w.policy_with(lambda t, _v: dict(t), {}), w.unit, settings)
    return Returns(run.times, run.returns, run.bills)


def _figures(run: Any, times: Sequence[str], bills: Sequence[float]) -> list[float]:
    """A run's Sharpe ratio and largest loss on the scored periods.

    Args:
        run: The run.
        times: The scored periods.
        bills: The bill rate in each.

    Returns:
        The two figures.
    """
    r = rrr._returns(run, times)
    return [sharpe(r, bills, per_year(times)), drawdown(r)]


def places(times: Sequence[float], sets: Sequence[Reading]) -> list[tuple[int, int]]:
    """Where ``regime_conditions.read_at`` reads at each time: the set, and the row in it.

    A shift moves the values and not the rows, so one search serves every shift.

    Args:
        times: The times, in seconds since 1970.
        sets: The readings of :func:`market_readings`.

    Returns:
        One pair per time. The row is -1 when none is visible.
    """
    rows = [(start, seen, list(range(len(ranks)))) for start, seen, ranks in sets]
    starts = [start for start, _, _ in sets]
    found = np.searchsorted(starts, times, side="right") - 1
    return [(int(i), -1 if (row := read_at(rows[i : i + 1], t)) is None else row)
            for i, t in zip(found, times, strict=True)]  # fmt: skip


def states_at(where: Sequence[tuple[int, int]], sets: Sequence[Reading],
              shift: int = 0) -> dict[str, list[float]]:  # fmt: skip
    """The market's ranks at each time, with the factor rows moved by a shift.

    Args:
        where: The places of :func:`places`.
        sets: The readings of :func:`market_readings`.
        shift: The rows to move the ranks by, as :func:`regime_random.shifted` does.

    Returns:
        The ranks for M and V, NaN where there is none.
    """
    none = (np.nan, np.nan)
    moved = [rr.shifted([None if np.isnan(r[0]) else r for r in ranks], shift)
             for _, _, ranks in sets]  # fmt: skip
    read = [none if row < 0 else moved[i][row] or none for i, row in where]
    return {k: [float(r[i]) for r in read] for k, i in MARKET.items()}


def run_one(base_id: str, sets: Sequence[Reading], shifts: Sequence[int],
            draws: int) -> dict[str, Any]:  # pragma: no cover (harness)  # fmt: skip
    """One strategy's gates, their matched random shifts and the shifts common to all.

    Args:
        base_id: The strategy's id.
        sets: The readings of :func:`market_readings`.
        shifts: The shifts of the factor rows, the same for each strategy.
        draws: The matched random shifts for each gate.

    Returns:
        What ``matrix_profile_study.strategy_row`` reads.
    """
    d = _target(base_id)
    g = Gated(base_id)
    where = places([t.timestamp() for t in g.starts], sets)
    ranks = states_at(where, sets)
    own = own_ranks(np.array(g.free.returns))
    for k, i in OWN.items():  # at the start of a period, the last return is the one before
        ranks[k] = [np.nan, *own[:-1, i].tolist()]
    ranked = ~np.isnan(np.array(list(ranks.values()))).any(axis=0)  # each gate has a rank
    ends, theirs = list(g.free.times), set(d.times)
    first = int(np.argmax(ranked)) if ranked.any() else len(ends)
    keep = [i for i in range(first, len(ends)) if ends[i] in theirs]
    times = [ends[i] for i in keep]
    if len(times) < mp.FIRST:
        return {"error": f"{len(times)} periods to score"}
    bills = rr.at_times(list(g.free.bills), ends, times)
    out: dict[str, Any] = {"times": times, "bills": bills, "gates": {}}
    out["returns"] = {"A": rrr._returns(g.free, times), "D": rrr._returns(d, times)}
    out["ranks"] = {k: [v[i] for i in keep] for k, v in ranks.items()}
    least = round(per_year([t.isoformat() for t in g.starts]))
    for k, v in ranks.items():
        states = [mp.closed(r) for r in v]
        out["returns"][k] = rrr._returns(g.run(states), times)
        moved = [rr.shifted(states, s) for s in rr.matched(states, g.exposure, least, draws)]
        out["gates"][k] = {"exposure": g.exposure(states),
                           "random": [_figures(g.run(s), times, bills) for s in moved]}  # fmt: skip
    common: dict[str, list[list[float]]] = {k: [] for k in MARKET}
    for s in shifts:
        for k, v in states_at(where, sets, s).items():
            common[k].append(_figures(g.run([mp.closed(r) for r in v]), times, bills))
    out["common"] = common
    return out


def run_all(cache: Path, ids: Sequence[str], shard: int, shards: int,
            draws: int = rr.DRAWS) -> None:  # pragma: no cover (harness)  # fmt: skip
    """Run each strategy's gates, skipping those already saved.

    Args:
        cache: The folder for the saved runs.
        ids: The strategies.
        shard: Which share of the strategies this process runs, from 0.
        shards: How many processes share them.
        draws: The random shifts for each gate.
    """
    from labinacan.progress import Progress

    cache.mkdir(parents=True, exist_ok=True)
    sets = market_readings()
    rows = sum(not np.isnan(r[0]) for r in sets[-1][2])
    rng = np.random.default_rng(mp.SEED)
    shifts = rng.integers(mp.FIRST, rows - mp.FIRST, size=draws).tolist()
    jobs = list(ids)[shard::shards]
    progress = Progress(f"matrix profile gates, shard {shard + 1} of {shards}", len(jobs))
    for base in jobs:
        path = cache / f"{base}.json"
        if not path.exists():
            try:
                saved: Mapping[str, Any] = run_one(base, sets, shifts, draws)
            except (SystemExit, ValueError) as error:  # a strategy with no run is reported
                saved = {"error": str(error)}
            path.write_text(json.dumps(saved))
        progress.step()
