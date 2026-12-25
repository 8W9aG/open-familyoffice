"""Find the first acting bar where a rule-based strategy can hold a position (#1353).

A strategy may read a signal series that starts years after its prices. Or its traded ticker
may list after a signal ticker. Before the rule can evaluate, the book sits in bills, inflating
DSR, StepM and headline metrics. :func:`first_ready` finds the first acting bar where enough
tradable tickers evaluate the condition, score and volatility window without raising
``Short``. :func:`harness.evaluate` starts there instead.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice.data.markets.actions import basis
from open_familyoffice.data.markets.fetchers import backfill
from open_familyoffice.rules.feed import Feed, Lazy, carried, incremental, incremental_scheduled
from open_familyoffice.rules.interpreter import Context, Short, value
from open_familyoffice.rules.interpreter_context import Node, _Track
from open_familyoffice.rules.spec import Parameters
from open_familyoffice.schedule import bar_horizon, due
from open_familyoffice.storage.insider_days import InsiderCache
from open_familyoffice.store.vintages import estimated, releases
from open_familyoffice.strategies import Data, EarningsCache, filed, harness_series
from open_familyoffice.units import Registry, Source, Strategy

Records = Mapping[Source, Sequence[dict[str, Any]]]


def visible_records(
    registry: Registry, strategy: Strategy, records: Records
) -> tuple[dict[Source, Sequence[dict[str, Any]]], dict[Source, Sequence[dict[str, Any]]]]:
    """Filter ``records`` to the series ``strategy`` may read, with estimated first releases.

    The harness's own cash and carry series are hidden unless the strategy names them.

    Args:
        registry: The registry.
        strategy: The strategy.
        records: Every series' stored lines.

    Returns:
        ``(wanted, shown)``, where ``wanted`` holds raw stored lines for :func:`releases`
        and ``shown`` holds first-release-estimated lines for the bar feed.
    """
    named = {
        *strategy.datasets,
        *(s for t in (*strategy.tickers, *strategy.reads) for s in registry.tickers[t].sources),
        *filed(registry, strategy),
    }
    hidden = set(harness_series(registry, strategy)) - named
    wanted = {src: lines for src, lines in records.items() if src not in hidden}
    shown = {src: estimated(lines, src.dataset) for src, lines in wanted.items()}
    return wanted, shown


def evaluable(
    rule: Mapping[str, Any],
    tickers: Sequence[str],
    parameters: Parameters,
    data: Any,
    now: datetime,
    closes: Mapping[str, Mapping[datetime, float]],
    history: dict[tuple[str, ...], _Track],
    clocks: dict[int, tuple[Node, str]],
) -> bool:
    """Whether ``rule`` can evaluate on enough tradable tickers at ``now`` to hold a position.

    A condition (``when``) returning 0 still counts as evaluable. The rule had its signal and
    chose cash, so that period belongs in the run. Only ``Short`` (missing data or incomplete
    warm-up) or an unpriced ticker disqualifies a ticker.

    Args:
        rule: Checked strategy rule.
        tickers: The strategy's tickers.
        parameters: The strategy's parameters.
        data: Bars visible at ``now``.
        now: The acting bar's timestamp.
        closes: Each ticker's closes keyed by bar timestamp.
        history: Shared incremental track cache across bars.
        clocks: Shared node-clock cache across bars.

    Returns:
        True when at least 2 tradable tickers (for ``long_short``) or 1 (otherwise) evaluate
        without raising :class:`Short` and yield a finite score.
    """
    sizing = rule["sizing"]
    needed = 2 if sizing["side"] == "long_short" else 1
    needs_vol = (
        sizing["weights"] == "inverse_volatility"
        or "target_volatility" in sizing
        or "target_variance" in sizing
    )
    vol_node: Node | None = (
        {"volatility": {"of": {"price": {}}, "window": sizing["window"]}} if needs_vol else None
    )
    ctx = Context(  # pragma: no mutate, equivalent: history is only a cache
        data, tickers, parameters, now=now, history=history, clocks=clocks
    )
    ready = 0
    # Check each tradable ticker without short-circuiting on when == 0 (cash is a valid decision).
    for ticker in tickers:
        price = closes[ticker].get(now)
        if price is None or price <= 0:
            continue
        mine = replace(ctx, ticker=ticker)
        try:
            for part in ("when", "scale"):  # a scale with no value holds nothing (#1532)
                if part in rule:
                    value(rule[part], mine)
            score = value(rule["score"], mine)
            if not math.isfinite(score):
                continue
            if vol_node is not None:
                value(vol_node, mine)
        except Short:
            continue
        ready += 1
        if ready >= needed:
            return True
    return False


def first_ready(
    times: Sequence[datetime],
    closes: Mapping[str, Mapping[datetime, float]],
    registry: Registry,
    strategy: Strategy,
    records: Records,
    feed: Feed = basis,
    *,
    events: Feed | None = None,
) -> int | None:
    """The index in ``times`` of the first acting bar where ``strategy`` can evaluate (#1353).

    Args:
        times: Shared market bar timestamps in order.
        closes: Each ticker's closes keyed by bar timestamp.
        registry: The registry.
        strategy: The strategy.
        records: Each of the strategy's series' stored lines.
        feed: Point-in-time bar reader (defaults to :func:`actions.basis`).
        events: Optional scheduled-event reader.

    Returns:
        The positive start index to trim ``times`` to, or None when no trimming applies
        (coded strategy with no rule, already ready at bar 0, never ready, or fewer than
        two return periods would remain).
    """
    if strategy.rule is None or len(times) < 3:  # pragma: no mutate, 3 times never trim (idx <= 0)
        return None
    wanted, shown = visible_records(registry, strategy, records)
    read, ev = (incremental(), incremental_scheduled()) if feed is basis else (feed, events)
    first = releases(delays := backfill(bar_horizon(strategy.horizon)))
    splits_at = carried(shown, delays)  # each price series' splits, indexed once (#2311)
    earnings_cache: EarningsCache = {}
    insider_cache: InsiderCache = {}  # the insider sums, kept across acts (#3494)
    history: dict[tuple[str, ...], _Track] = {}
    clocks: dict[int, tuple[Node, str]] = {}
    last: datetime | None = None
    for idx, now in enumerate(times[:-1]):
        if strategy.horizon is not None and not due(last, strategy.horizon, now):
            continue
        last = now
        lazy = Lazy(shown, now, read, delays, events=ev)
        data = Data(registry, lazy, lambda src: first(wanted[src], src.dataset), earnings_cache,
                    now, splits_at(now), _insider=insider_cache)  # fmt: skip
        if evaluable(strategy.rule, strategy.tickers, strategy.parameters, data, now, closes,
                     history, clocks):  # fmt: skip
            return idx if 0 < idx <= len(times) - 3 else None
    return None
