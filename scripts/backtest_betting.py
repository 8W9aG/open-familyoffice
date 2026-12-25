"""The betting replay of ``scripts/backtest.py``, for a sports-betting strategy (#742, #3508)."""

from __future__ import annotations

import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

# The local copies of the Volume's datasets, one folder each, that a betting run reads (#3508).
STAGING = Path.home() / ".cache/open-familyoffice/volume-staging"


def match_tables(registry: Any, unit: Any, stores: list[Path], staging: Path) -> Path:
    """The first folder that has the match table of each of a betting strategy's divisions.

    Args:
        registry: The loaded registry.
        unit: The sports-betting strategy unit.
        stores: The strategy's store and the root store, in that order.
        staging: The local staging folder of the Volume's datasets (:data:`STAGING`).

    Returns:
        The first of ``stores`` with every table. Else the first staging folder with them:
        first the folders of the tickers' datasets, then the others in name order, such as
        aussportsbetting's, which holds the AFL rows with their prices (#3508). Else the first
        of ``stores``, so that the load names each missing table.
    """
    from open_familyoffice.data.markets import football

    divisions = [registry.tickers[t].sources[0].symbol for t in unit.tickers]
    named = [staging / registry.tickers[t].sources[0].dataset for t in unit.tickers]
    others = sorted(staging.iterdir()) if staging.is_dir() else []
    roots = [*stores, *dict.fromkeys([*named, *others])]
    found = (c for c in roots if all(football.has(c, d) for d in divisions))
    return next(found, stores[0])


def run_betting(
    registry: Any, unit: Any, root: Path, now: datetime
) -> tuple[Any, Any]:  # pragma: no cover (network and betting evaluator)
    """Pull bill rates and match tables, then evaluate a sports-betting strategy (#742).

    Args:
        registry: The loaded registry.
        unit: The sports-betting strategy unit.
        root: Local store root containing ``<strategy>`` and ``shared``.
        now: Evaluation timestamp, UTC.

    Returns:
        The strategy unit and its :class:`Evaluation`.

    Raises:
        SystemExit: No betting ``step`` function, a division with no match file, or no rows.
    """
    from backtest import seed_cache

    from open_familyoffice.backtests import recorded_family
    from open_familyoffice.betting import betting
    from open_familyoffice.costs.cash import RISK_FREE
    from open_familyoffice.data.markets import football
    from open_familyoffice.data.markets.fetchers import FETCHERS
    from open_familyoffice.schedule import DAILY
    from open_familyoffice.store.pullcache import pull_through, shared_store
    from open_familyoffice.store.store import Store

    step = betting.step_for(unit)
    if step is None:
        raise SystemExit(f"{unit.id} has no betting step() in strategies/")
    store = Store(root / unit.id)
    plan = {(RISK_FREE, DAILY): DAILY}
    pull_through(store, shared_store(root), FETCHERS, plan, datetime.now(UTC),
                 seed=seed_cache)  # the pull runs now (#2834)  # fmt: skip
    divisions = [registry.tickers[t].sources[0].symbol for t in unit.tickers]
    match_root = match_tables(registry, unit, [store.root, root], STAGING)
    try:
        matches = betting.load_matches(match_root, divisions, now)
    except FileNotFoundError as e:
        raise SystemExit(f"{unit.id}: {e}") from e
    if not matches:
        raise SystemExit(f"{unit.id}: no match rows in {match_root / football.MATCHES}")
    print(f"running the betting evaluator on {unit.id}", file=sys.stderr, flush=True)
    result = betting.evaluate(
        unit,
        matches,
        step,
        now,
        bill_records=store.records(RISK_FREE, DAILY),
        family=recorded_family(registry, unit),
    )
    store.evaluate(result)
    return unit, result
