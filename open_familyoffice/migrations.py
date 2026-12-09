"""One-off fixes to the store's files, which the maintainer runs on the Volume (#891).

Before #840, the tick pulled each series at the finest horizon any strategy needed. So while
``spy-intraday-momentum`` was prelive, the tick appended SPY's hourly bars to SPY's daily
series. Since #840 hourly bars go to ``<symbol>@hourly.jsonl``, but the lines already in a
daily file stay there. :func:`split_hourly` moves them.
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from zoneinfo import ZoneInfo

from open_familyoffice import yahoo_fx
from open_familyoffice.schedule import HOURLY
from open_familyoffice.store import Store
from open_familyoffice.strategies import reads
from open_familyoffice.units import Registry, Source

MARKET = ZoneInfo("America/New_York")  # Yahoo stamps a US daily bar at midnight here


def is_daily(time: str) -> bool:
    """Whether a bar's time is a US daily bar's: 00:00 in New York, in winter or in summer.

    Args:
        time: The bar's time, ISO 8601 with a zone.

    Returns:
        True for a daily bar. An hourly bar starts at 09:30 to 15:30 New York time.
    """
    local = datetime.fromisoformat(time).astimezone(MARKET)
    return (local.hour, local.minute, local.second) == (0, 0, 0)


def split_hourly(store: Store, registry: Registry, apply: bool = False) -> dict[str, str]:
    """Move the hourly bars in the daily series that hourly strategies read to their own files.

    Args:
        store: The store.
        registry: The registry, whose hourly strategies name the series to check.
        apply: False for a dry run, which only counts. True moves the lines.

    Returns:
        For each series, by ``<dataset>/<symbol>``, how many daily and hourly lines its daily
        file holds, and how many lines moved.
    """
    hourly = [s for s in registry.strategies.values() if s.horizon == HOURLY]
    series = list(dict.fromkeys(src for s in hourly for src in reads(registry, s)))
    return {f"{src.dataset}/{src.symbol}": _split(store, src, apply) for src in series}


def _split(store: Store, source: Source, apply: bool) -> str:
    """Count, and with ``apply`` move, one daily file's hourly lines.

    Args:
        store: The store.
        source: The series.
        apply: Whether to move the lines.

    Returns:
        What it found and did.
    """
    lines = store.raw_records(source)  # the daily file
    stray = [line for line in lines if not is_daily(line["time"])]
    found = f"{len(lines) - len(stray)} daily and {len(stray)} hourly lines"
    if not apply or not stray:
        return f"{found}: none moved" if apply else f"{found}: dry run, none moved"
    held = store.raw_records(source, HOURLY)
    new = [line for line in stray if line not in held]
    for line in new:  # appended in the order the tick wrote them, each with its seen_at
        store._append(store._series(source, HOURLY), line)
    kept = [line for line in lines if is_daily(line["time"])]
    path = store.root / store._series(source)
    temporary = path.with_suffix(".jsonl.tmp")  # pragma: no mutate, equivalent: any free name
    # The lines came from the store sorted, so their key order is the same either way.
    rows = [json.dumps(line, sort_keys=True) for line in kept]  # pragma: no mutate, equivalent
    text = "".join(row + "\n" for row in rows)
    # JSON escapes every character outside ASCII, so any encoding writes the same bytes.
    temporary.write_text(text, encoding="utf-8")  # pragma: no mutate, equivalent
    os.replace(temporary, path)  # one step, so the file is never half written
    return f"{found}: moved {len(stray)}, {len(new)} of them new to the hourly file"


def restamp_fx(store: Store, registry: Registry, apply: bool = False) -> dict[str, str]:
    """Restamp each stored daily FX series' old lines to the day of their close (#933).

    The fetcher restamps new bars (:func:`yahoo_fx.restamp`). This rewrites the lines that the
    tick stored before that, in the old form with ``High`` and ``Low``. Each keeps its
    ``seen_at``, and lines already in the new form are left as they are.

    Args:
        store: The store.
        registry: The registry, whose tickers name the pairs' series.
        apply: False for a dry run, which only counts. True rewrites the files.

    Returns:
        For each series, by ``<dataset>/<symbol>``, how many lines are old and new, and what
        was done.
    """
    series = [s for t in registry.tickers.values() for s in t.sources
              if s.dataset == "yahoo-finance" and s.symbol.endswith(yahoo_fx.SUFFIX)]  # fmt: skip
    return {f"{s.dataset}/{s.symbol}": _restamp(store, s, apply) for s in dict.fromkeys(series)}


def _restamp(store: Store, source: Source, apply: bool) -> str:
    """Count, and with ``apply`` rewrite, one daily FX file's old lines.

    Args:
        store: The store.
        source: The series.
        apply: Whether to rewrite the file.

    Returns:
        What it found and did.
    """
    lines = store.raw_records(source)
    old = sum(map(yahoo_fx.is_old, lines))
    found = f"{old} old and {len(lines) - old} new lines"
    if not apply or not old:
        return f"{found}: none restamped" if apply else f"{found}: dry run, none restamped"
    rows = []
    for line in lines:  # in the order the tick wrote them, each with its seen_at
        if yahoo_fx.is_old(line):
            line = {**line, "time": yahoo_fx.day_of(line["time"]).isoformat(),
                    "values": {k: v for k, v in line["values"].items()
                               if k not in yahoo_fx.LATER}}  # fmt: skip
        rows.append(json.dumps(line, sort_keys=True))  # pragma: no mutate, equivalent: sorted
    path = store.root / store._series(source)
    temporary = path.with_suffix(".jsonl.tmp")  # pragma: no mutate, equivalent: any free name
    # JSON escapes every character outside ASCII, so any encoding writes the same bytes.
    text = "".join(row + "\n" for row in rows)
    temporary.write_text(text, encoding="utf-8")  # pragma: no mutate, equivalent
    os.replace(temporary, path)  # one step, so the file is never half written
    return f"{found}: restamped {old}"
