"""Rebuild the market of a cached run from the local store, with no simulation (#4282).

A null that shifts the weights reads each ticker's returns, and a cached run holds none.
:func:`ticker_excess` reads them from the unit's own local store, or else from the shared one.
It then proves that they are what the run earned. In each period, the return over the bills is
the sum of weight times ticker return, less the costs and the financing. So a store whose data was
revised since the run gives no wrong null. It gives a reason instead.
"""

from __future__ import annotations

import functools
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from itertools import pairwise
from pathlib import Path
from typing import Any

from open_familyoffice.costs import cash
from open_familyoffice.evaluation import exposure_null
from open_familyoffice.portfolios import portfolio_market
from open_familyoffice.store.pullcache import CACHE, SHARED
from open_familyoffice.store.store import Store
from open_familyoffice.strategies import records
from open_familyoffice.units import Holding, Portfolio

# The largest gap in one period between the run's return and the market's. A dividend that is
# not yet paid earns no bills in a run (#432), which this module leaves out, and that gap is
# smaller. A revised price gives a larger one.
CLOSE_RETURN = 1e-5


@functools.cache
def registry() -> Any:  # pragma: no cover (the registry)
    """The registry, read once in each process.

    Returns:
        The registry (``units.Registry``).
    """
    from open_familyoffice import units

    return units.load()


def _gap(run: Any, m: Any, found: Mapping[str, Sequence[float]], venue: Any) -> float:
    """The largest gap in a period between a run's return and what its weights earned.

    Args:
        run: The run (``runs.Run``).
        m: The rebuilt market, on the run's times.
        found: Each held ticker's excess returns over the bills.
        venue: The cost model of the run.

    Returns:
        The gap, as a share of capital. A period after a ruin doesn't count, because a loss
        there stops at all the capital.
    """
    unfunded = m.carry.keys() | m.multipliers.keys()  # they post no capital (harness.simulate)
    bills = run.bills or (0.0,) * len(run.returns)
    drags = run.drags or (0.0,) * len(run.returns)
    worst = 0.0
    for i, (start, end) in enumerate(pairwise(m.times)):
        if run.times[i] == run.ruined:
            break
        held = run.held[i]
        funded = {t: w for t, w in held.items() if t not in unfunded}
        fee = cash.financing(funded, cash.days(start, end), venue)
        earned = sum(w * found[t][i] for t, w in held.items() if w) - drags[i] - fee
        worst = max(worst, abs(run.returns[i] - bills[i] - earned))
    return worst


def ticker_excess(kind: str, unit: str, run: Any, at: datetime, settings: Any,
                  reg: Any = None, root: Path = CACHE) -> dict[str, list[float]] | str:  # fmt: skip
    """Each held ticker's excess returns over the bills in a cached run, from the local store.

    Args:
        kind: "strategies" or "portfolios".
        unit: The unit's id.
        run: The unit's cached run (``runs.Run``).
        at: The run's as-of time. Only what was known by then is used.
        settings: The run's settings (``harness.Settings``).
        reg: The registry, or None for the repository's own.
        root: The folder of the local stores, such as ``pullcache.CACHE``.

    Returns:
        The returns, by ticker, or why they aren't shown to be the run's.
    """
    reg = reg or registry()
    ids = [unit] if kind == "strategies" else [h.strategy for h in reg.portfolios[unit].holdings]
    # The market reads prices and rates only. A rule's news archive would take gigabytes.
    lean = [replace(reg.strategies[s], datasets=(), reads=(), rule=None) for s in ids]
    reg = replace(reg, strategies={s.id: s for s in lean})
    folio = Portfolio(unit, unit, "", "prelive", tuple(Holding(s, None) for s in ids))
    why = "no local store"
    for name in (unit, SHARED):
        if not (root / name).is_dir():
            continue
        try:
            read = records(reg, Store(root / name), lean)
            m = portfolio_market(reg, read, folio, at, settings)[0]
        except (LookupError, ValueError) as error:  # a series that the store lacks
            why = f"the local store gives no market: {type(error).__name__}: {error}"
            continue
        ends = [datetime.fromisoformat(t) for t in run.times]
        starts = [t for t in m.times if t < ends[0]]
        if not starts:
            why = "the local store starts after the run"
            continue
        times = [starts[-1], *ends]
        m = replace(m, times=times)
        found = exposure_null.ticker_excess(m, run.held, run.bills)
        if missing := {t for h in run.held for t, w in h.items() if w} - found.keys():
            why = f"the local store has no {', '.join(sorted(missing))}"
        elif (gap := _gap(run, m, found, settings.venue)) > CLOSE_RETURN:
            why = f"the local store's prices don't give the run's returns: a gap of {gap:.1e}"
        else:
            return found
    return why
