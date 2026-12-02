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
folder is a local store, not the Modal Volume: its data stays on this machine and is never
committed. By default it is ``pullcache.CACHE``, so a rerun fetches only what is new. Each
series comes through one shared cache that every strategy reads (#1093). ``--fresh`` empties
the shared cache first.
With Modal credentials, a series the shared cache lacks is first copied from the Volume, read
only, with its as-of times (``volume_seed``, #1108). Then only what is newer comes from the
provider.
The recorded file holds only derived results: the verdict, the checks and the metrics.

Usage::

    uv run python scripts/backtest.py <strategy> [--store <folder>] [--fresh]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from open_familyoffice.backtests import (
    BACKTESTS,
    BENCHMARK,
    BILLS,
    DIGITS,
    KEPT,
    NET,
    ONE_OVER_N,
    SERIES,
    compact,
    context_fingerprint,
    dumps,
    fingerprint,
    recorded_family,
    rows,
    with_split,
)
from open_familyoffice.labels import SUMMARY, label, summary, text
from open_familyoffice.out_of_sample import SECTION, heading
from open_familyoffice.out_of_sample import table as split_rows

ROOT = Path(__file__).parents[1]
# A year, in days, for the span of a backtest.
YEAR = 365.25
__all__ = [
    "BACKTESTS",
    "KEPT",
    "check_fetchers",
    "context_fingerprint",
    "failed_reads",
    "fingerprint",
    "missing_tickers",
    "pull_strategy",
    "record",
    "split_only",
    "split_report",
    "split_table",
    "summary",
    "table",
]


def failed_reads(statuses: Mapping[str, str], sources: Sequence[Any]) -> list[str]:
    """The series a strategy's rule reads beyond its prices whose pull failed.

    A failed pull leaves the series empty, and the rule then runs as if no event happened.
    Every Form 4 pull once failed this way, on a missing column. So the run must stop.

    Args:
        statuses: Each series' pull status, keyed ``dataset/symbol`` (``pullcache.pull_through``).
        sources: The series the rule reads: its datasets and its filings (``units.Source``).

    Returns:
        The failed series, as ``dataset/symbol``, in the order of ``sources``.
    """
    keys = [f"{s.dataset}/{s.symbol}" for s in sources]
    return [k for k in keys if statuses.get(k, "").startswith("error")]


def check_fetchers(strategy: str, plan: Mapping[Any, str], fetchers: Mapping[str, Any]) -> None:
    """Fail loudly when a strategy's backtest plan reads a dataset with no fetcher (#1121).

    Args:
        strategy: The strategy's id, for the error message.
        plan: Planned series keyed by ``(source, bars_horizon)``.
        fetchers: Registered fetchers keyed by dataset id.

    Raises:
        SystemExit: One or more datasets in ``plan`` have no fetcher in ``fetchers``.
    """
    from open_familyoffice.tick import missing_fetchers

    missing = missing_fetchers(plan, fetchers)
    if missing:
        raise SystemExit(f"{strategy}: no fetcher for dataset(s): {', '.join(missing)}")


def pull_strategy(
    registry: Any,
    unit: Any,
    root: Path,
    fetchers: Mapping[str, Any],
    now: datetime,
) -> dict[str, str]:
    """Validate fetchers and pull every series ``unit`` reads through the shared cache (#1121).

    Args:
        registry: The loaded registry.
        unit: The strategy (``units.Strategy``).
        root: Local store root containing ``<strategy>`` and ``shared``.
        fetchers: Fetchers keyed by dataset id.
        now: Pull timestamp.

    Returns:
        Per-series pull statuses from :func:`pullcache.pull_through`.
    """
    from open_familyoffice.pullcache import SHARED, pull_through
    from open_familyoffice.schedule import DAILY
    from open_familyoffice.store import Store
    from open_familyoffice.strategies import bars_of, harness_series, reads

    # A daily-only series, such as page views, is daily for an hourly strategy too (#1334).
    pairs = [(s, bars_of(s, unit.horizon)) for s in reads(registry, unit)]
    plan = {(s, b): b for s, b in pairs} | {
        (s, DAILY): DAILY for s in harness_series(registry, unit)
    }
    check_fetchers(unit.id, plan, fetchers)
    seed_cache(Store(root / SHARED), plan)
    return pull_through(Store(root / unit.id), Store(root / SHARED), fetchers, plan, now)


def seed_cache(shared: Any, plan: Any, volume: Any = None) -> None:
    """Seed the shared cache from the Modal Volume when this machine can read it (#1108).

    Args:
        shared: The shared cache's store.
        plan: Each series, with its horizon.
        volume: The Volume, or None to look it up from the credentials.
    """
    from open_familyoffice import volume_seed

    volume = volume if volume is not None else volume_seed.from_env()
    if volume is None:
        print("no Modal credentials: every series comes from its provider", file=sys.stderr)
        return
    print(volume_seed.report(volume_seed.seed(volume, shared, plan)), file=sys.stderr)


def missing_tickers(registry: Any, unit: Any, data: Mapping[Any, Sequence[Any]]) -> list[str]:
    """Tickers of ``unit`` (and its benchmark) whose primary price source has no bars (#1096).

    Args:
        registry: The loaded registry.
        unit: The strategy (``units.Strategy``).
        data: Stored records keyed by source, from :func:`strategies.records`.

    Returns:
        The missing ticker ids, in order without duplicates.
    """
    from open_familyoffice.strategies import benchmark_tickers

    tickers = dict.fromkeys([*unit.tickers, *benchmark_tickers(registry, unit)])
    return [t for t in tickers if not data.get(registry.tickers[t].sources[0])]


# Each 1/N metric of an evaluation (``one_over_n.report``), by its name in a summary.
SPLIT = {"1/N: a year": "a year", "1/N: Sharpe": "sharpe", "1/N: drawdown": "max drawdown"}


def split(result: Mapping[str, Any]) -> dict[str, float]:
    """The 1/N run's numbers in an evaluation, by their names in a summary (#1184).

    Args:
        result: The harness's evaluation, as ``Evaluation.to_dict`` gives it.

    Returns:
        "a year", "sharpe" and "max drawdown", where the evaluation has them. Empty with no
        1/N run.
    """
    metrics = result.get("metrics", {})
    return {name: metrics[key]["value"] for key, name in SPLIT.items() if key in metrics}


def short(result: Mapping[str, Any]) -> str | None:
    """Why buy and hold holds fewer tickers than the universe, or None when it holds them all.

    Args:
        result: The harness's evaluation, as ``Evaluation.to_dict`` gives it.

    Returns:
        The "benchmark tickers" check's reason when it failed.
    """
    found = [c for c in result.get("checks", []) if c["name"] == "benchmark tickers"]
    return found[0]["reason"] if found and not found[0]["passed"] else None


def table(series: Sequence[Sequence[str | float]], result: Mapping[str, Any] | None = None) -> str:
    """The strategy against its benchmarks, as a Markdown table.

    Args:
        series: The evaluation's series: each period's time, the strategy's return and the
            benchmark's return. The harness's benchmark there is buy and hold of the
            strategy's tickers, in equal shares.
        result: The whole evaluation, for the 1/N column and the note on buy and hold's
            tickers (#1184), or None for neither.

    Returns:
        The table, with one row for each summary metric (``labels.SUMMARY``).
    """
    start = datetime.fromisoformat(str(series[0][0]))
    end = datetime.fromisoformat(str(series[-1][0]))
    years = (end - start).days / YEAR
    bills = [float(b) for b in (result or {}).get(BILLS, [])]  # over the bills (#1348)
    mine, theirs = (summary([float(r[k]) for r in series], years, bills) for k in (1, 2))
    found = split(result or {})
    extra = (" 1/N |", " --- |") if found else ("", "")
    lines = [f"{start.date()} to {end.date()}, {len(series)} periods", "",
             f"| Metric | Strategy, net | Buy and hold |{extra[0]}",
             f"| --- | --- | --- |{extra[1]}"]  # fmt: skip
    for (shown, a, b), (name, (_, form)) in zip(rows(mine, theirs), SUMMARY.items(), strict=True):
        third = f" {form.format(found[name]) if name in found else '—'} |" if found else ""
        lines.append(f"| {shown} | {a} | {b} |{third}")
    note = short(result or {})
    return "\n".join(lines + (["", f"Buy and hold: {note}."] if note else []))


def record(
    unit: Any, result: Mapping[str, Any], when: datetime, registry: Any = None
) -> dict[str, Any]:
    """A backtest's record: the strategy's fingerprint, the verdict, the checks and the metrics.

    Args:
        unit: The strategy (``units.Strategy``).
        result: The harness's evaluation, as ``Evaluation.to_dict`` gives it.
        when: The time of the run.
        registry: Optional registry; when given, also stamps :func:`context_fingerprint` (#988).

    Returns:
        The record, for ``backtests/<strategy>.json``. It holds no price or other raw data,
        only results derived from them.
    """
    series = result["series"]
    bills = [float(b) for b in result.get(BILLS, [])]  # the Sharpe ratio is over them (#1348)
    start, end = datetime.fromisoformat(series[0][0]), datetime.fromisoformat(series[-1][0])
    years = (end - start).days / YEAR
    kept: dict[str, Any] = {
        "strategy": unit.id,
        "fingerprint": fingerprint(unit),
        # Kept apart from the fingerprint, so naming a family needs a new backtest here but
        # no new trial on the Volume (backtests.context_fingerprint, #988, #1217).
        **({"family": unit.family} if unit.family is not None else {}),
        **({"context": context_fingerprint(registry, unit)} if registry is not None else {}),
        "run": when.isoformat(),
        "start": series[0][0],
        "end": series[-1][0],
        "periods": len(series),
        "verdict": result["verdict"],
        "checks": result["checks"],
        NET: summary([float(r[1]) for r in series], years, bills),
        BENCHMARK: summary([float(r[2]) for r in series], years, bills),
        **({ONE_OVER_N: found} if (found := split(result)) else {}),
        "metrics": {k: result["metrics"][k]["value"] for k in KEPT if k in result["metrics"]},
        SERIES: compact(series),  # the page's charts are drawn from it (#878)
        **({BILLS: [round(b, DIGITS) for b in bills]} if bills else {}),  # #1348
    }
    return with_split(kept, unit)  # the split at the source's date, when it names one (#1342)


def split_table(kept: Mapping[str, Any]) -> str | None:
    """The record's split at its source's date, as a Markdown table (#1342).

    Args:
        kept: The record (:func:`record`).

    Returns:
        The heading and the table, or None for a record with no split.
    """
    found = kept.get(SECTION)
    if found is None:
        return None
    lines = [heading(found), "", f"| Metric | To {found['split']} | After it |",
             "| --- | --- | --- |"]  # fmt: skip
    lines += [f"| {shown} | {before} | {after} |" for shown, before, after in split_rows(found)]
    return "\n".join(lines)


def split_report(strategy: str, folder: Path = BACKTESTS) -> str:
    """Split a strategy's recorded backtest at its source's date, and say what it gives.

    Args:
        strategy: The strategy's id.
        folder: The folder of the records.

    Returns:
        The split's table (:func:`split_table`), or a line that says the strategy names no
        source.
    """
    from open_familyoffice import units

    kept = split_only(units.load().strategies[strategy], folder)
    return split_table(kept) or f"{strategy} names no source: no split"


def split_only(unit: Any, folder: Path = BACKTESTS) -> dict[str, Any]:
    """Give a recorded backtest the split at its source's date, with no new run (#1342).

    The split reads only the record's series and the strategy's ``source``
    (``backtests.with_split``). So a source date added to a strategy needs no new run, and
    no new trial.

    Args:
        unit: The strategy (``units.Strategy``).
        folder: The folder of the records.

    Returns:
        The new record, which is also written to its file.

    Raises:
        SystemExit: The strategy has no record yet.
    """
    path = folder / f"{unit.id}.json"
    if not path.is_file():
        raise SystemExit(f"{unit.id} has no backtest to split: run it in full first")
    kept = with_split(json.loads(path.read_text(encoding="utf-8")), unit)
    path.write_text(dumps(kept))
    return kept


def _run_betting(
    registry: Any, unit: Any, root: Path, now: datetime
) -> tuple[Any, Any]:  # pragma: no cover (network and betting evaluator)
    """Pull bill rates and match tables, then evaluate a sports-betting strategy (#742).

    Args:
        registry: The loaded registry.
        unit: The sports-betting strategy unit.
        root: Local store root containing ``<strategy>`` and ``shared``.
        now: Evaluation timestamp, UTC.

    Returns:
        The strategy unit and its :class:`Evaluation`.

    Raises:
        SystemExit: No betting ``step`` function or no match rows are available.
    """
    from open_familyoffice import betting, football
    from open_familyoffice.cash import RISK_FREE
    from open_familyoffice.fetchers import FETCHERS
    from open_familyoffice.pullcache import SHARED, pull_through
    from open_familyoffice.schedule import DAILY
    from open_familyoffice.store import Store

    step = betting.step_for(unit)
    if step is None:
        raise SystemExit(f"{unit.id} has no betting step() in strategies/")
    store = Store(root / unit.id)
    plan = {(RISK_FREE, DAILY): DAILY}
    seed_cache(Store(root / SHARED), plan)
    pull_through(store, Store(root / SHARED), FETCHERS, plan, now)
    divisions = [registry.tickers[t].sources[0].symbol for t in unit.tickers]
    # Look for match tables in the strategy store, the root store, or the local staging folder.
    staging = Path.home() / ".cache/open-familyoffice/volume-staging/football-data"
    match_root = next(
        (
            cand
            for cand in (store.root, root, staging)
            if all((cand / football.MATCHES / f"{d}.jsonl").is_file() for d in divisions)
        ),
        store.root,
    )
    matches = betting.load_matches(match_root, divisions, now)
    if not matches:
        raise SystemExit(f"{unit.id}: no match rows in {match_root / football.MATCHES}")
    print(f"running the betting evaluator on {unit.id}", file=sys.stderr, flush=True)
    result = betting.evaluate(
        unit,
        matches,
        step,
        now,
        bill_records=store.records(RISK_FREE, DAILY),
        family=recorded_family(registry, unit),
    )
    store.evaluate(result)
    return unit, result


def run(
    strategy: str, root: Path, venue: str, regime: str
) -> tuple[Any, Any]:  # pragma: no cover (network and harness)
    """Pull a strategy's series into its own store, and run the harness on them.

    Args:
        strategy: The strategy's id.
        root: The local folder. The strategy's store is its subfolder ``<strategy>``, and the
            shared cache is ``<root>/shared`` (``pullcache.pull_through``).
        venue: The cost model's venue, a key of ``costs.VENUES``.
        regime: The tax regime's code.

    Returns:
        The strategy (``units.Strategy``) and its evaluation.

    Raises:
        SystemExit: The strategy has neither a rule nor code.
    """
    from open_familyoffice import betting, units
    from open_familyoffice.costs import VENUES
    from open_familyoffice.fetchers import FETCHERS
    from open_familyoffice.harness import Settings, evaluate
    from open_familyoffice.store import Store
    from open_familyoffice.strategies import filed, records, targets_for

    registry = units.load()
    unit = registry.strategies[strategy]
    if betting.is_betting(registry, unit):
        return _run_betting(registry, unit, root, datetime.now(UTC))
    code = targets_for(unit)
    if code is None:
        raise SystemExit(f"{strategy} has no rule, and no code in strategies/")
    store = Store(root / strategy)
    statuses = pull_strategy(registry, unit, root, FETCHERS, datetime.now(UTC))
    print(statuses)
    failed = failed_reads(statuses, [*unit.datasets, *filed(registry, unit)])
    if failed:
        raise SystemExit(f"{strategy}: the pull failed for {', '.join(failed)}; fix or rerun")
    data = records(registry, store, [unit])
    missing = missing_tickers(registry, unit, data)
    if missing:
        raise SystemExit(f"{strategy}: no bars pulled for {', '.join(missing)}; rerun to retry")
    print(f"running the harness on {strategy}", file=sys.stderr, flush=True)  # (#1120)
    # A revision's DSR counts every trial of its family (#1217).
    result = evaluate(registry, data, unit, code, datetime.now(UTC),
                      Settings(VENUES[venue], regime),
                      family=recorded_family(registry, unit))  # fmt: skip
    store.evaluate(result)
    return unit, result


def main() -> None:  # pragma: no cover (it pulls from the network and runs the harness)
    """Run the backtest, print the results, and record them in ``backtests/``."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("strategy")
    parser.add_argument("--store", type=Path, default=None,
                        help="the local folder; pullcache.CACHE by default (#1093)")  # fmt: skip
    parser.add_argument("--fresh", action="store_true", help="empty the shared cache first")
    parser.add_argument("--venue", default="ibkr-us-stocks")
    parser.add_argument("--regime", default="uk")
    parser.add_argument("--split-only", action="store_true",
                        help="split the record at the source date, with no run")  # fmt: skip
    args = parser.parse_args()
    if args.split_only:  # a source's date needs no new run (#1342)
        print(split_report(args.strategy))
        return
    from open_familyoffice.pullcache import CACHE, clear

    root = args.store or CACHE
    if args.fresh:
        clear(root)
    unit, result = run(args.strategy, root, args.venue, args.regime)
    # Print what the PR's body reports (the work-an-issue skill). Then record it, since no
    # strategy may be posted without a backtest (tests/test_backtests.py).
    print(f"{args.strategy}: {result.verdict}")
    for check in result.checks:
        print(f"  {'pass' if check.passed else 'fail'}  {check.name}: {check.reason}")
    print()
    done = result.to_dict()
    print(table(done["series"], done))
    from open_familyoffice import units

    kept = record(unit, done, datetime.now(UTC), units.load())
    for name, value in kept["metrics"].items():
        print(f"{label(name)}: {text(name, value)}")
    if (shown := split_table(kept)) is not None:
        print(f"\n{shown}")
    BACKTESTS.mkdir(exist_ok=True)
    path = BACKTESTS / f"{args.strategy}.json"
    path.write_text(dumps(kept))
    print(f"recorded in {path.relative_to(ROOT)}: commit it with the strategy")


if __name__ == "__main__":
    main()
