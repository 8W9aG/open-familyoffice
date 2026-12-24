"""Pool the eight sources' own runs again under other rules of size (#3755).

The paper on ``eight-sources-past-risk`` asks what the hindsight in its parent's sizes was
worth. This module replays the eight members once. Then it runs the harness's own shared pool
on those runs, with a size for each member and period. There are four rules of size:

- ``hindsight``: the parent's size, from the member's whole record.
- ``warm-up only``: the parent's size, but 0 until the member has a size from its past.
- ``sizes only``: the size from the past, but the parent's size until there is one.
- ``past``: the size from the past, and 0 until there is one. This is the portfolio.

The two in the middle read the future. They split the gap, and are not portfolios.
"""

from __future__ import annotations

import pickle
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any
from unittest.mock import patch

import numpy as np

from open_familyoffice import units
from open_familyoffice.betting import betting_portfolios as bp
from open_familyoffice.costs import cash
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.evaluation.harness import Settings
from open_familyoffice.mixed_portfolios import evaluate_mixed
from open_familyoffice.pooling import pool_run
from open_familyoffice.pooling.sleeve_pool import charges, pooled, spans
from open_familyoffice.store.store import Store

UNIT, PARENT = "eight-sources-past-risk", "eight-sources-equal-risk"
HINDSIGHT, WARM_ONLY, SIZES_ONLY, PAST = "hindsight", "warm-up only", "sizes only", "past"
RULES = (HINDSIGHT, WARM_ONLY, SIZES_ONLY, PAST)

Sizes = dict[str, list[float]]  # each member's size in each of its own periods


def replay(store: Path, at: datetime, cache: Path) -> dict[str, Any]:
    """Each member's run alone, as the portfolio's evaluation makes it.

    Args:
        store: The local store, with the series of every member.
        at: The time of the portfolio's record.
        cache: The file that keeps the runs. When it exists, no member runs again.

    Returns:
        The members' runs by id, and the stored lines of the bill rate.
    """
    if cache.is_file():
        return pickle.loads(cache.read_bytes())  # noqa: S301, this script wrote the file
    kept: dict[str, Any] = {}
    real = bp.evaluate

    def keep(portfolio: Any, replays: Mapping[str, Any], *args: Any, **kwargs: Any) -> Any:
        """Keep the members' runs on their way to the evaluation.

        Args:
            portfolio: The portfolio.
            replays: Each member's run.
            args: The other positional arguments of ``betting_portfolios.evaluate``.
            kwargs: Its keyword arguments.

        Returns:
            The evaluation.
        """
        kept.update(replays=dict(replays), bills=list(kwargs["bill_records"]))
        return real(portfolio, replays, *args, **kwargs)

    reg = units.load()
    with patch.object(bp, "evaluate", keep):
        evaluate_mixed(reg, reg.portfolios[UNIT], Store(store), at,
                       Settings(VENUES["ibkr-us-stocks"], "uk", seed=0))  # fmt: skip
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_bytes(pickle.dumps(kept))
    return kept


@dataclass(frozen=True)
class PoolPath:
    """One rule's pool, on the portfolio's calendar.

    Attributes:
        returns: The pool's net return in each period.
        parts: What each member adds to it, by id: its weight times its excess return, less
            the cost of its changes of size.
        scaled: The share of periods in which the pool cut a request.
        resize_cost: The cost of the changes of size, summed, as a share of the pool.
    """

    returns: np.ndarray
    parts: dict[str, np.ndarray]
    scaled: float
    resize_cost: float


class Book:
    """The members' runs on one calendar, ready to pool under any sizes.

    Attributes:
        times: The end of each period of the calendar.
        bills: The bill return of each period.
        alone: Each member's net return alone, by id, on the calendar.
        ends: The end of each of each member's own periods.
    """

    def __init__(self, kept: Mapping[str, Any]) -> None:
        """Align the members' runs.

        Args:
            kept: What :func:`replay` returned.
        """
        self._runs = kept["replays"]
        folios = units.load().portfolios
        self._specs = {unit: folios[unit].pool for unit in (UNIT, PARENT)}
        self.ends = {s: list(r.times) for s, r in self._runs.items()}
        self.times = sorted({t for own in self.ends.values() for t in own})
        stamps = [datetime.fromisoformat(t) for t in self.times]
        known = cash.bill_returns(kept["bills"], stamps)
        self.bills = [known.get(t, 0.0) for t in stamps]
        rows = {s: bp.aligned(r, self.times, self.bills) for s, r in self._runs.items()}
        self.alone = {s: np.array(row[0]) for s, row in rows.items()}
        self._excess = {s: row[1] for s, row in rows.items()}
        self._exposures = {s: r.exposures for s, r in self._runs.items()}
        self._covers = {s: spans(own, self.times) for s, own in self.ends.items()}
        self._charge = charges(self._runs, self.times)

    def sizes(self) -> dict[str, Sizes]:
        """Each member's sizes under each of :data:`RULES`.

        Returns:
            The sizes by rule, then by member.
        """
        own = {
            unit: {s: list(pool_run.own_sizes(spec, s, self.ends[s], self._covers[s],
                                              self._exposures[s], self._excess[s]))
                   for s in self._runs}
            for unit, spec in self._specs.items()
        }  # fmt: skip
        out: dict[str, Sizes] = {rule: {} for rule in RULES}
        for s in self._runs:
            past, fixed = own[UNIT][s], own[PARENT][s]
            pairs = list(zip(past, fixed, strict=True))
            out[HINDSIGHT][s], out[PAST][s] = fixed, past
            out[WARM_ONLY][s] = [f if p > 0 else 0.0 for p, f in pairs]
            out[SIZES_ONLY][s] = [p if p > 0 else f for p, f in pairs]
        return out

    def pool(self, sizes: Sizes) -> PoolPath:
        """Run the harness's shared pool on the members' runs, with a budget of 1.

        Args:
            sizes: Each member's size in each of its own periods.

        Returns:
            The pool's path.
        """
        spec = self._specs[PARENT]  # its budget; the sizes are the ones given

        def given(_spec: Any, sid: str, *_: Sequence[Any]) -> list[float]:
            """The sizes given, in place of the block's.

            Args:
                _spec: The block.
                sid: The member's id.
                _: The member's periods, which the given sizes don't read.

            Returns:
                The member's size in each of its own periods.
            """
            return sizes[sid]

        with patch.object(pool_run, "own_sizes", given):
            run = pool_run.applied(spec, self.ends, self._covers, self._exposures, self._excess,
                                   self._charge)  # fmt: skip
            free = pool_run.applied(spec, self.ends, self._covers, self._exposures,
                                    self._excess, None)  # fmt: skip
        out = pooled(self.times, self.ends, run.exposures, run.excess, self.bills, None,
                     run.charge, spec.budget)  # fmt: skip
        share = {s: np.array(out.path[s]) for s in sizes}
        cost = sum(float((share[s] * (np.array(free.excess[s]) - np.array(run.excess[s]))).sum())
                   for s in sizes)  # fmt: skip
        parts = {s: share[s] * np.array(run.excess[s]) for s in sizes}
        return PoolPath(np.array(out.returns), parts, float(np.mean(out.scaled)), cost)
