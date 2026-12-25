"""Restate the in-market figures and the null of recorded backtests from their cached runs (#4221).

The in-market figures (``evaluation.in_market``) read only a finished run and its benchmark.
``scripts/rejudge.py`` refuses a record when any source file of its simulation changed since,
because the rest of the record could change too. This script changes only the in-market metrics,
the ``in_market`` section, the exposure null and the ``pool candidate`` check, so those changes
don't matter to it.
It never changes the verdict. It proves first that the cached run is the record's own run:

- the run's returns and its benchmark's are the record's series;
- the figures without the exits' costs, the formula before #4221, or the figures with them, are
  the figures that the record holds now.

It refuses every other record, and says why.

It draws the exposure null again only where the null shifts the gross exposure (#4251). A null
that shifts the weights needs the market, and so does one against a benchmark that holds
nothing. Those records keep their null: rerun them with ``scripts/backtest.py --as-of record``.

Usage::

    uv run python scripts/restate_in_market.py [--portfolios] [--dry-run] [id ...]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from itertools import pairwise
from pathlib import Path
from typing import Any

from labinacan.progress import Progress

from open_familyoffice import backtests
from open_familyoffice.evaluation import exposure_null, in_market
from open_familyoffice.evaluation.evaluation import EXPOSURES, Check, Estimate
from open_familyoffice.evaluation.exposure_benchmark import NULL_P, NULL_PCT
from open_familyoffice.phases import simulated, simulation_volume
from open_familyoffice.site.tearsheet_members import in_market_recorded

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rejudge import KINDS, folder, recorded  # noqa: E402

SAME, RESTATED, REFUSED = "same", "restated", "refused"  # an outcome's status
ORACLE = "look-ahead oracle"  # the verdict's check that the pool check reads
CLOSE = 1e-9  # the relative gap between machines' last digits of a metric
CLOSE_SECTION = 2e-6  # the same for the section, which keeps 6 significant digits
FIGURES = (in_market.IN_PERIODS, in_market.IN_RETURN, in_market.IN_BENCH_RETURN,
           in_market.IN_EXCESS, in_market.IN_SHARPE, in_market.IN_BENCH_SHARPE,
           in_market.IN_SHARPE_DIFF, in_market.IN_PSR)  # fmt: skip


@dataclass(frozen=True)
class Outcome:
    """What a restatement did to one record.

    Attributes:
        unit: The unit's id.
        status: :data:`SAME`, :data:`RESTATED` or :data:`REFUSED`.
        reason: Why it refused, or empty.
        pool: The old and the new result of the pool check, when it has one.
        returns: The old and the new in-market return.
        null: The old and the new p-value of the exposure null, when it changed.
    """

    unit: str
    status: str
    reason: str = ""
    pool: tuple[bool, bool] | None = None
    returns: tuple[float, float] | None = None
    null: tuple[float, float] | None = None

    def line(self) -> str:
        """The outcome as one line.

        Returns:
            Such as ``x: restated, in-market return 3.0 -> 2.8 bps, pool True -> False``.
        """
        parts = [self.reason] if self.reason else []
        if self.returns:
            old, new = (r * 1e4 for r in self.returns)
            parts.append(f"in-market return {old:.4g} -> {new:.4g} bps")
        if self.null:
            parts.append(f"null p {self.null[0]:.3f} -> {self.null[1]:.3f}")
        if self.pool:
            parts.append(f"pool {self.pool[0]} -> {self.pool[1]}")
        return ", ".join([f"{self.unit}: {self.status}", *parts])


def _near(old: Any, new: Any, rel: float) -> bool:
    """Whether two JSON values are the same but for the last digits of their floats.

    Args:
        old: A record's value: a number, a list of them, None or a mapping.
        new: The value to compare.
        rel: The relative gap that counts as the last digits.

    Returns:
        True when they are.
    """
    if isinstance(old, Mapping) and isinstance(new, Mapping):
        return old.keys() == new.keys() and all(_near(old[k], new[k], rel) for k in old)
    if isinstance(old, list) and isinstance(new, list):
        return len(old) == len(new) and all(map(lambda a, b: _near(a, b, rel), old, new))
    if old is None or new is None:
        return old is new
    return math.isclose(old, new, rel_tol=rel, abs_tol=1e-15)


def _section(metrics: Mapping[str, Estimate], checks: Sequence[Any]) -> dict[str, Any]:
    """The record's ``in_market`` section without the pool check's text.

    Args:
        metrics: The in-market figures and the null's.
        checks: The checks, which the section's pool result comes from.

    Returns:
        The section's numbers.
    """
    found = in_market_recorded(metrics, checks)
    return {k: v for k, v in found.items() if k != "pool_candidate"}


def _holds(record: Mapping[str, Any], figures: Mapping[str, Estimate]) -> bool:
    """Whether a record's in-market figures are these ones.

    Args:
        record: The record.
        figures: The in-market figures and the null's.

    Returns:
        True when each in-market metric and each number of the section agrees.
    """
    kept = {k: v for k, v in record["metrics"].items() if k in FIGURES}
    ours = {k: figures[k].value for k in backtests.KEPT if k in FIGURES and k in figures}
    section = {k: v for k, v in record.get(in_market.SECTION, {}).items() if k != "pool_candidate"}
    return _near(kept, ours, CLOSE) and (
        not section or _near(section, _section(figures, ()), CLOSE_SECTION)
    )


def _null(run: Any, bench: Any, exposures: Sequence[float], seed: int) -> dict[str, Estimate]:
    """The exposure null of a cached run, where it needs no market (#4251).

    Args:
        run: The record's run.
        bench: Its primary benchmark's run.
        exposures: The run's gross exposure in each period.
        seed: The evaluation's random seed.

    Returns:
        The null's percentile and p-value, or empty when the record keeps the null that it has.
    """
    if exposure_null.method(exposures) != exposure_null.EXPOSURE or not any(bench.held):
        return {}
    found = exposure_null.exposure_null(run.returns, bench.returns, exposures, run.bills, seed=seed)
    return dict(zip((NULL_PCT, NULL_P), map(Estimate, found), strict=True)) if found else {}


def restated(record: Mapping[str, Any], sim: Any, seed: int = 0) -> dict[str, Any] | str:
    """A record with the in-market figures, the null and the pool check of its own cached run.

    Args:
        record: The record, as its file holds it.
        sim: The cached bundle (``simulated.Simulated``) at the record's ``run`` time.
        seed: The evaluation's random seed (``harness.Settings``).

    Returns:
        The new record, or why the bundle's run isn't shown to be the record's.
    """
    run, bench = sim.run, sim.benchmarks[0]
    rows = zip(run.times, run.returns, bench.returns, strict=True)
    if backtests.compact(tuple(rows)) != record[backtests.SERIES]:
        return "the cached run's returns aren't the record's"
    # The oracle stays as the record has it. The null does too, unless _null draws it again.
    null = {k: Estimate(v) for k in (NULL_PCT, NULL_P)
            if (v := record["metrics"].get(k)) is not None}  # fmt: skip
    oracle = all(c["passed"] for c in record["checks"] if c["name"] == ORACLE)
    exposures = [sum(abs(w) for w in h.values()) for h in run.held]
    before = in_market.in_market(run.returns, bench.returns, exposures, run.bills)
    after = in_market.report(run, bench)
    if not (_holds(record, before | null) or _holds(record, after | null)):
        return "the cached run doesn't give the record's in-market figures"
    if null:  # a record without a null keeps none
        null |= _null(run, bench, exposures, seed)
    after |= null
    pool = in_market.pool_candidate(oracle, after)
    new = dict(record)
    new["metrics"] = {k: after[k].value if k in after else v
                      for k, v in record["metrics"].items()}  # fmt: skip
    new["checks"] = [_as_dict(pool) if c["name"] == in_market.POOL_CHECK else c
                     for c in record["checks"]]  # fmt: skip
    if in_market.SECTION in record:
        has_pool = "pool_candidate" in record[in_market.SECTION]
        new[in_market.SECTION] = in_market_recorded(after, (pool,) if has_pool else ())
    return new


def _as_dict(check: Check) -> dict[str, Any]:
    """A check as a record holds it.

    Args:
        check: The check.

    Returns:
        Its name, whether it passed and why.
    """
    return {"name": check.name, "passed": check.passed, "reason": check.reason}


def _pool(record: Mapping[str, Any]) -> bool | None:
    """Whether a record passes the pool check, or None when it has none.

    Args:
        record: The record.

    Returns:
        The check's result.
    """
    return next((c["passed"] for c in record["checks"] if c["name"] == in_market.POOL_CHECK), None)


def restate(kind: str, unit: str, base: Path = backtests.BACKTESTS, root: Path | None = None,
            write: bool = True) -> Outcome:  # fmt: skip
    """Restate one record from its cached run, and rewrite it if it changed.

    Args:
        kind: "strategies" or "portfolios".
        unit: The unit's id.
        base: The strategies' records' folder.
        root: The cache's root, or None for ``simulated.default_root``.
        write: Whether to rewrite a changed record. False only reports.

    Returns:
        What it did.
    """
    path = folder(kind, base) / f"{unit}.json"
    text = path.read_text()
    old = json.loads(text)
    if in_market.IN_RETURN not in old["metrics"]:
        return Outcome(unit, SAME, "no in-market figures")
    held = old.get(EXPOSURES)
    exits = not held or any(a > 0 >= b for a, b in pairwise(held))
    if not exits and exposure_null.method(held) != exposure_null.EXPOSURE:
        return Outcome(unit, SAME, "no exits")
    at = datetime.fromisoformat(old["run"])
    if (cached := simulated.load(kind, unit, at, root)) is None:
        return Outcome(unit, REFUSED, "no cached simulation at the record's run time", _both(old))
    new = restated(old, cached.simulated, cached.settings.seed)
    if isinstance(new, str):
        return Outcome(unit, REFUSED, new, _both(old))
    if (fresh := backtests.dumps(new)) == text:
        return Outcome(unit, SAME)
    if write:
        known = simulated.bound(kind, unit, at, text, root)
        path.write_text(fresh)
        if known:  # a record that was edited after its run stays unbound
            simulated.bind(kind, unit, at, fresh, root)
    before, after = _pool(old), _pool(new)
    pool = (before, after) if before is not None and after is not None else None
    was, now = old["metrics"], new["metrics"]
    null = (was[NULL_P], now[NULL_P]) if was.get(NULL_P) != now.get(NULL_P) else None
    name = in_market.IN_RETURN
    return Outcome(unit, RESTATED, "", pool, (was[name], now[name]), null)


def _both(record: Mapping[str, Any]) -> tuple[bool, bool] | None:
    """A refused record's pool result, as the unchanged pair of an :class:`Outcome`.

    Args:
        record: The record.

    Returns:
        The result twice, or None when the record has no pool check.
    """
    found = _pool(record)
    return None if found is None else (found, found)


def main(argv: Sequence[str] | None = None) -> int:  # pragma: no cover (the records)
    """Restate the named records, or every record of a kind, and print one line for each.

    Args:
        argv: The command line's arguments, or None for ``sys.argv``.

    Returns:
        0.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("units", nargs="*", help="the units, or none for every record")
    parser.add_argument("--portfolios", action="store_true", help="portfolios, not strategies")
    parser.add_argument("--dry-run", action="store_true", help="report, and rewrite nothing")
    args = parser.parse_args(argv)
    kind = KINDS[args.portfolios]
    ids = args.units or recorded(kind)
    bar = Progress(f"restating {kind}", len(ids))
    outcomes = []
    for unit in ids:
        outcomes.append(found := restate(kind, unit, write=not args.dry_run))
        print(found.line(), flush=True)
        bar.step()
    if not args.dry_run:  # another machine can then rejudge the new record (#3216)
        base = folder(kind, backtests.BACKTESTS)
        done = [o.unit for o in outcomes if o.status == RESTATED]
        times = [json.loads((base / f"{u}.json").read_text())["run"] for u in done]
        items = [(u, t) for u, t in zip(done, map(datetime.fromisoformat, times), strict=True)
                 if simulated.bound(kind, u, t, (base / f"{u}.json").read_text())]  # fmt: skip
        simulation_volume.share_apart(kind, items, fresh=False)
    print(", ".join(f"{sum(o.status == s for o in outcomes)} {s}"
                    for s in (SAME, RESTATED, REFUSED)))  # fmt: skip
    return 0


if __name__ == "__main__":
    sys.exit(main())
