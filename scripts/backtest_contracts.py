"""The contract replay of ``scripts/backtest.py``, for a prediction-market strategy (#1496).

:func:`guard` stops a backtest whose local contracts end before its run does (#4034).
"""

from __future__ import annotations

import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def guard(contracts: Sequence[Any], sources: Sequence[Any], at: datetime, root: Path) -> None:
    """Stop a backtest on contracts that end too early, and print each warning (#4034).

    Args:
        contracts: The contracts of every series, from ``event_contracts.load``.
        sources: The series (``units.Source``).
        at: The end of the run.
        root: The root of the store that the contracts came from.

    Raises:
        SystemExit: A series ends too long before ``at`` (``freshness.require``).
    """
    from open_familyoffice.contract_replay import freshness

    loaded = {s: [c for c in contracts if c.series == s.symbol] for s in sources}
    try:
        found = freshness.require(loaded, at, root)
    except ValueError as e:
        raise SystemExit(str(e)) from e
    for line in found:
        print(f"warning: {line}", file=sys.stderr, flush=True)


def guard_portfolio(registry: Any, unit: Any, store: Any, at: datetime) -> None:
    """:func:`guard` the contracts of a portfolio's contract strategies.

    Args:
        registry: The loaded registry.
        unit: The portfolio (``units.Portfolio``). One with no contract strategy passes.
        store: The portfolio's store.
        at: The end of the run.
    """
    from open_familyoffice.betting import event_replay as contracts

    held = [registry.strategies[h.strategy] for h in unit.holdings]
    held = [s for s in held if contracts.is_contracts(registry, s)]
    sources = list(dict.fromkeys(x for s in held for x in contracts.series_of(registry, s)))
    guard(contracts.load(store, sources, at), sources, at, store.root)


def run_contracts(
    registry: Any, unit: Any, root: Path, now: datetime, lone: bool = False, regime: str = "uk"
) -> tuple[Any, Any]:  # pragma: no cover (network and contract replay)
    """Pull bills and signals, then replay a prediction-market strategy on its contracts (#1496).

    The series' markets come from the first store that holds every series. The stores are the
    strategy's store, the root store, and the staging folder of ``scripts/pull_series.py``.

    Args:
        registry: The loaded registry.
        unit: The prediction-market strategy.
        root: Local store root containing ``<strategy>`` and ``shared``.
        now: Evaluation timestamp, UTC.
        lone: Run with no family statistics, as ``backtest.run`` does (#1352, #2852).
        regime: Tax regime code (#2916).

    Returns:
        The strategy unit and its :class:`Evaluation`.

    Raises:
        SystemExit: No contract ``step`` function, no store holds the series, or the store
            ends before the run does (:func:`guard`).
    """
    from backtest import seed_cache

    from open_familyoffice.backtests import recorded_family
    from open_familyoffice.betting import event_replay as contracts
    from open_familyoffice.betting.event_contracts import events_of
    from open_familyoffice.costs.cash import RISK_FREE
    from open_familyoffice.data.markets.fetchers import FETCHERS
    from open_familyoffice.schedule import DAILY
    from open_familyoffice.store.pullcache import pull_through, shared_store
    from open_familyoffice.store.store import Store
    from open_familyoffice.strategies import bars_of

    if (step := contracts.step_for(unit)) is None:
        raise SystemExit(f"{unit.id} has no contract step() in strategies/")
    store = Store(root / unit.id)
    signals = {s: bars_of(s, unit.horizon) for s in unit.datasets}
    events = {(s, DAILY): DAILY for s in events_of(registry, [unit]).values()}  # (#2852)
    plan = {(RISK_FREE, DAILY): DAILY, **{(s, b): b for s, b in signals.items()}, **events}
    pull_through(store, shared_store(root), FETCHERS, plan, datetime.now(UTC),
                 seed=seed_cache)  # the pull runs now (#2834)  # fmt: skip
    sources = contracts.series_of(registry, unit)
    staging = Path.home() / ".cache/open-familyoffice/volume-staging/prediction-markets"
    found = next((Store(c) for c in (store.root, root, staging)
                  if all(Store(c).bars(s) for s in sources)), None)  # fmt: skip
    if found is None:
        raise SystemExit(f"{unit.id}: no store holds {', '.join(s.symbol for s in sources)}")
    print(f"running the contract replay on {unit.id}", file=sys.stderr, flush=True)
    venues = contracts.venues_of(registry, [unit])
    cuts = contracts.event_times(store, registry, [unit])
    loaded = contracts.load(found, sources, now, venues, cuts)
    guard(loaded, sources, now, found.root)
    result = contracts.evaluate(unit, loaded, step, now,
                                bill_records=store.records(RISK_FREE, DAILY),
                                family=None if lone else recorded_family(registry, unit),
                                signals=contracts.signal_records(store, unit),
                                regime=regime)  # fmt: skip
    store.evaluate(result)
    return unit, result
