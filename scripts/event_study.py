"""Study every type of event in the catalogue in one table, with one count of trials (#3729).

The rules were posted on #3729 before any return was read. In short:

- **Company events** enter at the first daily open after the event became public, and hold 1, 3
  or 5 sessions. The return is the stock's, less its hedge in SPY and in its best-fitting
  sector fund. The hedge is fitted on the sessions before the entry.
- **Macro events** enter at the first hourly bar that opens after the event. They hold to that
  bar's close, the session's close or the next session's close. The return is the
  instrument's, less the mean of the same clock window on nearby sessions with no event.
- **The tests** are in ``event_study_measures``. Each type times each holding period (times each
  instrument) is one trial, and Benjamini and Hochberg's procedure runs over all of them.
- **The holdout** from 2024 is read only with ``--holdout``, and only for the pairs that pass.

Build the catalogue first (``scripts/event_catalogue.py``). Then:

    uv run python scripts/event_study.py [--holdout | --table]

It writes ``docs/analyses/event-catalogue.jsonl``, one line a pair, and prints a summary.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from bisect import bisect_right
from collections import defaultdict
from collections.abc import Collection, Iterable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import event_catalogue as catalogue  # noqa: E402
from event_catalogue import MACRO, Event, Reader, moment  # noqa: E402
from event_filings_pull import INDEX, STAGING  # noqa: E402
from event_study_hourly import WINDOWS, Intraday, against_controls  # noqa: E402
from event_study_measures import Panel, hedges, likeness, tested  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.data import dukascopy  # noqa: E402
from open_familyoffice.data.macro.nyse_calendar import ET  # noqa: E402
from open_familyoffice.evaluation.stats.haircut import bh, bhy  # noqa: E402
from open_familyoffice.schedule import HOURLY  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "analyses" / "event-catalogue.jsonl"
FIRST, LAST = "2009-01-01", "2023-12-31"  # the study's sample
HELD_OUT, HELD_END = "2024-01-01", "2026-11-30"  # the holdout, read once
HOLDINGS = (1, 3, 5)  # sessions
EVENTS, DAYS, MACRO_EVENTS = 100, 50, 60  # the fewest that a pair needs to be tested
BIG = ("FOMC statement", "CPI", "Employment Situation")  # never a control day
RATE = 0.10  # the false discovery rate
BP = 1e4
FUND_SPREAD, COMMISSION = 2.0, 1.0  # basis points a round trip: assumed (#3729, rule 8)
# The study was fixed before these had a registered spread (#4485), so they keep FUND_SPREAD.
ASSUMED_SPREAD = frozenset({"USO"})
DOWN = {f"8-K {i}" for i in ("1.02", "1.03", "1.05", "2.04", "2.05", "2.06", "3.01", "4.02")} | {
    catalogue.LATE_FILING,
    catalogue.OFFERING,
    catalogue.INSIDER_SALES,
    catalogue.BREAK_UP,
}
UP = {catalogue.STAKE, catalogue.INSIDER_BUYS, catalogue.VOLUME, catalogue.BREAK_DOWN}
BASELINE = "every member day"  # the row of the same measure with no event


def read(path: Path) -> list[Event]:
    """The events of a catalogue file.

    Args:
        path: The file that ``event_catalogue.main`` wrote.

    Returns:
        The events.
    """
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        for field in ("happened", "public"):
            row[field] = datetime.fromisoformat(row[field]).timestamp()
        out.append(Event(**row))
    return out


def stamps(panel: Panel) -> list[float]:
    """When each session opens.

    Args:
        panel: The prices.

    Returns:
        The opens, in seconds since 1970.
    """
    return [moment(day, catalogue.OPEN) for day in panel.days]


def expected(name: str) -> int:
    """The direction that the rules gave a type before the study.

    Args:
        name: The type.

    Returns:
        1 for up, -1 for down and 0 for none.
    """
    return int(name in UP) - int(name in DOWN)


def company_rows(events: Sequence[Event], panel: Panel, spreads: Mapping[str, float],
                 first: str, signed: Collection[str] = ()) -> list[dict[str, Any]]:  # fmt: skip
    """One row for each type of company event and holding period.

    Args:
        events: The company events, already spaced (``event_catalogue.spaced``).
        panel: The daily prices, which end where the sample does.
        spreads: Each stock's round-trip spread, in basis points.
        first: The first day of the sample, YYYY-MM-DD.
        signed: The types whose returns are multiplied by the sign of each event's size (#3848).

    Returns:
        The rows, without q-values. A pair with too few events has no test.
    """
    fit, daily, opens = hedges(panel), panel.returns(), stamps(panel)
    column = {name: n for n, name in enumerate(panel.names)}
    start = bisect_right([d.isoformat() for d in panel.days], first)
    groups: dict[str, dict[tuple[int, int], float]] = defaultdict(dict)
    for event in events:
        entry = bisect_right(opens, event.public)
        if start <= entry < len(opens):
            sign = math.copysign(1.0, event.size or 0.0) if event.type in signed else 1.0
            groups[event.type][entry, column[event.subject]] = sign
    out = []
    for sessions in HOLDINGS:
        value = fit.unexplained(panel.held(sessions))
        scaled = value / (fit.risk * math.sqrt(sessions))
        for name in sorted(groups):
            pairs = [(t, n) for t, n in sorted(groups[name])
                     if np.isfinite(value[t, n]) and np.isfinite(scaled[t, n])]  # fmt: skip
            row: dict[str, Any] = {"type": name, "holding": f"{sessions} sessions",
                                   "expected": expected(name), "events": len(pairs),
                                   "days": len({t for t, _ in pairs})}  # fmt: skip
            if row["events"] >= EVENTS and row["days"] >= DAYS:
                t, n = np.array([p[0] for p in pairs]), np.array([p[1] for p in pairs])
                alike = pooled(daily, fit, pairs)
                sign = np.array([groups[name][p] for p in pairs])
                row |= tested(sign * value[t, n], sign * scaled[t, n], t, sessions, alike)
                legs = (np.array([spreads[panel.names[k]] for k in n]) + COMMISSION
                        + np.abs(fit.market[t, n]) * spreads[catalogue.MARKET]
                        + np.abs(fit.sector[t, n]) * FUND_SPREAD)  # fmt: skip
                row["cost"] = float(legs.mean()) / BP
            out.append(row)
    return out


def pooled(daily: np.ndarray, fit: Any, pairs: Sequence[tuple[int, int]]) -> float:
    """The mean correlation between the residuals of events that enter on one day.

    Args:
        daily: The daily returns.
        fit: The hedges.
        pairs: Each event's entry session and column.

    Returns:
        The mean over every pair of events on one day, or 0 with no such pair.
    """
    by: dict[int, list[int]] = defaultdict(list)
    for t, n in pairs:
        by[t].append(n)
    found = [likeness(daily, fit, t, columns) for t, columns in by.items()]
    count = sum(c for _, c in found)
    return sum(s for s, _ in found) / count if count else 0.0


def baseline(panel: Panel, inside: np.ndarray, first: str) -> list[dict[str, Any]]:
    """The same hedged return over every member day, with no event asked for.

    Args:
        panel: The daily prices.
        inside: Whether each stock was a member at each session.
        first: The first day of the sample.

    Returns:
        One row for each holding period. It isn't a trial.
    """
    fit = hedges(panel)
    start = bisect_right([d.isoformat() for d in panel.days], first)
    out = []
    for sessions in HOLDINGS:
        value = fit.unexplained(panel.held(sessions))[start:, : panel.market]
        kept = value[inside[start:] & np.isfinite(value)]
        out.append({"type": BASELINE, "holding": f"{sessions} sessions", "events": len(kept),
                    "mean": float(kept.mean()) if len(kept) else 0.0})  # fmt: skip
    return out


def macro_rows(events: Sequence[Event], series: Mapping[str, Intraday],
               spreads: Mapping[str, float], first: str) -> list[dict[str, Any]]:  # fmt: skip
    """One row for each type of macro event, instrument and holding period.

    Args:
        events: The macro events.
        series: Each instrument's bars, which end where the sample does.
        spreads: Each instrument's round-trip spread, in basis points.
        first: The first day of the sample, YYYY-MM-DD.

    Returns:
        The rows, without q-values. A pair with too few events has no test.
    """
    begin = datetime.fromisoformat(first).replace(tzinfo=ET).timestamp()
    out = []
    for ticker, bars in series.items():
        entries: dict[str, list[int]] = {}
        for name in MACRO:
            found = {bars.entry(e.public) for e in events if e.type == name}
            by = {int(bars.session[b]): b for b in sorted(found, reverse=True)
                  if b < len(bars.start)}  # fmt: skip
            entries[name] = [by[s] for s in sorted(by)]  # the first entry of each session
        big = {int(bars.session[b]) for name in BIG for b in entries[name]}
        for name, kind in MACRO.items():
            if ticker not in kind.instruments:
                continue
            avoid = big | {int(bars.session[b]) for b in entries[name]}
            mine = [b for b in entries[name] if bars.start[b] >= begin]
            for holding in WINDOWS:
                values, scaled, sessions = against_controls(bars, mine, avoid, holding)
                row: dict[str, Any] = {"type": name, "instrument": ticker, "holding": holding,
                                       "expected": 0, "events": len(values),
                                       "days": len(set(sessions))}  # fmt: skip
                if len(values) >= MACRO_EVENTS:
                    row |= tested(np.array(values), np.array(scaled), np.array(sessions), 1, 0.0)
                    row["cost"] = spreads[ticker] / BP
                out.append(row)
    return out


def judged(rows: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """The rows with their q-values over the whole table, and whether each clears its costs.

    Args:
        rows: The rows of every type.

    Returns:
        New rows. ``found`` is a q-value at or under :data:`RATE`. ``clears`` also needs the mean
        to beat the cost, and ``firmly`` the near end of the interval.
    """
    trials = [k for k, row in enumerate(rows) if "p" in row]
    p = [rows[k]["p"] for k in trials]
    q = dict(zip(trials, zip(bh(p), bhy(p), strict=True), strict=True)) if p else {}
    out = []
    for k, row in enumerate(rows):
        new = dict(row)
        if k in q:
            new["q"], new["q_by"] = q[k]
            new["found"] = new["q"] <= RATE
            near = min(abs(new["low"]), abs(new["high"])) if new["low"] * new["high"] > 0 else 0.0
            new["clears"] = new["found"] and abs(new["mean"]) > new["cost"]
            new["firmly"] = new["found"] and near > new["cost"]
        out.append(new)
    return out


def key(row: Mapping[str, Any]) -> tuple[str, str, str]:
    """What names a trial.

    Args:
        row: A row of the table.

    Returns:
        Its type, its instrument or "", and its holding period.
    """
    return row["type"], row.get("instrument", ""), row["holding"]


def rounded(row: Mapping[str, Any]) -> str:
    """A row as one line of JSON, its numbers to 6 significant digits.

    Args:
        row: The row.

    Returns:
        The line.
    """
    return json.dumps({k: float(f"{v:.6g}") if isinstance(v, float) else v
                       for k, v in row.items()}) + "\n"  # fmt: skip


def table(rows: Iterable[Mapping[str, Any]]) -> str:
    """The study's trials as a Markdown table, for ``docs/analyses/event-catalogue.md``.

    The break-even cost is the size of the mean: the round trip that would take all of it.

    Args:
        rows: The recorded rows.

    Returns:
        The table, with a line for each tested pair, in the order recorded.
    """
    lines = ["| type | on | holding | events | days | mean, bp | 95% interval | adjusted p | "
             "break-even, bp | cost, bp |", "|---|---|---|" + "---:|" * 7]  # fmt: skip
    for r in rows:
        if r["sample"] == "study" and "p" in r:
            mean, low, high, cost = (r[k] * BP for k in ("mean", "low", "high", "cost"))
            cells = (r["type"], r.get("instrument", "hedged stock"), r["holding"],
                     f"{r['events']:,}", f"{r['days']:,}", f"{mean:+.1f}",
                     f"{low:+.1f} to {high:+.1f}", f"{r['q']:.3f}", f"{abs(mean):.1f}",
                     f"{cost:.1f}")  # fmt: skip
            lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def spread_of(registry: units.Registry, names: Iterable[str]) -> dict[str, float]:
    """Each ticker's registered spread in basis points, or the median of those that have one.

    Args:
        registry: The registry.
        names: The tickers.

    Returns:
        The spreads.
    """
    given = {n: registry.tickers[n].spread for n in names}
    typical = statistics.median(s.bps for s in given.values() if s)
    return {n: s.bps if s else typical for n, s in given.items()}


def macro_cost(ticker: units.Ticker) -> float:
    """The spread that a macro trade pays, in basis points.

    Args:
        ticker: The instrument.

    Returns:
        Its registered spread, or :data:`FUND_SPREAD` when it has none or the study assumed one.
    """
    if ticker.spread is None or ticker.id in ASSUMED_SPREAD:
        return FUND_SPREAD
    return ticker.spread.bps


def run(registry: units.Registry, reader: Reader, events: Sequence[Event], first: str,
        last: str) -> list[dict[str, Any]]:  # fmt: skip
    """The rows of one sample, from prices that end at its last day.

    Args:
        registry: The registry.
        reader: Reads the series.
        events: The whole catalogue.
        first: The first day.
        last: The last day. No later price is loaded.

    Returns:
        The company rows, the macro rows and the baseline, with no q-values.
    """
    names = catalogue.tickers(registry)
    panel = catalogue.panel(registry, reader, names, last)
    opens = stamps(panel)
    company = [e for e in events if e.type not in MACRO]
    kept = catalogue.spaced(company, opens, max(HOLDINGS))
    spreads = spread_of(registry, [*names, catalogue.MARKET])
    rows = company_rows(kept, panel, spreads, first)
    index = {t: reader.lines(units.Source(INDEX, f"{catalogue.SP100}.{s.symbol}"))
             for t in names for s in registry.tickers[t].sources
             if s.dataset == INDEX}  # fmt: skip
    inside = np.array([[catalogue.members(index[t], at) for t in names] for at in opens])
    series, costs = {}, {}
    for ticker in sorted({t for kind in MACRO.values() for t in kind.instruments}):
        unit = registry.tickers[ticker]
        source = unit.price(HOURLY)
        currency = source.dataset == dukascopy.DATASET
        series[ticker] = Intraday.of(reader.lines(source, HOURLY), currency, last)
        costs[ticker] = macro_cost(unit)
    macro = [e for e in events if e.type in MACRO]
    return rows + macro_rows(macro, series, costs, first) + baseline(panel, inside, first)


def main(args: Sequence[str] | None = None) -> None:
    """Run the study, or read the holdout for the pairs that passed.

    Args:
        args: The command's arguments, or None for ``sys.argv``.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--store", type=Path, default=catalogue.STORE)
    parser.add_argument("--staging", type=Path, default=STAGING)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--holdout", action="store_true", help="read 2024 onward, once")
    parser.add_argument("--table", action="store_true", help="print the recorded trials")
    given = parser.parse_args(args)
    if given.table:
        print(table(map(json.loads, given.out.read_text(encoding="utf-8").splitlines())))
        return
    registry = units.load()
    reader = Reader([Store(given.staging), Store(given.store)])
    events = read(given.staging / catalogue.OUT)
    if given.holdout:
        recorded = [json.loads(x) for x in given.out.read_text(encoding="utf-8").splitlines()]
        passed = {key(r) for r in recorded if r.get("found")}
        if not passed or any(r["sample"] == "holdout" for r in recorded):
            print("The holdout stays shut: no pair passed, or it was read before.")
            return
        rows = [r for r in run(registry, reader, events, HELD_OUT, HELD_END) if key(r) in passed]
        lines = [rounded({"sample": "holdout", **r}) for r in rows]
        with given.out.open("a", encoding="utf-8") as file:
            file.writelines(lines)
        print("".join(lines), end="")
        return
    rows = judged(run(registry, reader, events, FIRST, LAST))
    given.out.write_text("".join(rounded({"sample": "study", **r}) for r in rows), encoding="utf-8")
    trials = [r for r in rows if "p" in r]
    print(f"{datetime.now(UTC):%Y-%m-%d %H:%M} UTC: {len(trials)} trials, "
          f"{sum(r['found'] for r in trials)} found at {RATE:.0%}, "
          f"{sum(r['clears'] for r in trials)} clear their costs, "
          f"{sum(r['firmly'] for r in trials)} firmly")  # fmt: skip
    for r in sorted(trials, key=lambda r: r["p"])[:40]:
        print(f"{r['type']:28} {r.get('instrument', ''):7} {r['holding']:10} {r['events']:6} "
              f"{r['days']:5} {r['mean'] * BP:8.1f} [{r['low'] * BP:7.1f}, {r['high'] * BP:7.1f}] "
              f"p {r['p']:.4f} q {r['q']:.3f} cost {r['cost'] * BP:.1f}")  # fmt: skip


if __name__ == "__main__":  # pragma: no cover
    main()
