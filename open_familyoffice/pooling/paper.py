"""Paper trading of a climbed pool in the hourly tick (#3485).

A portfolio with a ``pool`` block can hold prices, bets and contracts at once. No one order
book holds all three, so the pool places no orders of its own. Each member paper trades alone,
and the pool's record combines the members' records by the pool's rule:

- **Start.** The first tick of a live pool writes a line with no periods. Its time is the
  pool's start, and the record never goes back before it.
- **Combine.** Each later tick reads each member's own paper periods. It runs them through
  :func:`sleeve_pool.weighed`, the evaluation's own rule, with the same sizes, gates, budget
  and costs. So the paper record and the backtest differ only by what the members did.
- **Record.** The line holds the pool's new periods, each as ``[end, return, bill, capital in
  use]``. The tick writes a period once, after the record of every member covers it. So a
  member that acts once a month makes the pool's record a month late, but never wrong.

A member that holds a position at the pool's start joins with it, and pays no cost to enter.

No real money moves.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from itertools import pairwise
from typing import Any, cast

from open_familyoffice.betting import betting, event_replay
from open_familyoffice.betting.betting_portfolios import aligned
from open_familyoffice.costs import cash
from open_familyoffice.costs.costs import CostModel
from open_familyoffice.evaluation.harness import CAPITAL, simulate
from open_familyoffice.pooling.pool_run import labelled
from open_familyoffice.pooling.pool_spec import PoolSpec
from open_familyoffice.pooling.sleeve_pool import charges, weighed
from open_familyoffice.price_sleeves import PriceSleeve
from open_familyoffice.site import tearsheet
from open_familyoffice.store.store import Store
from open_familyoffice.units import ACTIVE, Portfolio, Registry, Source, Strategy

KIND = "portfolios"  # the ledger kind of a pool


def gate_series(registry: Registry) -> list[Source]:
    """The series that the gates of each active pool read, so that the tick pulls them.

    Args:
        registry: The registry.

    Returns:
        The series. A retired pool needs none.
    """
    pools = [p.pool for p in registry.portfolios.values() if p.status in ACTIVE and p.pool]
    return [Source(**rule["series"]) for pool in pools for rule in pool.rules.values()]


@dataclass(frozen=True)
class Track:
    """The paper periods of a betting or contract member.

    Attributes:
        times: Each period's end, ISO 8601.
        returns: Each period's return.
        bills: Each period's bill return.
        exposures: The share of the member's bankroll in bets or contracts in each period.
    """

    times: tuple[str, ...]
    returns: tuple[float, ...]
    bills: tuple[float, ...]
    exposures: tuple[float, ...]


def track(ledger: Sequence[Mapping[str, Any]]) -> Track | None:
    """The paper periods in a betting or contract member's ledger.

    Args:
        ledger: The member's ledger lines.

    Returns:
        The periods, or None with none. A period written before #3485 has no capital in use.
        It counts as 1, the most that a member can ask for, which is the cautious side.
    """
    rows = [row for line in ledger for row in line.get("returns", [])]
    if not rows:
        return None
    return Track(tuple(str(r[0]) for r in rows), tuple(float(r[1]) for r in rows),
                 tuple(float(r[2]) for r in rows),
                 tuple(float(r[3]) if len(r) > 3 else 1.0 for r in rows))  # fmt: skip


def price_track(ledger: Sequence[dict[str, Any]], model: CostModel,
                bills: Sequence[dict[str, Any]]) -> PriceSleeve | None:  # fmt: skip
    """The paper run of a price member, as a sleeve.

    Args:
        ledger: The member's ledger lines, with its targets and prices.
        model: The cost model to charge.
        bills: DTB3's stored lines.

    Returns:
        The sleeve, replayed as the member's own paper part is (``tearsheet.paper_market``),
        or None with fewer than two actions.
    """
    made = tearsheet.paper_market(ledger)
    if made is None:
        return None
    market, policy = made
    market = replace(market, cash=cash.bill_returns(bills, market.times))
    run = simulate(market, policy, model, CAPITAL)
    gross = tuple(sum(abs(w) for w in h.values()) for h in run.held)
    return PriceSleeve(run.times, run.returns, run.bills, gross, True, run, market, model,
                       CAPITAL, run)  # fmt: skip


def member(registry: Registry, store: Store, s: Strategy, model: CostModel,
           bills: Sequence[dict[str, Any]]) -> Track | PriceSleeve | None:  # fmt: skip
    """One member's own paper record.

    Args:
        registry: The registry.
        store: The store, with the member's ledger.
        s: The member.
        model: The cost model of a price member.
        bills: DTB3's stored lines.

    Returns:
        Its record, or None when it has no period yet.
    """
    ledger = store.ledger("strategies", s.id)
    if betting.is_betting(registry, s) or event_replay.is_contracts(registry, s):
        return track(ledger)
    return price_track(ledger, model, bills)


def periods(store: Store, p: Portfolio, spec: PoolSpec, runs: Mapping[str, Track | PriceSleeve],
            bill_records: Sequence[dict[str, Any]], since: str,
            after: str) -> list[list[Any]]:  # fmt: skip
    """The pool's periods that its ledger doesn't have yet.

    Args:
        store: The store, with the regimes' series.
        p: The portfolio.
        spec: Its ``pool`` block.
        runs: Each member's own paper record, by its id.
        bill_records: DTB3's stored lines.
        since: The pool's start, ISO 8601.
        after: The end of the last period in the pool's ledger, or its start.

    Returns:
        Each period as ``[end, return, bill, capital in use]``, in order.
    """
    times = sorted({t for run in runs.values() for t in run.times})
    ends = [datetime.fromisoformat(t) for t in times]
    known = cash.bill_returns(bill_records, ends)
    bills = [known.get(end, 0.0) for end in ends]
    sleeves = cast(Mapping[str, Any], runs)  # pragma: no mutate, equivalent: cast does nothing
    excess = {sid: aligned(run, times, bills)[1] for sid, run in sleeves.items()}
    returns, used, _path, _report = weighed(runs, excess, times, bills, p.cap,
                                            charges(runs, times),
                                            labelled(spec, runs, store))  # fmt: skip
    through = min(run.times[-1] for run in runs.values())
    starts = {end: start for start, end in pairwise(times)}
    rows = zip(times, returns, bills, used, strict=True)  # pragma: no mutate, one length
    return [[t, r, b, u] for t, r, b, u in rows
            if starts.get(t, "") >= since and after < t <= through]  # fmt: skip


def act(registry: Registry, store: Store, p: Portfolio, spec: PoolSpec, now: datetime,
        model: CostModel) -> str:  # fmt: skip
    """Start a live pool's paper record, or add its new periods.

    Args:
        registry: The registry.
        store: The store, after the members acted.
        p: The portfolio.
        spec: Its ``pool`` block.
        now: The tick's time.
        model: The cost model of the price members.

    Returns:
        What happened: "started", "acted", "nothing new", which member has no period yet, or
        the error.
    """
    ledger = store.ledger(KIND, p.id)
    new: list[list[Any]] = []
    if ledger:
        since = str(ledger[0]["at"])
        ends = [str(row[0]) for line in ledger for row in line["returns"]]
        try:
            lines, runs = store.records(cash.RISK_FREE), {}
            for h in p.holdings:
                run = member(registry, store, registry.strategies[h.strategy], model, lines)
                if run is None:
                    return f"{h.strategy} has no paper period yet"
                runs[h.strategy] = run
            new = periods(store, p, spec, runs, lines, since, max([since, *ends]))
        except Exception as error:  # noqa: BLE001 (one portfolio mustn't stop the tick)
            return f"error: {type(error).__name__}: {error}"[:300]
        if not new:
            return "nothing new"
    store.act_contracts(KIND, p.id, now, [], new)
    store.acted(KIND, p.id, now)
    return "acted" if ledger else "started"
