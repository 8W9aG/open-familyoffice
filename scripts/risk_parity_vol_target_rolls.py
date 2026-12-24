"""How much of ``futures-risk-parity-commodities-vol-target``'s record rests on its rolls (#2929).

Since protocol version 10 (#2836), the harness back-adjusts Yahoo's continuous futures by ratio
at each roll of a stated rule (``futures_rolls``). :func:`harness_runs` runs the harness,
unchanged, at the record's time on the stored lines and on variants of the registry's roll
rules:

- ``stored``: the rules as registered. This run must give the record row for row.
- ``raw``: no future adjusted, so each roll gap is a return, as before protocol 10.
- ``raw metals``: GC and HG not adjusted, the other four adjusted.
- ``raw bonds and indices``: ES, NQ, ZN and ZB not adjusted, the metals adjusted.
- ``metals a bar early``, ``metals a bar late`` and ``metals at expiry``: the metals' roll on
  another bar. The registered rule is weak for the metals, whose roll gaps are too small to
  find among the overnight moves (#2836).

A variant keeps each roll's cost on the bars of its rule, so ``raw`` and ``stored`` pay the
same costs. Each run counts the family's other six trials from their records, which stay on
the adjusted prices, as the record did. No run changes a parameter of the rule, so no run
adds a trial to the family.
:func:`gap_lines` sums each future's roll gaps by year, on the raw lines.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any

from open_familyoffice.costs.contracts import Contract, LastDay
from open_familyoffice.storage.futures_rolls import roll_bars

UNIT = "futures-risk-parity-commodities-vol-target"
METALS = ("GC", "HG")
OTHERS = ("ES", "NQ", "ZN", "ZB")  # the rule's bond and index futures
VENUE, REGIME = "ibkr-us-stocks", "uk"  # backtest.py's defaults, as the record ran
DAYS_A_YEAR = 365.25  # calendar days a year, as the harness gives the return a year
# The metals' roll on other bars. The registered rule is the last bar of the month before
# the contract month. COMEX's last trading day is the third last business day of the contract
# month, so "at expiry" rolls on the bar after that day.
METAL_RULES = {"metals a bar early": LastDay(-1, "end", 1),
               "metals a bar late": LastDay(0, "start", 1),
               "metals at expiry": LastDay(0, "end", 2)}  # fmt: skip


def unadjusted(contract: Contract) -> Contract:
    """A contract whose series the harness doesn't adjust, with its roll costs kept.

    Args:
        contract: The registered contract.

    Returns:
        The contract with the adjustment ``none``. Its ``last_trading_day`` stays, so the
        harness charges each roll on the same bar.
    """
    return replace(contract, adjustment="none")


def variant(tickers: Mapping[str, Any], raw: Sequence[str] = (),
            rule: LastDay | None = None) -> dict[str, Any]:  # fmt: skip
    """The registry's tickers, with some futures left raw or the metals rolled by another rule.

    Args:
        tickers: The registry's tickers, by id.
        raw: The futures whose series stay raw.
        rule: The metals' roll rule, or None for the registered rule.

    Returns:
        A new mapping. The tickers that don't change are the same objects.
    """
    out = dict(tickers)
    for t in raw:
        out[t] = replace(out[t], contract=unadjusted(out[t].contract))
    if rule is not None:
        for t in METALS:
            out[t] = replace(out[t], contract=replace(out[t].contract, last_trading_day=rule))
    return out


def variants(tickers: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    """Every run's tickers, by the run's name, in the order of the paper's table.

    Args:
        tickers: The registry's tickers, by id.
    """
    out = {"stored": dict(tickers), "raw": variant(tickers, METALS + OTHERS),
           "raw metals": variant(tickers, METALS),
           "raw bonds and indices": variant(tickers, OTHERS)}  # fmt: skip
    return out | {name: variant(tickers, rule=rule) for name, rule in METAL_RULES.items()}


def roll_gaps(lines: Sequence[dict[str, Any]], contract: Contract) -> list[tuple[datetime, float]]:
    """Each roll's gap on a raw series: the roll bar's open over the last close.

    Args:
        lines: The series' raw stored lines.
        contract: The future's contract, with its ``last_trading_day``.

    Returns:
        Each roll bar's time and its gap as a log return, in order. A roll with a missing or
        non-positive price is left out.
    """
    newest: dict[datetime, dict[str, Any]] = {}
    for line in lines:  # the last line written for a bar is its newest
        newest[datetime.fromisoformat(line["time"])] = line["values"]
    times = sorted(newest)
    out = []
    for i in roll_bars(times, contract):
        opened, closed = newest[times[i]].get("Open"), newest[times[i - 1]].get("Close")
        if opened and closed and opened > 0 and closed > 0:
            out.append((times[i], math.log(opened / closed)))
    return out


def gap_lines(gaps: Mapping[str, Sequence[tuple[datetime, float]]], span: float) -> list[dict]:
    """Each future's roll gaps: their count, their sum and their share below zero, and by year.

    A positive gap is one that the raw series counts as a gain that no holder earned.

    Args:
        gaps: Each future's gaps, from :func:`roll_gaps`, by ticker.
        span: The years that the gaps span, which give the sum as a log return a year.

    Returns:
        One ``gap`` line a ticker, in the order given.
    """
    out = []
    for ticker, rows in gaps.items():
        years: dict[int, float] = {}
        for time, gap in rows:
            years[time.year] = years.get(time.year, 0.0) + gap
        values = [g for _, g in rows]
        out.append({"kind": "gap", "ticker": ticker, "rolls": len(values),
                    "sum": sum(values), "a year": sum(values) / span,
                    "mean": sum(values) / len(values) if values else 0.0,
                    "below zero": sum(g < 0 for g in values) / len(values) if values else 0.0,
                    "years": years})  # fmt: skip
    return out


def harness_runs(record: dict) -> tuple[dict[str, dict], list[dict]]:  # pragma: no cover (harness)
    """Run the harness on the stored lines under each variant of the roll rules.

    Args:
        record: The rule's recorded backtest.

    Returns:
        Each run's record, by name, and the ``gap`` lines of the raw series.

    Raises:
        SystemExit: The run on the stored lines differs from the record, so the store has
            changed.
    """
    from backtest import record as as_record

    from open_familyoffice import units
    from open_familyoffice.backtests import recorded_family
    from open_familyoffice.costs.costs import VENUES
    from open_familyoffice.evaluation.harness import Settings, evaluate
    from open_familyoffice.store.pullcache import CACHE
    from open_familyoffice.store.store import Store
    from open_familyoffice.strategies import records, targets_for

    registry = units.load()
    unit = registry.strategies[UNIT]
    store = Store(Path(CACHE) / UNIT)
    at = datetime.fromisoformat(record["run"])
    settings = Settings(VENUES[VENUE], REGIME)
    family = recorded_family(registry, unit)  # the other six trials, as the record ran (#1217)
    out = {}
    for name, tickers in variants(registry.tickers).items():
        print(f"running the harness on {UNIT}, {name}", file=sys.stderr, flush=True)
        changed = replace(registry, tickers=tickers)
        lines = records(changed, store, [unit])
        result = evaluate(changed, lines, unit, targets_for(unit), at, settings, family=family)
        out[name] = as_record(unit, result.to_dict(), at, registry)
    stored = out["stored"]
    if (stored["series"], stored["metrics"]["dsr"]) != (record["series"], record["metrics"]["dsr"]):
        raise SystemExit("the run on the stored lines differs from the record: rerun backtest.py")
    return out, raw_gaps(registry, store, record)


def raw_gaps(registry: Any, store: Any, record: dict) -> list[dict]:  # pragma: no cover (store)
    """The ``gap`` lines of each future's raw series, over the record's span.

    Args:
        registry: The registry (``units.Registry``).
        store: The strategy's local store.
        record: The rule's recorded backtest.

    Returns:
        One ``gap`` line a future, from :func:`gap_lines`.
    """
    from open_familyoffice.strategies import records

    unit = registry.strategies[UNIT]
    raw = records(replace(registry, tickers=variants(registry.tickers)["raw"]), store, [unit])
    by_symbol = {source.symbol: source for source in raw}
    start, end = (datetime.fromisoformat(record[k]) for k in ("start", "end"))
    gaps = {
        t: [g for g in roll_gaps(raw[by_symbol[f"{t}=F"]], registry.tickers[t].contract)
            if g[0] >= start]
        for t in OTHERS + METALS
    }  # fmt: skip
    return gap_lines(gaps, (end - start).days / DAYS_A_YEAR)
