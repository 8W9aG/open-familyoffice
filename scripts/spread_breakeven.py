"""Find the multiple of the S&P 100 stocks' quoted spreads at which each verdict changes (#2363).

#2302 gives each S&P 100 stock one quoted spread from 2013 (``scripts/sp100_spreads.py``).
Spreads widen in a crisis and on days with news, so one value is too low in some months. This
script asks how much wider every spread must be before a verdict changes. It runs a strategy on
a copy of the registry, in which each of these quotes is multiplied by k. The run is at the time
of the strategy's own record, so it reads the same data as the record.

- A candidate or a paper trade: k doubles from 1 until the verdict is ``rejected``, up to
  :data:`TOP`. Then k is bisected until the two ends differ by :data:`TOLERANCE` or less, as
  a share.
- A rejected strategy: k = 0 runs first. If the strategy is still rejected with no spread on
  these stocks, its verdict does not depend on the spread. Otherwise k is bisected on [0, 1].

The DSR of a family member reads the other members' records at k = 1. A run at k = 1 comes
first. If its verdict is not the record's, the search stops. The record is then stale, for
example after a change to the harness, and needs ``scripts/backtest.py`` first.

Usage::

    uv run python scripts/spread_breakeven.py [strategy ...]

With no strategy, it runs every strategy with a recorded backtest that holds one of these
stocks. It writes :data:`OUT`.
"""

from __future__ import annotations

import argparse
import copy
import dataclasses
import json
import math
import statistics
import sys
from collections.abc import Callable, Iterable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sp100_spreads import SEC_PAGE, STUDY  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "docs" / "analyses" / "spread-breakeven.jsonl"
SOURCES = frozenset({SEC_PAGE, STUDY})  # the quotes that #2302 wrote
REJECTED = "rejected"  # "candidate" and "paper trade" both pass (verdict.py)
TOP = 32.0  # this repo's choice: the largest multiple tried
TOLERANCE = 0.1  # this repo's choice: the ends of the search differ by 10% or less


@dataclasses.dataclass(frozen=True)
class Search:
    """Where a verdict changes, and every multiple tried.

    Attributes:
        holds: The multiple nearest the change at which the recorded verdict still holds, or
            None if the verdict holds at every multiple tried.
        changes: The multiple nearest the change at which the verdict differs, or None if it
            never differs.
        tried: Each multiple tried, and whether the strategy was a candidate at it, in order.
    """

    holds: float | None
    changes: float | None
    tried: tuple[tuple[float, bool], ...]


def search(passes: Callable[[float], bool], candidate: bool, top: float = TOP,
           tolerance: float = TOLERANCE) -> Search:  # fmt: skip
    """Find the multiple of the quotes at which a verdict changes.

    Args:
        passes: Whether the strategy is a candidate at a multiple.
        candidate: Whether its recorded verdict, at a multiple of 1, is ``candidate``.
        top: The largest multiple tried for a candidate.
        tolerance: The bisection stops when the ends differ by this share of the larger one.

    Returns:
        The search. For a candidate, the verdict holds at ``holds`` and is rejected at
        ``changes``. For a rejected strategy, it is a candidate at ``changes`` and rejected at
        ``holds``.

    Examples:
        >>> found = search(lambda k: k < 5, True)
        >>> found.holds, found.changes, len(found.tried)
        (4.5, 5.0, 6)
    """
    tried: list[tuple[float, bool]] = []

    def at(k: float) -> bool:
        """Whether the strategy passes at a multiple, kept in ``tried``.

        Args:
            k: The multiple.

        Returns:
            Whether the strategy is a candidate or a paper trade at k.
        """
        tried.append((k, outcome := passes(k)))
        return outcome

    if candidate:
        # The record passes at k = 1. Double k to find a multiple at which it is rejected.
        holds, k = 1.0, 2.0
        while at(k):
            holds, k = k, k * 2
            if k > top:
                return Search(holds, None, tuple(tried))
        changes = k
    else:
        # A rejected record that is still rejected with no spread doesn't depend on the spread.
        if not at(0.0):
            return Search(None, None, tuple(tried))
        changes, holds = 0.0, 1.0
    # The verdict holds at one end and changes at the other. Halve the gap between them.
    while abs(holds - changes) > tolerance * max(holds, changes):
        mid = (holds + changes) / 2
        if at(mid) == candidate:
            holds = mid
        else:
            changes = mid
    return Search(holds, changes, tuple(tried))


def quoted(registry: Any, tickers: Iterable[str]) -> list[float]:
    """The quotes from #2302 among some tickers, in basis points.

    Args:
        registry: The registry (``units.Registry``).
        tickers: The tickers' ids.

    Returns:
        Each ticker's quote, where it has one from :data:`SOURCES`.
    """
    spreads = (registry.tickers[t].spread for t in tickers)
    return [s.bps for s in spreads if s is not None and s.source in SOURCES]


def scaled(registry: Any, k: float) -> Any:
    """A copy of the registry in which each quote from #2302 is multiplied by k.

    Args:
        registry: The registry (``units.Registry``).
        k: The multiple, 0 or more.

    Returns:
        The copy. The registry given doesn't change.
    """
    out = copy.copy(registry)
    out.tickers = dict(registry.tickers)
    for tid, ticker in registry.tickers.items():
        if ticker.spread is not None and ticker.spread.source in SOURCES:
            # A multiple of 0 keeps a tiny quote, because a quote must be positive (quotes.py).
            spread = dataclasses.replace(ticker.spread, bps=max(ticker.spread.bps * k, 1e-9))
            out.tickers[tid] = dataclasses.replace(ticker, spread=spread)
    return out


def affected(registry: Any, folder: Path) -> list[str]:
    """Every strategy with a recorded backtest that holds a stock with a quote from #2302.

    Args:
        registry: The registry (``units.Registry``).
        folder: The folder of the backtest records.

    Returns:
        The strategies' ids, in order.
    """
    held = (s for s in registry.strategies.values() if quoted(registry, s.tickers))
    return sorted(s.id for s in held if (folder / f"{s.id}.json").exists())


def _rounded(value: float | None) -> float | None:
    """A value to 3 decimals, or None for no value or one that is not finite.

    Args:
        value: The value, or None.

    Returns:
        The rounded value, or None. JSON has no NaN, such as the Sharpe ratio of a book that
        never trades.
    """
    return None if value is None or not math.isfinite(value) else round(value, 3)


def row(strategy: str, verdict: str, bps: float, found: Search,
        runs: dict[float, dict[str, Any]]) -> dict[str, Any]:  # fmt: skip
    """One strategy's row in :data:`OUT`.

    Args:
        strategy: The strategy's id.
        verdict: Its recorded verdict.
        bps: The median quote of its stocks, in basis points.
        found: The search.
        runs: Each multiple's verdict, net Sharpe ratio and DSR.

    Returns:
        The row.
    """
    return {
        "strategy": strategy,
        "verdict": verdict,
        "median quote, bp": round(bps, 2),
        "holds at": found.holds,
        "changes at": found.changes,
        "runs": [{"k": k, **runs[k]} for k, _ in found.tried],
    }


def change(row: dict[str, Any]) -> str:
    """Where a strategy's verdict changes, for the page's table.

    Args:
        row: A row of :data:`OUT`.

    Returns:
        The text, such as "5× (holds at 4.5×)".
    """
    if row["changes at"] is None:
        return "never: rejected at 0×" if row["verdict"] == REJECTED else f"above {TOP:g}×"
    return f"{row['changes at']:g}× (holds at {row['holds at']:g}×)"


def table(rows: Iterable[dict[str, Any]]) -> str:
    """The page's table: each strategy, its verdict and where the verdict changes.

    Args:
        rows: The rows of :data:`OUT`.

    Returns:
        The Markdown table. The passing strategies come first, then the rejected ones, each in
        id order.
    """
    head = (
        "Strategy",
        "Verdict at 1×",
        "Median quote",
        "Verdict changes at",
        "Sharpe, DSR at last k",
    )
    lines = ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
    for r in sorted(rows, key=lambda r: (r["verdict"] == REJECTED, r["strategy"])):
        last = r["runs"][-1]
        sharpe = "n/a" if last["sharpe"] is None else f"{last['sharpe']:+.2f}"
        dsr = "n/a" if last["dsr"] is None else f"{last['dsr']:.3f}"
        lines.append(f"| `{r['strategy']}` | {r['verdict']} | {r['median quote, bp']:g} bp | "
                     f"{change(r)} | {sharpe}, {dsr} at {last['k']:g}× |")  # fmt: skip
    return "\n".join(lines) + "\n"


def main() -> None:  # pragma: no cover (network and harness)  # long-function: CLI, then a loop
    """Search each strategy, and write :data:`OUT`."""
    from backtest import failed_reads, pull_strategy, record
    from labinacan.progress import Progress

    from open_familyoffice import units
    from open_familyoffice.backtests import BACKTESTS, NET, recorded_family
    from open_familyoffice.costs.costs import VENUES
    from open_familyoffice.data.markets.fetchers import FETCHERS
    from open_familyoffice.evaluation.harness import Settings, evaluate
    from open_familyoffice.store.pullcache import CACHE
    from open_familyoffice.store.store import Store
    from open_familyoffice.strategies import filed, records, targets_for

    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("strategies", nargs="*", help="strategy ids; every affected one if none")
    parser.add_argument("--venue", default="ibkr-us-stocks")
    parser.add_argument("--regime", default="uk")
    parser.add_argument("--out", type=Path, default=OUT, help="the file of results")
    args = parser.parse_args()
    registry = units.load()
    settings = Settings(VENUES[args.venue], args.regime)
    targets = args.strategies or affected(registry, BACKTESTS)
    out: Path = args.out
    lines = out.read_text().splitlines() if out.exists() else []
    rows = {(r := json.loads(line))["strategy"]: r for line in lines}
    bar = Progress("strategies searched", len(targets))  # (#1120)
    for strategy in targets:
        recorded = json.loads((BACKTESTS / f"{strategy}.json").read_text())
        at = datetime.fromisoformat(recorded["run"])
        unit = registry.strategies[strategy]
        # One pull serves every multiple. The family is read on the registry as it is, because
        # the multiple changes each record's context fingerprint. The pull runs now, not at
        # ``at``, or its bars look known at ``at`` (#2834).
        statuses = pull_strategy(registry, unit, CACHE, FETCHERS, datetime.now(UTC))
        failed = failed_reads(statuses, [*unit.datasets, *filed(registry, unit)], unit.horizon)
        if failed:
            raise SystemExit(f"{strategy}: the pull failed for {', '.join(failed)}; rerun")
        data = records(registry, Store(CACHE / strategy), [unit])
        family, code = recorded_family(registry, unit), targets_for(unit)
        runs: dict[float, dict[str, Any]] = {}

        def passes(k: float, unit: Any = unit, at: datetime = at, data: Any = data,
                   family: Any = family, code: Any = code,
                   runs: dict[float, dict[str, Any]] = runs) -> bool:  # fmt: skip
            result = evaluate(scaled(registry, k), data, unit, code, at, settings, family=family)
            kept = record(unit, result.to_dict(), at)
            runs[k] = {"verdict": kept["verdict"], "sharpe": _rounded(kept[NET]["sharpe"]),
                       "dsr": _rounded(kept["metrics"].get("dsr"))}  # fmt: skip
            print(f"{unit.id} k={k:g}: {runs[k]}", file=sys.stderr, flush=True)
            return kept["verdict"] != REJECTED

        if passes(1.0) != (recorded["verdict"] != REJECTED):
            raise SystemExit(
                f"{strategy}: k=1 gives {runs[1.0]['verdict']}, the record "
                f"{recorded['verdict']}; run scripts/backtest.py {strategy} first"
            )
        bps = statistics.median(quoted(registry, unit.tickers))
        found = search(passes, recorded["verdict"] != REJECTED)
        rows[strategy] = row(strategy, recorded["verdict"], bps, found, runs)
        out.write_text("".join(json.dumps(rows[s]) + "\n" for s in sorted(rows)))
        bar.step()


if __name__ == "__main__":
    main()
