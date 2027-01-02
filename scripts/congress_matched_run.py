"""Re-test Congress purchases against random tickers matched on size, value and momentum (#1764).

The paper's null (``congress_buys.null``) draws each purchase's stand-in from every ticker
priced on its entry day. This run draws it from the purchase's own cell instead: the same
size, book-to-market and momentum quintiles on that day (``congress_matched.cells``). It reports
both nulls on the same purchases, those whose ticker has the three measures, so the only
difference between them is the match.

The measures use only what was public by the entry day: the SEC's XBRL company facts, as
filed (``sec-xbrl``), and Yahoo's closes. The prices and the fundamentals stay in the private
pull cache (#1093), and the trades in a staging store.

Usage::

    uv run python scripts/congress_matched_run.py --staging <the congress store>
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import click
import congress_buys as cb
import congress_buys_run as cbr
import congress_matched as cm
import numpy as np
from labinacan.progress import Stages

from open_familyoffice import units
from open_familyoffice.data.filings import congress, xbrl
from open_familyoffice.data.markets import actions
from open_familyoffice.data.markets.fetchers import FETCHERS, _sec
from open_familyoffice.schedule import DAILY
from open_familyoffice.storage import symbol_windows
from open_familyoffice.store import pullcache
from open_familyoffice.store.records import KNOWN
from open_familyoffice.store.store import Store
from open_familyoffice.tick import pull
from open_familyoffice.units import Source

OUT = Path("papers/congress-trades/matched.jsonl")
STORE = pullcache.CACHE / "congress-matched"  # the XBRL fields, apart from the shared prices
TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"  # the SEC's ticker to CIK map
XBRL = "sec-xbrl"
FIELDS = ("shares_outstanding", "equity")  # the XBRL fields that size and book-to-market need
LAST = "2026-11-29"  # the paper's last filing day, so the window is the paper's


def ciks(path: Path, get: Callable[[str], bytes] = _sec) -> dict[str, int]:
    """Each Yahoo symbol's CIK, from the SEC's list of current tickers.

    The list is read once and kept at ``path``. It holds today's tickers only, so a company
    delisted since has no CIK.

    Args:
        path: Where the list is kept.
        get: Reads a URL of the SEC (``fetchers._sec``).

    Returns:
        The CIK of each symbol (``congress_buys.symbol``).
    """
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(get(TICKERS_URL))
    rows = json.loads(path.read_text()).values()
    return {cb.symbol(r["ticker"]): int(r["cik_str"]) for r in rows}


def vintages(records: Sequence[dict[str, Any]]) -> list[cm.Vintage]:
    """An XBRL series' values, each with the day it became public and its period's end.

    Args:
        records: The series' lines (``Store.records``).

    Returns:
        (public day, period end, value) for each line.
    """
    return [(datetime.fromtimestamp(r["values"][KNOWN], UTC).date().isoformat(), r["time"][:10],
             r["values"]["value"]) for r in records]  # fmt: skip


def field_sources(registry: units.Registry, ticker: str, cik: str) -> dict[str, list[Source]]:
    """Select the company's equity and the counts for its traded shares.

    Args:
        registry: The ticker definitions and their share classes.
        ticker: The panel's Yahoo symbol.
        cik: The current issuer in the SEC ticker list.

    Returns:
        Each field's sources in issuer order.
    """
    info = registry.tickers.get(ticker)
    # The spin-off registry keys issuers by CIK. Only an equal-claim total
    # applies to every traded class of the issuer (#5090).
    spin = registry.tickers.get(f"SPINCO-{cik}")
    if (
        spin
        and spin.share_count == xbrl.ALL_CLASSES
        and not (info and (info.share_class or info.share_count))
    ):
        info = spin
    fields = {f: [Source(XBRL, xbrl.symbol(cik, f))] for f in FIELDS}
    if ticker == "BRK-A" and cik == "1067983":
        fields[xbrl.COVER_COUNT] = [Source(XBRL, xbrl.symbol(cik, xbrl.COVER_COUNT, "A"))]
    elif info and (info.share_class or info.share_count):
        windows = symbol_windows.symbols(info, XBRL)
        # A reused ticker must not borrow another issuer's class rules.
        if windows and symbol_windows.window(windows[-1])[0] == cik:
            fields[xbrl.COVER_COUNT] = [
                Source(XBRL, xbrl.symbol(w, xbrl.COVER_COUNT, info.share_class, info.share_count))
                for w in windows
            ]
    return fields


def fundamentals(
    store: Store,
    found: dict[str, int],
    tickers: Sequence[str],
    now: datetime,
    get: Callable | None = pull,
) -> dict[str, dict[str, list[cm.Vintage]]]:
    """Pull :data:`FIELDS` for each ticker that has a CIK, and read their vintages.

    Args:
        store: Where the fields are kept.
        found: Each symbol's CIK (:func:`ciks`).
        tickers: The panel's tickers.
        now: The pull's time.
        get: The pull (``tick.pull``), or ``None`` to read only cached vintages.

    Returns:
        Each ticker's vintages of each field, for the tickers with a CIK.
    """
    registry = units.load()
    sources: dict[str, dict[str, list[Source]]] = {}
    for ticker in tickers:
        if ticker not in found:
            continue
        cik = str(found[ticker])
        sources[ticker] = field_sources(registry, ticker, cik)
    if get is not None:
        needed = {(src, DAILY): DAILY for row in sources.values() for group in row.values()
                  for src in group}  # fmt: skip
        get(store, FETCHERS, needed, now)
    return {
        t: {
            f: [v for src in group for v in vintages(store.records(src))]
            for f, group in row.items()
        }
        for t, row in sources.items()
    }


def cached_prices(shared: Store, symbols: Sequence[str]) -> dict[str, dict[str, float]]:
    """Read adjusted closes already in the shared pull cache without pulling.

    Args:
        shared: The pull cache's shared store.
        symbols: Yahoo's symbols, the benchmark among them.

    Returns:
        Each symbol that has bars, with its adjusted close by day.
    """
    out = {}
    for s in symbols:
        closes_by_day = {b.time[:10]: b.values["Adj Close"]
                         for b in shared.bars(Source(cbr.DATASET, s))
                         if "Adj Close" in b.values}  # fmt: skip
        if closes_by_day:
            out[s] = closes_by_day
    return out


def closes(shared: Store, tickers: Sequence[str], now: datetime) -> dict[str, dict[str, float]]:
    """Each ticker's close as it traded on each day (``congress_matched.traded``).

    Args:
        shared: The pull cache's shared store, which holds the prices.
        tickers: The tickers.
        now: The time of the read.

    Returns:
        Each ticker's closes by day.
    """
    out = {}
    for t in tickers:
        bars = actions.basis(shared.records(Source(cbr.DATASET, t)), now)
        out[t] = cm.traded({b.time[:10]: b.values["Close"] for b in bars if "Close" in b.values},
                           {b.time[:10]: b.values[actions.SPLIT] for b in bars
                            if b.values.get(actions.SPLIT)})  # fmt: skip
    return out


class Cells:
    """Each ticker's cell on each entry day, computed once a day.

    Args:
        p: The panel.
        raw: Each ticker's traded closes (:func:`closes`).
        facts: Each ticker's XBRL vintages (:func:`fundamentals`).
    """

    def __init__(self, p: cb.Panel, raw: dict[str, dict[str, float]],
                 facts: dict[str, dict[str, list[cm.Vintage]]]) -> None:  # fmt: skip
        self.p = p
        nan = np.full(len(p.days), np.nan)
        self.price = np.column_stack([[raw.get(t, {}).get(d, np.nan) for d in p.days]
                                      for t in p.tickers])  # fmt: skip
        self.shares, self.equity = (
            np.column_stack([cm.fill(p.days, cm.steps(facts[t][f])) if t in facts else nan
                             for t in p.tickers]) for f in FIELDS)  # fmt: skip
        self._sizes: dict[int, np.ndarray] = {}
        self._cells: dict[int, np.ndarray] = {}

    def size(self, start: int) -> np.ndarray:
        """Each ticker's market value on the day ``start``, NaN where non-positive or missing.

        Args:
            start: The day's index.

        Returns:
            One market value per ticker, NaN where unavailable or not positive.
        """
        if start not in self._sizes:
            shares = self.shares[start]
            val = self.price[start] * np.where(shares > 0, shares, np.nan)
            self._sizes[start] = np.where(val > 0, val, np.nan)
        return self._sizes[start]

    def __call__(self, start: int) -> np.ndarray:
        """Each ticker's cell on the day ``start`` (``congress_matched.cells``).

        A market value or a share count that isn't positive counts as missing.

        Args:
            start: The day's index.

        Returns:
            One cell per ticker, -1 where it has none.
        """
        if start not in self._cells:
            size = self.size(start)
            self._cells[start] = cm.cells(size, self.equity[start] / size,
                                          cm.momentum(self.p.prices, start))  # fmt: skip
        return self._cells[start]


def compare(p: cb.Panel, buys: Sequence[cb.Event], cell: Callable[[int], np.ndarray],
            size: Callable[[int], np.ndarray] | None = None) -> list[dict]:  # fmt: skip
    """Each trial's purchases against the nulls, on the purchases that have a cell.

    When ``size`` is given, adds a value-weighted matched null (``value_weighted``, #1807).
    Stand-ins are drawn in proportion to market value with a separate seeded generator.
    That keeps the equal-weighted draws unchanged.

    Args:
        p: The panel.
        buys: Every purchase.
        cell: Each ticker's cell on a day (:class:`Cells`).
        size: Optional market value on a day (:meth:`Cells.size`), for value-weighted draws.

    Returns:
        One row per trial, in ``congress_buys.TRIALS``' order, then one tails row per hold.
    """
    rng = np.random.default_rng(cb.SEED)
    vw_rng = np.random.default_rng(cb.SEED)
    names = ("unmatched", "matched") + (("value_weighted",) if size is not None else ())
    rows, kept, drawn = [], {}, {}
    stages = Stages(len(cb.TRIALS))
    for hold, weight in cb.TRIALS:
        stages.next(f"trial: {hold} days, {weight} weight")
        returns = cb.Returns(p, hold)
        if hold not in drawn:
            kept[hold] = cm.matchable(returns, buys, cell)
            draws_for_hold = [cb.null(returns, kept[hold], rng),
                              cm.matched(returns, kept[hold], cell, rng)]  # fmt: skip
            if size is not None:
                draws_for_hold.append(cm.matched(returns, kept[hold], cell, vw_rng, weights=size))
            drawn[hold] = tuple(draws_for_hold)
        bought = cb.side(returns, kept[hold], weight)
        w = cb.weights(kept[hold], weight)
        row = {"kind": "matched", "hold": hold, "weight": weight, "buys": bought,
               "all": cb.side(returns, buys, weight)}  # fmt: skip
        for name, draws in zip(names, drawn[hold], strict=True):
            means = draws @ (w / w.sum())
            row[name] = {"p": cb.against(bought["mean"], means), "mean": float(means.mean()),
                         "sd": float(means.std())}  # fmt: skip
        rows.append(row)
    for hold in sorted(drawn):
        _, r = cb.Returns(p, hold).of(kept[hold])
        row: dict[str, Any] = {"kind": "matched-tails", "hold": hold}
        for q in (95, 99):
            seen = float(np.percentile(r, q))
            row[f"p{q}"] = {"observed": seen}
            for name, draws in zip(names, drawn[hold], strict=True):
                null = np.percentile(draws, q, axis=1)
                row[f"p{q}"][name] = {"null": float(null.mean()), "p": cb.against(seen, null)}
        rows.append(row)
    return rows


@click.command()
@click.option("--staging", type=click.Path(file_okay=False, path_type=Path), required=True,
              help="The store that holds the congress/ folder of kept reports.")  # fmt: skip
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), default=OUT)
@click.option(
    "--pull/--no-pull",
    "pull_data",
    default=True,
    help="Pull missing or stale Yahoo prices and SEC XBRL facts before running.",
)
def main(staging: Path, out: Path, pull_data: bool = True) -> None:
    """Run the matched comparison, and write each result as one line of ``out``.

    Args:
        staging: The store with the kept reports.
        out: The results file.
        pull_data: Whether to pull Yahoo prices and SEC XBRL facts before reading the cache.
    """
    now = datetime.now(UTC)
    evs, _ = cb.events(t for t in congress.kept(staging) if t.report.filed <= LAST)
    shared = Store(pullcache.CACHE / pullcache.SHARED)
    symbols = sorted({e.ticker for e in evs} | {cb.BENCHMARK})
    series = cbr.prices(shared, symbols, now) if pull_data else cached_prices(shared, symbols)
    p = cb.panel(series)
    found = ciks(STORE / "company_tickers.json")
    facts = fundamentals(Store(STORE), found, p.tickers, now, get=pull if pull_data else None)
    cell = Cells(p, closes(shared, p.tickers, now), facts)
    buys = [e for e in evs if e.side == "buy"]
    rows: list[dict] = [{"kind": "matched-sample", "events": len(evs), "buys": len(buys),
                         "members": len({e.member for e in evs}), "priced": len(p.tickers),
                         "with_cik": sum(t in found for t in p.tickers),
                         "filed": [evs[0].filed, evs[-1].filed]}]  # fmt: skip
    rows += compare(p, buys, cell, size=cell.size)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows), encoding="utf-8")
    print(f"wrote {len(rows)} rows to {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
