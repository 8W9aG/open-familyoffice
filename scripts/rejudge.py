"""Judge recorded backtests again from their cached simulations, with no new simulation (#3196).

A backtest caches its simulate phase (``open_familyoffice.simulated``). Some changes touch
only the judging, such as the tax, a harness check, the verdict or a protocol bump. After one,
this script judges each record again from that cache and rewrites it. It prints which
verdicts and checks changed. It refuses a record, and says why, when only a full rerun can
give it:

- no cached simulation exists at the record's ``run`` time;
- the unit's spec or its cost context changed;
- a source file that the simulation used changed;
- the record is not the one that the cached simulation made (``simulated.bind``), such as a
  record from another machine's run;
- the new verdict is "paper trade" and the suspect-bar reruns were never simulated.

Usage::

    uv run python scripts/rejudge.py <strategy> [more ...] [--dry-run]
    uv run python scripts/rejudge.py --all [--portfolios] [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from labinacan.progress import Progress

from open_familyoffice import backtests
from open_familyoffice.phases import simulated

sys.path.insert(0, str(Path(__file__).resolve().parent))
from backtest import record  # noqa: E402
from portfolio_record import portfolio_record  # noqa: E402

KINDS = ("strategies", "portfolios")
SAME, REWRITTEN, REFUSED = "same", "rewritten", "refused"  # an outcome's status


@dataclass(frozen=True)
class Outcome:
    """What a rejudge did to one record.

    Attributes:
        unit: The unit's id.
        status: :data:`SAME`, :data:`REWRITTEN` or :data:`REFUSED`.
        reason: Why it refused, or empty.
        verdicts: The old and the new verdict, when they differ.
        checks: The checks whose result or reason changed, came or went, by name.
    """

    unit: str
    status: str
    reason: str = ""
    verdicts: tuple[str, str] | None = None
    checks: tuple[str, ...] = ()

    def line(self) -> str:
        """The outcome as one line.

        Returns:
            Such as ``spy-trend: rewritten, verdict reject -> paper trade, checks: tax``.
        """
        if self.status == REFUSED:
            return f"{self.unit}: refused, {self.reason}"
        parts = [f"verdict {self.verdicts[0]} -> {self.verdicts[1]}"] if self.verdicts else []
        parts += [f"checks: {', '.join(self.checks)}"] if self.checks else []
        return ", ".join([f"{self.unit}: {self.status}", *parts])


def changed_checks(old: Sequence[Mapping[str, Any]],
                   new: Sequence[Mapping[str, Any]]) -> tuple[str, ...]:  # fmt: skip
    """The checks whose result or reason differs between two records.

    Args:
        old: The record's checks, each with a name, whether it passed and why.
        new: The rejudged record's checks.

    Returns:
        Each such check's name, once, in the new record's order and then the old one's.
    """
    before = {c["name"]: (c["passed"], c["reason"]) for c in old}
    after = {c["name"]: (c["passed"], c["reason"]) for c in new}
    names = dict.fromkeys([*after, *before])
    return tuple(n for n in names if before.get(n) != after.get(n))


def folder(kind: str, base: Path) -> Path:
    """The folder of one kind's records.

    Args:
        kind: "strategies" or "portfolios".
        base: The strategies' records' folder (``backtests.BACKTESTS``).

    Returns:
        ``base`` for strategies, ``base/portfolios`` for portfolios.
    """
    return base if kind == "strategies" else base / backtests.PORTFOLIO_BACKTESTS.name


def _refusal(cached: simulated.Cached, registry: Any, kind: str, unit: str) -> str:
    """Why a cached simulation can't judge the unit now, or empty when it can.

    Args:
        cached: The cache file's content.
        registry: The registry.
        kind: "strategies" or "portfolios".
        unit: The unit's id.

    Returns:
        The reason, or "".
    """
    fingerprint, context = simulated.unit_keys(registry, kind, unit)
    if cached.fingerprint != fingerprint:
        return "its spec changed since the simulation"
    if cached.context != context:
        return "its cost context changed since the simulation"
    if changed := simulated.stale(cached.sources):
        return f"simulation code changed: {', '.join(changed)}"
    return ""


def _judged(cached: simulated.Cached, registry: Any, kind: str, unit: str,
            base: Path) -> dict[str, Any]:  # fmt: skip
    """The record that the cached simulation gives when judged now.

    Args:
        cached: The cache file's content.
        registry: The registry.
        kind: "strategies" or "portfolios".
        unit: The unit's id.
        base: The strategies' records' folder, for a family's other members.

    Returns:
        The new record.
    """
    from open_familyoffice.phases.strategy_phases import judged_strategy
    from open_familyoffice.portfolios import judged_portfolio

    sim, settings = cached.simulated, cached.settings
    if kind == "strategies":
        strategy = registry.strategies[unit]
        family = backtests.recorded_family(registry, strategy, base)
        e = judged_strategy(sim, registry, strategy, sim.at, settings, family)
        return record(strategy, e.to_dict(), sim.at, registry)
    portfolio = registry.portfolios[unit]
    e = judged_portfolio(sim, registry, portfolio, sim.at, settings)
    return portfolio_record(registry, portfolio, e, sim.at)


def rejudge(registry: Any, kind: str, unit: str, base: Path = backtests.BACKTESTS,
            root: Path | None = None, write: bool = True) -> Outcome:  # fmt: skip
    """Judge one record again from its cached simulation, and rewrite it if it changed.

    Args:
        registry: The registry.
        kind: "strategies" or "portfolios".
        unit: The unit's id.
        base: The strategies' records' folder (``backtests.BACKTESTS``).
        root: The cache's root, or None for ``simulated.default_root``.
        write: Whether to rewrite a changed record. False only reports.

    Returns:
        What it did.
    """
    path = folder(kind, base) / f"{unit}.json"
    if not path.is_file():
        return Outcome(unit, REFUSED, "no record")
    text = path.read_text()
    old, at = json.loads(text), datetime.fromisoformat(json.loads(text)["run"])
    cached = simulated.load(kind, unit, at, root)
    if cached is None:
        return Outcome(unit, REFUSED, "no cached simulation at the record's run time")
    if not simulated.bound(kind, unit, at, text, root):
        return Outcome(unit, REFUSED, "its record isn't the one made from the cached simulation")
    if reason := _refusal(cached, registry, kind, unit):
        return Outcome(unit, REFUSED, reason)
    try:
        new = _judged(cached, registry, kind, unit, base)
    except (simulated.Unsimulated, ValueError) as error:  # ValueError: a family member's record
        return Outcome(unit, REFUSED, str(error))
    if (fresh := backtests.dumps(new)) == text:
        return Outcome(unit, SAME)
    if write:
        path.write_text(fresh)
        simulated.bind(kind, unit, at, fresh, root)  # the new record is the bundle's now
    verdicts = (old["verdict"], new["verdict"]) if old["verdict"] != new["verdict"] else None
    return Outcome(unit, REWRITTEN, "", verdicts, changed_checks(old["checks"], new["checks"]))


def recorded(kind: str, base: Path = backtests.BACKTESTS) -> list[str]:
    """Every unit of one kind with a record.

    Args:
        kind: "strategies" or "portfolios".
        base: The strategies' records' folder.

    Returns:
        The ids, sorted.
    """
    return sorted(p.stem for p in folder(kind, base).glob("*.json"))


def main(argv: Sequence[str] | None = None) -> int:  # pragma: no cover (the registry)
    """Rejudge the named records, or every record, and print one line for each.

    Args:
        argv: The command line's arguments, or None for ``sys.argv``.

    Returns:
        0, or 1 when any record was refused.
    """
    from open_familyoffice import units

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("units", nargs="*", help="the strategies or portfolios to rejudge")
    parser.add_argument("--all", action="store_true", help="every record of the kind")
    parser.add_argument("--portfolios", action="store_true", help="portfolios, not strategies")
    parser.add_argument("--dry-run", action="store_true", help="report, and rewrite nothing")
    args = parser.parse_args(argv)
    kind = KINDS[args.portfolios]
    if not args.all and not args.units:
        parser.error("name the units, or pass --all")
    registry = units.load()
    ids = recorded(kind) if args.all else args.units
    bar = Progress(f"rejudging {kind}", len(ids))  # (#1120)
    outcomes = []
    for unit in ids:
        outcomes.append(found := rejudge(registry, kind, unit, write=not args.dry_run))
        if found.status != SAME or not args.all:
            print(found.line(), flush=True)
        bar.step()
    counts = {s: sum(o.status == s for o in outcomes) for s in (SAME, REWRITTEN, REFUSED)}
    print(", ".join(f"{n} {s}" for s, n in counts.items()))
    return int(counts[REFUSED] > 0)


if __name__ == "__main__":
    sys.exit(main())
