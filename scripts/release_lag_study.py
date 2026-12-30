"""Find the companies that file their earnings 8-K hours after the release (#2696).

``sec-edgar`` times an earnings release by its 8-K. When a company files after the close for a
release that came before it, ``8-K 2.02 close`` is a session late. No free source gives the
release's time well enough. So a company is a late filer only when two sources agree. Each
must hold for at least half of the releases that the SEC accepted after the close.

- **The price.** The stock's return less the market's is larger on the filing day than on the
  reacting day.
- **Alpha Vantage.** ``alpha-vantage-earnings`` puts the report at an earlier close.

The script then gives each late filer's releases the earlier close, builds the surprises again
(``earnings.release_bars``) and counts the bars that change. Run it with::

    uv run python scripts/release_lag_study.py [--store STORE] [--earnings STORE] [--backtest]

It writes ``docs/analyses/release-lag.jsonl``, one line a company, and prints the totals.
"""

from __future__ import annotations

import argparse
import json
import statistics
from bisect import bisect_left
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from open_familyoffice import units
from open_familyoffice.data.filings import earnings, xbrl
from open_familyoffice.storage import symbol_windows
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.units import Source

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "analyses" / "release-lag.jsonl"
CACHE = Path.home() / ".cache" / "open-familyoffice"
UNIVERSE = "pead-sp100-sue"  # the strategy whose tickers are the sample
MARKET = Source("yahoo-finance", "SPY")
ALPHA = "alpha-vantage-earnings"
NEAREST = 5 * 86400.0  # the most seconds between the closes of an 8-K and of its quarter
ENOUGH = 4  # this repo's choice: fewer late releases say nothing about a habit
HALF = 0.5  # this repo's choice: the share of releases that makes a habit


@dataclass(frozen=True)
class Release:
    """One earnings 8-K that the SEC accepted on a weekday, at or after the close.

    Attributes:
        time: Its acceptance time, as the store has it.
        filed: The stock's return less the market's on the filing day.
        reacting: The same on the day of ``8-K 2.02 close``.
        close: The close that ``8-K 2.02 close`` gives, in seconds since 1970.
        reported: The nearest close in ``alpha-vantage-earnings``, or None when none is near.
    """

    time: str
    filed: float
    reacting: float
    close: float
    reported: float | None

    @property
    def moved(self) -> bool:
        """Whether the filing day moved more than the reacting day."""
        return abs(self.filed) > abs(self.reacting)

    @property
    def early(self) -> bool:
        """Whether Alpha Vantage puts the report at an earlier close."""
        return self.reported is not None and self.reported < self.close


def closes(bars: Sequence[Bar]) -> dict[str, float]:
    """Each session's adjusted close.

    Args:
        bars: The daily bars.

    Returns:
        The closes by day, YYYY-MM-DD, in time order.
    """
    return {b.time[:10]: b.values["Adj Close"] for b in bars if b.values.get("Adj Close")}


def hedged(stock: Mapping[str, float], market: Mapping[str, float], day: str) -> float | None:
    """A stock's return on one day, less the market's.

    Args:
        stock: The stock's closes by day, in time order.
        market: The market's closes by day.
        day: The day, YYYY-MM-DD.

    Returns:
        The difference, or None when either has no close on the day or on the stock's
        session before it.

    Examples:
        >>> days = {"2026-01-05": 100.0, "2026-01-06": 110.0}
        >>> round(hedged(days, {"2026-01-05": 50.0, "2026-01-06": 51.0}, "2026-01-06"), 3)
        0.08
    """
    days = list(stock)
    k = bisect_left(days, day)
    if k in (0, len(days)) or days[k] != day or not {days[k - 1], day} <= market.keys():
        return None
    return stock[day] / stock[days[k - 1]] - market[day] / market[days[k - 1]]


def late_releases(events: Sequence[Bar], stock: Mapping[str, float], market: Mapping[str, float],
                  reported: Sequence[float]) -> list[Release]:  # fmt: skip
    """A company's earnings 8-Ks that came on a weekday, at or after the close.

    Args:
        events: Its ``sec-edgar`` bars.
        stock: Its closes by day, in time order.
        market: The market's closes by day.
        reported: The closes of its quarters in ``alpha-vantage-earnings``.

    Returns:
        The releases with a return on both days, in time order.
    """
    out = []
    for bar in events:
        close = bar.values.get(earnings.RELEASE_CLOSE)
        at = datetime.fromisoformat(bar.time).astimezone(earnings.NEW_YORK)
        if close is None or at.time() < earnings.CLOSE or at.weekday() > earnings.FRIDAY:
            continue
        reacting = datetime.fromtimestamp(close, earnings.NEW_YORK).date().isoformat()
        moves = [hedged(stock, market, day) for day in (at.date().isoformat(), reacting)]
        if moves[0] is None or moves[1] is None:
            continue
        near = min(reported, key=lambda t: abs(t - close), default=None)
        if near is not None and abs(near - close) > NEAREST:
            near = None
        out.append(Release(bar.time, moves[0], moves[1], close, near))
    return out


def is_late_filer(releases: Sequence[Release]) -> bool:
    """Whether the price and Alpha Vantage both say that a company files late as a habit.

    Args:
        releases: Its releases (:func:`late_releases`).

    Returns:
        True for :data:`ENOUGH` releases or more, where each source says so for :data:`HALF`
        of them or more.
    """
    n = len(releases)
    return n >= ENOUGH and all(
        sum(said) >= HALF * n for said in ([r.moved for r in releases], [r.early for r in releases])
    )


def first_vintages(bars: Sequence[Mapping[str, Any]]) -> list[Bar]:
    """The first filed value of each quarter, which is what a run sees when it comes out.

    Args:
        bars: The stored lines of an ``eps_diluted_q`` series, with every vintage.

    Returns:
        One bar a quarter, in time order.
    """
    first: dict[str, dict[str, Any]] = {}
    for line in sorted(bars, key=lambda line: line["values"].get(KNOWN, 0.0)):
        first.setdefault(line["time"], line["values"])
    return [Bar(time, first[time]) for time in sorted(first)]


def changed(events: Sequence[Bar], eps: Sequence[Bar],
            releases: Sequence[Release]) -> tuple[int, int]:  # fmt: skip
    """How many surprise bars change when each early report gets its earlier close.

    Args:
        events: A company's ``sec-edgar`` bars.
        eps: Its quarterly EPS (:func:`first_vintages`).
        releases: Its releases (:func:`late_releases`).

    Returns:
        The bars that change, by time or value, and all the bars.
    """
    early = {r.time: r.reported for r in releases if r.early}
    moved = [Bar(b.time, b.values | {earnings.RELEASE_CLOSE: early[b.time]})
             if b.time in early else b for b in events]  # fmt: skip
    before, after = earnings.release_bars(events, eps), earnings.release_bars(moved, eps)
    kept = {(b.time, tuple(sorted(b.values.items()))) for b in after}
    return sum((b.time, tuple(sorted(b.values.items()))) not in kept for b in before), len(before)


def row(ticker: str, releases: Sequence[Release], bars: tuple[int, int]) -> dict[str, Any]:
    """One company's line of :data:`OUT`.

    Args:
        ticker: The ticker's id.
        releases: Its releases, one or more.
        bars: Its surprise bars that change, and all of them (:func:`changed`).

    Returns:
        The line.
    """
    return {
        "ticker": ticker,
        "releases": len(releases),
        "moved more on the filing day": sum(r.moved for r in releases),
        "earlier in alpha-vantage-earnings": sum(r.early for r in releases),
        "no quarter in alpha-vantage-earnings": sum(r.reported is None for r in releases),
        "median move, filing day": round(statistics.median(abs(r.filed) for r in releases), 4),
        "median move, reacting day": round(statistics.median(abs(r.reacting) for r in releases), 4),
        "late filer": is_late_filer(releases),
        "surprise bars changed": bars[0],
        "surprise bars": bars[1],
    }


def series(unit: units.Ticker, dataset: str) -> list[Source]:
    """A ticker's series in a dataset, the earliest window first.

    Args:
        unit: The ticker.
        dataset: The dataset.

    Returns:
        The series, or none when the ticker has no source there.
    """
    return [Source(dataset, s) for s in symbol_windows.symbols(unit, dataset)]


def company(unit: units.Ticker, store: Store, reports: Store, market: Mapping[str, float],
            ) -> tuple[list[Bar], list[Release], list[Source]]:  # fmt: skip
    """A company's filings, and its releases after the close.

    Args:
        unit: The ticker.
        store: The store of the prices and the filings.
        reports: The store of ``alpha-vantage-earnings``.
        market: The market's closes by day.

    Returns:
        Its ``sec-edgar`` bars, its releases (:func:`late_releases`) and its ``sec-edgar`` series.
    """
    sources = series(unit, "sec-edgar")
    events = symbol_windows.joined([store.bars(s) for s in sources])
    stock = closes([b for s in series(unit, "yahoo-finance") for b in store.bars(s)])
    reported = [datetime.fromisoformat(b.time).timestamp()
                for s in series(unit, ALPHA) for b in reports.bars(s)]  # fmt: skip
    return events, late_releases(events, dict(sorted(stock.items())), market, reported), sources


def study(registry: units.Registry, store: Store, reports: Store) -> list[dict[str, Any]]:
    """Every company's line.

    Args:
        registry: The registry.
        store: The store of the prices, the filings and the EPS.
        reports: The store of ``alpha-vantage-earnings``.

    Returns:
        The lines, by ticker. A company with no release after the close, or with no prices in
        ``yahoo-finance``, has none.
    """
    market, rows = closes(store.bars(MARKET)), []
    for ticker in sorted(registry.strategies[UNIVERSE].tickers):
        unit = registry.tickers[ticker]
        events, releases, _ = company(unit, store, reports, market)
        if not releases:
            continue
        names = [xbrl.symbol(s.symbol, earnings.EPS_FIELD, unit.share_class)
                 for s in series(unit, "sec-xbrl")]  # fmt: skip
        eps = first_vintages([x for n in names for x in store.records(Source("sec-xbrl", n))])
        rows.append(row(ticker, releases, changed(events, eps, releases)))
    return rows


def with_closes(lines: Sequence[Mapping[str, Any]],
                early: Mapping[str, float]) -> list[dict[str, Any]]:  # fmt: skip
    """A ``sec-edgar`` series' lines, with an earlier reacting close where one is given.

    Args:
        lines: The stored lines.
        early: The earlier close of each release, by its acceptance time.

    Returns:
        New lines. The lines given don't change.
    """
    return [{**x, "values": {**x["values"], earnings.RELEASE_CLOSE: early[x["time"]]}}
            if x["time"] in early and earnings.RELEASE_CLOSE in x["values"] else dict(x)
            for x in lines]  # fmt: skip


def backtest(registry: units.Registry, store: Store, reports: Store,
             late: Sequence[str]) -> None:  # pragma: no cover (harness)  # fmt: skip
    """Evaluate :data:`UNIVERSE` as it is and with the late filers' earlier closes, and print both.

    It evaluates at the time of the strategy's record. It writes no record and no simulation.

    Args:
        registry: The registry.
        store: The strategy's store.
        reports: The store of ``alpha-vantage-earnings``.
        late: The late filers' tickers.
    """
    from open_familyoffice.backtests import BACKTESTS, recorded_family
    from open_familyoffice.costs.costs import VENUES
    from open_familyoffice.evaluation.harness import Settings, evaluate
    from open_familyoffice.strategies import records, targets_for

    unit = registry.strategies[UNIVERSE]
    at = datetime.fromisoformat(json.loads((BACKTESTS / f"{UNIVERSE}.json").read_text())["run"])
    data = dict(records(registry, store, [unit]))
    moved = dict(data)
    market = closes(store.bars(MARKET))
    for ticker in late:
        _, releases, sources = company(registry.tickers[ticker], store, reports, market)
        early = {r.time: r.reported for r in releases if r.early and r.reported is not None}
        for source in sources:
            moved[source] = with_closes(data[source], early)
    # The control has no filings of these companies. Its result must differ, or the edits
    # don't reach the harness.
    control = {k: [] if k in {x for t in late for x in series(registry.tickers[t], "sec-edgar")}
               else v for k, v in data.items()}  # fmt: skip
    found = {}
    for name, rows in (("as it is", data), ("earlier closes", moved), ("control", control)):
        found[name] = evaluate(registry, rows, unit, targets_for(unit), at,
                               Settings(VENUES["ibkr-us-stocks"], "uk"),
                               family=recorded_family(registry, unit)).to_dict()  # fmt: skip
        kept, base = found[name], found["as it is"]
        same = sum(a == b for a, b in zip(kept["series"], base["series"], strict=True))
        print(f"{name}: {kept['verdict']}, DSR {kept['metrics'].get('dsr')}, "
              f"{same} of {len(base['series'])} periods as recorded", flush=True)  # fmt: skip


def main(argv: Sequence[str] | None = None) -> None:
    """Run the study, write :data:`OUT` and print the totals.

    Args:
        argv: The command line, or None for the process's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, default=CACHE / "backtests" / UNIVERSE)
    parser.add_argument("--earnings", type=Path, default=CACHE / "volume-staging" / ALPHA)
    parser.add_argument("--backtest", action="store_true",
                        help="also evaluate it with the late filers' earlier closes")  # fmt: skip
    args = parser.parse_args(argv)
    registry, store, reports = (
        units.load(ROOT / "registry"),
        Store(args.store),
        Store(args.earnings),
    )
    rows = study(registry, store, reports)
    OUT.write_text("".join(json.dumps(r) + "\n" for r in rows))
    for name in ("releases", "moved more on the filing day", "earlier in alpha-vantage-earnings",
                 "surprise bars changed", "surprise bars"):  # fmt: skip
        print(f"{name}: {sum(r[name] for r in rows)}")
    print(f"companies: {len(rows)}")
    late = [r["ticker"] for r in rows if r["late filer"]]
    print(f"late filers: {late}")
    if args.backtest:
        backtest(registry, store, reports, late)  # pragma: no cover (harness)


if __name__ == "__main__":
    main()
