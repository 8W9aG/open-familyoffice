"""Run the climb of the shared pool at each cap on capital use, and report it (#3483).

The maintainer set the risk target at 10% a year (#3483, 2026-12-18). The maintainer also
asked to see the climbed pool at caps on capital use up to 10 times the capital. Each cap is
its own climb. Every candidate at every step of every climb is a trial of the pool.
"""

from __future__ import annotations

import json
import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Any

from open_familyoffice.evaluation.pool_score import Step
from open_familyoffice.evaluation.pool_score import record as record_trials
from open_familyoffice.pooling import search
from open_familyoffice.pooling.climb_pool import (
    Calendar,
    Summary,
    calendar_of,
    climb,
    per_year,
    summary,
    with_variants,
)
from open_familyoffice.pooling.sleeves import Sleeve

CLIMBS = "climbs"  # the backtests' folder of each climbed pool's report, <pool>.json
BEST = 5  # the candidates that a step's row keeps; the trial ledger keeps them all


def _step_row(k: int, s: Step, cal: Calendar, risk: float, cap: float) -> dict[str, Any]:
    """One step, as the report keeps it: the chosen strategy, the best few scores and the pool.

    Args:
        k: The step's index.
        s: The step.
        cal: The calendar.
        risk: The risk target, per day.
        cap: The cap on capital use.

    Returns:
        The step's row. Its ``after`` is the pool's Sharpe ratio, its return over the bills a
        year, and its mean capital in use at its scale, once the chosen strategy is in.
    """
    best = sorted(s.scores, key=lambda c: -s.scores[c].value)[:BEST]
    pool = [*s.pool, *([s.chosen] if s.chosen is not None else [])]
    after = summary(cal, pool, risk, cap)
    return {"step": k, "chosen": s.chosen, "pool": len(s.pool), "candidates": len(s.scores),
            "best": [{"strategy": c, "label": cal.sleeves[c].label, "score": s.scores[c].value,
                      "se": s.scores[c].se, "low": s.low[c]} for c in best],
            "after": {"sharpe": after.sharpe, "excess": after.excess,
                      "use": after.mean_use * after.scale}}  # fmt: skip


def _climb_row(cal: Calendar, steps: Sequence[Step], figures: Summary, searched: search.Search,
               risk: float, cap: float) -> dict[str, Any]:  # fmt: skip
    """One cap's climb, as the report keeps it.

    Args:
        cal: The calendar.
        steps: The climb's steps.
        figures: The climbed pool's figures a year.
        searched: The climb's trials.
        risk: The risk target, per day.
        cap: The cap on capital use.

    Returns:
        The climb's row.
    """
    return {"cap": cap, **asdict(figures), "search": asdict(searched),
            "sizes": {m: cal.sizes[m] for m in figures.members},
            "labels": {m: cal.sleeves[m].label for m in figures.members},
            "steps": [_step_row(k, s, cal, risk, cap) for k, s in enumerate(steps)]}  # fmt: skip


def run(pool: str, sleeves: Mapping[str, Sleeve], days: Sequence[str], risk: float,
        caps: Sequence[float], reps: int, seed: int, echo: Callable[[str], None] = print,
        gated: Mapping[str, Sleeve] | None = None) -> dict[str, Any]:  # fmt: skip
    """Climb at each cap, and say each step as it ends.

    Args:
        pool: The pool's name.
        sleeves: Each candidate, by its id.
        days: The calendar.
        risk: The risk target, a year.
        caps: The caps on capital use.
        reps: The bootstrap's draws.
        seed: The bootstrap's seed.
        echo: Where each line goes.
        gated: Each gated variant, by its id (:mod:`pooling.regimes`), or None for none.

    Returns:
        The report: the inputs, and for each cap its steps and its pool's figures a year.
        Its ``steps`` key keeps each climb's :class:`Step` objects, for the ledger.
    """
    daily = risk / math.sqrt(per_year(days))
    cal = with_variants(calendar_of(sleeves, days, daily), gated or {})
    climbs: list[dict[str, Any]] = []
    steps: dict[float, list[Step]] = {}
    searched: list[search.Search] = []
    for cap in caps:
        echo(f"cap {cap:g}: climbing over {len(cal.sleeves)} strategies on {len(days)} days")

        def tick(s: Step, cap: float = cap) -> None:
            """Say one step of the climb at ``cap``.

            Args:
                s: The step.
                cap: The cap on capital use.
            """
            if s.chosen is None:
                echo(f"cap {cap:g}: step {len(s.pool)}: none adds; the pool stops")
                return
            e = s.scores[s.chosen]
            low = s.low[s.chosen] or 0.0  # pragma: no mutate, equivalent: a chosen one has one
            echo(f"cap {cap:g}: step {len(s.pool)}: {s.chosen} "
                 f"({cal.sleeves[s.chosen].label}) +{e.value * cal.per_year:.4%} a year, "
                 f"5% quantile {low * cal.per_year:+.4%}")  # fmt: skip

        sharpes: list[float] = []
        found = climb(cal, daily, cap, reps=reps, seed=seed, tick=tick, sharpes=sharpes)
        searched.append(search.found(sharpes, cal.per_year))
        members = [s.chosen for s in found if s.chosen is not None]
        figures = summary(cal, members, daily, cap)
        echo(f"cap {cap:g}: {len(members)} members, Sharpe {figures.sharpe:.2f}, "
             f"{figures.excess:+.2%} a year over bills at k={figures.scale:.2f}, "
             f"mean capital in use {figures.mean_use * figures.scale:.2f}")  # fmt: skip
        steps[cap] = found
        climbs.append(_climb_row(cal, found, figures, searched[-1], daily, cap))
    return {"pool": pool, "risk": risk, "days": [days[0], days[-1], len(days)],
            "candidates": len(cal.sleeves), "reps": reps, "seed": seed, "climbs": climbs,
            "per_year": cal.per_year, "search": asdict(search.joined(searched)),
            "_steps": steps}  # fmt: skip


def record(root: Path, pool: str, report: Mapping[str, Any], now: datetime) -> int:
    """Write every candidate of every step of every climb as a trial of the pool.

    Args:
        root: The store's root, with the trial ledger.
        pool: The pool's name. Each cap's climb is recorded as ``<pool>-x<cap>``.
        report: The report from :func:`run`.
        now: When it ran.

    Returns:
        The number of trials written.
    """
    from open_familyoffice.evaluation.trials import Ledger

    ledger = Ledger(root)
    return sum(len(record_trials(ledger, f"{pool}-x{cap:g}", found, now))
               for cap, found in report["_steps"].items())  # fmt: skip


def dumps(report: Mapping[str, Any]) -> str:
    """The report as JSON, without its step objects.

    Args:
        report: The report from :func:`run`.

    Returns:
        The JSON text.
    """
    return json.dumps({k: v for k, v in report.items() if k != "_steps"}, indent=2) + "\n"


def published(folder: Path, pool: str) -> dict[str, Any] | None:
    """A pool's committed climb report, which its page shows (#3485).

    Args:
        folder: The folder of the recorded backtests.
        pool: The pool's name, which is its portfolio's id.

    Returns:
        The report from :func:`run`, or None for a pool with none.
    """
    path = folder / CLIMBS / f"{pool}.json"
    return json.loads(path.read_text()) if path.exists() else None
