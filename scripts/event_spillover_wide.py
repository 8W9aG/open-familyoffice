"""Test whether customers' earnings news moves their suppliers, on 1,000 stocks a year (#3884).

``scripts/event_spillover.py`` (#3734) left this link open on the S&P 100, with 149 events. The
rules of this study were posted on #3884 before any return was read. In short:

- **The supplier** is one of the year's 1,000 most traded stocks, outside the S&P 100, delisted
  ones included (``scripts/event_wide_pull.py``).
- **The source** is a customer that its latest 10-K names (``scripts/spillover_wide_links.py``).
  It is in the S&P 100 or in the same 1,000, and its earnings events are those of #3848 and #3733.
- **Everything else** is #3734's: the groups, the supplier's own events, the entry, the hedge and
  the tests. The costs are #3733's. The trials of all five studies are one family.

Stage the links and the suppliers' filings first. Then:

    uv run python scripts/event_spillover_wide.py [--holdout | --table]

It writes ``papers/supplier-spillovers-wide/results.jsonl``, and prints the trials.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import event_catalogue as catalogue  # noqa: E402
import event_spillover as spillover  # noqa: E402
import event_study as study  # noqa: E402
import event_surprise as surprise  # noqa: E402
import event_wide as wide  # noqa: E402
import spillover_links  # noqa: E402
import spillover_wide_links as links  # noqa: E402
from event_catalogue import Event, Reader  # noqa: E402
from event_filings_pull import FOLDER, STAGING  # noqa: E402
from event_spillover import SUPPLIER, Report, World  # noqa: E402
from event_study_measures import hedges  # noqa: E402
from event_wide_pull import ROOT, members  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.data.macro.nyse_calendar import ET  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

OUT = links.PAPER / "results.jsonl"
EARLIER = (study.OUT, surprise.OUT, wide.OUT, spillover.OUT)  # the records of the same family


@dataclass(frozen=True)
class Suppliers(World):
    """What was known of the suppliers at each session.

    Attributes:
        yearly: The suppliers in each year's universe, with their rank. A company with two share
            classes is there once.
    """

    yearly: Mapping[int, Mapping[str, int]]

    def linked(self, event: Event, t: int) -> dict[str, list[str]]:  # noqa: ARG002 (World's)
        """The suppliers whose latest 10-K names an event's company as a customer.

        Args:
            event: The source event.
            t: Its entry session, which the link doesn't depend on.

        Returns:
            The suppliers in the universe of the event's year.
        """
        found = []
        for ticker in self.yearly.get(year(event), {}):
            report = spillover.latest(self.filed[ticker], event.public)
            if report and event.subject in report.customers:
                found.append(ticker)
        return {SUPPLIER: found}


def year(event: Event) -> int:
    """The year in New York in which an event became public.

    Args:
        event: The event.

    Returns:
        The year.
    """
    return datetime.fromtimestamp(event.public, ET).year


def reports(rows: Sequence[Mapping[str, Any]]) -> dict[str, list[Report]]:
    """Each supplier's 10-Ks, in time order, for the suppliers that name a customer.

    Args:
        rows: The rows of ``links.jsonl``, with the judged customers only.

    Returns:
        The reports, by the supplier's symbol.
    """
    out: dict[str, list[Report]] = defaultdict(list)
    for row in rows:
        at = datetime.fromisoformat(row["accepted"]).timestamp()
        out[row["supplier"]].append(Report(at, None, frozenset(row["customers"])))
    return {s: sorted(mine, key=lambda r: r.public) for s, mine in sorted(out.items())
            if any(r.customers for r in mine)}  # fmt: skip


def universe(ranks: Mapping[int, Mapping[str, int]], names: Mapping[str, int]) -> dict[
        int, dict[str, int]]:  # fmt: skip
    """The suppliers in each year's universe, each company once.

    Args:
        ranks: Each year's stocks, with their rank (``event_wide.Staged``).
        names: The CIK of each supplier.

    Returns:
        The suppliers' ranks by year. Of two share classes, the more traded one is kept.
    """
    out: dict[int, dict[str, int]] = {}
    for when, stocks in ranks.items():
        seen: set[int] = set()
        out[when] = {}
        for symbol, rank in sorted(stocks.items(), key=lambda item: item[1]):
            if symbol in names and names[symbol] not in seen:
                seen.add(names[symbol])
                out[when][symbol] = rank
    return out


def own_events(folder: Path, names: Mapping[str, int]) -> dict[str, list[float]]:
    """When each supplier's own filings became public, for ``World.quiet``.

    Args:
        folder: The rows of ``event_filings_pull``, one file a CIK.
        names: The CIK of each supplier.

    Returns:
        The times, in order. An 8-K that only lists exhibits isn't an event.
    """
    out = {}
    for symbol, cik in names.items():
        rows = map(json.loads, (folder / f"{cik}.jsonl").read_text(encoding="utf-8").splitlines())
        out[symbol] = sorted(e.public for e in catalogue.filing_events(rows, symbol, str(cik)))
    return out


def costs(found: Sequence[Event], world: Suppliers, start: int) -> dict[str, float]:
    """The mean spread that each type's events are assumed to pay, by the suppliers' ranks.

    Args:
        found: The suppliers' events.
        world: What was known at each session.
        start: The first session of the sample.

    Returns:
        The spreads, in basis points a round trip.
    """
    paid: dict[str, list[float]] = defaultdict(list)
    for event in found:
        if start <= bisect_right(world.opens, event.public) < len(world.opens):
            rank = world.yearly[year(event)][event.subject]
            paid[event.type].append(wide.SIZES[wide.group(rank)][1])
    return {name: statistics.fmean(spreads) for name, spreads in paid.items()}


def dispersion(world: World, found: Sequence[Event], start: int,
               before: str = "") -> list[dict[str, Any]]:  # fmt: skip
    """How far the events' signed hedged returns spread around their mean.

    With the number of events, it says why an interval is wide. It isn't a trial.

    Args:
        world: What was known at each session.
        found: The linked companies' events.
        start: The first session of the sample.
        before: Put before each type, to name another study.

    Returns:
        One row for each type and holding period, with the standard deviation.
    """
    column = {name: n for n, name in enumerate(world.panel.names)}
    out = []
    for sessions in study.HOLDINGS:
        value = world.fit.unexplained(world.panel.held(sessions))
        signed: dict[str, list[float]] = defaultdict(list)
        for event in found:
            t = bisect_right(world.opens, event.public)
            if start <= t < len(world.opens) and np.isfinite(value[t, column[event.subject]]):
                signed[event.type].append(value[t, column[event.subject]] * (event.size or 0.0))
        out += [{"type": before + name, "holding": f"spread, {sessions} sessions", "check": True,
                 "events": len(got), "deviation": float(np.std(got))}
                for name, got in sorted(signed.items())]  # fmt: skip
    return out


def largest(world: Suppliers, sources: Sequence[Event], name: str) -> tuple[str, int]:
    """The customer whose news makes the most of a type's events.

    Args:
        world: What was known of the suppliers.
        sources: The customers' news.
        name: The type, such as "supplier: miss".

    Returns:
        The customer, and the number of events that its news is a part of.
    """
    reached: dict[str, set[tuple[int, str]]] = defaultdict(set)
    kept = {(bisect_right(world.opens, e.public), e.subject)
            for e in spillover.spillovers(world, sources, Counter()) if e.type == name}  # fmt: skip
    for event in sources:
        t = bisect_right(world.opens, event.public)
        if event.type == spillover.group(name):
            for ticker in world.linked(event, t)[SUPPLIER]:
                if (t, ticker) in kept:
                    reached[event.subject].add((t, ticker))
    return max(((c, len(events)) for c, events in reached.items()), key=lambda x: x[1])


@dataclass(frozen=True)
class Data:
    """The staged data of the study.

    Attributes:
        staged: The 1,000 stocks a year.
        registry: The registry, for the S&P 100's companies.
        reader: Reads the S&P 100's surprises and the funds' prices.
        events: The catalogue of the S&P 100's events.
        rows: The rows of ``links.jsonl``, with the judged customers only.
        filings: The folder of the suppliers' own filings.
    """

    staged: wide.Staged
    registry: units.Registry
    reader: Reader
    events: Sequence[Event]
    rows: Sequence[Mapping[str, Any]]
    filings: Path

    def world(self, last: str) -> Suppliers:
        """What was known of the suppliers, with no price after the last day.

        Args:
            last: The last day, YYYY-MM-DD.

        Returns:
            The world.
        """
        filed = reports(self.rows)
        names = {r["supplier"]: r["cik"] for r in self.rows if r["supplier"] in filed}
        panel = wide.panel(self.staged, self.reader, sorted(names), last)
        return Suppliers(panel, hedges(panel), panel.returns(), study.stamps(panel), {}, filed,
                         own_events(self.filings, names),
                         universe(self.staged.ranks, names))  # fmt: skip

    def sources(self, opens: Sequence[float], start: int) -> list[Event]:
        """The customers' earnings news, in the two groups.

        Args:
            opens: The sessions' opens, in seconds since 1970.
            start: The first session of the sample.

        Returns:
            The events of the S&P 100's companies, then those of the 1,000 stocks.
        """
        every = [*surprise.surprises(self.registry, self.reader, self.events, opens),
                 *wide.events(self.staged, self.staged.followed(), opens)]  # fmt: skip
        return [e for e in every if e.type in spillover.GROUPS
                and bisect_right(opens, e.public) >= start]  # fmt: skip


def run(data: Data, first: str, last: str) -> tuple[
        list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:  # fmt: skip
    """The rows of one sample, from prices that end at its last day.

    Args:
        data: The staged data.
        first: The first day.
        last: The last day. No later price is used.

    Returns:
        The trials' rows without q-values, the rows that aren't trials, and the :func:`pairs`.
    """
    world = data.world(last)
    start = bisect_right([d.isoformat() for d in world.panel.days], first)
    counts: Counter[tuple[str, str]] = Counter()
    sources = data.sources(world.opens, start)
    found = spillover.spillovers(world, sources, counts)
    names = world.panel.names[: world.panel.market]
    free = dict.fromkeys(names, 0.0) | {catalogue.MARKET: 1.0}  # each supplier's spread is below
    paid = costs(found, world, start)
    trials = []
    for row in study.company_rows(found, world.panel, free, first, {e.type for e in found}):
        new = {**row, "expected": spillover.GROUPS[spillover.group(row["type"])]}
        if "cost" in row:
            new["cost"] = row["cost"] + paid[row["type"]] / study.BP
        trials.append(new)
    inside = np.array([[s in world.yearly.get(d.year, {}) for s in names]
                       for d in world.panel.days])  # fmt: skip
    tally = [{"type": name, "holding": "", "check": True, "events": counts[name, "kept"],
              "own event": counts[name, "own event"],
              "entries": sum(e.type == name for e in found),
              "sources": len({e.public for e in found if e.type == name}),
              "suppliers": len({e.subject for e in found if e.type == name}),
              "largest": list(largest(world, sources, name))}
             for name in sorted({n for n, _ in counts})]  # fmt: skip
    checks = [*spillover.reactions(world, found, start),
              *spillover.reactions(world, found, start, alone=True),
              *study.baseline(world.panel, inside, first),
              *dispersion(world, found, start), *tally]  # fmt: skip
    return trials, checks, pairs(data, sources)


def first_study(data: Data, folder: Path) -> list[dict[str, Any]]:
    """The :func:`dispersion` of the S&P 100 study's supplier events, to compare.

    Args:
        data: The staged data.
        folder: The links of that study (``scripts/spillover_links.py``).

    Returns:
        The rows.
    """
    world = spillover.world_of(data.registry, data.reader, data.events, study.LAST, folder)
    start = bisect_right([d.isoformat() for d in world.panel.days], study.FIRST)
    news = [e for e in surprise.surprises(data.registry, data.reader, data.events, world.opens)
            if e.type in spillover.GROUPS]  # fmt: skip
    found = [e for e in spillover.spillovers(world, news, Counter())
             if e.type.startswith(f"{SUPPLIER}: ")]  # fmt: skip
    return dispersion(world, found, start, "S&P 100, ")


def pairs(data: Data, sources: Sequence[Event]) -> list[dict[str, Any]]:
    """The pairs of a supplier and a customer, for the customers with news in the sample.

    Args:
        data: The staged data.
        sources: The customers' news.

    Returns:
        One row a pair: the years of the first and last 10-K that names it, and how many do.
    """
    heard = {e.subject for e in sources}
    years: dict[tuple[str, str], list[str]] = defaultdict(list)
    for row in data.rows:
        for customer in row["customers"]:
            if customer in heard:
                years[row["supplier"], customer].append(row["accepted"][:4])
    return [{"sample": "links", "type": "customer named", "supplier": supplier,
             "customer": customer, "first": min(found), "last": max(found), "reports": len(found)}
            for (supplier, customer), found in sorted(years.items())]  # fmt: skip


def options(args: Sequence[str] | None) -> argparse.Namespace:
    """Read the command's options.

    Args:
        args: The command's arguments, or None for ``sys.argv``.

    Returns:
        The options.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--root", type=Path, default=links.ROOT)
    parser.add_argument("--wide", type=Path, default=ROOT, help="the 1,000 stocks a year")
    parser.add_argument("--staging", type=Path, default=STAGING, help="the S&P 100's events")
    stores = [STAGING.parent / surprise.EARNINGS, STAGING, catalogue.STORE]
    parser.add_argument("--stores", type=Path, nargs="*", default=stores)
    parser.add_argument("--pairs", type=Path, default=links.PAIRS)
    parser.add_argument("--first-links", type=Path, help="the links of the S&P 100 study",
                        default=spillover_links.STAGING / spillover_links.FOLDER)  # fmt: skip
    parser.add_argument("--earlier", type=Path, nargs="*", default=list(EARLIER))
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--holdout", action="store_true", help="read 2024 onward, once")
    parser.add_argument("--table", action="store_true", help="print the recorded trials")
    return parser.parse_args(args)


def load(given: argparse.Namespace) -> Data:
    """Read the staged data.

    Args:
        given: The command's options.

    Returns:
        The data.
    """
    registry = units.load()
    text = (given.root / links.LINKS).read_text(encoding="utf-8")
    rows = links.judged(map(json.loads, text.splitlines()), links.verdicts(given.pairs))
    return Data(wide.Staged.read(given.wide, members(registry)), registry,
                Reader([Store(p) for p in given.stores]),
                study.read(given.staging / catalogue.OUT), rows, given.root / FOLDER)  # fmt: skip


def main(args: Sequence[str] | None = None) -> None:
    """Run the study, or read the holdout for the pairs that passed.

    Args:
        args: The command's arguments, or None for ``sys.argv``.
    """
    given = options(args)
    if given.table:
        print(study.table(r for r in surprise.recorded(given.out) if not r.get("check")))
        return
    data = load(given)
    if given.holdout:
        surprise.held_out(given.out, lambda: run(data, study.HELD_OUT, study.HELD_END)[0])
        return
    trials, checks, links_found = run(data, wide.FIRST, study.LAST)
    before = [r for path in given.earlier for r in surprise.recorded(path)]
    checks += first_study(data, given.first_links)
    surprise.record(given.out, trials, checks, surprise.tested(before))
    with given.out.open("a", encoding="utf-8") as file:
        file.writelines(study.rounded(row) for row in links_found)


if __name__ == "__main__":  # pragma: no cover
    main()
