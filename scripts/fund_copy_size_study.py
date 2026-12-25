"""The experiments on position size, increases, cuts and amendments in the fund-copy paper (#3411).

``scripts/backtest.py`` backtests the six members that read ``sec-13f-filer-sizes``. This study
reads the same series from the shared local store that the backtests read. These are each
stock's closes and its ``sec-13f-filer-sizes`` series. It asks three questions of the events:

- ``kind``: what does a follower earn over the universe after each kind of event? An increase
  is set beside an opened position, and a cut beside a closed one (``kind difference``).
- ``weight``: do the opened positions that weigh more in the filer's portfolio earn more?
- ``amended``: what does a follower earn after a position that an amendment discloses?

No run here is a new trial: each is a diagnostic. The rows are added to
``papers/fund-copy/results.jsonl``, after those of ``scripts/fund_copy_study.py``:

    uv run python scripts/fund_copy_size_study.py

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
from fund_copy_study import EXCESS, OUT, Closes  # noqa: E402
from insider_copy_study import STORE, record  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.data.markets.filers import sizes as fs  # noqa: E402
from open_familyoffice.store.store import KNOWN, Store  # noqa: E402
from open_familyoffice.strategies import Data, records  # noqa: E402
from open_familyoffice.strategies.own import _parts  # noqa: E402

MEMBERS = tuple(f"fund-copy-{v}-{p}" for v in ("resized", "weighted", "amended")
                for p in ("skilled", "hashed"))  # fmt: skip
HOLD = 63  # the holding of the paper's main outcome, as in the rules
SIGNED = tuple(f"s{k[1:]}" for k in EXCESS)  # the outcomes over the universe, times the sign


Found = list[tuple[str, int, int, str, float]]  # each event's stock, bar, filer, name and weight


def read_events(registry: units.Registry, unit: units.Strategy
                ) -> tuple[Found, Closes]:  # fmt: skip  # pragma: no cover
    """Each stock's net events, and its dates and closes, from the local store.

    Args:
        registry: The registry.
        unit: A member that reads ``sec-13f-filer-sizes``, whose tickers the study reads.

    Returns:
        Each event's stock, bar, filer, name and weight, and each stock's dates and closes.
    """
    store = Store(STORE)
    series = {src: store.bars(src) for src in records(registry, store, [unit])}
    data = Data(registry, series)
    found: Found = []
    closes_by: Closes = {}
    progress = Progress("stocks read", len(unit.tickers))
    for ticker in unit.tickers:
        progress.step()
        bars = [b for b in data.ticker(ticker) if "Close" in b.values]
        if not bars:
            continue
        stamps = [datetime.fromisoformat(b.time).timestamp() for b in bars]
        closes_by[ticker] = ([b.time[:10] for b in bars], [float(b.values["Close"]) for b in bars])
        raw = [(b.values[KNOWN], int(b.values[fs.FILER]), b.values[fs.SIGN], b.values[fs.KIND],
                b.values[fs.WEIGHT])
               for s in _parts(registry, ticker, fs.DATASET)
               for b in series.get(units.Source(fs.DATASET, s), [])]  # fmt: skip
        found += [(ticker, *e) for e in fm.sized(stamps, sorted(raw))]
    return found, closes_by


def rows_of(found: Found, closes_by: Closes) -> list[dict[str, Any]]:
    """One row per event, with its signed outcomes over the universe at each holding.

    Args:
        found: Each event's stock, bar, filer, name and weight.
        closes_by: Each stock's dates and closes.

    Returns:
        The rows. ``t`` holds the weight, so that :func:`insider_copy_measures.persistence`
        ranks by it.
    """
    index = cm.index_levels(closes_by)
    rows = []
    for ticker, bar, filer, name, weight in found:
        dates, closes = closes_by[ticker]
        sign = fm.KINDS[name][1]
        row: dict[str, Any] = {"ticker": ticker, "bar": bar, "month": dates[bar][:7],
                               "date": dates[bar], "filer": filer, "kind": name,
                               "t": weight}  # fmt: skip
        # The stock's return less the universe's over the same bars, times the event's sign.
        for h, key in zip(cm.HORIZONS, SIGNED, strict=True):
            raw = cm.forward(closes, bar, h)
            end = min(bar + h, len(dates) - 1)
            moved = index[dates[end]] / index[dates[bar]] - 1.0
            row[key] = None if raw is None else sign * (raw - moved)
        rows.append(row)
    return rows


def experiments(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The sample, kind, kind difference and weight lines of the results.

    Args:
        rows: The events' rows, with their signed outcomes.

    Returns:
        The lines.
    """
    by = {name: [r for r in rows if r["kind"] == name] for name in fm.KINDS}
    key = f"s{HOLD}"
    out: list[dict[str, Any]] = [{
        "experiment": "sizes sample", "events": len(rows),
        "filers": len({r["filer"] for r in rows}), **{n: len(v) for n, v in by.items()},
        "first": min(r["date"] for r in rows), "last": max(r["date"] for r in rows),
    }]  # fmt: skip
    for name, found in by.items():
        out.append({"experiment": "kind", "kind": name, **cm.follow(found, SIGNED)})
    for a, b in (("increased", "opened"), ("cut", "closed"), ("amended", "opened")):
        out.append({"experiment": "kind difference", "kind": a, "against": b,
                    "outcome": f"signed excess, {HOLD} bars",
                    **fm.paired(by[a], by[b], key, cm.LAGS)})  # fmt: skip
    out.append({"experiment": "weight", "kind": "opened", "outcome": f"excess, {HOLD} bars",
                **cm.persistence(by["opened"], key)})  # fmt: skip
    return out


def main() -> None:  # pragma: no cover (reads the local store)
    """Add the study's results to the paper's."""
    registry = units.load()
    found, closes_by = read_events(registry, registry.strategies[MEMBERS[0]])
    out = experiments(rows_of(found, closes_by))
    out += [record(m) for m in MEMBERS]
    first = next(
        x["first"]
        for x in map(json.loads, OUT.read_text("utf-8").splitlines())
        if x["experiment"] == "since"
    )  # the first date that the first rules held a stock
    for member in MEMBERS:
        kept = json.loads((OUT.parents[2] / "backtests" / f"{member}.json").read_text("utf-8"))
        out.append({"experiment": "since", "member": member, "first": first,
                    **fm.since(kept["series"], first)})  # fmt: skip
    mine = {"sizes sample", "kind", "kind difference", "weight"}
    old = [line for line in OUT.read_text(encoding="utf-8").splitlines()
           if json.loads(line)["experiment"] not in mine
           and json.loads(line).get("member") not in MEMBERS]  # fmt: skip
    with OUT.open("w", encoding="utf-8") as fh:
        for line in old:
            fh.write(line + "\n")
        for row in out:
            fh.write(json.dumps(row, sort_keys=True) + "\n")
    print(f"wrote {len(out)} rows to {OUT}")


if __name__ == "__main__":
    main()
