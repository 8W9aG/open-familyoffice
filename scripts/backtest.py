"""Backtest a strategy on a local store, print its verdict and metrics, and record them.

Every strategy's PR includes this backtest (the ``work-an-issue`` skill). The maintainer asked
for it on 2026-11-29: a strategy can't be posted without a backtest. So the script writes the
results to ``backtests/<strategy>.json``, with a fingerprint of the strategy as it ran.
``tests/test_backtests.py`` fails while a registered strategy has no such file, or when the
strategy has changed since its run.

The script pulls the strategy's series into a local folder, as the hourly tick does
(:func:`tick.pull`). Then it runs the harness (:func:`harness.evaluate`) and prints the
verdict, each check, and a table of the strategy against its benchmark. Each strategy gets
its own store in the folder. Its series are pulled as daily bars, or hourly for an hourly
strategy, and the harness trades once each period of its horizon (#836). On the Volume, the
graphs pull these series daily, and a rule's windows count those bars. One shared store would
mix one ticker's hourly bars with another's daily bars, with no times in common (#840). The
folder is a scratch store, not the Modal Volume: its data stays on this machine and is never
committed.
The recorded file holds only derived results: the verdict, the checks and the metrics.

Usage::

    uv run python scripts/backtest.py <strategy> --store <scratch folder>
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).parents[1]
BACKTESTS = ROOT / "backtests"  # each strategy's recorded backtest, <id>.json
STRATEGIES = ROOT / "open_familyoffice" / "strategies"  # code of a strategy with no rule
# A year, in days, for the span of a backtest.
YEAR = 365.25
# The metrics of the harness that a record keeps, beside the table's.
KEPT = ("costs", "turnover", "mean gross exposure", "dsr", "sharpe", "sharpe, excess")


def fingerprint(unit: Any, code: Path = STRATEGIES) -> str:
    """The SHA-256 of what decides a strategy's result, so a change needs a new backtest.

    Args:
        unit: The strategy (``units.Strategy``).
        code: The folder of the strategies' modules, for a strategy with no rule.

    Returns:
        The hash of its tickers, datasets, horizon, parameters and rule. A strategy with no
        rule hashes its module's source instead of a rule.
    """
    what: dict[str, Any] = {
        "tickers": list(unit.tickers),
        "datasets": [f"{s.dataset}/{s.symbol}" for s in unit.datasets],
        "horizon": unit.horizon,
        "parameters": dict(unit.parameters),
        "rule": unit.rule,
    }
    if unit.rule is None:
        module = code / f"{unit.id.replace('-', '_')}.py"
        what["code"] = module.read_text() if module.exists() else None
    text = json.dumps(what, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def summary(returns: Sequence[float], years: float) -> dict[str, float]:
    """The metrics of one series of period returns.

    Args:
        returns: Each period's return, as a fraction.
        years: The span of the series, in years.

    Returns:
        ``total`` and ``a year`` (compounded returns), ``volatility`` and ``sharpe``
        (annualised by the periods a year), and ``max drawdown`` (the worst fall from a
        peak). Each is a fraction, and the Sharpe ratio is NaN for a series with no
        variance.

    Raises:
        ValueError: The series is empty, or the span isn't above zero.
    """
    if not returns or years <= 0:
        raise ValueError("a backtest needs at least one return over a positive span")
    equity, peak, drawdown = 1.0, 1.0, 0.0
    for r in returns:
        equity *= 1 + r
        peak = max(peak, equity)
        drawdown = min(drawdown, equity / peak - 1)
    per_year = len(returns) / years
    sd = statistics.pstdev(returns)
    mean = statistics.fmean(returns)
    return {
        "total": equity - 1,
        "a year": equity ** (1 / years) - 1,
        "volatility": sd * math.sqrt(per_year),
        "sharpe": mean / sd * math.sqrt(per_year) if sd else math.nan,
        "max drawdown": drawdown,
    }


def table(rows: Sequence[Sequence[str | float]]) -> str:
    """The strategy against its benchmark, as a Markdown table.

    Args:
        rows: The evaluation's series: each period's time, the strategy's return and the
            benchmark's return. The harness's benchmark there is buy and hold of the
            strategy's tickers, in equal shares.

    Returns:
        The table, with one row for each metric of :func:`summary`.
    """
    start, end = datetime.fromisoformat(str(rows[0][0])), datetime.fromisoformat(str(rows[-1][0]))
    years = (end - start).days / YEAR
    mine = summary([float(r[1]) for r in rows], years)
    theirs = summary([float(r[2]) for r in rows], years)
    lines = [f"{start.date()} to {end.date()}, {len(rows)} periods", "",
             "| Metric | Strategy, net | Buy and hold |", "| --- | --- | --- |"]  # fmt: skip
    for name in mine:
        if name == "sharpe":
            lines.append(f"| Sharpe ratio | {mine[name]:+.2f} | {theirs[name]:+.2f} |")
        else:
            lines.append(f"| {name.capitalize()} | {mine[name]:+.1%} | {theirs[name]:+.1%} |")
    return "\n".join(lines)


def record(unit: Any, result: Mapping[str, Any], when: datetime) -> dict[str, Any]:
    """A backtest's record: the strategy's fingerprint, the verdict, the checks and the metrics.

    Args:
        unit: The strategy (``units.Strategy``).
        result: The harness's evaluation, as ``Evaluation.to_dict`` gives it.
        when: The time of the run.

    Returns:
        The record, for ``backtests/<strategy>.json``. It holds no price or other raw data.
    """
    rows = result["series"]
    start, end = datetime.fromisoformat(rows[0][0]), datetime.fromisoformat(rows[-1][0])
    years = (end - start).days / YEAR
    return {
        "strategy": unit.id,
        "fingerprint": fingerprint(unit),
        "run": when.isoformat(),
        "start": rows[0][0],
        "end": rows[-1][0],
        "periods": len(rows),
        "verdict": result["verdict"],
        "checks": result["checks"],
        "strategy, net": summary([float(r[1]) for r in rows], years),
        "buy and hold": summary([float(r[2]) for r in rows], years),
        "metrics": {k: result["metrics"][k]["value"] for k in KEPT if k in result["metrics"]},
    }


def run(
    strategy: str, root: Path, venue: str, regime: str
) -> tuple[Any, Any]:  # pragma: no cover (network and harness)
    """Pull a strategy's series into its own store, and run the harness on them.

    Args:
        strategy: The strategy's id.
        root: The scratch folder. The strategy's store is its subfolder ``<strategy>``.
        venue: The cost model's venue, a key of ``costs.VENUES``.
        regime: The tax regime's code.

    Returns:
        The strategy (``units.Strategy``) and its evaluation.

    Raises:
        SystemExit: The strategy has neither a rule nor code.
    """
    from open_familyoffice import units
    from open_familyoffice.cash import RISK_FREE
    from open_familyoffice.costs import VENUES
    from open_familyoffice.fetchers import FETCHERS
    from open_familyoffice.harness import Settings, evaluate
    from open_familyoffice.store import Store
    from open_familyoffice.strategies import reads, targets_for
    from open_familyoffice.tick import pull

    registry = units.load()
    unit = registry.strategies[strategy]
    code = targets_for(unit)
    if code is None:
        raise SystemExit(f"{strategy} has no rule, and no code in strategies/")
    # Every series it reads, such as a ticker's filings beside its prices, as the CLI does.
    sources = [*reads(registry, unit), RISK_FREE]
    store = Store(root / strategy)
    # Daily bars, as on the Volume, or hourly for an hourly strategy. The bill rate is daily.
    bars = "hourly" if unit.horizon == "hourly" else "daily"
    horizons = {s: bars for s in sources} | {RISK_FREE: "daily"}
    print(pull(store, FETCHERS, horizons, datetime.now(UTC)))
    records = {s: store.records(s) for s in sources}
    result = evaluate(registry, records, unit, code, datetime.now(UTC),
                      Settings(VENUES[venue], regime))  # fmt: skip
    store.evaluate(result)
    return unit, result


def main() -> None:  # pragma: no cover (it pulls from the network and runs the harness)
    """Run the backtest, print the results, and record them in ``backtests/``."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("strategy")
    parser.add_argument("--store", type=Path, required=True, help="a scratch folder")
    parser.add_argument("--venue", default="ibkr-us-stocks")
    parser.add_argument("--regime", default="uk")
    args = parser.parse_args()
    unit, result = run(args.strategy, args.store, args.venue, args.regime)
    # Print what the PR's body reports (the work-an-issue skill). Then record it, since no
    # strategy may be posted without a backtest (tests/test_backtests.py).
    print(f"{args.strategy}: {result.verdict}")
    for check in result.checks:
        print(f"  {'pass' if check.passed else 'fail'}  {check.name}: {check.reason}")
    print()
    done = result.to_dict()
    print(table(done["series"]))
    kept = record(unit, done, datetime.now(UTC))
    for name, value in kept["metrics"].items():
        print(f"{name}: {value:.4g}")
    BACKTESTS.mkdir(exist_ok=True)
    path = BACKTESTS / f"{args.strategy}.json"
    path.write_text(json.dumps(kept, indent=2) + "\n")
    print(f"recorded in {path.relative_to(ROOT)}: commit it with the strategy")


if __name__ == "__main__":
    main()
