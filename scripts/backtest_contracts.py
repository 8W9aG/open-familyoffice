"""The contract replay of ``scripts/backtest.py``, for a prediction-market strategy (#1496)."""

from __future__ import annotations

import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def run_contracts(
    registry: Any, unit: Any, root: Path, now: datetime
) -> tuple[Any, Any]:  # pragma: no cover (network and contract replay)
    """Pull bills and signals, then replay a prediction-market strategy on its contracts (#1496).

    The series' markets come from the first store that holds every series. The stores are the
    strategy's store, the root store, and the staging folder of ``scripts/pull_series.py``.

    Args:
        registry: The loaded registry.
        unit: The prediction-market strategy.
        root: Local store root containing ``<strategy>`` and ``shared``.
        now: Evaluation timestamp, UTC.

    Returns:
        The strategy unit and its :class:`Evaluation`.

    Raises:
        SystemExit: No contract ``step`` function, or no store holds the series.
    """
    from backtest import seed_cache

    from open_familyoffice import event_replay as contracts
    from open_familyoffice.backtests import recorded_family
    from open_familyoffice.cash import RISK_FREE
    from open_familyoffice.fetchers import FETCHERS
    from open_familyoffice.pullcache import SHARED, pull_through
    from open_familyoffice.schedule import DAILY
    from open_familyoffice.store import Store
    from open_familyoffice.strategies import bars_of

    step = contracts.step_for(unit)
    if step is None:
        raise SystemExit(f"{unit.id} has no contract step() in strategies/")
    store = Store(root / unit.id)
    signals = {s: bars_of(s, unit.horizon) for s in unit.datasets}
    events = {(s, DAILY): DAILY for s in contracts.events_of(registry, [unit]).values()}
    plan = {(RISK_FREE, DAILY): DAILY, **{(s, bars): bars for s, bars in signals.items()},
            **events}  # the scheduled events that cancel a taker's order (#2852)
    seed_cache(Store(root / SHARED), plan)
    pull_through(store, Store(root / SHARED), FETCHERS, plan, datetime.now(UTC))  # (#2834)
    sources = contracts.series_of(registry, unit)
    staging = Path.home() / ".cache/open-familyoffice/volume-staging/prediction-markets"
    found = next((Store(c) for c in (store.root, root, staging)
                  if all(Store(c).bars(s) for s in sources)), None)  # fmt: skip
    if found is None:
        raise SystemExit(f"{unit.id}: no store holds {', '.join(s.symbol for s in sources)}")
    print(f"running the contract replay on {unit.id}", file=sys.stderr, flush=True)
    result = contracts.evaluate(
        unit,
        contracts.load(found, sources, now, contracts.venues_of(registry, [unit]),
                       contracts.event_times(store, registry, [unit])),
        step,
        now,
        bill_records=store.records(RISK_FREE, DAILY),
        family=recorded_family(registry, unit),
        signals=contracts.signal_records(store, unit),
    )
    store.evaluate(result)
    return unit, result
