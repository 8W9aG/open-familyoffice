"""Compare the shared pool with equal weights on every betting, contract and mixed portfolio.

Each registered portfolio of sleeves (#1709) runs three times, as ``shared_pool_study`` runs
the price portfolios (#1427). The runs are: equal weights, the shared pool of sleeves
(#3482), and the pool at a cap of half the capital. Every run has the same venue, tax regime
and bill rate, and each run is a trial in the ledger. No registered portfolio changes. The
pool mostly adds exposure (#1427), so the page also gives each pool run at the equal run's
volatility (#1429). The script writes ``docs/analyses/sleeve-pool.md`` (#1747).

Run each portfolio with ``--only <id>`` (``--list`` gives the ids; several can run at once),
then ``--page``. The store must hold the match tables, the contracts' series and the price
series that the sleeves read.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from labinacan.progress import Stages

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shared_pool_study as sps  # noqa: E402
from evaluate_sleeves import evaluate_sleeves  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.betting.betting_portfolios import PRICES, held_kind  # noqa: E402
from open_familyoffice.costs.capital import SCALED_DOWN  # noqa: E402
from open_familyoffice.evaluation.trials import Ledger  # noqa: E402
from open_familyoffice.site.labels import summary  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

PAGE = Path(__file__).resolve().parents[1] / "docs" / "analyses" / "sleeve-pool.md"
EQUAL = "equal"  # the run that the others are set against, the first of sps.variants
MATCHED = ("a year", "max drawdown")  # the columns given again at the equal run's volatility
USED = "capital used"  # a pool run's mean capital used, summed over its sleeves
# A sleeve has no gross exposure of targets, so the price study's exposure columns are left out.
COLUMNS = ("total", "a year", "volatility", "sharpe", "max drawdown", USED, SCALED_DOWN,
           *(f"{c} at equal volatility" for c in MATCHED))  # fmt: skip


def chosen(reg: units.Registry) -> list[str]:
    """The study's portfolios: every registered one whose sleeves bet or trade contracts.

    Args:
        reg: The registry.

    Returns:
        Their ids, sorted.
    """
    return sorted(p for p, unit in reg.portfolios.items() if held_kind(reg, unit) != PRICES)


def at_volatility(returns: Sequence[float], bills: Sequence[float],
                  target: float) -> list[float]:  # fmt: skip
    """The returns with their excess over the bill scaled to a target volatility (#1429).

    The scale is the target over the excess returns' standard deviation, so the Sharpe ratio
    stays the same.

    Args:
        returns: A run's returns.
        bills: The bill return of each period.
        target: The standard deviation a period to scale to.

    Returns:
        The scaled returns. They are the bills when the excess returns don't vary.

    Examples:
        >>> [round(r, 12) + 0.0 for r in at_volatility([0.03, -0.01], [0.01, 0.01], 0.01)]
        [0.02, 0.0]
        >>> at_volatility([0.01, 0.01], [0.01, 0.01], 0.05)
        [0.01, 0.01]
    """
    excess = [r - b for r, b in zip(returns, bills, strict=True)]
    spread = statistics.pstdev(excess)
    scale = target / spread if spread else 0.0
    return [b + scale * x for b, x in zip(bills, excess, strict=True)]


def ruined(run: dict[str, Any]) -> dict[str, Any]:
    """A run's numbers, with a return a year of -100% when the run lost all its capital.

    A total below -100% has no real yearly rate, so ``labels.summary`` gives a complex
    number (#3506).

    Args:
        run: The run's numbers, by column.

    Returns:
        The same numbers, but each complex yearly return is -1.

    Examples:
        >>> ruined({"total": -1.2, "a year": complex(-0.3, 0.1), "sharpe": -0.7})
        {'total': -1.2, 'a year': -1.0, 'sharpe': -0.7}
        >>> ruined({"total": 0.1, "a year": 0.02})
        {'total': 0.1, 'a year': 0.02}
    """
    out = dict(run)
    for c in ("a year", "a year at equal volatility"):
        if isinstance(out.get(c), complex):
            out[c] = -1.0
    return out


def matched(ev: Any, target: float) -> dict[str, float]:
    """A run's :data:`MATCHED` columns at a target volatility.

    Args:
        ev: The run's evaluation (``evaluation.Evaluation``).
        target: The standard deviation a period of the equal run's excess returns.

    Returns:
        Each column, by its name with " at equal volatility" after it.
    """
    returns = [float(r) for _t, r, _b in ev.series]
    bills = list(ev.bills) or [0.0] * len(returns)
    start, end = (datetime.fromisoformat(ev.series[i][0]) for i in (0, -1))
    years = max((end - start).days, 1) / sps.bt.YEAR
    got = summary(at_volatility(returns, bills, target), years, bills)
    return {f"{c} at equal volatility": got[c] for c in MATCHED}


def spread_of(ev: Any) -> float:
    """The standard deviation a period of a run's returns over the bill.

    Args:
        ev: The run's evaluation (``evaluation.Evaluation``).

    Returns:
        The standard deviation.
    """
    returns = [float(r) for _t, r, _b in ev.series]
    bills = list(ev.bills) or [0.0] * len(returns)
    return statistics.pstdev([r - b for r, b in zip(returns, bills, strict=True)])


def page(results: Mapping[str, Mapping[str, Mapping[str, Any]]], at: datetime,
         missing: Mapping[str, str]) -> str:  # fmt: skip
    """The study's page: each portfolio's runs, at their own and at equal volatility.

    Args:
        results: Each portfolio's runs, with :data:`COLUMNS`, by the portfolio's id and the
            run's name.
        at: When the runs were made.
        missing: The reason that each portfolio with no runs has none, by its id.

    Returns:
        The Markdown text.
    """
    head = ["Portfolio", "Run", *COLUMNS]
    lines = [
        "# The shared pool of sleeves against equal weights (#1747)",
        "",
        f"Run on {at.date().isoformat()} by `scripts/sleeve_pool_study.py`, on every "
        "registered betting, contract and mixed portfolio. The pool is `pooling.sleeve_pool` "
        '(#3482). The Sharpe ratio is over the bill rate, a year. "At equal volatility" '
        "scales the run's excess returns over the bill to the equal run's volatility (#1429). "
        "So the pool's extra exposure does not count as extra return. Each run is a trial in "
        "the ledger.",
        "",
        *[f"- Not run: {p}: {why}" for p, why in missing.items()],
        *([""] if missing else []),
        "| " + " | ".join(head) + " |",
        "|" + "---|" * len(head),
    ]
    # An equal run has no capital used or scaling, so those cells are NaN and print as "–".
    for pid, runs in results.items():
        for name, r in runs.items():
            cells = [sps._cell(c, r.get(c, math.nan)) for c in COLUMNS]
            lines.append(f"| {pid} | {name} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def run_one(store_root: Path, pid: str) -> dict[str, dict[str, Any]]:  # pragma: no cover
    """Run one portfolio three ways (``shared_pool_study.variants``), each kept as a trial.

    Args:
        store_root: The store, with every sleeve's data.
        pid: The portfolio's id.

    Returns:
        Each run's numbers, by the run's name.
    """
    reg = units.load()
    store, ledger, at = Store(store_root), Ledger(store_root), datetime.now(UTC)
    runs = sps.variants(reg.portfolios[pid])
    stages = Stages(len(runs))  # each run can take minutes (#1120)
    out: dict[str, dict[str, Any]] = {}
    target = math.nan
    for name, unit in runs:
        stages.next(f"{pid}: {name}")
        ev = evaluate_sleeves(reg, unit, store, at)
        ledger.add(pid, [(t, r) for t, r, _b in ev.series], at, family=f"portfolio-{pid}",
                   parameters={"weighting": unit.weighting, "cap": unit.cap or 1.0},
                   agent="sleeve_pool_study")  # fmt: skip
        target = spread_of(ev) if name == EQUAL else target
        r = sps.row(ev)
        used = r.pop(USED)
        r[USED] = sum(used.values()) if used else math.nan
        out[name] = ruined({c: r[c] for c in COLUMNS if c in r} | matched(ev, target))
    return out


def main() -> None:  # pragma: no cover (it reads the store)
    """Run the study's portfolios, one process each, then write the page from their numbers.

    ``--list`` prints the portfolios' ids. ``--only ID`` runs one portfolio and writes its
    numbers, or the reason it failed, to ``CACHE/sleeve-pool-study/<ID>.json``. ``--page``
    writes the page from every portfolio's numbers that are there.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, required=False, default=None,
                        help="the store; CACHE/sleeve-pool-store by default")  # fmt: skip
    parser.add_argument("--list", action="store_true", help="print the portfolios' ids")
    parser.add_argument("--only", action="append", default=[], metavar="ID",
                        help="run only this portfolio; once for each")  # fmt: skip
    parser.add_argument("--page", action="store_true", help="write the page from the numbers")
    args = parser.parse_args()
    from open_familyoffice.store.pullcache import CACHE

    store, folder = args.store or CACHE / "sleeve-pool-store", CACHE / "sleeve-pool-study"
    folder.mkdir(parents=True, exist_ok=True)
    ids = chosen(units.load())
    if args.list:
        print("\n".join(ids))
    for pid in args.only:
        try:
            result: dict[str, Any] = run_one(store, pid)
        except (ValueError, SystemExit) as e:
            result = {"error": str(e)}
        (folder / f"{pid}.json").write_text(json.dumps(result, indent=2, default=str))
        print(f"Wrote {folder / pid}.json")
    if args.page:
        found = {p: json.loads((folder / f"{p}.json").read_text()) for p in ids
                 if (folder / f"{p}.json").exists()}  # fmt: skip
        done = {p: r for p, r in found.items() if "error" not in r}
        missing = {p: found.get(p, {}).get("error", "not run yet") for p in ids if p not in done}
        PAGE.parent.mkdir(parents=True, exist_ok=True)
        PAGE.write_text(page(done, datetime.now(UTC), missing), encoding="utf-8")
        print(f"Wrote {PAGE} with {len(done)} of {len(ids)} portfolios")


if __name__ == "__main__":  # pragma: no cover
    main()
