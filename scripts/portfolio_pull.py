"""Fill a local store with the series that portfolios' strategies read (#1040, #3527).

``scripts/backtest_portfolios.py --pull`` runs it, for every portfolio or for the one that
``--betting`` names. The match tables and some contract series have no fetcher here. A run
without them stops with an error that names them.
"""

from __future__ import annotations

import sys
from collections.abc import Iterable, Sequence
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backtest as bt  # noqa: E402

from open_familyoffice.betting.betting_portfolios import CONTRACTS, PRICES, kind_of  # noqa: E402
from open_familyoffice.betting.event_contracts import events_of  # noqa: E402
from open_familyoffice.costs.cash import RISK_FREE  # noqa: E402
from open_familyoffice.schedule import DAILY  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.strategies import bars_of, harness_series, reads  # noqa: E402
from open_familyoffice.switching.regime import signals  # noqa: E402
from open_familyoffice.units import Portfolio, Registry, Source  # noqa: E402


def plan(reg: Registry, portfolios: Iterable[Portfolio],
         extra: Sequence[str] = ()) -> dict[tuple[Source, str], str]:  # fmt: skip
    """Every series that the portfolios' members, regimes and gates read, with its bars.

    Args:
        reg: The registry.
        portfolios: The portfolios.
        extra: More price strategies, by id.

    Returns:
        The plan that ``pullcache.pull_through`` takes: each series and its bars, to its bars.
    """
    folios = list(portfolios)
    held = [reg.strategies[s] for s in sorted({h.strategy for p in folios for h in p.holdings})]
    kinds = {s.id: kind_of(reg, s) for s in held}
    priced = [s for s in held if kinds[s.id] == PRICES]
    traded = [s for s in held if kinds[s.id] == CONTRACTS]
    found = {(RISK_FREE, DAILY)}  # idle cash earns it in every kind of sleeve
    for unit in [*priced, *(reg.strategies[s] for s in extra), *signals(folios)]:
        found |= {(source, bars_of(source, unit.horizon)) for source in reads(reg, unit)}
        found |= {(rate, DAILY) for rate in harness_series(reg, unit)}  # #461, #1081
    for unit in traded:
        found |= {(source, bars_of(source, unit.horizon)) for source in unit.datasets}
    found |= {(source, DAILY) for source in events_of(reg, traded).values()}  # (#2852)
    for pool in (p.pool for p in folios if p.pool is not None):  # the gates' series (#3485)
        found |= {(Source(**pool.rules[g]["series"]), DAILY) for g in pool.gates.values()}
    return {(source, bars): bars for source, bars in sorted(
        found, key=lambda k: (k[0].dataset, k[0].symbol, k[1]))}  # fmt: skip


def pull_held(store_root: Path, extra: Sequence[str] = (),
              only: Sequence[str] = ()) -> None:  # pragma: no cover (network)  # fmt: skip
    """Fill the store with every series that the portfolios' strategies read (#1040).

    It pulls through the shared cache of ``pullcache``, so a series is fetched once (#1093).

    Args:
        store_root: The local store.
        extra: More strategies to pull for, by id, such as a study's own portfolio (#1427).
        only: The portfolios' ids, or none for every registered portfolio.
    """
    from open_familyoffice import units
    from open_familyoffice.data.markets.fetchers import FETCHERS
    from open_familyoffice.store.pullcache import CACHE, pull_through, shared_store

    reg = units.load()
    folios = [reg.portfolios[p] for p in only] if only else reg.portfolios.values()
    # The seed from the Modal Volume, when it can be read, runs under the pull's locks (#1108).
    print(pull_through(Store(store_root), shared_store(CACHE), FETCHERS, plan(reg, folios, extra),
                       datetime.now(UTC), seed=bt.seed_cache))  # fmt: skip
