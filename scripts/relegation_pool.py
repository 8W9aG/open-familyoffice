"""Pool the four members of the commodity, trend and relegation pool in any mix (#3766).

The paper on ``futures-monthly-commodity-trend-relegation-pool`` asks why the pool earns less
than its thesis expected. This module replays the members once. Then it runs the harness's own
shared pool on any of them, with the portfolio's own sizes.

It also replays the two futures baskets without the contracts that both hold.
"""

from __future__ import annotations

import pickle
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

from open_familyoffice import units
from open_familyoffice.betting import betting_portfolios as bp
from open_familyoffice.costs import cash
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.evaluation.harness import Settings
from open_familyoffice.mixed_portfolios import part, price_runs
from open_familyoffice.pooling import pool_run
from open_familyoffice.pooling.sleeve_pool import charges, pooled, spans
from open_familyoffice.store.store import Store

UNIT = "futures-monthly-commodity-trend-relegation-pool"
INDEX = "commodity-futures-equal-weight-index"
TREND = "time-series-momentum-futures-slots"
PLATINUM = "platinum-cheap-against-gold"
BETS = "football-relegation-sensitive-games"
MEMBERS = (INDEX, TREND, PLATINUM, BETS)
SHARED = ("GC", "HG", "ZC")  # the contracts that the index and the trend sleeve both hold


def kept(path: Path, make: Callable[[], Any]) -> Any:
    """A result from its file, or made and then written to it.

    Args:
        path: The file.
        make: Makes the result when there is no file.

    Returns:
        The result.
    """
    if path.is_file():
        return pickle.loads(path.read_bytes())  # noqa: S301, this script wrote the file
    made = make()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(made))
    return made


def replay(store: Path, at: datetime, drop: Sequence[str] = ()) -> dict[str, Any]:
    """Each member's run alone, as the portfolio's evaluation makes it.

    Args:
        store: The local store, with the series of every member and the match tables.
        at: The time of the portfolio's record.
        drop: Contracts to take out of the index and the trend sleeve.

    Returns:
        The members' runs by id, in the portfolio's order.
    """
    reg = units.load()
    changed = {
        s: replace(reg.strategies[s],
                   tickers=tuple(t for t in reg.strategies[s].tickers if t not in drop))
        for s in (INDEX, TREND)
    }  # fmt: skip
    reg = replace(reg, strategies={**reg.strategies, **changed})
    data, folio = Store(store), reg.portfolios[UNIT]
    settings = Settings(VENUES["ibkr-us-stocks"], "uk", seed=0)
    runs = price_runs(reg, part(reg, folio, bp.PRICES), data, at, settings)
    runs |= bp.bet_runs(reg, part(reg, folio, bp.BETS), data, at, data.records(cash.RISK_FREE))
    return {s: runs[s] for s in MEMBERS}


@dataclass(frozen=True)
class PoolPath:
    """One pool, on the members' calendar.

    Attributes:
        returns: The pool's net return in each period.
        parts: What each member adds to it, by id: its sized excess return, less the cost of
            its changes of size.
        sizes: Each member's size at each time, by id.
        scaled: The share of periods in which the pool cut a request.
        resize_cost: The cost of the changes of size, summed, as a share of the pool.
    """

    returns: np.ndarray
    parts: dict[str, np.ndarray]
    sizes: dict[str, np.ndarray]
    scaled: float
    resize_cost: float


class Book:
    """The members' runs on one calendar, ready to pool in any mix.

    Attributes:
        times: The end of each period of the calendar.
        bills: The bill return of each period.
        alone: Each member's excess return alone, by id, on the calendar, before any size.
    """

    def __init__(self, runs: Mapping[str, Any], bill_records: Sequence[dict[str, Any]]) -> None:
        """Align the members' runs.

        Args:
            runs: What :func:`replay` returned.
            bill_records: The stored lines of the bill rate.
        """
        self._spec = units.load().portfolios[UNIT].pool
        self._ends = {s: list(r.times) for s, r in runs.items()}
        self.times = sorted({t for own in self._ends.values() for t in own})
        stamps = [datetime.fromisoformat(t) for t in self.times]
        known = cash.bill_returns(bill_records, stamps)
        self.bills = np.array([known.get(t, 0.0) for t in stamps])
        self._excess = {s: bp.aligned(r, self.times, list(self.bills))[1] for s, r in runs.items()}
        self.alone = {s: np.array(x) for s, x in self._excess.items()}
        self._exposures = {s: r.exposures for s, r in runs.items()}
        self._covers = {s: spans(own, self.times) for s, own in self._ends.items()}
        self._charge = charges(runs, self.times)

    def pool(self, members: Sequence[str] = MEMBERS) -> PoolPath:
        """Run the harness's shared pool on some of the members, each at its own size.

        Args:
            members: The members to hold. The others' capital stays in bills.

        Returns:
            The pool's path, on the calendar of all four members.
        """
        spec = replace(self._spec, risks={s: self._spec.risks[s] for s in members})
        ends, covers, held, excess = (
            {s: d[s] for s in members}
            for d in (self._ends, self._covers, self._exposures, self._excess)
        )
        run = pool_run.applied(spec, ends, covers, held, excess, self._charge)
        free = pool_run.applied(spec, ends, covers, held, excess, None)
        out = pooled(self.times, ends, run.exposures, run.excess, list(self.bills), None,
                     run.charge, spec.budget)  # fmt: skip
        share = {s: np.array(out.path[s]) for s in members}
        cost = sum(float((share[s] * (np.array(free.excess[s]) - np.array(run.excess[s]))).sum())
                   for s in members)  # fmt: skip
        parts = {s: share[s] * np.array(run.excess[s]) for s in members}
        sizes = {s: np.array(run.factors[s]) for s in members}
        return PoolPath(np.array(out.returns), parts, sizes, float(np.mean(out.scaled)), cost)
