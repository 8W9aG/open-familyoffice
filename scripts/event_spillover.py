"""Test whether a company's earnings news moves the companies linked to it (#3734).

The rules were posted on #3734 before any return of a linked company was read. In short:

- **The source** is an earnings release of ``event_surprise`` (#3848), in the groups ``miss``
  and ``better less worse``.
- **The links** (:data:`LINKS`) are the ones known when the release was public. They come from
  the customers that a 10-K names and the SIC code in its header (``spillover_links``). They
  also come from the past correlation of the hedged returns.
- **The linked company** is in the S&P 100, and has no event of its own near the entry.
- **Everything else** is the study of #3729: the entry, the hedge, the tests, the costs, the
  sample and the holdout. The trials of all three studies are one family.

It needs the catalogue (``scripts/event_catalogue.py``) and the rows of ``spillover_links``:

    uv run python scripts/event_spillover.py [--holdout | --table]

It writes ``papers/event-spillovers-sp100/results.jsonl``, and prints the trials.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import event_catalogue as catalogue  # noqa: E402
import event_study as study  # noqa: E402
import event_surprise as surprise  # noqa: E402
import spillover_links  # noqa: E402
from event_catalogue import DAY, Event, Reader  # noqa: E402
from event_filings_pull import EDGAR, INDEX, STAGING  # noqa: E402
from event_study_measures import WINDOW, Hedges, Panel, clustered, hedges  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.storage.symbol_windows import window  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

OUT = study.ROOT / "papers" / "event-spillovers-sp100" / "results.jsonl"
SUPPLIER, CUSTOMER = "supplier", "customer"  # what the linked company is to the source
COMPETITOR, ALIKE, NONE = "competitor", "most alike", "no link"
LINKS = (SUPPLIER, CUSTOMER, COMPETITOR, ALIKE)
GROUPS = {surprise.MISS: -1, surprise.SPREAD: 1}  # each group's expected direction
PEERS = 5  # the companies that count as most alike
FRESH = 550 * DAY  # how long a 10-K counts, when the company files no other
MARKET_ONLY = "reaction session, market hedge"  # a check added after the trials were read
LONGEST = max(study.HOLDINGS)
NOT_OWN = (catalogue.INSIDER_BUYS, catalogue.INSIDER_SALES, catalogue.GAP_UP, catalogue.GAP_DOWN,
           catalogue.VOLUME, catalogue.VOLATILITY, catalogue.BREAK_UP,
           catalogue.BREAK_DOWN)  # fmt: skip


@dataclass(frozen=True)
class Report:
    """What a company's 10-K says of its links, from when it was accepted."""

    public: float
    sic: str | None
    customers: frozenset[str]


def reports(registry: units.Registry, names: Sequence[str],
            folder: Path) -> dict[str, list[Report]]:  # fmt: skip
    """Each ticker's 10-Ks, in time order.

    Args:
        registry: The registry.
        names: The tickers.
        folder: The rows of ``spillover_links``, one file a CIK.

    Returns:
        The reports. A ticker whose company changed its CIK has those of both.
    """
    out: dict[str, list[Report]] = {}
    for ticker in names:
        mine = []
        for source in registry.tickers[ticker].sources:
            if source.dataset != EDGAR:
                continue
            cik, first, last = window(source.symbol)
            for line in (folder / f"{cik}.jsonl").read_text(encoding="utf-8").splitlines():
                row = json.loads(line)
                if first <= row["accepted"][:10] <= last:
                    at = datetime.fromisoformat(row["accepted"]).timestamp()
                    mine.append(Report(at, row["sic"], frozenset(row["customers"])))
        out[ticker] = sorted(mine, key=lambda r: r.public)
    return out


def latest(filed: Sequence[Report], at: float) -> Report | None:
    """A company's newest 10-K at a time.

    Args:
        filed: Its reports, in time order.
        at: The time, in seconds since 1970.

    Returns:
        The report, or None when there is none in the :data:`FRESH` seconds before.
    """
    k = bisect_right([r.public for r in filed], at) - 1
    return filed[k] if k >= 0 and at - filed[k].public <= FRESH else None


def alike(daily: np.ndarray, fit: Hedges, t: int, source: int,
          columns: Sequence[int]) -> list[int]:  # fmt: skip
    """The stocks whose hedged daily returns move most with the source's, before an entry.

    Args:
        daily: The daily returns.
        fit: The hedges.
        t: The entry session. No return of it or after it is read.
        source: The source's column.
        columns: The columns to choose from.

    Returns:
        At most :data:`PEERS` columns with a correlation above 0, the highest first.
    """
    past, every = daily[max(0, t - WINDOW) : t], np.array([source, *columns])
    left = (past[:, every] - fit.constant[t, every] - fit.market[t, every] * past[:, [fit.column]]
            - fit.sector[t, every] * past[:, fit.fund[t, every]])  # fmt: skip
    left = np.where(np.isfinite(left), left, 0.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        likeness = (left[:, 0] @ left[:, 1:]) / np.sqrt(
            (left[:, 0] ** 2).sum() * (left[:, 1:] ** 2).sum(axis=0)
        )
    likeness = np.where(np.isfinite(likeness), likeness, 0.0)
    best = np.argsort(-likeness, kind="stable")[:PEERS]
    return [columns[k] for k in best if likeness[k] > 0]


@dataclass(frozen=True)
class World:
    """What was known of the companies at each session.

    Attributes:
        panel: The daily prices.
        fit: The hedges.
        daily: The daily returns.
        opens: When each session opens, in seconds since 1970.
        index: Each ticker's lines of ``index-history``.
        filed: Each ticker's 10-Ks.
        own: When each ticker's own events became public, in order.
    """

    panel: Panel
    fit: Hedges
    daily: np.ndarray
    opens: list[float]
    index: Mapping[str, list[dict[str, Any]]]
    filed: Mapping[str, list[Report]]
    own: Mapping[str, list[float]]

    def members(self, at: float) -> list[int]:
        """The columns of the companies in the S&P 100 at a time.

        Args:
            at: The time.

        Returns:
            The columns.
        """
        return [n for n in self.panel.stocks
                if catalogue.members(self.index[self.panel.names[n]], at)]  # fmt: skip

    def quiet(self, ticker: str, t: int) -> bool:
        """Whether a company has no event of its own near an entry.

        Args:
            ticker: The company.
            t: The entry session.

        Returns:
            False with an event from the open of the session before the entry to the close of
            the last session held.
        """
        last = min(t + LONGEST, len(self.opens)) - 1
        end = catalogue.moment(self.panel.days[last], catalogue.CLOSE)
        times = self.own.get(ticker, [])
        k = bisect_left(times, self.opens[max(t - 1, 0)])
        return k == len(times) or times[k] > end

    def linked(self, event: Event, t: int) -> dict[str, list[str]]:
        """The members linked to an event's company when the event became public.

        Args:
            event: The source event.
            t: Its entry session.

        Returns:
            The tickers of each link, and of the members with none.
        """
        names, source = self.panel.names, event.subject
        mine = latest(self.filed[source], event.public)
        out: dict[str, list[str]] = {link: [] for link in (*LINKS, NONE)}
        near = [n for n in self.members(event.public) if names[n] != source]
        fitted = [n for n in near if self.fit.fund[t, n] >= 0]
        column = names.index(source)
        if self.fit.fund[t, column] >= 0:
            out[ALIKE] = [names[n] for n in alike(self.daily, self.fit, t, column, fitted)]
        for ticker in (names[n] for n in near):
            theirs = latest(self.filed[ticker], event.public)
            if theirs and source in theirs.customers:
                out[SUPPLIER].append(ticker)
            if mine and ticker in mine.customers:
                out[CUSTOMER].append(ticker)
            if mine and theirs and mine.sic and mine.sic == theirs.sic:
                out[COMPETITOR].append(ticker)
            if not any(ticker in out[link] for link in LINKS):
                out[NONE].append(ticker)
        return out


def direction(event: Event) -> int:
    """The sign that multiplies the returns after a source event.

    Args:
        event: The event.

    Returns:
        1 for every miss, as in #3848, and else the sign of the news.
    """
    return 1 if event.type == surprise.MISS else int(math.copysign(1, event.size or 0.0))


def spillovers(world: World, sources: Sequence[Event],
               counts: Counter[tuple[str, str]]) -> list[Event]:  # fmt: skip
    """One event for each linked company, entry session, link and group.

    Args:
        world: What was known at each session.
        sources: The source events.
        counts: Filled with how many linked companies were kept, and left out for an event of
            their own, by the link and its group.

    Returns:
        The events. The type is the link and the group, the subject is the linked company and
        the size is the sign of the news. Signs that cancel leave no event.
    """
    signs: dict[tuple[str, int, str], int] = defaultdict(int)
    public: dict[tuple[str, int, str], float] = {}
    for event in sources:
        t = bisect_right(world.opens, event.public)
        if t >= len(world.opens):
            continue
        for link, tickers in world.linked(event, t).items():
            name = f"{link}: {event.type}"
            for ticker in tickers:
                kept = world.quiet(ticker, t)
                counts[name, "kept" if kept else "own event"] += 1
                if kept:
                    signs[name, t, ticker] += direction(event)
                    public[name, t, ticker] = event.public
    return [Event(name, ticker, public[name, t, ticker], public[name, t, ticker], "", False,
                  float(np.sign(total)))
            for (name, t, ticker), total in sorted(signs.items()) if total]  # fmt: skip


def group(name: str) -> str:
    """The source's group in a row's type.

    Args:
        name: Such as "supplier: miss".

    Returns:
        Such as "miss".
    """
    return name.split(": ", 1)[1]


def reactions(world: World, events: Sequence[Event], start: int,
              alone: bool = False) -> list[dict[str, Any]]:  # fmt: skip
    """The hedged return of the session that reacts to the news. It can't be traded.

    Args:
        world: What was known at each session.
        events: The linked companies' events.
        start: The first session of the sample.
        alone: Hedge the market alone, and leave the sector fund's move in.

    Returns:
        One row a type, with the 95% interval of the mean.
    """
    move = world.fit.unexplained(world.daily)
    if alone:
        move = world.daily - world.fit.alone * world.daily[:, [world.fit.column]]
    column = {name: n for n, name in enumerate(world.panel.names)}
    found: dict[str, list[tuple[float, int]]] = defaultdict(list)
    for event in events:
        t = bisect_right(world.opens, event.public)
        got = move[t, column[event.subject]]
        if t >= start and np.isfinite(got):
            found[event.type].append((got * (event.size or 0.0), t))
    out = []
    for name, pairs in sorted(found.items()):
        row = {"type": name, "holding": MARKET_ONLY if alone else surprise.REACTION,
               "expected": GROUPS[group(name)], "check": True, "events": len(pairs)}  # fmt: skip
        if len({t for _, t in pairs}) > 1:
            values, entries = (np.array(x) for x in zip(*pairs, strict=True))
            row |= {k: v for k, v in clustered(values, entries, 1).items() if k != "se"}
        out.append(row)
    return out


def world_of(registry: units.Registry, reader: Reader, events: Sequence[Event], last: str,
             folder: Path) -> World:  # fmt: skip
    """Read what the study needs, with no price after its last day.

    Args:
        registry: The registry.
        reader: Reads the series.
        events: The catalogue.
        last: The last day, YYYY-MM-DD.
        folder: The rows of ``spillover_links``.

    Returns:
        The prices, the hedges, the members, the 10-Ks and the companies' own events.
    """
    names = catalogue.tickers(registry)
    panel = catalogue.panel(registry, reader, names, last)
    index = {t: reader.lines(units.Source(INDEX, f"{catalogue.SP100}.{s.symbol}"))
             for t in names for s in registry.tickers[t].sources
             if s.dataset == INDEX}  # fmt: skip
    own: dict[str, list[float]] = defaultdict(list)
    for event in events:
        if event.type not in catalogue.MACRO and event.type not in NOT_OWN:
            own[event.subject].append(event.public)
    times = {ticker: sorted(found) for ticker, found in own.items()}
    return World(panel, hedges(panel), panel.returns(), study.stamps(panel), index,
                 reports(registry, names, folder), times)  # fmt: skip


def run(registry: units.Registry, reader: Reader, events: Sequence[Event], folder: Path,
        first: str, last: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:  # fmt: skip
    """The rows of one sample, from prices that end at its last day.

    Args:
        registry: The registry.
        reader: Reads the series.
        events: The catalogue.
        folder: The rows of ``spillover_links``.
        first: The first day.
        last: The last day. No later price is loaded.

    Returns:
        The trials' rows without q-values, then the checks: the members with no link, the
        session that reacts, and the number of linked companies kept and left out.
    """
    world = world_of(registry, reader, events, last, folder)
    start = bisect_right([d.isoformat() for d in world.panel.days], first)
    news = [e for e in surprise.surprises(registry, reader, events, world.opens)
            if e.type in GROUPS and bisect_right(world.opens, e.public) >= start]  # fmt: skip
    counts: Counter[tuple[str, str]] = Counter()
    found = spillovers(world, news, counts)
    spreads = study.spread_of(registry, [*world.panel.names[: world.panel.market],
                                         catalogue.MARKET])  # fmt: skip
    rows = [{**row, "expected": GROUPS[group(row["type"])]}
            for row in study.company_rows(found, world.panel, spreads, first,
                                          {e.type for e in found})]  # fmt: skip
    trials = [r for r in rows if not r["type"].startswith(NONE)]
    checks = [{**r, "check": True} for r in rows if r["type"].startswith(NONE)]
    tally = [{"type": name, "holding": "", "check": True, "events": counts[name, "kept"],
              "own event": counts[name, "own event"],
              "sources": len({e.public for e in found if e.type == name}),
              "companies": len({e.subject for e in found if e.type == name})}
             for name in sorted({n for n, _ in counts})]  # fmt: skip
    return trials, [*checks, *reactions(world, found, start),
                    *reactions(world, found, start, alone=True), *tally]  # fmt: skip


def earlier(paths: Sequence[Path]) -> list[dict[str, Any]]:
    """The trials that the earlier studies recorded, which share the false discovery rate.

    Args:
        paths: Their records.

    Returns:
        The rows.
    """
    return [r for path in paths for r in surprise.recorded(path)
            if r["sample"] == "study" and "p" in r and not r.get("check")]  # fmt: skip


def options(args: Sequence[str] | None) -> argparse.Namespace:
    """Read the command's options.

    Args:
        args: The command's arguments, or None for ``sys.argv``.

    Returns:
        The options.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--store", type=Path, default=catalogue.STORE)
    parser.add_argument("--staging", type=Path, default=STAGING)
    parser.add_argument("--links", type=Path,
                        default=spillover_links.STAGING / spillover_links.FOLDER)  # fmt: skip
    parser.add_argument("--surprises", type=Path, help="the store of the surprises, read first",
                        default=STAGING.parent / surprise.EARNINGS)  # fmt: skip
    parser.add_argument("--earlier", type=Path, nargs="*", default=[study.OUT, surprise.OUT])
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--holdout", action="store_true", help="read 2024 onward, once")
    parser.add_argument("--table", action="store_true", help="print the recorded trials")
    return parser.parse_args(args)


def held_out(given: argparse.Namespace, registry: units.Registry, reader: Reader,
             events: Sequence[Event]) -> None:  # fmt: skip
    """Read the holdout once, for the pairs that passed, and add its rows to the record.

    Args:
        given: The command's options.
        registry: The registry.
        reader: Reads the series.
        events: The catalogue.
    """
    before = surprise.recorded(given.out)
    passed = {study.key(r) for r in before if r.get("found")}
    if not passed or any(r["sample"] == "holdout" for r in before):
        print("The holdout stays shut: no pair passed, or it was read before.")
        return
    trials, _ = run(registry, reader, events, given.links, study.HELD_OUT, study.HELD_END)
    lines = [study.rounded({"sample": "holdout", **r}) for r in trials if study.key(r) in passed]
    with given.out.open("a", encoding="utf-8") as file:
        file.writelines(lines)
    print("".join(lines), end="")


def main(args: Sequence[str] | None = None) -> None:
    """Run the study, or read the holdout for the pairs that passed.

    Args:
        args: The command's arguments, or None for ``sys.argv``.
    """
    given = options(args)
    if given.table:
        print(study.table(r for r in surprise.recorded(given.out) if not r.get("check")))
        return
    registry = units.load()
    reader = Reader([Store(p) for p in (given.surprises, given.staging, given.store)])
    events = study.read(given.staging / catalogue.OUT)
    if given.holdout:
        held_out(given, registry, reader, events)
        return
    trials, checks = run(registry, reader, events, given.links, study.FIRST, study.LAST)
    others = earlier(given.earlier)
    judged = study.judged([*trials, *others])[: len(trials)]
    lines = [study.rounded({"sample": "study", **r}) for r in (*judged, *checks)]
    lines += [study.rounded(r) for r in spillover_links.pairs(registry, given.links)]
    given.out.parent.mkdir(parents=True, exist_ok=True)
    given.out.write_text("".join(lines), encoding="utf-8")
    tested = [r for r in judged if "p" in r]
    print(study.table({"sample": "study", **r} for r in tested))
    print(f"{len(tested)} trials beside {len(others)} earlier ones, "
          f"{sum(r['found'] for r in tested)} found at {study.RATE:.0%}, "
          f"{sum(r['clears'] for r in tested)} clear their costs")  # fmt: skip


if __name__ == "__main__":  # pragma: no cover
    main()
