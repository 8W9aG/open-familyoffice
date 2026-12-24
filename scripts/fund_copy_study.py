"""Run the experiments of the paper on the fund-copy family (#3391).

The family's two members are backtested by ``scripts/backtest.py``, whose records are in
``backtests/``. This study reads the same series from the shared local store that the
backtests read: each stock's closes and its ``sec-13f-filers`` series. It works out each
filer's events with the rule's own record and choice (:func:`fund_copy_measures.events`), and
asks two questions of them:

- ``persistence``: does an eligible filer's skill at an event predict the event's outcome?
- ``follow``: what does a follower earn after an opened position, by how the filer was chosen?

No run here is a new trial: each is a diagnostic of the recorded rules. The results go to
``papers/fund-copy/results.jsonl``:

    uv run python scripts/fund_copy_study.py

Then draw the figures with ``scripts/paper_figures.py``.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fund_copy_measures as fm  # noqa: E402
import insider_copy_measures as cm  # noqa: E402
from insider_copy_study import STORE, record  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.data.markets.filers.holdings import DATASET, FILER, SIGN  # noqa: E402
from open_familyoffice.store.store import KNOWN, Store  # noqa: E402
from open_familyoffice.strategies import Data, records  # noqa: E402
from open_familyoffice.strategies.own import _parts  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SLUG = "fund-copy"
FAMILY = "fund-copy-skilled"
MEMBERS = (FAMILY, "fund-copy-hashed")
OUT = ROOT / "papers" / SLUG / "results.jsonl"
KEYS = tuple(f"r{h}" for h in cm.HORIZONS)  # the raw outcomes, by holding
EXCESS = tuple(f"x{h}" for h in cm.HORIZONS)  # the outcomes over the equal-weighted universe

Closes = dict[str, tuple[list[str], list[float]]]  # each stock's dates and closes


def read_stocks(registry: units.Registry, unit: units.Strategy
                ) -> tuple[dict[str, fm.Stock], Closes]:  # fmt: skip  # pragma: no cover
    """Each stock's bars and its filers' events, from the local store.

    Args:
        registry: The registry.
        unit: The skilled member, whose tickers the study reads.

    Returns:
        Each stock's times, closes and events (:data:`fund_copy_measures.Stock`), and each
        stock's dates and closes.
    """
    store = Store(STORE)
    series = {src: store.bars(src) for src in records(registry, store, [unit])}
    data = Data(registry, series)
    stocks: dict[str, fm.Stock] = {}
    closes_by: Closes = {}
    progress = Progress("stocks read", len(unit.tickers))
    for ticker in unit.tickers:
        progress.step()
        bars = [b for b in data.ticker(ticker) if "Close" in b.values]
        if not bars:
            continue
        stamps = [datetime.fromisoformat(b.time).timestamp() for b in bars]
        closes = [float(b.values["Close"]) for b in bars]
        closes_by[ticker] = ([b.time[:10] for b in bars], closes)
        found = [(b.values[KNOWN], int(b.values[FILER]), b.values[SIGN])
                 for s in _parts(registry, ticker, DATASET)
                 for b in series.get(units.Source(DATASET, s), [])]  # fmt: skip
        stocks[ticker] = (stamps, closes, sorted(found))
    return stocks, closes_by


def rows_of(found: list[fm.Event], closes_by: Closes) -> list[dict[str, Any]]:
    """One row per event, with its raw outcomes and its outcomes over the universe.

    Args:
        found: The events.
        closes_by: Each stock's dates and closes.

    Returns:
        The rows.
    """
    index = cm.index_levels(closes_by)
    rows = []
    for e in found:
        dates, closes = closes_by[e.ticker]
        row: dict[str, Any] = {"ticker": e.ticker, "bar": e.bar, "date": dates[e.bar],
                               "month": dates[e.bar][:7], "filer": e.filer, "net": e.sign,
                               "n": e.n, "t": e.t, "skilled": e.skilled,
                               "hashed": e.hashed}  # fmt: skip
        for h, key, excess in zip(cm.HORIZONS, KEYS, EXCESS, strict=True):
            row[key] = cm.forward(closes, e.bar, h)
            end = min(e.bar + h, len(dates) - 1)
            moved = index[dates[end]] / index[dates[e.bar]] - 1.0
            row[excess] = None if row[key] is None else row[key] - moved
        rows.append(row)
    return rows


def _nets(rows: list[dict[str, Any]], which: str) -> dict[str, dict[int, float]]:
    """Each stock's net count of the filers that one pick chose, at each bar.

    Args:
        rows: The events' rows.
        which: ``skilled`` or ``hashed``.

    Returns:
        The net counts, by stock and bar.
    """
    out: dict[str, dict[int, float]] = {}
    for r in rows:
        if r[which]:
            bars = out.setdefault(r["ticker"], {})
            bars[r["bar"]] = bars.get(r["bar"], 0.0) + r["net"]
    return out


def experiments(rows: list[dict[str, Any]], dates: dict[str, list[str]], p: dict[str, Any],
                start: str) -> list[dict[str, Any]]:  # fmt: skip
    """The sample, persistence, follow and held lines of the results.

    Args:
        rows: The events' rows, with their outcomes.
        dates: Each stock's dates with a close.
        p: The skilled member's parameters.
        start: The first date of the backtests, YYYY-MM-DD.

    Returns:
        The lines.
    """
    least, hold = int(p["least"]), int(p["hold"])
    opened = [r for r in rows if r["net"] > 0]
    eligible = [r for r in rows if r["n"] >= least]
    out: list[dict[str, Any]] = [{
        "experiment": "sample", "stocks": len(dates), "filers": len({r["filer"] for r in rows}),
        "events": len(rows), "opened": len(opened), "closed": len(rows) - len(opened),
        "eligible events": len(eligible),
        "eligible opened": sum(r["net"] > 0 for r in eligible),
        "eligible filers": len({r["filer"] for r in eligible}),
        "skilled opened": sum(r["skilled"] and r["net"] > 0 for r in rows),
        "hashed opened": sum(r["hashed"] and r["net"] > 0 for r in rows),
        "first": min(r["date"] for r in rows), "last": max(r["date"] for r in rows),
        "hold": hold, "least": least, "share": float(p["share"]),
    }]  # fmt: skip
    key = f"x{hold}"
    signed = [r | {"signed": None if r[key] is None else r["net"] * r[key]} for r in eligible]
    out.append({"experiment": "persistence", "outcome": f"signed excess, {hold} bars",
                **cm.persistence(signed, "signed")})  # fmt: skip
    out.append({"experiment": "persistence", "outcome": f"opened, excess, {hold} bars",
                **cm.persistence([r for r in eligible if r["net"] > 0], key)})  # fmt: skip
    groups = {"all opened": opened, "eligible": [r for r in eligible if r["net"] > 0],
              "skilled": [r for r in opened if r["skilled"]],
              "hashed": [r for r in opened if r["hashed"]]}  # fmt: skip
    for name, found in groups.items():
        out.append({"experiment": "follow", "group": name, **cm.follow(found, EXCESS)})
    for which in ("skilled", "hashed"):  # counted from the first date with a stock held
        nets, window = _nets(rows, which), int(p["window"])
        first = fm.held(nets, dates, window, start)["first"] or start
        out.append({"experiment": "held", "group": which,
                    **fm.held(nets, dates, window, first)})  # fmt: skip
    return out


def main() -> None:  # pragma: no cover (reads the local store)
    """Write the study's results."""
    registry = units.load()
    unit = registry.strategies[FAMILY]
    p = dict(unit.parameters)
    stocks, closes_by = read_stocks(registry, unit)
    found = fm.events(stocks, int(p["hold"]), int(p["least"]), float(p["share"]))
    rows = rows_of(found, closes_by)
    out = [record(m) for m in MEMBERS]
    dates = {t: d for t, (d, _) in closes_by.items()}
    out += experiments(rows, dates, p, out[0]["start"][:10])
    first = min(x["first"] for x in out if x["experiment"] == "held")
    for member in MEMBERS:  # from the first date that a rule could hold a stock
        found = json.loads((ROOT / "backtests" / f"{member}.json").read_text(encoding="utf-8"))
        out.append({"experiment": "since", "member": member, "first": first,
                    **fm.since(found["series"], first)})  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as fh:
        for row in out:
            fh.write(json.dumps(row, sort_keys=True) + "\n")
    print(f"wrote {len(out)} rows to {OUT}")


if __name__ == "__main__":
    main()
