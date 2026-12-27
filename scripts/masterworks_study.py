"""Buy every Masterworks painting at its offering, and count the ones that are unsold (#1710).

Masterworks reports its sales, and each one so far made money. Most paintings aren't sold, and
their holders can't get out. This study buys every offering on EDGAR with the same small share of
the bankroll. It values the unsold paintings in three ways (``art.replay.MARKS``): at cost, at
the company's last estimate, and at that estimate less 20%. It writes :data:`OUT`: one line for
each way, and one for the paintings offered in each year.

Usage::

    uv run python scripts/masterworks_study.py --store <folder> [--as-of <time>]

The store has ``observations/masterworks-edgar`` and ``observations/fred/DTB3.jsonl``, as on the
Modal Volume.
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections.abc import Sequence
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from open_familyoffice import units
from open_familyoffice.art import replay
from open_familyoffice.art.replay import Painting
from open_familyoffice.costs import cash
from open_familyoffice.store.store import Store
from open_familyoffice.units import Registry, Source

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "analyses" / "masterworks.jsonl"
STAKE = 0.0015  # of the starting bankroll in each painting, so the cash lasts for every offering
YEAR = 365.25  # days


def paintings(registry: Registry, store: Store, at: datetime) -> list[Painting]:
    """Every registered painting, as its filings describe it at a time.

    Args:
        registry: The registry.
        store: The store.
        at: The time.

    Returns:
        The paintings whose terms a circular states, in ticker order.
    """
    found = []
    for name, unit in sorted(registry.tickers.items()):
        if unit.market == units.ART:
            bars = sorted((b for s in unit.sources for b in store.bars(s)), key=lambda b: b.time)
            known = replay.painting(name, bars)
            if known is not None and known.offered <= at:
                found.append(known.known(at))
    return found


def years(start: datetime, end: datetime) -> float:
    """The years between two times.

    Args:
        start: The first time.
        end: The last time.

    Returns:
        The years, of 365.25 days.
    """
    return (end - start).total_seconds() / 86_400 / YEAR


def pooled(flows: Sequence[tuple[float, float]]) -> float:
    """The yearly rate at which every purchase, of one dollar each, gives what came back.

    Args:
        flows: For each purchase, the years that it was held and what each dollar became.

    Returns:
        The internal rate of return, as if every purchase was made on one day.
    """
    low, high = -0.99, 100.0
    for _ in range(200):
        rate = (low + high) / 2
        worth = sum(back * (1 + rate) ** -held for held, back in flows)
        low, high = (rate, high) if worth > len(flows) else (low, rate)
    return (low + high) / 2


def bill_levels(bills: list[dict[str, Any]], start: datetime, end: datetime) -> dict[date, float]:
    """What a dollar in Treasury bills is worth on each day.

    Args:
        bills: DTB3's stored lines.
        start: A time on the first day, when it is worth 1.
        end: A time on the last day.

    Returns:
        The worth, by day.
    """
    first = datetime(start.year, start.month, start.day, tzinfo=UTC)
    days = [first + n * replay.DAY for n in range((end - first) // replay.DAY + 1)]
    earned, level, found = cash.bill_returns(bills, days), 1.0, {}
    for day in days:
        level *= 1 + earned.get(day, 0.0)
        found[day.date()] = level
    return found


def row(p: Painting, at: datetime) -> dict[str, Any]:
    """One painting's part of the results.

    Args:
        p: The painting, as known at the end.
        at: The end.

    Returns:
        Its facts. ``multiple`` is what a dollar at the offering became, at the sale or at the
        last stated value.
    """
    end = p.sold or at
    nav = p.values[-1][1] if p.values else None
    return {
        "id": p.id, "offered": p.offered.isoformat(), "raised": p.raised,
        "cost": p.cost, "sold": p.sold.isoformat() if p.sold else None,
        "years": round(years(p.offered, end), 3),
        "multiple": round((p.paid if p.paid is not None else p.mark(at, replay.STATED)) / p.price,
                          4),
        "last_nav": None if nav is None else round(nav / p.price, 4),
        "stated_return": p.stated_return,
    }  # fmt: skip


def summary(rows: Sequence[Painting], how: str, at: datetime,
            bills: list[dict[str, Any]]) -> dict[str, Any]:  # fmt: skip
    """The replay of every offering, with one way to value an unsold painting.

    Args:
        rows: The paintings.
        how: One of ``replay.MARKS``.
        at: The end.
        bills: DTB3's stored lines.

    Returns:
        The line of the results.
    """
    rep = replay.replay(rows, lambda _at, _p: STAKE, at, bills, how=how)
    ev = replay.evaluate(f"every-offering-{how}", rep, at)
    flows = [(years(p.offered, p.sold or at),
              (p.paid if p.paid is not None else p.mark(at, how)) / p.price)
             for p in rows]  # fmt: skip
    return {
        "kind": "replay", "mark": how, "as_of": at.isoformat(), "bought": rep.bought,
        "missed": rep.missed, "sold": len(rep.payoffs), "pooled": pooled(flows),
        "mean_multiple": statistics.fmean(back for _, back in flows), "verdict": ev.verdict,
        "metrics": {name: found.value for name, found in ev.metrics.items()},
    }  # fmt: skip


def study(registry: Registry, store: Store, at: datetime) -> list[dict[str, Any]]:
    """Every line of the results.

    Args:
        registry: The registry.
        store: The store.
        at: The end.

    Returns:
        The lines: one for each way to value an unsold painting, one for the same money in
        Treasury bills, one for the sold paintings alone, one for the unsold ones, and one for
        the paintings offered in each year.
    """
    held = paintings(registry, store, at)
    bills = store.records(Source("fred", "DTB3"))
    level = bill_levels(bills, min(p.offered for p in held), at)
    in_bills = {p.id: level[(p.sold or at).date()] / level[p.offered.date()] for p in held}
    done = [(p, p.sold, p.paid) for p in held if p.sold is not None and p.paid is not None]
    flows = [(years(p.offered, sold), paid / p.price) for p, sold, paid in done]
    against = [paid / p.values[-1][1] for p, _, paid in done if p.values]
    kept = [p.values[-1][1] / p.price for p in held if p.sold is None and p.values]
    sold = {"kind": "sold", "count": len(done), "of": len(held), "pooled": pooled(flows),
            "mean_multiple": statistics.fmean(back for _, back in flows),
            "mean_years": statistics.fmean(length for length, _ in flows),
            "bills_multiple": statistics.fmean(in_bills[p.id] for p, _, _ in done),
            "with_value": len(against), "above_value": sum(x > 1 for x in against),
            "paid_over_value": statistics.median(against)}  # fmt: skip
    unsold = {"kind": "unsold", "count": len(held) - len(done), "with_value": len(kept),
              "below_price": sum(x < 1 for x in kept), "median_multiple": statistics.median(kept),
              "lowest": min(kept), "highest": max(kept)}  # fmt: skip
    every = {"kind": "bills", "pooled": pooled([(years(p.offered, p.sold or at), in_bills[p.id])
                                                for p in held]),
             "mean_multiple": statistics.fmean(in_bills.values())}  # fmt: skip
    return [*(summary(held, how, at, bills) for how in replay.MARKS), every, sold, unsold,
            *({"kind": "paintings", "offered": year,
               "paintings": [row(p, at) for p in held if p.offered.year == year]}
              for year in sorted({p.offered.year for p in held}))]  # fmt: skip


def main(argv: list[str] | None = None) -> None:
    """Run the command.

    Args:
        argv: The arguments, or None for the process's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, required=True, help="the store's folder")
    parser.add_argument("--as-of", type=datetime.fromisoformat, help="the end, such as "
                        "2026-12-27T00:00:00+00:00")  # fmt: skip
    parser.add_argument("--out", type=Path, default=OUT, help="the file to write")
    args = parser.parse_args(argv)
    lines = study(units.load(), Store(args.store), args.as_of or datetime.now(UTC))
    args.out.write_text("".join(json.dumps(line) + "\n" for line in lines))
    for line in lines:
        if line["kind"] != "paintings":
            print(json.dumps(line, indent=1))


if __name__ == "__main__":
    main()
