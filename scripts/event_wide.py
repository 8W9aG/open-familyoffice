"""Repeat the earnings-surprise study on 1,000 stocks a year outside the S&P 100 (#3733).

#3848 found that S&P 100 stocks go on falling after an earnings miss. It had too few misses to
confirm that. The rules of this study were posted on #3733 before any return was read. In short:

- **The universe** is each year's :data:`event_wide_pull.TOP` stocks by the traded value of the
  year before, delisted ones included. The companies that were ever in the S&P 100 are left out.
- **The events, groups, hedge and tests** are those of ``scripts/event_surprise.py``. A miss is also
  tested by size (:data:`SIZES`).
- **The costs** assume a spread by size. The false discovery rate runs over these trials and the two
  earlier studies' together.
- **The survivors.** Only companies listed today have a consensus. :func:`coverage` counts the rest.

Stage the data first (``scripts/event_wide_pull.py``). Then:

    uv run python scripts/event_wide.py [--holdout | --table]

It writes ``docs/analyses/event-surprise-wide.jsonl``, one line a pair, and prints each one.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import event_catalogue as catalogue  # noqa: E402
import event_study as study  # noqa: E402
import event_surprise as split  # noqa: E402
from event_catalogue import Event, Reader  # noqa: E402
from event_filings_pull import STAGING  # noqa: E402
from event_study_measures import Panel  # noqa: E402
from event_wide_pull import ROOT, START, members  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.data.macro.nyse_calendar import ET  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

OUT = study.ROOT / "docs" / "analyses" / "event-surprise-wide.jsonl"
FIRST = "2015-01-01"  # the first day of the sample; the last days are the first study's
SIZES = ((333, 5.0), (667, 10.0), (1000, 20.0))  # each group's last rank, and its assumed spread
BY_SIZE = tuple(f"{split.MISS}, rank {low + 1} to {high}" for low, high in
                zip((0, *(r for r, _ in SIZES)), (r for r, _ in SIZES), strict=False))  # fmt: skip
EXPECTED = split.EXPECTED | dict.fromkeys(BY_SIZE, -1)


@dataclass(frozen=True)
class Staged:
    """The staged data.

    Attributes:
        root: The staging folder.
        ranks: Each year's stocks outside the S&P 100, with their rank from 1.
        ciks: The CIK of each stock that is listed today.
        gone: Each delisted stock's last day.
    """

    root: Path
    ranks: Mapping[int, Mapping[str, int]]
    ciks: Mapping[str, str]
    gone: Mapping[str, str]

    @classmethod
    def read(cls, root: Path, leave: frozenset[str]) -> Staged:
        """Read the universe, with one share class for each company in a year.

        Args:
            root: The staging folder.
            leave: The symbols that were in the S&P 100.

        Returns:
            The data.
        """

        def load(name: str) -> Any:
            """One of the folder's JSON files.

            Args:
                name: Its name.

            Returns:
                What it holds.
            """
            return json.loads((root / name).read_text(encoding="utf-8"))

        ciks: dict[str, str] = load("ciks.json")
        ranks: dict[int, dict[str, int]] = {}
        for year, names in load("universe.json").items():
            seen: set[str] = set()
            kept = ranks[int(year)] = {}
            for rank, symbol in enumerate(names, 1):
                company = ciks.get(symbol, symbol)
                if symbol not in leave and company not in seen:
                    seen.add(company)
                    kept[symbol] = rank
        gone = {r["symbol"]: r["delistingDate"] for r in load("listing.json")
                if r["delistingDate"] != "null"}  # fmt: skip
        return cls(root, ranks, ciks, gone)

    def item(self, folder: str, name: str) -> Any:
        """One staged file.

        Args:
            folder: Its folder.
            name: Its stock or CIK.

        Returns:
            What it holds.
        """
        return json.loads((self.root / folder / f"{name}.txt").read_text(encoding="utf-8"))

    def followed(self) -> list[str]:
        """The stocks that can have an event: with a CIK and a consensus.

        Returns:
            The symbols, in order.
        """
        every = {s for names in self.ranks.values() for s in names}
        return sorted(s for s in every if s in self.ciks and self.item("earnings", s))


def panel(staged: Staged, reader: Reader, names: Sequence[str], end: str) -> Panel:
    """The daily prices of the stocks, the market and the sector funds.

    Args:
        staged: The staged data.
        reader: Reads the funds' series.
        names: The stocks.
        end: The last session to keep, YYYY-MM-DD.

    Returns:
        The panel, on the market's sessions.
    """
    bars = [{d: v for d, v in staged.item("daily", s).items() if d <= end} for s in names]
    funds = (catalogue.MARKET, *catalogue.SECTORS)
    for fund in funds:
        lines = reader.lines(units.Source("yahoo-finance", fund))
        latest = {line["time"][:10]: line["values"] for line in lines}
        bars.append({d: v for d, v in latest.items() if START <= d <= end})
    return Panel.of([*names, *funds], bars, catalogue.MARKET, len(names))


def events(staged: Staged, names: Sequence[str], opens: Sequence[float]) -> list[Event]:
    """Every release's groups, while its stock was in the universe.

    Args:
        staged: The staged data.
        names: The stocks that can have one.
        opens: The sessions' opens, in seconds since 1970.

    Returns:
        The events. A miss is also there under its size group.
    """
    out = []
    for name in names:
        times = [datetime.fromisoformat(t).timestamp()
                 for t in staged.item("filings", staged.ciks[name])]  # fmt: skip
        mine = [Event(split.RELEASE, name, t, t, "sec-edgar", False) for t in times]
        spaced = catalogue.spaced(mine, opens, max(study.HOLDINGS))
        for event in split.matched(spaced, split.quarters(staged.item("earnings", name))):
            rank = rank_of(staged, event)
            if rank:
                out.append(event)
                if event.type == split.MISS:
                    out.append(replace(event, type=BY_SIZE[group(rank)]))
    return out


def rank_of(staged: Staged, event: Event) -> int:
    """An event's stock's rank in the event's year.

    Args:
        staged: The staged data.
        event: The event.

    Returns:
        The rank, or 0 when the stock wasn't in that year's universe.
    """
    year = datetime.fromtimestamp(event.public, ET).year
    return staged.ranks.get(year, {}).get(event.subject, 0)


def group(rank: int) -> int:
    """The size group of a rank.

    Args:
        rank: The rank, from 1.

    Returns:
        The group's place in :data:`SIZES`.
    """
    return next(k for k, (last, _) in enumerate(SIZES) if rank <= last)


def coverage(staged: Staged, followed: Sequence[str]) -> list[dict[str, Any]]:
    """How many of each year's stocks have no consensus, and how many of those later delisted.

    Args:
        staged: The staged data.
        followed: The stocks that can have an event.

    Returns:
        One row a year.
    """
    able, out = set(followed), []
    for year, names in sorted(staged.ranks.items()):
        without = [s for s in names if s not in able]
        out.append({"type": f"universe {year}", "holding": "", "events": len(names),
                    "no consensus": len(without),
                    "later delisted": sum(s in staged.gone for s in without)})  # fmt: skip
    return out


def run(staged: Staged, reader: Reader, first: str,
        last: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:  # fmt: skip
    """The rows of one sample, from prices that end at its last day.

    Args:
        staged: The staged data.
        reader: Reads the funds' series.
        first: The first day.
        last: The last day. No later price is used.

    Returns:
        The trials' rows without q-values, then the rows that aren't trials.
    """
    names = staged.followed()
    prices = panel(staged, reader, names, last)
    opens = study.stamps(prices)
    found = events(staged, names, opens)
    free = dict.fromkeys(names, 0.0) | {catalogue.MARKET: 1.0}  # each stock's spread is added below
    begin, end = catalogue.moment(datetime.fromisoformat(first).date(), catalogue.OPEN), opens[-1]
    paid: dict[str, list[float]] = {name: [] for name in EXPECTED}
    for event in found:
        if begin <= event.public < end:
            paid[event.type].append(SIZES[group(rank_of(staged, event))][1])
    trials = []
    for row in study.company_rows(found, prices, free, first, split.SPREAD):
        new = {**row, "expected": EXPECTED[row["type"]]}
        if "cost" in row:
            new["cost"] = row["cost"] + statistics.fmean(paid[row["type"]]) / study.BP
        trials.append(new)
    inside = np.array([[s in staged.ranks.get(d.year, {}) for s in names] for d in prices.days])
    plain = [e for e in found if e.type in split.EXPECTED]
    checks = split.reactions(plain, prices, first) + study.baseline(prices, inside, first)
    return trials, checks + coverage(staged, names)


def options(args: Sequence[str] | None) -> argparse.Namespace:
    """Read the command's options.

    Args:
        args: The command's arguments, or None for ``sys.argv``.

    Returns:
        The options.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--root", type=Path, default=ROOT)
    stores = [STAGING, catalogue.STORE]
    parser.add_argument("--stores", type=Path, nargs="*", default=stores, help="the funds' prices")
    parser.add_argument("--earlier", type=Path, nargs="*", default=[study.OUT, split.OUT])
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--holdout", action="store_true", help="read 2024 onward, once")
    parser.add_argument("--table", action="store_true", help="print the recorded trials")
    return parser.parse_args(args)


def main(args: Sequence[str] | None = None) -> None:
    """Run the wide study, or read the holdout for the pairs that passed.

    Args:
        args: The command's arguments, or None for ``sys.argv``.
    """
    given = options(args)
    if given.table:
        print(study.table(split.recorded(given.out)))
        return
    staged = Staged.read(given.root, members(units.load()))
    reader = Reader([Store(p) for p in given.stores])
    if given.holdout:
        split.held_out(given.out, lambda: run(staged, reader, study.HELD_OUT, study.HELD_END)[0])
        return
    trials, checks = run(staged, reader, FIRST, study.LAST)
    before = [r for path in given.earlier for r in split.recorded(path)]
    split.record(given.out, trials, checks, split.tested(before))


if __name__ == "__main__":  # pragma: no cover
    main()
