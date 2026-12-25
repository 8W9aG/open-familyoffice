"""Runs of the half put-writing portfolio and of its diagnostic books on the harness (#4195).

``scripts/half_put_write_study.py`` calls these. A :class:`Lab` holds the portfolio's market at
the time of the committed record, and :data:`LEVELS` names the futures' spreads that a run can
pay. The registry states no spread for a future, so the harness estimates each one from daily
ranges, and #1659 says that the estimate is too high. None of these runs is recorded.
"""

from __future__ import annotations

import json
import pickle
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

from open_familyoffice import units
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.evaluation.harness import Market, Run, Settings, simulate
from open_familyoffice.portfolios import combined, portfolio_market
from open_familyoffice.schedule import DAILY
from open_familyoffice.store.pullcache import CACHE
from open_familyoffice.store.store import Store
from open_familyoffice.strategies import records, targets_for
from open_familyoffice.units import Holding, Portfolio

ROOT = Path(__file__).resolve().parents[1]
UNIT = "options-weekly-put-write-half-fixed-weights-buffer"
PARENT = "options-weekly-put-write-commodities-bond-trend-hrp"
PUT = "put-write-variance-ratio"
COMMODITY = "commodity-futures-equal-weight-index"
BONDS = "bond-etf-tsmom-12m"
MEMBERS = {PUT: 0.5, COMMODITY: 0.25, BONDS: 0.25}  # the recorded weights
SETTINGS = Settings(VENUES["ibkr-us-stocks"], "uk", seed=0)  # as backtest_portfolios.py runs it
HORIZON = "weekly"
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals

# One price step of each future, in the units of its closes. At least 98% of the stored closes
# lie on this grid. Silver is the exception: its closes move by 0.001, and 0.005 is used.
STEP = {"GC": 0.1, "SI": 0.005, "PL": 0.1, "HG": 0.0005, "HO": 0.0001, "NG": 0.001,
        "ZC": 0.25, "ZW": 0.25, "ZS": 0.25, "LE": 0.025, "HE": 0.025, "KC": 0.05,
        "SB": 0.01, "CT": 0.01, "CC": 1.0}  # fmt: skip
RECORDED = "estimate"  # the level that the committed record pays
STEPS3 = "3 steps"
# Each level's spread: a share of the harness's estimate, or a number of price steps.
LEVELS: dict[str, tuple[str, float]] = {
    RECORDED: ("share", 1.0),
    **{f"{share}%": ("share", share / 100) for share in (90, 80, 70, 60, 50, 25)},
    STEPS3: ("steps", 3.0),
    "1 step": ("steps", 1.0),
    "none": ("share", 0.0),
}


def step_spreads(closes: Mapping[str, float], step: float, months: Mapping[str, float],
                 count: float) -> dict[str, float]:  # fmt: skip
    """A number of price steps as a share of each month's mean price.

    Args:
        closes: The future's closes as its provider gives them, by ISO time. A series adjusted at
            its rolls has the wrong level in the past.
        step: One price step.
        months: The months to give, as the keys of the harness's estimate.
        count: The number of steps.

    Returns:
        The spread by month. A month with no close takes the last month before it that has one.

    Examples:
        >>> step_spreads({"2020-01-02": 100.0}, 0.1, {"2020-01": 0.5, "2020-02": 0.5}, 2)
        {'2020-01': 0.002, '2020-02': 0.002}
    """
    by: dict[str, list[float]] = defaultdict(list)
    for time, close in closes.items():
        by[time[:7]].append(close)
    out, last = {}, 0.0
    for month in sorted(months):
        if month in by:
            last = count * step / float(np.mean(by[month]))
        out[month] = last
    return out


def at_level(m: Market, raw: Mapping[str, Mapping[str, float]], level: str) -> Market:
    """The market with every future's spread at one of :data:`LEVELS`.

    Args:
        m: The market as the harness builds it.
        raw: Each future's closes as its provider gives them.
        level: The level's name.

    Returns:
        The market. The spreads of the funds and of the options index don't change.
    """
    how, size = LEVELS[level]
    spreads = dict(m.spreads)
    for ticker in m.multipliers:
        own = m.spreads[ticker]
        spreads[ticker] = (step_spreads(raw[ticker], STEP[ticker], own, size) if how == "steps"
                           else {k: v * size for k, v in own.items()})  # fmt: skip
    return replace(m, spreads=spreads)


def book(weights: Mapping[str, float], buffer: float | None = 0.25) -> Portfolio:
    """A book of the three members at fixed weights. The capital that is left stays in bills.

    Args:
        weights: Each held member's weight.
        buffer: The trading buffer, or None for none.

    Returns:
        The book, as an unregistered portfolio.
    """
    recorded = units.load().portfolios[UNIT]
    held = tuple(Holding(s, w) for s, w in weights.items() if w > 0)
    return replace(recorded, holdings=held, buffer=buffer)


@dataclass(frozen=True)
class Lab:  # pragma: no cover (the harness and the local store)
    """The portfolio's data and market, to run books on.

    Attributes:
        registry: The registry.
        data: Each series' stored lines, with bad prints dropped.
        m: The market of the portfolio's 20 tickers, as of the committed record's run.
        raw: Each future's closes as its provider gives them.
    """

    registry: units.Registry
    data: Any
    m: Market
    raw: dict[str, dict[str, float]]

    def run(self, unit: Portfolio, m: Market | None = None) -> Run:
        """Simulate a book, net of costs.

        Args:
            unit: The book.
            m: Its market, or None for the lab's own.
        """
        on = self.m if m is None else m
        targets = {h.strategy: targets_for(self.registry.strategies[h.strategy])
                   for h in unit.holdings}  # fmt: skip
        policy = combined(self.registry, unit, self.data, targets, SETTINGS.feed, closes=on.closes)
        return simulate(on, policy, SETTINGS.venue, SETTINGS.capital, HORIZON)


def record(unit: str) -> dict[str, Any]:
    """A portfolio's committed record.

    Args:
        unit: The portfolio.

    Returns:
        The record.
    """
    path = ROOT / "backtests" / "portfolios" / f"{unit}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def lab(keep: Path) -> Lab:  # pragma: no cover (the local store)
    """Load the portfolio's market, at the time of its record.

    Args:
        keep: A file that keeps the data as the study first read it. The shared store changes
            when another session pulls.
    """
    registry = units.load()
    portfolio = registry.portfolios[UNIT]
    if not keep.is_file():
        store = Store(CACHE / "shared")
        lines = records(registry, store, [registry.strategies[s] for s in MEMBERS])
        raw = {}
        for ticker in STEP:
            source = registry.tickers[ticker].price_in(lines)
            raw[ticker] = {r["time"]: r["values"]["Close"] for r in store.records(source, DAILY)
                           if r["values"].get("Close")}  # fmt: skip
        keep.parent.mkdir(parents=True, exist_ok=True)
        keep.write_bytes(pickle.dumps((lines, raw)))
    lines, raw = pickle.loads(keep.read_bytes())  # noqa: S301, this script wrote the file
    at = datetime.fromisoformat(record(UNIT)["run"])
    m, data, _ = portfolio_market(registry, lines, portfolio, at, SETTINGS)
    return Lab(registry, data, m, raw)


def matches(run: Run, committed: Mapping[str, Any]) -> float:
    """The largest gap between a run and its committed record, which must be only rounding.

    Args:
        run: The study's run.
        committed: The committed record.

    Returns:
        The gap.

    Raises:
        SystemExit: The days differ, or a day's return does.
    """
    if list(run.times) != [row[0] for row in committed["series"]]:
        raise SystemExit(f"{committed['portfolio']}: the run's days differ from the record's")
    worst = max(abs(a - row[1]) for a, row in zip(run.returns, committed["series"], strict=True))
    if worst > TOLERANCE:
        raise SystemExit(f"{committed['portfolio']}: a day differs from the record by {worst:.1e}")
    return worst
