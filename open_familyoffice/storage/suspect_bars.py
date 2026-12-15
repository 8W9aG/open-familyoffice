"""Suspect-bar robustness diagnostic for paper-trade futures strategies (#3051).

Data-quality checks flag large daily moves and suspect splits without changing the main
backtest. When a strategy reaches ``paper trade`` and reads futures, this diagnostic
reruns the rule with flagged futures bars replaced by the previous unflagged close:

- **(a) all flagged:** every flagged bar across the strategy's futures is flattened to the
  previous close (no move).
- **(b) unconfirmed only:** a flagged bar is flattened only when no registered peer moved
  the same way by at least :data:`CONFIRM_RATIO` of the move.

It reports the annualised Sharpe ratio over bills, the deflated Sharpe ratio (DSR), and the
verdict for both reruns as a non-gating warning check.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from collections.abc import Set as AbstractSet
from dataclasses import dataclass
from datetime import date, datetime
from typing import TYPE_CHECKING, Any

from open_familyoffice import edges, evaluation, labels, quality
from open_familyoffice.actions import consistent, suspect_splits
from open_familyoffice.benchmarks import CASH, named_runs
from open_familyoffice.evaluation import Check
from open_familyoffice.fetchers import backfill
from open_familyoffice.harness_checks import _versus
from open_familyoffice.schedule import DAILY, bar_horizon
from open_familyoffice.units import Registry, Source, Strategy
from open_familyoffice.verdict import Case, judge, mean_gross

if TYPE_CHECKING:
    from open_familyoffice.harness import Family, FamilyOf, Records, Settings
    from open_familyoffice.strategies import Targets

WARNING = f"{evaluation.WARNING} (#3051)"
CONFIRM_RATIO = 0.5  # peer return must match sign and reach at least this share of the move
YEAR = 365.25  # calendar days a year, matching scripts/backtest.py
_OHLC = ("Open", "High", "Low", "Close")
# Registered ETF, spot, or sister-contract peers for each futures ticker.
PEERS: Mapping[str, tuple[str, ...]] = {
    "6E": ("EURUSD",),
    "CL": ("USO", "DCOILWTICO"),
    "ES": ("SPY", "IVV"),
    "GC": ("GLD", "MGC"),
    "HG": ("DBB",),
    "MGC": ("GC", "GLD"),
    "NQ": ("QQQ",),
    "SI": ("SLV",),
    "ZB": ("TLT",),
    "ZN": ("IEF",),
}


@dataclass(frozen=True)
class Outcome:
    """Result of one suspect-bar rerun.

    Attributes:
        replaced: Total futures bars flattened across the strategy's futures.
        sharpe: Annualised Sharpe ratio over bills (Lo-adjusted, matching the record), or None.
        dsr: Deflated Sharpe ratio over the strategy's family, or None.
        verdict: The evaluator's verdict on the modified series.
    """

    replaced: int
    sharpe: float | None
    dsr: float | None
    verdict: str


@dataclass(frozen=True)
class Diagnostic:
    """Both suspect-bar reruns for one futures strategy.

    Attributes:
        flagged: Total flagged bars across the strategy's futures.
        all_replaced: Mode (a), every flagged bar replaced by the previous close.
        unconfirmed_replaced: Mode (b), only peer-unconfirmed flagged bars replaced.
    """

    flagged: int
    all_replaced: Outcome
    unconfirmed_replaced: Outcome


def _peer_sources_for(registry: Registry, ticker: str) -> list[Source]:
    """Registered peer sources for one futures ticker (secondary sources and matching ETFs).

    Args:
        registry: The registry.
        ticker: A futures ticker id present in ``registry.tickers``.

    Returns:
        Deduplicated peer sources in deterministic order.
    """
    unit = registry.tickers[ticker]
    sources: list[Source] = list(unit.sources[1:])
    for peer_id in PEERS.get(ticker, ()):
        peer = registry.tickers.get(peer_id)
        if peer is not None and peer.sources:
            sources.append(peer.price(DAILY))
    return list(dict.fromkeys(sources))


def peer_sources(registry: Registry, tickers: Sequence[str]) -> list[Source]:
    """Daily peer sources to fetch for any futures tickers in ``tickers``.

    Args:
        registry: The registry.
        tickers: Ticker ids read by a strategy or its benchmark.

    Returns:
        Deduplicated peer sources across all futures in ``tickers``.
    """
    out: list[Source] = []
    for ticker in tickers:
        unit = registry.tickers.get(ticker)
        if unit is not None and unit.contract is not None:
            out.extend(_peer_sources_for(registry, ticker))
    return list(dict.fromkeys(out))


def flagged_bars(
    records: Records,
    futures: Mapping[str, Source],
    at: datetime,
    horizon: str,
    sigmas: float = quality.BAD_TICK,
) -> dict[str, list[tuple[datetime, float]]]:
    """Flagged bars for each futures ticker using the same rules as :mod:`quality`.

    Combines :func:`quality.bad_ticks` at ``sigmas`` with :func:`actions.suspect_splits`.

    Args:
        records: Each series' stored lines.
        futures: Each futures ticker's primary price source.
        at: Evaluation timestamp.
        horizon: The strategy's horizon.
        sigmas: Bad-tick threshold in trailing standard deviations.

    Returns:
        Mapping from ticker to sorted ``(time, return)`` pairs for every flagged bar.
    """
    delays = backfill(bar_horizon(horizon))
    out: dict[str, list[tuple[datetime, float]]] = {}
    for ticker, src in futures.items():
        delay = delays.get(src.dataset)
        bars = [
            (b.time, b.close)
            for b in consistent(records[src], at, delay)
            if b.close is not None and b.close > 0
        ]
        times = [t for t, _ in bars]
        closes = [c for _, c in bars]
        by_time = {tick.time: tick.move for tick in quality.bad_ticks(times, closes, sigmas)}
        idx_by_time = {t: i for i, t in enumerate(times)}
        # Union suspect splits with >sigmas bad ticks so both quality checks are covered.
        for split_time in suspect_splits(records[src], at, delay):
            i = idx_by_time.get(split_time)
            if i and split_time not in by_time:
                by_time[split_time] = closes[i] / closes[i - 1] - 1.0
        if by_time:
            out[ticker] = sorted(by_time.items())
    return out


def peer_returns(
    registry: Registry,
    records: Records,
    ticker: str,
    at: datetime,
) -> list[dict[date, float]]:
    """Daily return maps of all available registered peer series for ``ticker``.

    Args:
        registry: The registry.
        records: Stored lines keyed by source.
        ticker: Futures ticker id.
        at: Evaluation timestamp (only bars known at ``at`` are read).

    Returns:
        One ``{date: daily_return}`` mapping per peer source present in ``records``.
    """
    delays = backfill(DAILY)
    out: list[dict[date, float]] = []
    for src in _peer_sources_for(registry, ticker):
        raw = records.get(src)
        if not raw:
            continue
        bars = [
            (b.time, b.close)
            for b in consistent(raw, at, delays.get(src.dataset))
            if b.close is not None and b.close > 0
        ]
        if len(bars) < 2:
            continue
        rmap = {bars[i][0].date(): bars[i][1] / bars[i - 1][1] - 1.0 for i in range(1, len(bars))}
        out.append(rmap)
    return out


def is_confirmed(
    day: date,
    move: float,
    peers: Sequence[Mapping[date, float]],
    ratio: float = CONFIRM_RATIO,
) -> bool:
    """Whether any peer series moved in the same direction by at least ``ratio * |move|``.

    Args:
        day: Trading date of the flagged bar.
        move: Flagged bar's return.
        peers: Daily return maps of the ticker's registered peers.
        ratio: Minimum peer-to-future magnitude ratio required to confirm.

    Returns:
        True if at least one peer confirms the move on ``day``.
    """
    return any(
        (peer_move := pm.get(day)) is not None
        and peer_move * move > 0.0
        and abs(peer_move) >= ratio * abs(move)
        for pm in peers
    )


def unconfirmed_dates(
    flagged: Mapping[str, Sequence[tuple[datetime, float]]],
    peers: Mapping[str, Sequence[Mapping[date, float]]],
    ratio: float = CONFIRM_RATIO,
) -> dict[str, set[date]]:
    """Flagged dates per ticker that no registered peer series confirms.

    Args:
        flagged: Flagged ``(time, move)`` bars per futures ticker.
        peers: Peer return maps per futures ticker.
        ratio: Minimum peer-to-future magnitude ratio required to confirm.

    Returns:
        Mapping from ticker to set of unconfirmed flagged dates (omitting empty sets).
    """
    out: dict[str, set[date]] = {}
    for ticker, bars in flagged.items():
        ticker_peers = peers.get(ticker, ())
        kept = {
            t.date() for t, move in bars if not is_confirmed(t.date(), move, ticker_peers, ratio)
        }
        if kept:
            out[ticker] = kept
    return out


def replace_bars(lines: Sequence[dict[str, Any]], dates: AbstractSet[date]) -> list[dict[str, Any]]:
    """Replace each flagged date's OHLC prices with the previous unflagged close.

    Consecutive flagged dates carry forward the last unflagged close so each produces a
    zero move. Non-price fields and lines outside ``dates`` are preserved unchanged.

    Args:
        lines: A series' stored lines, in the order written.
        dates: Calendar dates whose bars should be flattened.

    Returns:
        Modified copy of ``lines``.
    """
    if not dates:
        return list(lines)
    newest: dict[str, float] = {}
    for line in lines:
        close = (line.get("values") or {}).get("Close")
        if isinstance(close, int | float) and close > 0:
            newest[line["time"]] = float(close)
    replacements: dict[str, float] = {}
    last_good: float | None = None
    # Carry forward the last unflagged close so consecutive flagged bars each have zero move.
    for stamp in sorted(newest, key=datetime.fromisoformat):
        if datetime.fromisoformat(stamp).date() in dates:
            if last_good is not None:
                replacements[stamp] = last_good
        else:
            last_good = newest[stamp]
    if not replacements:
        return list(lines)
    out: list[dict[str, Any]] = []
    for line in lines:
        fill = replacements.get(line["time"])
        if fill is None:
            out.append(line)
            continue
        values = dict(line["values"])
        for field in _OHLC:
            if field in values:
                values[field] = fill
        values["Close"] = fill
        out.append({**line, "values": values})
    return out


def _rerun(registry: Registry, records: Records, strategy: Strategy, targets: Targets,
           at: datetime, settings: Settings, family: Family | FamilyOf | None,
           oracle_ok: bool, replaced: int) -> Outcome:  # fmt: skip
    """Run the core simulation, benchmark, and verdict on modified records (no recursion).

    Args:
        registry: The registry.
        records: Modified stored lines.
        strategy: The strategy.
        targets: Its ``targets`` function.
        at: Evaluation timestamp.
        settings: Evaluation settings.
        family: Other trials of the strategy's ledger family, or callable aligning them.
        oracle_ok: Whether the main run caught the look-ahead oracle.
        replaced: Number of futures bars replaced in ``records``.

    Returns:
        The rerun's :class:`Outcome`.
    """
    from open_familyoffice import harness

    m = harness.strategy_market(registry, records, strategy, at, settings)
    pol = harness.strategy_policy(registry, strategy, records, targets, settings.feed)
    run = harness.simulate(m, pol, settings.venue, settings.capital, strategy.horizon,
                           maker=settings.maker)  # fmt: skip
    k, _ = edges.judged(strategy.edges, strategy.source, run.times)
    if callable(family):
        resolved = family(run.times[k:], run.returns[k:], run.bills[k:])
    elif family is not None:
        need = len(run.returns) - k
        rows = [row[k:] if len(row) > need else list(row) for row in family[0]]
        resolved = (rows, family[1])
    else:
        resolved = None
    runs = named_runs(registry, records, strategy, m, at, settings)
    held = runs[0]
    excess, gap = _versus(run, runs, settings, k)
    others, variance = resolved if resolved else ([], 0.0)
    n = len(run.returns) - k
    case = Case(
        "strategies", strategy.id, at.isoformat(), run.times[0], run.times[-1],
        [*others, list(run.returns[k:])], len(others), variance, held.returns[k:], excess,
        oracle_ok, strategy.model is not None, min(5, n), min(5, n - 1), settings.seed,
        exposure=mean_gross(run.held[k:]), sharpe_gap=gap,
        cash_benchmark=strategy.benchmark == CASH, bills=run.bills[k:],
    )  # fmt: skip
    judged = judge(case)
    start, end = datetime.fromisoformat(run.times[0]), datetime.fromisoformat(run.times[-1])
    years = (end - start).total_seconds() / (YEAR * 86400.0)
    sr = labels.summary(run.returns, years, run.bills)["sharpe"]
    sharpe = None if math.isnan(sr) else sr
    dsr = judged.metrics["dsr"].value if "dsr" in judged.metrics else None
    return Outcome(replaced, sharpe, dsr, judged.verdict)


def _apply(
    records: Records, futures: Mapping[str, Source], by_ticker: Mapping[str, AbstractSet[date]]
) -> dict[Source, Sequence[dict[str, Any]]]:
    """Return a copy of ``records`` with each ticker's ``by_ticker`` dates flattened.

    Args:
        records: Original stored lines.
        futures: Each futures ticker's primary price source.
        by_ticker: Dates to replace per ticker.

    Returns:
        Updated records mapping.
    """
    out = dict(records)
    for ticker, dates in by_ticker.items():
        src = futures[ticker]
        out[src] = replace_bars(records[src], dates)
    return out


def diagnose(registry: Registry, records: Records, futures: Mapping[str, Source],
             strategy: Strategy, targets: Targets, at: datetime, settings: Settings,
             family: Family | FamilyOf | None, oracle_ok: bool,
             flagged: Mapping[str, Sequence[tuple[datetime, float]]]) -> Diagnostic:  # fmt: skip
    """Run both suspect-bar replacement modes (a) and (b) on a futures strategy.

    Args:
        registry: The registry.
        records: Stored lines (after bad-print cleaning).
        futures: Each futures ticker's primary price source.
        strategy: The strategy.
        targets: Its ``targets`` function.
        at: Evaluation timestamp.
        settings: Evaluation settings.
        family: Other trials of the strategy's family.
        oracle_ok: Whether the main run caught the look-ahead oracle.
        flagged: Precomputed flagged bars per futures ticker.

    Returns:
        The :class:`Diagnostic` with both outcomes.
    """
    all_dates = {t: {dt.date() for dt, _ in bars} for t, bars in flagged.items()}
    total_flagged = sum(len(ds) for ds in all_dates.values())
    peers = {t: peer_returns(registry, records, t, at) for t in flagged}
    unconf_dates = unconfirmed_dates(flagged, peers)
    unconf_count = sum(len(ds) for ds in unconf_dates.values())
    outcome_a = _rerun(registry, _apply(records, futures, all_dates), strategy, targets, at,
                       settings, family, oracle_ok, total_flagged)  # fmt: skip
    if unconf_dates == all_dates:
        outcome_b = outcome_a
    else:
        outcome_b = _rerun(registry, _apply(records, futures, unconf_dates), strategy, targets, at,
                           settings, family, oracle_ok, unconf_count)  # fmt: skip
    return Diagnostic(total_flagged, outcome_a, outcome_b)


def _fmt(outcome: Outcome) -> str:
    """Format one :class:`Outcome` for a check reason.

    Args:
        outcome: The rerun outcome.

    Returns:
        Compact summary of replaced bars, Sharpe ratio, DSR, and verdict.
    """
    sr = "n/a" if outcome.sharpe is None else f"{outcome.sharpe:.2f}"
    dsr = "n/a" if outcome.dsr is None else f"{outcome.dsr:.3f}"
    return f"{outcome.replaced} replaced -> Sharpe {sr}, DSR {dsr}, verdict {outcome.verdict}"


def checks(
    registry: Registry, records: Records, firsts: Mapping[str, Source],
    strategy: Strategy, targets: Targets, at: datetime, settings: Settings,
    family: Family | FamilyOf | None, oracle_ok: bool, verdict: str,
) -> tuple[Check, ...]:  # fmt: skip
    """Non-gating suspect-bar diagnostic check for paper-trade futures strategies (#3051).

    Returns no check unless ``verdict == "paper trade"`` and the strategy reads at least one
    futures contract.

    Args:
        registry: The registry.
        records: Stored lines (after bad-print cleaning).
        firsts: Each strategy ticker's primary price source.
        strategy: The strategy.
        targets: Its ``targets`` function.
        at: Evaluation timestamp.
        settings: Evaluation settings.
        family: Other trials of the strategy's family.
        oracle_ok: Whether the main run caught the look-ahead oracle.
        verdict: The main run's verdict.

    Returns:
        A single-element tuple with the diagnostic check, or empty when not applicable.
    """
    if verdict != "paper trade":
        return ()
    futures = {t: firsts[t] for t in strategy.tickers if registry.tickers[t].contract is not None}
    if not futures:
        return ()
    flagged = flagged_bars(records, futures, at, strategy.horizon, settings.bad_tick_sigmas)
    if not flagged:
        names = ", ".join(futures)
        msg = f"{WARNING}: 0 flagged bars across {names}; no rerun needed"
        return (Check("suspect bars", True, msg),)
    diag = diagnose(registry, records, futures, strategy, targets, at, settings, family,
                    oracle_ok, flagged)  # fmt: skip
    passed = (
        diag.all_replaced.verdict == "paper trade"
        and diag.unconfirmed_replaced.verdict == "paper trade"
    )
    reason = (
        f"{WARNING}: {diag.flagged} flagged futures bars; "
        f"(a) all flattened: {_fmt(diag.all_replaced)}; "
        f"(b) unconfirmed only: {_fmt(diag.unconfirmed_replaced)}"
    )
    return (Check("suspect bars", passed, reason),)
