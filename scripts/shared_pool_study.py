"""Compare the shared pool with equal weights on every price portfolio (#1427).

Each registered portfolio that trades prices runs three times through
``portfolios.evaluate_portfolio``, and so does one portfolio of event strategies. The runs
are: equal weights, the shared pool, and the shared pool at a cap of half the capital.
Every run has the same venue, tax regime and bill rate, and each run is a trial in the
ledger. No registered portfolio changes. The script writes ``docs/analyses/shared-pool.md``.

Run ``--pull`` once, then each portfolio with ``--only <id>`` (``--list`` gives the ids;
several can run at once), then ``--page``.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from labinacan.progress import Stages

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backtest as bt  # noqa: E402
import backtest_portfolios as bp  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs.capital import CAPITAL_USED, SCALED_DOWN  # noqa: E402
from open_familyoffice.costs.costs import VENUES  # noqa: E402
from open_familyoffice.evaluation.harness import Settings  # noqa: E402
from open_familyoffice.evaluation.trials import Ledger  # noqa: E402
from open_familyoffice.portfolios import evaluate_portfolio  # noqa: E402
from open_familyoffice.site.labels import summary  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.strategies import records as strategy_records  # noqa: E402
from open_familyoffice.strategies import targets_for  # noqa: E402
from open_familyoffice.units import SHARED_POOL, Holding, Portfolio  # noqa: E402

PAGE = Path(__file__).resolve().parents[1] / "docs" / "analyses" / "shared-pool.md"
# Daily event strategies, each in the market on 3% to 18% of days in its own backtest.
EVENTS = ("pre-fomc-drift", "equity-turn-of-month", "treasury-month-end-tlt",
          "crypto-turn-of-month")  # fmt: skip
EVENT_ID = "study-event-days"
HALF = 0.5  # the cap of the third run: no strategy takes more than half the capital
VOL_TARGET = bp.CLIMB_RISK_ANN  # the risk target that the realised volatility is set against
IDLE = 1e-12  # a member's return this close to the bill rate is a period out of the market
COLUMNS = ("total", "a year", "volatility", "sharpe", "max drawdown", "capital efficiency",
           "mean gross exposure", SCALED_DOWN)  # fmt: skip


def event_portfolio(ids: Sequence[str] = EVENTS) -> Portfolio:
    """The study's own portfolio of event strategies, with equal weights.

    Args:
        ids: The strategies, by id.

    Returns:
        The portfolio. It is not in the registry.
    """
    return Portfolio(EVENT_ID, "Event days", "Daily event strategies (#1427).", "prelive",
                     tuple(Holding(s, None) for s in ids))  # fmt: skip


def variants(p: Portfolio) -> list[tuple[str, Portfolio]]:
    """The three runs of a portfolio: equal weights, the shared pool, and the pool capped.

    Args:
        p: The portfolio, with any weighting.

    Returns:
        Each run's name and its portfolio, in that order.
    """
    plain = tuple(Holding(h.strategy, None) for h in p.holdings)
    equal = replace(p, holdings=plain, weighting="equal", window=None, cap=None)
    pool = replace(equal, weighting=SHARED_POOL)
    return [("equal", equal), (SHARED_POOL, pool), (f"{SHARED_POOL} cap {HALF:g}",
                                                    replace(pool, cap=HALF))]  # fmt: skip


def active(members: Mapping[str, Sequence[float]], bills: Sequence[float]) -> list[int]:
    """How many strategies are in the market in each period, from their returns alone.

    A strategy out of the market holds cash, so its return is the bill rate.

    Args:
        members: Each strategy's returns alone, by its id.
        bills: Each period's bill return, on the same periods, or none for 0.

    Returns:
        One count per period.

    Examples:
        >>> active({"a": [0.01, 0.0], "b": [0.0, 0.0]}, [])
        [1, 0]
    """
    n = len(next(iter(members.values()), ()))
    rate = list(bills) or [0.0] * n
    return [sum(abs(rs[k] - rate[k]) > IDLE for rs in members.values()) for k in range(n)]


def vol_by_active(returns: Sequence[float], counts: Sequence[int],
                  per_year: float) -> dict[int, float]:  # fmt: skip
    """The realised volatility a year, over the periods with each number of active strategies.

    Args:
        returns: The portfolio's returns.
        counts: How many strategies are active in each period (:func:`active`).
        per_year: The periods a year.

    Returns:
        The volatility, by the number active. A number with fewer than 2 periods is left out.

    Examples:
        >>> vol_by_active([0.01, -0.01, 0.0, 0.0, 0.5], [1, 1, 0, 0, 2], 1.0)
        {0: 0.0, 1: 0.01}
    """
    out = {}
    for c in sorted(set(counts)):
        part = [r for r, k in zip(returns, counts, strict=True) if k == c]
        if len(part) >= 2:
            out[c] = statistics.pstdev(part) * math.sqrt(per_year)
    return out


def row(ev: Any) -> dict[str, Any]:
    """One run's numbers: its summary over the bills, its capital use and its volatility.

    Args:
        ev: The run's evaluation (``evaluation.Evaluation``).

    Returns:
        :data:`COLUMNS`, "capital used" by strategy (for a shared pool), and "vol by
        active": the volatility by the number of strategies active.
    """
    returns = [float(r) for _t, r, _b in ev.series]
    start, end = (datetime.fromisoformat(ev.series[i][0]) for i in (0, -1))
    years = max((end - start).days, 1) / bt.YEAR
    bills = list(ev.bills)
    out: dict[str, Any] = summary(returns, years, bills)
    got = {k: v.value for k, v in ev.metrics.items()}
    out |= {k: got.get(k, math.nan) for k in COLUMNS if k not in out}
    out["capital used"] = {k.removeprefix(CAPITAL_USED): v for k, v in got.items()
                           if k.startswith(CAPITAL_USED)}  # fmt: skip
    counts = active(ev.members, bills)
    out["vol by active"] = vol_by_active(returns, counts, len(returns) / years)
    return out


def _cell(name: str, value: float) -> str:
    """A number for the page's table.

    Args:
        name: The column, of :data:`COLUMNS`.
        value: The number.

    Returns:
        The text: a ratio for the Sharpe ratio, a percentage for the others, "–" for NaN.
    """
    if math.isnan(value):
        return "–"
    return f"{value:.2f}" if name == "sharpe" else f"{value:.1%}"


def page(results: Mapping[str, Mapping[str, Mapping[str, Any]]], at: datetime,
         missing: Sequence[str] = ()) -> str:  # fmt: skip
    """The study's page: one table row for each run of each portfolio, then the volatility.

    Args:
        results: Each portfolio's runs (:func:`row`), by the portfolio's id and the run's name.
        at: When the runs were made.
        missing: The portfolios whose runs had not ended, which the page names.

    Returns:
        The Markdown text.
    """
    head = ["Portfolio", "Run", *COLUMNS]
    lines = [
        "# The shared pool against equal weights (#1427)",
        "",
        f"Run on {at.date().isoformat()} by `scripts/shared_pool_study.py`, net of costs, at "
        "the IBKR US stocks venue. The returns are before UK tax, which only the verdict's check "
        "of the excess applies. The Sharpe ratio is over the bill rate, a year. "
        f"`{EVENT_ID}` is the study's own portfolio of {', '.join(EVENTS)}. It is not in the "
        "registry. Each run is a trial in the ledger.",
        "",
        *([f"Not run to the end yet: {', '.join(missing)}.", ""] if missing else []),
        "| " + " | ".join(head) + " |",
        "|" + "---|" * len(head),
    ]
    for pid, runs in results.items():
        for name, r in runs.items():
            cells = [_cell(c, r[c]) for c in COLUMNS]
            lines.append(f"| {pid} | {name} | " + " | ".join(cells) + " |")
    lines += ["", f"## Realised volatility a year, by the number of strategies active "
              f"(target {VOL_TARGET:.0%})", ""]  # fmt: skip
    for pid, runs in results.items():
        for name, r in runs.items():
            vols = ", ".join(f"{k}: {v:.1%}" for k, v in r["vol by active"].items())
            lines.append(f"- {pid}, {name}: {vols or '–'}")
    return "\n".join(lines) + "\n"


def portfolios(reg: units.Registry) -> dict[str, Portfolio]:
    """The study's portfolios: every registered one that trades prices, and the event one.

    Args:
        reg: The registry.

    Returns:
        Each portfolio, by its id, in the page's order.
    """
    return {**{p: reg.portfolios[p] for p in bp.chosen(reg)}, EVENT_ID: event_portfolio()}


def run_one(  # pragma: no cover (it reads the store)
    store_root: Path, pid: str, venue: str = "ibkr-us-stocks", regime: str = "uk"
) -> dict[str, dict[str, Any]]:
    """Run one portfolio three ways (:func:`variants`), and keep each run as a trial.

    Each portfolio reads its own records, because two portfolios can read GLD at two
    horizons, which one read can't mix (#840).

    Args:
        store_root: The local store, filled with the strategies' series.
        pid: The portfolio's id, of :func:`portfolios`.
        venue: The cost model's venue.
        regime: The tax regime.

    Returns:
        Each run's numbers (:func:`row`), by the run's name.
    """
    reg = units.load()
    p = portfolios(reg)[pid]
    store, ledger = Store(store_root), Ledger(store_root)
    settings, at = Settings(VENUES[venue], regime, seed=0), datetime.now(UTC)
    held = [reg.strategies[h.strategy] for h in p.holdings]
    recs = strategy_records(reg, store, held)
    targets = {s.id: targets_for(s) for s in held}
    stages = Stages(3)  # each run can take minutes (#1120)
    out: dict[str, dict[str, Any]] = {}
    for name, unit in variants(p):
        stages.next(f"{pid}: {name}")
        ev = evaluate_portfolio(reg, recs, unit, targets, at, settings)
        ledger.add(pid, [(t, r) for t, r, _b in ev.series], at, family=f"portfolio-{pid}",
                   parameters={"weighting": unit.weighting, "cap": unit.cap or 1.0},
                   agent="shared_pool_study")  # fmt: skip
        out[name] = row(ev)
    return out


def main() -> None:  # pragma: no cover (it reads the store)
    """Run the study's portfolios, one process each, then write the page from their numbers.

    ``--list`` prints the portfolios' ids. ``--only ID`` runs one portfolio and writes its
    numbers to ``CACHE/shared-pool-study/<ID>.json``, so several can run at once.
    ``--page`` writes the page from every portfolio's numbers that are there.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, default=None,
                        help="the store; CACHE/portfolios by default (#1093)")  # fmt: skip
    parser.add_argument("--pull", action="store_true", help="fill the store from the network first")
    parser.add_argument("--list", action="store_true", help="print the portfolios' ids")
    parser.add_argument("--only", action="append", default=[], metavar="ID",
                        help="run only this portfolio; once for each")  # fmt: skip
    parser.add_argument("--page", action="store_true", help="write the page from the numbers")
    args = parser.parse_args()
    from open_familyoffice.store.pullcache import CACHE

    store, folder = args.store or CACHE / "portfolios", CACHE / "shared-pool-study"
    folder.mkdir(parents=True, exist_ok=True)
    ids = list(portfolios(units.load()))
    if args.list:
        print("\n".join(ids))
    if args.pull:
        bp.pull_held(store, EVENTS)
    for pid in args.only:
        result = run_one(store, pid)
        (folder / f"{pid}.json").write_text(json.dumps(result, indent=2, default=str))
        print(f"Wrote {folder / pid}.json")
    if args.page:
        done = {p: json.loads((folder / f"{p}.json").read_text()) for p in ids
                if (folder / f"{p}.json").exists()}  # fmt: skip
        PAGE.parent.mkdir(parents=True, exist_ok=True)
        missing = [p for p in ids if p not in done]
        PAGE.write_text(page(done, datetime.now(UTC), missing), encoding="utf-8")
        print(f"Wrote {PAGE} with {len(done)} of {len(ids)} portfolios")


if __name__ == "__main__":  # pragma: no cover
    main()
