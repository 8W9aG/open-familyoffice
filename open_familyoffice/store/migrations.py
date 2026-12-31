"""One-off fixes to the store's files, which the maintainer runs on the Volume (#891).

Before #840, the tick pulled each series at the finest horizon any strategy needed. So while
``spy-intraday-momentum`` was prelive, the tick appended SPY's hourly bars to SPY's daily
series. Since #840 hourly bars go to ``<symbol>@hourly.jsonl``, but the lines already in a
daily file stay there. :func:`split_hourly` moves them.
"""

from __future__ import annotations

import json
import os
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from open_familyoffice.data.markets import yahoo_fx
from open_familyoffice.schedule import HOURLY
from open_familyoffice.storage.state import CORRECTIONS
from open_familyoffice.store.records import latest_values, line_text
from open_familyoffice.store.store import EVALUATIONS, Bar, Store, series_key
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
    """Restamp each stored daily FX series' old lines to the day of their close (#933, #2314).

    The fetcher restamps new bars (:func:`yahoo_fx.restamp`). This rewrites the lines in an older
    form with :func:`yahoo_fx.migrate`: the yfinance stamp, with ``High`` and ``Low``, that the
    tick stored before #933. It drops the bar of :data:`yahoo_fx.CUTOVER`.
    Each line keeps its ``seen_at``, and lines already in the new form are left as they are.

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
    # In the order the tick wrote them, each with its seen_at. The cutover's bar is dropped.
    migrated = [m for m in map(yahoo_fx.migrate, lines) if m is not None]
    rows = [json.dumps(m, sort_keys=True) for m in migrated]  # pragma: no mutate, equivalent
    path = store.root / store._series(source)
    temporary = path.with_suffix(".jsonl.tmp")  # pragma: no mutate, equivalent: any free name
    # JSON escapes every character outside ASCII, so any encoding writes the same bytes.
    text = "".join(row + "\n" for row in rows)
    temporary.write_text(text, encoding="utf-8")  # pragma: no mutate, equivalent
    os.replace(temporary, path)  # one step, so the file is never half written
    dropped = len(lines) - len(migrated)
    return f"{found}: restamped {old - dropped}, dropped {dropped}"


def evaluation_starts(store: Store, apply: bool = False) -> dict[str, str]:
    """Set each stored evaluation's start to its series' first time, when the series starts earlier.

    Under protocol v8 (#2744), the harness gave a strategy with graph edges the start of its
    verdict's window, after the graph's build. But it kept the series of its whole run. The store
    can't load such a record, and the site's build failed (#2789). The harness now records the
    whole run's start. This rewrites the records made before that. The other lines, and the
    order of the lines, stay as they are.

    Args:
        store: The store.
        apply: False for a dry run, which only counts. True rewrites the files.

    Returns:
        For each file with such a record, by ``<kind>/<unit>``, how many records it has and
        what was done.
    """
    found = {}
    for path in sorted((store.root / EVALUATIONS).glob("*/*.jsonl")):
        text = path.read_text(encoding="utf-8")  # pragma: no mutate, equivalent: ASCII lines
        lines = [json.loads(line) for line in text.splitlines()]
        early = [k for k, line in enumerate(lines)
                 if line.get("series") and line["series"][0][0] < line["start"]]  # fmt: skip
        if not early:
            continue
        name = f"{path.parent.name}/{path.stem}"
        found[name] = f"{len(early)} of {len(lines)} records start after their series"
        if not apply:
            found[name] += ": dry run, none rewritten"
            continue
        for k in early:
            lines[k]["start"] = lines[k]["series"][0][0]
        temporary = path.with_suffix(".jsonl.tmp")  # pragma: no mutate, equivalent: any free name
        # JSON escapes every character outside ASCII, so any encoding writes the same bytes.
        temporary.write_text("".join(map(line_text, lines)), encoding="utf-8")  # pragma: no mutate
        os.replace(temporary, path)  # one step, so the file is never half written
        found[name] += f": rewrote {len(early)}"
    return found


def append_revisions(
    store: Store, path: Path, now: datetime, apply: bool = False
) -> dict[str, dict[str, int]]:
    """Append a file's corrected values to the stored series, as revisions (#3962).

    A pull reads only new days. So after a fix of a fetcher, the store keeps the old values of
    the earlier days. The file holds the corrected values, made on another machine from a copy of
    the store. No stored line changes: each revision is a new line, with ``now`` as its
    ``seen_at``.

    ``values`` needs :data:`store.KNOWN`, when the value that it corrects was public. Without
    it, a backtest reads the old value on each day before ``now`` (#4127).

    The store's state notes ``now`` as the time of each corrected series' last correction. A
    correction isn't a pull, so the last pull's time stays. The local caches read the note to
    know that their copy is old (``volume_seed.seed``, #4892).

    Args:
        store: The store.
        path: The file, one JSON object a line, with ``dataset``, ``symbol``, ``time``, ``old``
            and ``values``. ``old`` is the values that the correction replaces.
        now: When the store learned of the corrections.
        apply: False for a dry run, which only counts. True appends the lines.

    Returns:
        For each series, by ``<dataset>/<symbol>``, how many of its lines are ``to append`` (or
        ``appended``), ``already there``, or ``skipped``. A line is skipped when the store's
        latest values are not ``old``, because something else changed them since the copy.
    """
    wanted: dict[Source, list[dict[str, Any]]] = {}
    for text in path.read_text(encoding="utf-8").splitlines():  # pragma: no mutate, equivalent
        line = json.loads(text)
        wanted.setdefault(Source(line["dataset"], line["symbol"]), []).append(line)
    done = "appended" if apply else "to append"
    report = {}
    for source, lines in wanted.items():
        latest = latest_values(store.raw_records(source))
        found, bars = Counter[str](), []
        for line in lines:
            stored = latest.get(line["time"])
            if stored == line["values"]:
                found["already there"] += 1
            elif stored == line["old"]:
                found[done] += 1
                bars.append(Bar(line["time"], line["values"]))
            else:
                found["skipped"] += 1
        if apply and bars:
            # A correction can restore values that an earlier one replaced. The count is of the
            # lines written, not of the lines asked for (#5084).
            found[done] = sum(store.record(source, bars, now, restore=True))
            store.acted(CORRECTIONS, series_key(source), now)
        report[f"{source.dataset}/{source.symbol}"] = dict(found)
    return report
