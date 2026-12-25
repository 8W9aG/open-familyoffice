"""Runs of ``futures-dual-ma-trend-financial-slots`` and its variants on the harness (#4179).

``scripts/financial_slots_study.py`` calls these. A :class:`Lab` holds one version of the unit
with its market, as of the committed record's run. None of its runs is recorded.
"""

from __future__ import annotations

import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from itertools import pairwise
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import financial_slots_model as model  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs import futures  # noqa: E402
from open_familyoffice.costs.costs import VENUES  # noqa: E402
from open_familyoffice.evaluation.benchmarks import Policy, buy_and_hold  # noqa: E402
from open_familyoffice.evaluation.exposure_benchmark import exposure_null  # noqa: E402
from open_familyoffice.evaluation.harness import (  # noqa: E402
    Market,
    Run,
    Settings,
    simulate,
    spells,
    strategy_market,
    strategy_policy,
)
from open_familyoffice.schedule import DAILY  # noqa: E402
from open_familyoffice.sizing.weights import apply_buffer  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.strategies import records, targets_for  # noqa: E402

STORE = CACHE / "shared"  # the shared local store
SETTINGS = Settings(VENUES["ibkr-us-stocks"], "uk")  # as scripts/backtest.py runs a unit
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
NULL_REPS = 10_000  # the harness draws 1,000; more draws make its p-value steadier


@dataclass(frozen=True)
class Lab:  # pragma: no cover (the harness and the local store)
    """One version of a unit with its market, to simulate policies on.

    Attributes:
        registry: The registry.
        unit: The unit, or a changed copy of it that is never recorded.
        data: Its series' stored lines.
        m: Its market, as of the committed record's run.
    """

    registry: units.Registry
    unit: units.Strategy
    data: Any
    m: Market

    def rule(self) -> Run:
        """The unit's own rule, net of costs."""
        targets = targets_for(self.unit)
        if targets is None:
            raise SystemExit(f"{self.unit.id} has no rule")
        return self.policy(strategy_policy(self.registry, self.unit, self.data, targets))

    def signal(self) -> np.ndarray:
        """The contracts that the unit's rule wants in each period, one contract a column."""
        targets = targets_for(self.unit)
        if targets is None:
            raise SystemExit(f"{self.unit.id} has no rule")
        wants = strategy_policy(self.registry, self.unit, self.data, targets)
        want = [wants(t, {}) for t in self.m.times[:-1]]
        return np.array([[t in w for t in self.unit.tickers] for w in want])

    def skipping(self) -> Lab:
        """The same lab with no fill in a bar of volume 0, as the harness ran until #4191."""
        volumes = {}
        for ticker, bars in self.m.volumes.items():
            lines = self.data[self.registry.tickers[ticker].price_in(self.data)]
            volumes[ticker] = dict(bars) | silent(lines)
        return replace(self, m=replace(self.m, volumes=volumes))

    def policy(self, policy: Policy) -> Run:
        """Simulate a policy on the unit's market, net of costs.

        Args:
            policy: The policy.
        """
        return simulate(self.m, policy, SETTINGS.venue, SETTINGS.capital, self.unit.horizon)

    def slots(self, weight: Mapping[str, float], flags: Mapping[str, np.ndarray]) -> Run:
        """Hold each contract at its weight on its flagged days, with the unit's buffer.

        Args:
            weight: Each contract's weight when it is held.
            flags: Each contract's flags, one a period.
        """
        index = {t: i for i, t in enumerate(self.m.times)}
        buffer = float(self.unit.parameters["buffer"])
        top = most(weight, buffer)

        def policy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
            """The flagged contracts at their weights, less the trades inside the buffer.

            Args:
                now: The time.
                drifted: The weights drifted to now.
            """
            want = {t: w for t, w in weight.items() if flags[t][index[now]]}
            return apply_buffer(want, drifted, buffer, top)

        return self.policy(policy)

    def moves(self) -> np.ndarray:
        """Each contract's daily moves before costs, one contract a column, 0 before it starts."""
        columns = []
        for ticker in self.unit.tickers:
            closes = self.m.closes[ticker]
            columns.append([futures.period_close(self.m, ticker, end) / closes[start] - 1
                            if start in closes and end in closes else 0.0
                            for start, end in pairwise(self.m.times)])  # fmt: skip
        return np.array(columns).T


def lab(registry: units.Registry, unit: units.Strategy,
        at: datetime) -> Lab:  # pragma: no cover (the local store)  # fmt: skip
    """Load a version of a unit and its market.

    Args:
        registry: The registry.
        unit: The version.
        at: The time of the evaluation.
    """
    data = records(registry, Store(STORE), [unit])
    return Lab(registry, unit, data, strategy_market(registry, data, unit, at, SETTINGS))


def most(weight: Mapping[str, float], buffer: float) -> float:
    """The largest sum that slots can drift to inside their buffer.

    ``apply_buffer`` trades every slot back to its size when the sum passes its cap. Six slots
    of 0.1667 pass a cap of 1 with no drift at all, so a cap of 1 would switch the buffer off.

    Args:
        weight: Each contract's weight when it is held.
        buffer: The drift that is left alone, as a share of the position.
    """
    return sum(weight.values()) / (1 - buffer)


def cost_line(name: str, run: Run) -> dict:
    """What a book trades and pays.

    Args:
        name: The book's name.
        run: The book's run.
    """
    return {"kind": "cost", "book": name, "turnover": run.turnover,
            "costs a year": float(np.mean(run.drags)) * model.YEAR,
            "exposure": float(np.mean([sum(h.values()) for h in run.held]))}  # fmt: skip


def silent(lines: Sequence[Mapping[str, Any]]) -> dict[datetime, float]:
    """The bars whose newest line has a volume of 0, each with that 0.

    Args:
        lines: A series' stored lines, the oldest first.
    """
    newest = {r["time"]: r["values"].get("Volume") for r in lines}
    return {datetime.fromisoformat(t): 0.0 for t, v in newest.items() if v == 0}


def idle_bars(volumes: Mapping[str, Mapping[datetime, float]], first: datetime,
              last: datetime) -> dict[str, int]:  # fmt: skip
    """How many bars of each contract have a volume of 0.

    Args:
        volumes: Each contract's volume by time.
        first: The first time to count.
        last: The last one.
    """
    return {t: sum(v == 0 and first <= at <= last for at, v in bars.items())
            for t, bars in volumes.items()}  # fmt: skip


def flags_of(run: Run, tickers: Sequence[str]) -> np.ndarray:
    """The days on which a run holds each contract, one contract a column.

    Args:
        run: The run.
        tickers: The contracts.
    """
    return np.array([[t in held for t in tickers] for held in run.held])


def matches(run: Run, record: Mapping[str, Any]) -> None:
    """Stop when a run differs from the committed record.

    Args:
        run: The study's run of the unit's rule.
        record: The committed record.

    Raises:
        SystemExit: The days differ, or a day's return does.
    """
    if list(run.times) != [row[0] for row in record["series"]]:
        raise SystemExit(f"{record['strategy']}: the run's days differ from the record's")
    worst = max(abs(a - row[1]) for a, row in zip(run.returns, record["series"], strict=True))
    if worst > TOLERANCE:
        raise SystemExit(f"{record['strategy']}: a day differs from the record by {worst:.1e}")


def raw_line(own: Lab, ticker: str, run: Run) -> dict:  # pragma: no cover (the local store)
    """One contract's gap on closes that are not adjusted at the rolls.

    Args:
        own: The lab of a unit that holds the contract.
        ticker: The contract.
        run: The unit's run, for its days.
    """
    source = own.registry.tickers[ticker].price_in(own.data)
    # The store's own lines: ``own.data`` holds them after the adjustment at the rolls.
    lines = Store(STORE).records(source, DAILY)
    closes = {r["time"]: r["values"]["Close"] for r in lines if r["values"].get("Close")}
    fast, slow = (int(own.unit.parameters[k]) for k in ("fast", "slow"))
    found = model.raw_gap(sorted(closes.items()), run.times[0], run.times[-1], fast, slow)
    return {"kind": "unadjusted", "unit": own.unit.id, "ticker": ticker} | found


def null_lines(own: Lab, run: Run,
               slots: np.ndarray) -> list[dict]:  # pragma: no cover (the harness)  # fmt: skip
    """The harness's exposure null, as it is and against the slots always held.

    Args:
        own: The unit's lab.
        run: The rule's run.
        slots: The daily returns of the slots always held, net of costs.
    """
    held = [sum(h.values()) for h in run.held]
    inside = spells(run.held)
    bench = simulate(own.m, buy_and_hold(sorted(own.m.closes), own.m), SETTINGS.venue,
                     SETTINGS.capital)  # fmt: skip
    out: list[dict] = [{"kind": "null", "spells": [b - a + 1 for a, b in inside],
                        "idle days": sum(h <= 0 for h in held),
                        "last weights": bench.held[-1]}]  # fmt: skip
    for name, book in (("buy and hold", list(bench.returns)), ("held", slots.tolist())):
        for seed, reps in ((0, 1000), (1, NULL_REPS)):
            got = exposure_null(run.returns, book, held, run.bills, reps=reps, seed=seed)
            out.append({"kind": "null p", "book": name, "seed": seed, "reps": reps,
                        "p": got[1] if got else None})  # fmt: skip
    return out
