"""Count the biotech insiders' purchases that were made in an offering or a private trade (#5101).

``biotech-ten-pct-owner-buyers`` and ``biotech-insider-net-buyers`` read the purchases of 13
companies in ``sec-insiders``. A purchase there can be new shares that the company sold to its
owner. This study reads each purchase with the footnotes that its own filing gives it:

- ``pull`` reads the filings of the 13 companies from the SEC's quarterly zips. It reads the
  later ones from EDGAR, which needs ``SEC_USER_AGENT``. It saves them outside the repository.
- ``count`` flags each purchase as ``docs/analyses/insider-private-trades.md`` does, sorts it
  by its footnotes, and prints the counts. ``--list`` also prints each purchase to read.
- ``gates`` counts the weeks in which each rule's gate changes without those purchases.
- ``trial`` runs a rule at its record's time. ``--run control`` keeps every purchase.
  ``stated`` leaves out those that their filings state, and ``all`` leaves out all that are
  known. It takes them out of ``buys`` in memory, so no store and no record changes.

Run them in this order, with the folder of the zips (``2006q1_form345.zip`` and later):

    uv run python scripts/insider_offering_study.py pull --zips <folder>
    uv run python scripts/insider_offering_study.py count
    uv run python scripts/insider_offering_study.py gates
    uv run python scripts/insider_offering_study.py trial --run stated
"""

from __future__ import annotations

import argparse
import bisect
import itertools
import json
import re
import sys
from collections import Counter
from collections.abc import Callable, Collection, Mapping, Sequence
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any, NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))

from insider_offering_filings import Key, load, pull, windows  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.data.filings import insiders  # noqa: E402
from open_familyoffice.storage import trade_prices  # noqa: E402
from open_familyoffice.storage.insider_trades import Filing, Trade, counted  # noqa: E402
from open_familyoffice.storage.symbol_windows import window  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
STRATEGY = "biotech-ten-pct-owner-buyers"  # biotech-insider-net-buyers holds the same tickers
CACHE = Path.home() / ".cache" / "open-familyoffice"
STORE = CACHE / "backtests" / STRATEGY
OUT = CACHE / "insider-offerings" / "filings.json"
PURCHASE = "P"
MATCH, PRICE, VOLUME = "matching sale", "price outside the range", "more than the volume"
OFFERING, PRIVATE, NEITHER = "offering", "private", "neither"
# What a footnote says of new shares sold to investors, and of a trade away from the exchange.
SAYS_OFFERING = re.compile(
    r"\boffering\b|underwrit|prospectus|registered direct|at[- ]the[- ]market|\bIPO\b",
    re.IGNORECASE)  # fmt: skip
SAYS_PRIVATE = re.compile(
    r"private(ly)?\b|(securities|stock|share|unit) purchase agreement|subscription agreement"
    r"|(from|with|by) the (issuer|company)\b|\bone unit\b", re.IGNORECASE)  # fmt: skip
# Filings read by hand (#5101). Their own footnotes don't say where the shares came from. The
# company's prospectus or 8-K does, or its price and closing day fit the offering's.
ELSEWHERE = {
    "0000899243-18-026451": OFFERING,  # KOD's IPO at $10.00: 424B4 of 2018-10-05.
    "0000899243-18-009028": PRIVATE,  # EYPT's first tranche at $1.10: 8-K of 2018-03-29.
    "0000929638-23-003419": OFFERING,  # EYPT at $17.00: 424B5 of 2023-12-07.
    "0001209191-14-049771": OFFERING,  # OCUL's IPO at $13.00: 424B4 of 2014-07-25.
    "0001209191-14-051456": OFFERING,  # the same.
    "0001209191-15-023756": OFFERING,  # the same, reported in 2015.
    "0001181431-10-050881": OFFERING,  # REGN at $28.00: 424B5 of 2010-10-08.
}
# The words match, but the purchase was on an exchange: "a private Australian company" owns it.
MISREAD = {"0000904454-12-000536"}


class Purchase(NamedTuple):
    """One purchase, counted once, with what its own filing says of it."""

    ticker: str
    filing: Filing
    trade: Trade  # its price is as filed
    notes: str  # the footnotes of its row
    flags: frozenset[str]
    barred: bool  # whether the store has a daily bar on the trade date


def daily(root: Path, ticker: str) -> dict[str, tuple[float, float, float]]:
    """A ticker's low, high and volume of each day, as traded before any later split.

    Args:
        root: The store's root.
        ticker: The ticker.
    """
    from open_familyoffice.store.store import Store
    from open_familyoffice.units import Source

    lines = Store(root).raw_records(Source("yahoo-finance", ticker))
    latest = {str(line["time"])[:10]: line["values"] for line in lines}
    days, closes = trade_prices.as_traded(lines)
    out = {}
    for day, close in zip(days, closes, strict=True):
        bar = latest[day]
        ratio = close / bar[trade_prices.CLOSE]  # the later splits
        out[day] = (bar["Low"] * ratio, bar["High"] * ratio, bar["Volume"] / ratio)
    return out


def flags(trade: Trade, price: float, owners: Collection[int],
          sales: Collection[tuple[Filing, Trade]],
          bar: tuple[float, float, float] | None) -> frozenset[str]:  # fmt: skip
    """What the audit of #5074 finds odd in a purchase.

    Args:
        trade: The purchase, with its price as filed.
        price: Its price in dollars a share.
        owners: The CIKs of its owners.
        sales: The issuer's sales, each with its filing.
        bar: The low, high and volume of the trade date, or None when there is no bar.

    Returns:
        Any of :data:`MATCH`, :data:`PRICE` and :data:`VOLUME`.
    """
    out = set()
    if any((s.day, s.price, s.shares) == (trade.day, trade.price, trade.shares)
           and not set(f.owners) & set(owners) for f, s in sales):  # fmt: skip
        out.add(MATCH)
    if bar is not None:
        low, high, volume = bar
        # Half a cent covers the rounding of a price that a filing gives in cents.
        if price > 0 and not low - 0.005 <= price <= high + 0.005:
            out.add(PRICE)
        if trade.shares > volume:
            out.add(VOLUME)
    return frozenset(out)


def purchases(filings: Mapping[int, Sequence[Filing]], notes: Mapping[Key, str],
              root: Path, tickers: Sequence[str]) -> list[Purchase]:  # fmt: skip
    """The purchases that the strategies' tickers read, each counted once.

    Args:
        filings: Each issuer's filings.
        notes: The footnotes of each trade.
        root: The store with the daily bars.
        tickers: The tickers.
    """
    out = []
    for ticker, issuers in windows(tickers).items():
        bars = daily(root, ticker)
        for cik, first, last in issuers:
            closes = trade_prices.closes(root, str(cik))
            rows = counted(filings.get(cik, []))
            sales = [(f, t) for f, trades in rows for t in trades if t.code != PURCHASE]
            for filing, trades in rows:
                if not first <= filing.filed <= last:
                    continue
                for trade in trades:
                    if trade.code == PURCHASE and trade.shares > 0:
                        price = trade_prices.corrected(trade, closes).price
                        key = (filing.accession, trade.day, trade.shares, trade.price)
                        out.append(Purchase(
                            ticker, filing, trade, notes.get(key, ""),
                            flags(trade, price, filing.owners, sales, bars.get(trade.day)),
                            trade.day in bars))  # fmt: skip
    return sorted(out, key=lambda p: (p.ticker, p.filing.filed, p.filing.accession))


def kind(notes: str) -> str:
    """What a purchase's footnotes say of where the shares came from, by their words.

    Args:
        notes: The footnotes.

    Returns:
        :data:`OFFERING`, :data:`PRIVATE` or :data:`NEITHER`.
    """
    if SAYS_OFFERING.search(notes):
        return OFFERING
    return PRIVATE if SAYS_PRIVATE.search(notes) else NEITHER


def removed(found: Sequence[Purchase], tickers: Sequence[str],
            says: Callable[[Purchase], str]) -> dict[tuple[str, str], float]:  # fmt: skip
    """The shares of the offering and private purchases, by source symbol and filing date.

    Args:
        found: The purchases.
        tickers: The tickers.
        says: :func:`stated` for what the filings say, or :func:`source` for all that is known.
    """
    registry, out = units.load().tickers, Counter[tuple[str, str]]()
    for p in found:
        if says(p) == NEITHER or p.ticker not in tickers:
            continue
        for series in registry[p.ticker].sources:
            if series.dataset == trade_prices.INSIDERS:
                _, first, last = window(series.symbol)
                if first <= p.filing.filed <= last:
                    out[series.symbol, p.filing.filed] += p.trade.shares
    return dict(out)


def without(lines: Sequence[dict[str, Any]], symbol: str,
            drop: Mapping[tuple[str, str], float]) -> list[dict[str, Any]]:  # fmt: skip
    """A ``sec-insiders`` series' lines with some shares taken out of its purchases.

    Args:
        lines: The lines. They don't change.
        symbol: The series' symbol.
        drop: The shares to take out, by symbol and filing date (:func:`removed`).
    """
    out = []
    for line in lines:
        shares = drop.get((symbol, str(line["time"])[:10]), 0.0)
        values = dict(line["values"])
        values[insiders.BUYS] = max(0.0, values[insiders.BUYS] - shares)
        out.append(line | {"values": values})
    return out


def gates(data: Mapping[Any, Sequence[dict[str, Any]]], days: Sequence[str], sources: Sequence[Any],
          strategy: str, length: int) -> dict[str, bool]:  # fmt: skip
    """Whether a rule's insider gate is open for one ticker at the last bar of each week.

    It leaves out the trend condition of ``biotech-insider-net-buyers``, which no purchase moves.

    Args:
        data: Each source's lines.
        days: The ticker's trading days, in order.
        sources: The ticker's ``sec-insiders`` sources.
        strategy: The strategy's id, which picks the gate.
        length: The gate's window in daily bars.

    Returns:
        The gate on the last trading day of each week.
    """
    latest = {(s.symbol, line["time"]): line["values"] for s in sources for line in data[s]}
    fields = (insiders.BUYS, insiders.SELLS, insiders.TEN_PERCENT)
    sums = {f: [0.0] * (len(days) + 1) for f in fields}
    for values in latest.values():
        known = datetime.fromtimestamp(values["known"], UTC).date().isoformat()
        at = bisect.bisect_left(days, known)  # the first bar that can read it
        for field in fields:
            sums[field][at] += values[field]
    total = {f: [0.0, *itertools.accumulate(v)] for f, v in sums.items()}
    out = {}
    for i, day in enumerate(days):
        if i + 1 < len(days) and _week(days[i + 1]) == _week(day):
            continue
        buys, sells, large = (total[f][i + 1] - total[f][max(0, i + 1 - length)] for f in fields)
        out[day] = buys > 0 and large > 0 if strategy == STRATEGY else buys > sells
    return out


def _week(day: str) -> tuple[int, int]:
    """A day's ISO year and week.

    Args:
        day: The day, YYYY-MM-DD.
    """
    return date.fromisoformat(day).isocalendar()[:2]


def changed(strategy: str, root: Path, found: Sequence[Purchase]) -> list[str]:
    """The weeks in which a rule's gate changes without the offering and private purchases.

    Args:
        strategy: The strategy's id.
        root: Its store.
        found: The purchases.

    Returns:
        A line for each ticker.
    """
    from open_familyoffice.store.store import Store
    from open_familyoffice.strategies import records

    registry = units.load()
    unit = registry.strategies[strategy]
    data = records(registry, Store(root), [unit])
    drops = [removed(found, unit.tickers, says) for says in (stated, source)]
    first = json.loads((ROOT / "backtests" / f"{strategy}.json").read_text())["start"][:10]
    length, lines = unit.parameters["window"], []
    for ticker in unit.tickers:
        sources = [s for s in registry.tickers[ticker].sources if s in data
                   and s.dataset == trade_prices.INSIDERS]  # fmt: skip
        price = registry.tickers[ticker].price("daily")
        days = sorted({str(line["time"])[:10] for line in data[price]})
        old = gates(data, days, sources, strategy, length)
        weeks = [d for d in old if d >= first]
        held = sum(old[d] for d in weeks)
        line = f"{strategy} {ticker}: gate open in {held} of {len(weeks)} weeks"
        for name, drop in zip(("stated", "all known"), drops, strict=True):
            less = {s: without(data[s], s.symbol, drop) for s in sources}
            new = gates(less, days, sources, strategy, length)
            moved = [d for d in weeks if old[d] != new[d]]
            line += f"; without the {name}: {len(moved)} changed {moved[:1] + moved[-1:]}"
        lines.append(line)
    return lines


def trial(strategy: str, root: Path, found: Sequence[Purchase],
          run: str) -> list[str]:  # pragma: no cover (harness)  # fmt: skip
    """Run a rule at its record's time, as it is or without the purchases.

    Args:
        strategy: The strategy's id.
        root: Its store.
        found: The purchases.
        run: One of :data:`RUNS`.

    Returns:
        The record's metrics and the run's verdict, checks and metrics, as JSON lines.
    """
    from open_familyoffice.backtests import recorded_family
    from open_familyoffice.costs.costs import VENUES
    from open_familyoffice.evaluation.harness import Settings, evaluated
    from open_familyoffice.store.store import Store
    from open_familyoffice.strategies import records, targets_for

    registry = units.load()
    unit = registry.strategies[strategy]
    data = records(registry, Store(root), [unit])
    if (says := RUNS[run]) is not None:
        drop = removed(found, unit.tickers, says)
        data = {s: without(v, s.symbol, drop) if s.dataset == trade_prices.INSIDERS else v
                for s, v in data.items()}  # fmt: skip
    record = json.loads((ROOT / "backtests" / f"{strategy}.json").read_text())
    at = datetime.fromisoformat(record["run"])
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    lines = [json.dumps({"run": "record", "verdict": record["verdict"], **record["strategy, net"]})]
    _, result = evaluated(registry, data, unit, targets_for(unit), at, settings,
                          family=recorded_family(registry, unit))  # fmt: skip
    done = {k: v for k, v in result.to_dict().items() if k != "series"}
    lines.append(json.dumps({"run": run} | done, default=str))
    return lines


def stated(p: Purchase) -> str:
    """What a purchase's own filing says of where the shares came from.

    Args:
        p: The purchase.

    Returns:
        As :func:`kind`, corrected for the footnotes in :data:`MISREAD`.
    """
    return NEITHER if p.filing.accession in MISREAD else kind(p.notes)


def source(p: Purchase) -> str:
    """Where a purchase's shares came from, by its own filing or the company's documents.

    Args:
        p: The purchase.

    Returns:
        :data:`OFFERING`, :data:`PRIVATE` or :data:`NEITHER`.
    """
    own = stated(p)
    return ELSEWHERE.get(p.filing.accession, NEITHER) if own == NEITHER else own


# What each run of ``trial`` takes out: nothing, what the filings state, or all that is known.
RUNS: dict[str, Callable[[Purchase], str] | None] = {
    "control": None, "stated": stated, "all": source}  # fmt: skip


def report(found: Sequence[Purchase], every: bool) -> list[str]:
    """The counts as text.

    Args:
        found: The purchases.
        every: Whether to list each purchase that has a flag or a kind.
    """
    lines = []
    for ticker in sorted({p.ticker for p in found}):
        own = [p for p in found if p.ticker == ticker]
        marks = Counter(f for p in own for f in p.flags)
        says, all_known = Counter(map(stated, own)), Counter(map(source, own))
        lines.append(f"{ticker}: {len(own)} purchases, {sum(p.barred for p in own)} with a bar, "
                     f"{sum(bool(p.flags) for p in own)} flagged {dict(marks)}, "
                     f"stated {dict(says)}, all known {dict(all_known)}, "
                     f"{sum(p.filing.large for p in own)} by a 10% owner")  # fmt: skip
    if every:
        for p in found:
            if p.flags or source(p) != NEITHER:
                t = p.trade
                lines.append(f"{p.ticker} {p.filing.accession} filed {p.filing.filed} {t.day} "
                             f"{t.shares:,.0f} at {t.price} large={p.filing.large} "
                             f"{sorted(p.flags)} [{stated(p)}; {source(p)}] "
                             f"{p.notes[:600]}")  # fmt: skip
    return lines


def main(argv: Sequence[str] | None = None) -> None:
    """Run one stage.

    Args:
        argv: The arguments, or None for the command line's.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("pull", "count", "gates", "trial"))
    parser.add_argument("--zips", type=Path, help="the folder of the SEC's quarterly zips")
    parser.add_argument("--out", type=Path, default=OUT, help="the saved filings")
    parser.add_argument("--store", type=Path, default=STORE, help="a store with the daily bars")
    parser.add_argument("--strategy", default=STRATEGY, help="the rule of gates and trial")
    parser.add_argument("--run", choices=RUNS, default="stated", help="the run of trial")
    parser.add_argument("--list", action="store_true", help="print each purchase to read")
    args: Any = parser.parse_args(argv)
    # Only pull needs the network. The other stages read the file that it saves.
    if args.stage == "pull":
        if args.zips is None:
            parser.error("pull needs --zips")
        from open_familyoffice.data.filings import spinoffs
        from open_familyoffice.data.markets.fetchers import _sec

        tickers = units.load().strategies[STRATEGY].tickers
        pull(tickers, args.zips, args.out, spinoffs.paced(_sec))
        return
    found = purchases(*load(args.out), args.store, units.load().strategies[STRATEGY].tickers)
    if args.stage == "count":
        print("\n".join(report(found, args.list)))
    elif args.stage == "gates":
        print("\n".join(changed(args.strategy, args.store, found)))
    else:
        print("\n".join(trial(args.strategy, args.store, found, args.run)))


if __name__ == "__main__":
    main()
