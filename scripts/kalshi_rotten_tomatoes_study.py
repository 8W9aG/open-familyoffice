"""Measure whether yes costs too much in Kalshi's Rotten Tomatoes markets (#4996).

The study reads the cache of ``scripts/kalshi_rotten_tomatoes_pull.py``. At 14, 7, 3, 2 and 1
days before the score it reads each open market's last price. Then it measures two numbers by
10c range of that price: the payout less the price, and the profit of a taker who sells yes.

The seller's price is that of the next trade in which a taker really sold yes, within a day.
So each fill is a price that the book paid. The profit is after Kalshi's taker fee.

The markets of one film share one score, so every interval resamples whole films. The issue's
hypothesis came from Kalshi View's CSV of 29 December 2026. So the main test reads only the films
that the CSV lacks.

    uv run python scripts/kalshi_rotten_tomatoes_study.py --csv accuracy.csv [--cache DIR]

It writes :data:`OUT`, one line for each sample, range and time, and prints them.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections.abc import Iterable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
from kalshi_rotten_tomatoes_pull import CACHE, SERIES
from labinacan.progress import Progress

from open_familyoffice.fees.rules import kalshi as taker_fee

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "analyses" / "kalshi-rotten-tomatoes.jsonl"
DAYS = (14, 7, 3, 2, 1)  # the snapshots, in days before the score
FRESH = timedelta(days=1)  # the oldest last price, and the longest wait for a fill
CONTRACTS = 100  # the order that the fee is charged on
MAIN = (5, 9, 7)  # the main test: 50c to 90c, 7 days before
FILMS = 10  # the fewest films in a cell of the grid
EACH = 5  # the fewest films with a market that paid yes, and with one that paid no
DRAWS = 10_000
READERS = 16  # files read at a time
SEED = 4996
LEVEL = 0.05
NEW_YORK = ZoneInfo("America/New_York")
SCORED = re.compile(
    r"\bon ([A-Z][a-z]{2})[a-z]*\.?,? (\d{1,2}), (\d{4})(?: at (\d{1,2}:\d\d) ?([AP]M))?"
)
TITLE = re.compile(r"^If (.*?) has an? ")
RENAMED = {"deadpool3": "deadpoolwolverine", "starwarstheacolyte": "theacolyte"}  # one film each


@dataclass(frozen=True)
class Row:
    """One market at one snapshot."""

    film: str
    fresh: bool  # the film is not in Kalshi View's CSV
    series: bool  # the market is in KXRT, not in a one-film series
    days: int
    price: float  # the last price of yes before the snapshot
    paid: float
    fill: float | None  # what the next taker who sold yes got, or None
    size: float  # the contracts sold at the fill's price or better within a day

    @property
    def gap(self) -> float:
        """The payout less the price."""
        return self.paid - self.price

    @property
    def profit(self) -> float | None:
        """A yes seller's profit on one contract after the fee, or None with no fill."""
        if self.fill is None:
            return None
        return self.fill - self.paid - taker_fee(self.fill, CONTRACTS, False) / CONTRACTS


def score_time(record: dict[str, Any]) -> datetime:
    """When the score is read, as the rules stated it at the listing.

    Args:
        record: The market's record.

    Returns:
        The time in the rules, at 10:00 in New York if they give only a day. Rules with no date
        say "the Monday after wide release", and then it is the recorded close.
    """
    found = SCORED.search(record["rules_primary"])
    if not found:
        return datetime.fromisoformat(record["close_time"])
    month, day, year, clock, half = found.groups()
    text = f"{month} {day} {year} {clock or '10:00'} {half or 'AM'}"
    return datetime.strptime(text, "%b %d %Y %I:%M %p").replace(tzinfo=NEW_YORK)


def film(record: dict[str, Any]) -> str:
    """The film of a market, from its rules.

    A series or an event is not enough. Kalshi listed three films in two series each, and its
    series ``KXRTTV`` holds several titles.

    Args:
        record: The market's record.

    Returns:
        The title in lower case, with only its letters and digits. Rules with no title give the
        event's ticker.
    """
    found = TITLE.search(record["rules_primary"])
    if not found:
        return str(record["event_ticker"])
    title = re.sub(r"[^a-z0-9]", "", found[1].lower())
    return RENAMED.get(title, title)


def snapshots(record: dict[str, Any], trades: Sequence[Sequence[Any]], name: str, fresh: bool,
              series: bool) -> list[Row]:  # fmt: skip
    """A market's rows, one for each snapshot at which it was open and had a recent price.

    Args:
        record: The market's record.
        trades: Its trades, oldest first: time, yes price, contracts, and if the taker bought yes.
        name: The film.
        fresh: Whether the film is not in Kalshi View's CSV.
        series: Whether the market is in ``KXRT``.

    Returns:
        The rows.
    """
    end, opened = score_time(record), datetime.fromisoformat(record["open_time"])
    timed = [(datetime.fromisoformat(t[0]), *t[1:]) for t in trades]
    rows = []
    for days in DAYS:
        at = end - timedelta(days=days)
        before = [t for t in timed if at - FRESH <= t[0] <= at]
        if opened > at or not before:
            continue
        sold = [t for t in timed if at < t[0] <= min(at + FRESH, end) and not t[3]]
        fill = sold[0][1] if sold else None
        size = sum(t[2] for t in sold if t[1] >= sold[0][1])
        rows.append(Row(name, fresh, series, days, before[-1][1],
                        float(record["settlement_value_dollars"]), fill, size))  # fmt: skip
    return rows


def decile(price: float) -> int:
    """The 10c range of a price: 0 for under 10c, 5 for 50c to under 60c.

    Args:
        price: The price in dollars.
    """
    return min(int(round(price * 100, 6) // 10), 9)


def draws(values: Sequence[Sequence[float]], films: Sequence[Sequence[str]],
          equal: bool = False) -> tuple[np.ndarray, np.ndarray]:  # fmt: skip
    """The mean of each cell, and its bootstrap means from one shared draw of the films.

    Args:
        values: Each cell's values.
        films: The film of each value.
        equal: Whether each film weighs the same, not each market.

    Returns:
        The means, and an array of :data:`DRAWS` by cells. A draw with none of a cell's films is
        NaN there.
    """
    names = {name: k for k, name in enumerate(sorted({f for cell in films for f in cell}))}
    total, count = np.zeros((2, len(names), len(values)))
    for c, (cell, keys) in enumerate(zip(values, films, strict=True)):
        for value, key in zip(cell, keys, strict=True):
            total[names[key], c] += value
            count[names[key], c] += 1
    if equal:
        total, count = np.divide(total, count, out=np.zeros_like(total), where=count > 0), count > 0
    weights = np.random.default_rng(SEED).multinomial(
        len(names), np.full(len(names), 1 / len(names)), size=DRAWS
    )
    with np.errstate(invalid="ignore"):
        return total.sum(0) / count.sum(0), (weights @ total) / (weights @ count.astype(float))


def estimate(values: Sequence[float], films: Sequence[str], equal: bool = False) -> dict[str, Any]:
    """A mean in points with its 95% interval, and the one-sided p-value that it is above zero.

    Args:
        values: The values in dollars.
        films: The film of each.
        equal: Whether each film weighs the same.

    Returns:
        ``n``, ``films``, ``mean``, ``low``, ``high`` and ``p``. With under two films, only the
        counts and the mean.
    """
    out: dict[str, Any] = {"n": len(values), "films": len(set(films))}
    if not values:
        return out
    mean, means = draws([values], [films], equal)
    out["mean"] = round(100 * float(mean[0]), 1)
    if out["films"] > 1:
        low, high = np.quantile(means[:, 0], [LEVEL / 2, 1 - LEVEL / 2])
        out |= {"low": round(100 * float(low), 1), "high": round(100 * float(high), 1),
                "p": round(float(np.mean(means[:, 0] - mean[0] >= mean[0])), 4)}  # fmt: skip
    return out


def describe(rows: Sequence[Row], equal: bool = False) -> dict[str, Any]:
    """The gap, the seller's profit and the size of some rows.

    Args:
        rows: The rows.
        equal: Whether each film weighs the same.

    Returns:
        ``gap`` and ``profit``, as :func:`estimate` gives them, and the median ``size``.
    """
    filled = [(r.profit, r.film, r.size) for r in rows if r.profit is not None]
    return {
        "gap": estimate([r.gap for r in rows], [r.film for r in rows], equal),
        "profit": estimate([f[0] for f in filled], [f[1] for f in filled], equal),
        "size": round(float(np.median([f[2] for f in filled]))) if filled else 0,
    }


def testable(rows: Iterable[Row]) -> bool:
    """Whether a cell has enough films, and enough of each result, for a bootstrap.

    A cell whose markets all paid the same has almost no spread, so its error looks like zero.

    Args:
        rows: The cell's filled rows.
    """
    kept = list(rows)
    yes, no = {r.film for r in kept if r.paid > 0.5}, {r.film for r in kept if r.paid <= 0.5}
    return len(yes | no) >= FILMS and len(yes) >= EACH and len(no) >= EACH


def corrected(cells: Sequence[Sequence[Row]]) -> list[float]:
    """Each cell's p-value that selling yes pays, corrected for all the cells by max-t.

    Args:
        cells: The filled rows of each testable cell.

    Returns:
        The p-values, in the cells' order.
    """
    mean, means = draws([[r.profit or 0.0 for r in cell] for cell in cells],
                        [[r.film for r in cell] for cell in cells])  # fmt: skip
    error = np.nanstd(means, axis=0)
    largest = np.nanmax((means - mean) / error, axis=1)
    return [round(float(np.mean(largest >= t)), 4) for t in mean / error]


def samples(rows: Sequence[Row]) -> dict[str, list[Row]]:
    """The rows of each sample: the films that the CSV lacks or has, and each kind of series.

    Args:
        rows: The rows.

    Returns:
        The rows by the sample's name.
    """
    return {
        "fresh": [r for r in rows if r.fresh],
        "all": list(rows),
        "kxrt": [r for r in rows if r.series],
        "csv": [r for r in rows if not r.fresh],
        "one-film series": [r for r in rows if not r.series],
    }


def results(rows: Sequence[Row]) -> list[dict[str, Any]]:
    """Every line of the result: the main test, the grid, and each surviving cell by sample.

    Args:
        rows: Every row.

    Returns:
        The lines.
    """
    low, high, days = MAIN
    main = [r for r in rows if low <= decile(r.price) < high and r.days == days]
    lines: list[dict[str, Any]] = []
    for name, kept in samples(main).items():
        for equal in (False, True):
            lines.append({"kind": "main", "sample": name, "equal": equal, **describe(kept, equal)})
    grid = {(b, d): [r for r in rows if decile(r.price) == b and r.days == d]
            for d in DAYS for b in range(10)}  # fmt: skip
    filled = {key: [r for r in cell if r.fill is not None] for key, cell in grid.items()}
    tested = [key for key, cell in filled.items() if testable(cell)]
    adjusted = dict(zip(tested, corrected([filled[key] for key in tested]) if tested else [],
                        strict=True))  # fmt: skip
    for (b, d), cell in grid.items():
        lines.append({"kind": "grid", "range": b, "days": d, **describe(cell),
                      "corrected": adjusted.get((b, d))})  # fmt: skip
    for (b, d), p in adjusted.items():
        if p <= LEVEL:
            lines += [{"kind": "survivor", "range": b, "days": d, "sample": name, **describe(kept)}
                      for name, kept in samples(grid[(b, d)]).items()]  # fmt: skip
    return lines


def load(cache: Path, sampled: set[str]) -> list[Row]:
    """Every row of the cache.

    Args:
        cache: The cache of the pull.
        sampled: The events in Kalshi View's CSV.

    Returns:
        The rows of each threshold market. A market that compares two films has none.
    """
    records: dict[str, tuple[dict[str, Any], str]] = {}
    for path in sorted((cache / "series").glob("*.json")):
        for record in json.loads(path.read_text(encoding="utf-8")):
            if record["strike_type"] == "greater":
                records[record["ticker"]] = (record, path.stem)
    known = {film(record) for record, _ in records.values() if record["event_ticker"] in sampled}
    progress, rows = Progress("markets measured", len(records)), []
    paths = [cache / "trades" / f"{ticker}.json" for ticker in records]
    with ThreadPoolExecutor(READERS) as pool:  # the disk is the slow part, not the parsing
        texts = pool.map(lambda path: path.read_text(encoding="utf-8"), paths)
        for (record, series), text in zip(records.values(), texts, strict=True):
            name = film(record)
            rows += snapshots(record, json.loads(text), name, name not in known, series == SERIES)
            progress.step()
    return rows


def main(argv: Sequence[str] | None = None) -> None:
    """Write the result, and print it.

    Args:
        argv: The arguments, or None for the command line's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])  # type: ignore[union-attr]
    parser.add_argument("--csv", type=Path, required=True, help="Kalshi View's accuracy.csv")
    parser.add_argument("--cache", type=Path, default=CACHE, help="the pull's cache")
    parser.add_argument("--out", type=Path, default=OUT, help="the result's file")
    args = parser.parse_args(argv)
    with args.csv.open(encoding="utf-8", newline="") as file:
        sampled = {row["event_ticker"] for row in csv.DictReader(file)}
    lines = [json.dumps(line) for line in results(load(args.cache, sampled))]
    args.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
