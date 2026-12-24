"""Evaluate a portfolio that holds two or more kinds of strategy, as sleeves (#1709).

A football rule beside an equity rule can't be one run of :func:`harness.simulate`, because the
football rule has no price bars. So each member runs alone, by its kind:

- a betting strategy through :func:`betting.replay`;
- a contract strategy through :func:`event_replay.replay`;
- a price strategy through ``simulate``, on its own backtest's market
  (:func:`price_sleeves.sleeve`).

:func:`betting_portfolios.evaluate` then holds the runs as sleeves of one bankroll, on the union
of their times. It judges the bankroll against cash, after the tax of all the sleeves in one
return (:mod:`pooling.sleeve_tax`, #3970).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice.betting import betting_portfolios as bp
from open_familyoffice.costs import cash
from open_familyoffice.evaluation.benchmarks import benchmark_tickers
from open_familyoffice.evaluation.evaluation import Evaluation
from open_familyoffice.evaluation.harness import Settings
from open_familyoffice.pooling.pool_run import labelled
from open_familyoffice.price_sleeves import PriceSleeve, sleeve
from open_familyoffice.schedule import bar_horizon, finest
from open_familyoffice.store.store import Store
from open_familyoffice.strategies import XBRL, at_bars, filed, targets_for
from open_familyoffice.strategies import records as stored
from open_familyoffice.units import Portfolio, Registry, Source, Strategy

FILINGS = "sec-"  # the start of each dataset of filings, where one firm can have no series

# Runs one kind's part of a portfolio: (registry, part, store, at, bill lines) to its runs.
Loader = Callable[[Registry, Portfolio, Store, datetime, Sequence[dict[str, Any]]],
                  Mapping[str, bp.Replay]]  # fmt: skip


def part(registry: Registry, portfolio: Portfolio, kind: str) -> Portfolio:
    """The portfolio with only its holdings of one kind.

    Args:
        registry: The registry.
        portfolio: The portfolio.
        kind: The kind: :data:`betting_portfolios.BETS`, ``CONTRACTS`` or ``PRICES``.

    Returns:
        The portfolio, with the holdings whose strategy is of that kind.
    """
    held = tuple(h for h in portfolio.holdings
                 if bp.kind_of(registry, registry.strategies[h.strategy]) == kind)  # fmt: skip
    return replace(portfolio, holdings=held)


def absent(registry: Registry, strategy: Strategy,
           records: Mapping[Source, Sequence[Any]]) -> list[str]:  # fmt: skip
    """The series that a price strategy's rule reads and that have no stored lines (#3527).

    A rule runs to the end without them: its condition is never true, so the sleeve holds
    bills for the whole run. One firm often files no such field, so filings count as absent
    only when no firm has any. That is judged for each dataset, and for each field of
    ``sec-xbrl``. Every other series must have lines.

    Args:
        registry: The registry.
        strategy: The price strategy.
        records: Each series' stored lines, as ``strategies.records`` gives them.

    Returns:
        Each absent series as ``<dataset>/<symbol>``, and each absent group of filings as
        ``<dataset>/*`` or ``<dataset>/*.<field>``.
    """
    lines = at_bars(registry, records, [strategy])
    bars = bar_horizon(strategy.horizon)  # an hourly strategy reads a ticker's hourly source
    tickers = [*strategy.tickers, *strategy.reads, *benchmark_tickers(registry, strategy)]
    reads = [*(registry.tickers[t].price(bars) for t in tickers), *strategy.datasets]
    found: dict[str, bool] = {}  # whether each series, or group of filings, has lines
    for source in [*reads, *filed(registry, strategy)]:
        name = f"{source.dataset}/{source.symbol}"
        if source.dataset.startswith(FILINGS) and source not in reads:
            _cik, dot, field = source.symbol.rpartition(".")
            name = f"{source.dataset}/*{dot + field if source.dataset == XBRL else ''}"
        found[name] = found.get(name, False) or bool(lines.get(source))
    return [name for name, has in found.items() if not has]


def price_runs(registry: Registry, portfolio: Portfolio, store: Store, at: datetime,
               settings: Settings) -> dict[str, PriceSleeve]:  # fmt: skip
    """Run each held price strategy alone on the store's series, as a sleeve.

    Args:
        registry: The registry.
        portfolio: The portfolio's price part.
        store: The store, with each price strategy's series.
        at: When the evaluation is made.
        settings: The venue, the tax regime, the capital and the feed.

    Returns:
        Each held strategy's sleeve, by its id.

    Raises:
        ValueError: A held strategy has no rule and no code, or the store has no lines of a
            series that its rule reads (:func:`absent`).
    """
    held = [registry.strategies[h.strategy] for h in portfolio.holdings]
    codes = {s.id: targets_for(s) for s in held}
    missing = sorted(sid for sid, code in codes.items() if code is None)
    if missing:
        raise ValueError(f"no rule, and no code in strategies/, for {', '.join(missing)}")
    records = stored(registry, store, held)
    holes = {s.id: names for s in held if (names := absent(registry, s, records))}
    if holes:
        said = "; ".join(f"{sid} reads {', '.join(names)}" for sid, names in holes.items())
        raise ValueError(f"the store {store.root} has no lines of a series: {said}")
    return {s.id: sleeve(registry, records, s, codes[s.id], at, settings)  # type: ignore[arg-type]
            for s in held}  # fmt: skip


def evaluate_mixed(registry: Registry, portfolio: Portfolio, store: Store, at: datetime,
                   settings: Settings) -> Evaluation:  # fmt: skip
    """Run each held strategy alone by its kind, and judge the sleeves as one portfolio.

    Args:
        registry: The registry.
        portfolio: The portfolio, of two or more kinds of strategy.
        store: The store, with the match tables, the contracts and the price series that the
            members read, and the bill rate.
        at: When the evaluation is made.
        settings: The venue, the tax regime, the capital, the feed and StepM's seed. The
            regime and the capital also set the tax of the whole portfolio.

    Returns:
        The evaluation, from :func:`betting_portfolios.evaluate`, with the sleeves in the
        order of the portfolio's holdings.
    """
    bills = store.records(cash.RISK_FREE)

    def prices(r: Registry, p: Portfolio, s: Store, a: datetime,
               _b: Sequence[dict[str, Any]]) -> dict[str, PriceSleeve]:  # fmt: skip
        """The price sleeves, which read the settings in place of the bill lines.

        Args:
            r: The registry.
            p: The portfolio's price part.
            s: The store.
            a: When the evaluation is made.
            _b: The bill lines, which the price runs read from the store themselves.

        Returns:
            Each price strategy's sleeve, by its id.
        """
        return price_runs(r, p, s, a, settings)

    loaders: dict[str, Loader] = {bp.BETS: bp.bet_runs, bp.CONTRACTS: bp.contract_runs,
                                  bp.PRICES: prices}  # fmt: skip
    runs: dict[str, bp.Replay] = {}
    for kind, load in loaders.items():
        held = part(registry, portfolio, kind)
        if held.holdings:
            runs |= load(registry, held, store, at, bills)
    ordered = {h.strategy: runs[h.strategy] for h in portfolio.holdings}
    horizon = finest([registry.strategies[h.strategy].horizon for h in portfolio.holdings])
    if portfolio.pool is not None:  # its gates' labels read the store (#3485)
        portfolio = replace(portfolio, pool=labelled(portfolio.pool, ordered, store))
    return bp.evaluate(portfolio, ordered, horizon, at, bill_records=bills, seed=settings.seed,
                       regime=settings.regime, capital=settings.capital)  # fmt: skip
