"""Backtest strategies on a local store, print a summary line, and record derived JSON.

Every strategy PR includes ``backtests/<strategy>.json`` (``tests/test_backtests.py``).
Series pull through a shared local cache (``pullcache.CACHE``, #1093, #1108). When Modal
credentials exist, the cache seeds from the Volume first. Per-strategy stores keep daily and
hourly bars separate (#840). Only derived results are saved, and raw data never enters the
repository.

Usage::

    uv run python scripts/backtest.py <strategy> [more ...] [--family] [--verbose]
"""

from __future__ import annotations

import argparse
import faulthandler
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
    with_split,
)
from open_familyoffice.factors import kept as factor_fits
from open_familyoffice.labels import summary

sys.path.insert(0, str(Path(__file__).resolve().parent))
from backtest_format import (  # noqa: E402
    SPLIT,
    YEAR,
    family_members,
    print_verbose,
    short,
    split,
    split_table,
    summary_line,
    table,
)

__all__ = [
    "BACKTESTS", "KEPT", "SPLIT", "check_fetchers", "context_fingerprint", "factor_fits",
    "failed_reads", "family_members", "fingerprint", "missing_tickers", "pull_strategy",
    "record", "short", "split", "split_only", "split_report", "split_table", "summary",
    "summary_line", "table",
]  # fmt: skip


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

    if volume is not None:  # a Volume the caller holds, such as a test's
        print(volume_seed.report(volume_seed.seed(volume, shared, plan)), file=sys.stderr)
        return
    if volume_seed.from_env() is None:  # no remote call, so no Modal thread starts here
        print("no Modal credentials: every series comes from its provider", file=sys.stderr)
        return
    print(volume_seed.report(volume_seed.seed_apart(shared, plan)), file=sys.stderr)


def missing_tickers(registry: Any, unit: Any, data: Mapping[Any, Sequence[Any]]) -> list[str]:
    """Tickers of ``unit`` (and its benchmark) whose primary price source has no bars (#1096).

    Args:
        registry: The loaded registry.
        unit: The strategy (``units.Strategy``).
        data: Stored records keyed by source, from :func:`strategies.records`.

    Returns:
        The missing ticker ids, in order without duplicates.
    """
    from open_familyoffice.schedule import bar_horizon
    from open_familyoffice.strategies import benchmark_tickers

    tickers = dict.fromkeys([*unit.tickers, *benchmark_tickers(registry, unit)])
    bars = bar_horizon(unit.horizon)  # an hourly strategy reads a ticker's hourly source (#1360)
    return [t for t in tickers if not data.get(registry.tickers[t].price(bars))]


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
        **factor_fits(result["metrics"]),  # the factor fits (#1842)
    }
    return with_split(kept, unit)  # the split at the source's date, when it names one (#1342)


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
        SystemExit: No betting ``step`` function, a division with no match file, or no match
            rows.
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
    found = (c for c in (store.root, root, staging) if all(football.has(c, d) for d in divisions))
    match_root = next(found, store.root)
    try:
        matches = betting.load_matches(match_root, divisions, now)
    except FileNotFoundError as e:
        raise SystemExit(f"{unit.id}: {e}") from e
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


def _run_contracts(
    registry: Any, unit: Any, root: Path, now: datetime
) -> tuple[Any, Any]:  # pragma: no cover (network and contract replay)
    """Pull bills and signals, then replay a prediction-market strategy on its contracts (#1496).

    The series' markets come from the first store that holds every series. The stores are the
    strategy's store, the root store, and the staging folder of ``scripts/pull_series.py``.

    Args:
        registry: The loaded registry.
        unit: The prediction-market strategy.
        root: Local store root containing ``<strategy>`` and ``shared``.
        now: Evaluation timestamp, UTC.

    Returns:
        The strategy unit and its :class:`Evaluation`.

    Raises:
        SystemExit: No contract ``step`` function, or no store holds the series.
    """
    from open_familyoffice import event_replay as contracts
    from open_familyoffice.cash import RISK_FREE
    from open_familyoffice.fetchers import FETCHERS
    from open_familyoffice.pullcache import SHARED, pull_through
    from open_familyoffice.schedule import DAILY
    from open_familyoffice.store import Store

    step = contracts.step_for(unit)
    if step is None:
        raise SystemExit(f"{unit.id} has no contract step() in strategies/")
    store = Store(root / unit.id)
    signals = contracts.signals_of(registry, unit)
    plan = {(RISK_FREE, DAILY): DAILY, **{(s, DAILY): DAILY for s in signals.values()}}
    seed_cache(Store(root / SHARED), plan)
    pull_through(store, Store(root / SHARED), FETCHERS, plan, now)
    sources = contracts.series_of(registry, unit)
    staging = Path.home() / ".cache/open-familyoffice/volume-staging/prediction-markets"
    found = next((Store(c) for c in (store.root, root, staging)
                  if all(Store(c).bars(s) for s in sources)), None)  # fmt: skip
    if found is None:
        raise SystemExit(f"{unit.id}: no store holds {', '.join(s.symbol for s in sources)}")
    print(f"running the contract replay on {unit.id}", file=sys.stderr, flush=True)
    result = contracts.evaluate(
        unit,
        contracts.load(found, sources, now, contracts.venues_of(registry, [unit])),
        step,
        now,
        bill_records=store.records(RISK_FREE, DAILY),
        family=recorded_family(registry, unit),
        signals=contracts.signal_records(store, signals),
    )
    store.evaluate(result)
    return unit, result


def run(
    strategy: str,
    root: Path,
    venue: str,
    regime: str,
    *,
    verbose: bool = False,
    registry: Any = None,
    lone: bool = False,
) -> tuple[Any, Any]:  # pragma: no cover (network and harness)
    """Pull a strategy's series into its own store, and run the harness on them.

    Args:
        strategy: The strategy's id.
        root: Local folder containing ``<strategy>`` and ``shared``.
        venue: Cost model venue key in ``costs.VENUES``.
        regime: Tax regime code.
        verbose: Print raw pull status dict when True.
        registry: Optional pre-loaded registry to avoid repeated loads.
        lone: Run with no family statistics. The returns are the same, so a family whose
            members all changed can record each member's returns first (#1352).

    Returns:
        The strategy (``units.Strategy``) and its evaluation.

    Raises:
        SystemExit: The strategy has neither a rule nor code.
    """
    from open_familyoffice import betting, event_replay, units
    from open_familyoffice.costs import VENUES
    from open_familyoffice.fetchers import FETCHERS
    from open_familyoffice.harness import Settings, evaluate
    from open_familyoffice.store import Store
    from open_familyoffice.strategies import filed, records, targets_for

    registry = registry if registry is not None else units.load()
    unit = registry.strategies[strategy]
    if betting.is_betting(registry, unit):
        return _run_betting(registry, unit, root, datetime.now(UTC))
    if event_replay.is_contracts(registry, unit):
        return _run_contracts(registry, unit, root, datetime.now(UTC))
    code = targets_for(unit)
    if code is None:
        raise SystemExit(f"{strategy} has no rule, and no code in strategies/")
    store = Store(root / strategy)
    statuses = pull_strategy(registry, unit, root, FETCHERS, datetime.now(UTC))
    if verbose:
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
                      family=None if lone else recorded_family(registry, unit))  # fmt: skip
    store.evaluate(result)
    return unit, result


def _returns_first(targets: list[str], root: Path, venue: str, regime: str,
                   registry: Any) -> None:  # pragma: no cover (network and harness)  # fmt: skip
    """Record each member's returns, with no family statistics, before the family's run.

    Each member's family statistics read the others' current returns. When a change touches
    every member, none is current, so none could run first (#1352).

    Args:
        targets: The strategies' ids.
        root: The local store's root.
        venue: The cost model's venue.
        regime: The tax regime's code.
        registry: The registry (``units.Registry``).
    """
    for strategy in targets:
        unit, result = run(strategy, root, venue, regime, registry=registry, lone=True)
        path = BACKTESTS / f"{strategy}.json"
        path.write_text(dumps(record(unit, result.to_dict(), datetime.now(UTC), registry)))


def main() -> None:  # pragma: no cover  # long-function: its CLI options, then one loop
    """Run one or more backtests, record them in ``backtests/``, and print summaries."""
    faulthandler.enable()  # a crash prints every thread's Python stack (#1771)
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("strategies", nargs="+", help="one or more strategy ids")
    parser.add_argument("--store", type=Path, default=None,
                        help="the local folder; pullcache.CACHE by default (#1093)")  # fmt: skip
    parser.add_argument("--fresh", action="store_true", help="empty the shared cache first")
    parser.add_argument("--venue", default="ibkr-us-stocks")
    parser.add_argument("--regime", default="uk")
    parser.add_argument("--split-only", action="store_true",
                        help="split the record at the source date, with no run")  # fmt: skip
    parser.add_argument("--family", action="store_true",
                        help="also rerun every member of the family (#1256)")  # fmt: skip
    parser.add_argument("--verbose", "-v", action="store_true",
                        help="print full checks, tables, and pull statuses")  # fmt: skip
    args = parser.parse_args()
    if args.split_only:  # a source's date needs no new run (#1342)
        for strategy in args.strategies:
            print(split_report(strategy))
        return
    from open_familyoffice import units
    from open_familyoffice.pullcache import CACHE, clear

    root = args.store or CACHE
    if args.fresh:
        clear(root)
    registry = units.load()
    targets = family_members(registry, args.strategies) if args.family else args.strategies
    BACKTESTS.mkdir(exist_ok=True)
    if args.family:  # record each member's returns first (#1352)
        _returns_first(targets, root, args.venue, args.regime, registry)
    # Record each strategy and print one line by default (or the full report with --verbose).
    for strategy in targets:
        unit, result = run(strategy, root, args.venue, args.regime, verbose=args.verbose,
                           registry=registry)  # fmt: skip
        done = result.to_dict()
        kept = record(unit, done, datetime.now(UTC), registry)
        path = BACKTESTS / f"{strategy}.json"
        path.write_text(dumps(kept))
        if args.verbose:
            print_verbose(strategy, result, done, kept, path)
        else:
            print(summary_line(kept, path))


if __name__ == "__main__":
    main()
