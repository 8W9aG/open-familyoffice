"""The record of what the hourly tick pulls and does, kept on the Modal Volume.

Every file is append-only JSON lines, except ``state.json``. Under the store's root:

- ``observations/<dataset>/<symbol>.jsonl``: each value of a series, the first time the tick
  saw it, and again each time it changed. A line is ``{"time", "values", "seen_at"}``.
  A series of hourly bars has a file of its own, ``<symbol>@hourly.jsonl``. So an hourly
  strategy's bars never mix with a daily one's (#840).
  ``time`` is the bar's or the observation's own time. ``seen_at`` is when the tick saw it.
  So the file says when a source published or revised a value, also for a source that
  doesn't say so itself.
- ``pulls.jsonl``: one line per pull: when, what, its status, and how many values were new
  or revised.
- ``ledgers/<kind>/<id>.jsonl``: each action of a strategy or a portfolio in paper trading.
- ``evaluations/<kind>/<id>.jsonl``: each evaluation of a strategy or a portfolio
  (:class:`open_familyoffice.evaluation.Evaluation`), oldest first.
- ``graphs/<name>.jsonl``: each version of a dependency graph, one line per edge with its
  ``as_of`` (:class:`open_familyoffice.graph.Edge`, #187).
- ``state.json``: the time of each series' last pull, and each unit's last action.
"""

from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, cast
from urllib.parse import quote

from open_familyoffice.evaluation import KINDS, Evaluation
from open_familyoffice.graph import Edge
from open_familyoffice.schedule import BAR_HORIZONS, DAILY
from open_familyoffice.units import ID, Source

OBSERVATIONS = "observations"  # the folder of each series' values
PULLS = "pulls.jsonl"  # the log of each pull
LEDGERS = "ledgers"  # the folder of each unit's paper-trading actions
EVALUATIONS = "evaluations"  # the folder of each unit's evaluations
GRAPHS = "graphs"  # the folder of each dependency graph's versions (#187)
VOLUME = "open-familyoffice-data"  # the Modal Volume that holds the store (scripts/modal_app.py)
STATE = "state.json"  # each series' last pull and each unit's last action
KNOWN = "known"  # a value's field that says when it became public, in seconds since 1970


def public(line: dict[str, Any]) -> float:
    """When a line became public, with no back-fill delay: its :data:`KNOWN`, or its ``seen_at``.

    Args:
        line: A series' line (``Store.records``).

    Returns:
        The time, in seconds since 1970.
    """
    return float(line["values"].get(KNOWN, datetime.fromisoformat(line["seen_at"]).timestamp()))


def known_times(records: list[dict[str, Any]],
                delay: timedelta | None = None) -> list[tuple[float, dict[str, Any]]]:  # fmt: skip
    """Each line with when it became public: the one rule of when a value was public.

    A line with :data:`KNOWN` became public then, as FRED's vintages did (#295). Any other
    line became public at its ``seen_at``. With a back-fill ``delay``, the first line of each
    time became public earlier: at its own time plus ``delay``, if that came first. So a
    series' history from its first pull is visible to a backtest before that pull (#302). A
    later line, a revision, still counts from when it was seen.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        delay: How long after its own time a back-filled value was public, or None.

    Returns:
        Each line, in the order written, with the POSIX time when it became public.
    """
    first, out = set(), []
    for line in records:
        time = line["time"]
        at = public(line)
        if delay is not None and time not in first and KNOWN not in line["values"]:
            at = min(at, (datetime.fromisoformat(time) + delay).timestamp())
        first.add(time)
        out.append((at, line))
    return out


def known_lines(records: list[dict[str, Any]], when: datetime,
                delay: timedelta | None = None) -> dict[str, dict[str, Any]]:  # fmt: skip
    """Each time's line as it was known at ``when``, by :func:`known_times`' rule.

    For each time, the line that became public last, by ``when``, wins.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        when: The moment of the reading, with a time zone.
        delay: How long after its own time a back-filled value was public, or None.

    Returns:
        Each time that has a line known by ``when``, and that line.
    """
    cutoff = when.timestamp()
    latest: dict[str, tuple[float, dict[str, Any]]] = {}
    for at, line in known_times(records, delay):
        time = line["time"]
        if at <= cutoff and (time not in latest or at >= latest[time][0]):
            latest[time] = (at, line)
    return {t: latest[t][1] for t in latest}


@dataclass(frozen=True)
class Bar:
    """One value of a series: its own time (ISO 8601, UTC) and its fields."""

    time: str
    values: dict[str, float]


def _suffix(horizon: str) -> str:
    """The mark of a series' bar horizon in its file and key: none for daily bars.

    Args:
        horizon: The bars' horizon, one of :data:`BAR_HORIZONS`.

    Returns:
        "" for daily bars, or ``@hourly``.

    Raises:
        ValueError: The horizon isn't one of :data:`BAR_HORIZONS`.
    """
    if horizon not in BAR_HORIZONS:
        raise ValueError(f"bars are {' or '.join(BAR_HORIZONS)}, not {horizon!r}")
    return "" if horizon == DAILY else f"@{horizon}"


def series_key(source: Source, horizon: str = DAILY) -> str:
    """The series' key in ``state.json``.

    Args:
        source: The series.
        horizon: Its bars' horizon.

    Returns:
        ``<dataset>/<symbol>``, with ``@hourly`` for hourly bars.
    """
    return f"{source.dataset}/{source.symbol}{_suffix(horizon)}"


class Store:
    """The files under one root: the Volume's mount in Modal, a folder in a test."""

    def __init__(self, root: Path) -> None:
        """Open the store at ``root``, which may not exist yet.

        Args:
            root: The store's folder.
        """
        self.root = root

    def _append(self, path: Path, record: dict[str, Any]) -> None:
        """Append one record to a JSON-lines file.

        Args:
            path: The file, relative to the root.
            record: The record.
        """
        full = self.root / path
        full.parent.mkdir(parents=True, exist_ok=True)
        with full.open("a", encoding="utf-8") as f:  # pragma: no mutate, equivalent on UTF-8 hosts
            # Equivalent mutant: CPython json.dumps treats allow_nan=None as False.
            f.write(json.dumps(record, sort_keys=True, allow_nan=False) + "\n")  # pragma: no mutate

    def _lines(self, path: Path) -> list[dict[str, Any]]:
        """Every record of a JSON-lines file, in order, or none if it doesn't exist.

        Args:
            path: The file, relative to the root.

        Returns:
            The records.
        """
        full = self.root / path
        if not full.is_file():
            return []
        return [json.loads(line) for line in full.read_text(encoding="utf-8").splitlines()]

    def _series(self, source: Source, horizon: str = DAILY) -> Path:
        """The observations file of a series. The symbol is quoted, so ``^GSPC`` is safe.

        Args:
            source: The series.
            horizon: Its bars' horizon (:func:`_suffix`).

        Returns:
            The file, relative to the root.

        Raises:
            ValueError: The dataset isn't a registry id, so its folder could leave the store.
        """
        if not ID.fullmatch(source.dataset):
            raise ValueError(f"dataset {source.dataset!r} is not a registry id")
        name = f"{quote(source.symbol, safe='')}{_suffix(horizon)}.jsonl"
        return Path(OBSERVATIONS) / source.dataset / name

    def bars(self, source: Source, horizon: str = DAILY) -> list[Bar]:
        """The latest value of each time of a series, in time order.

        Args:
            source: The series.
            horizon: Its bars' horizon.

        Returns:
            The bars. A revised value replaces the one before it.
        """
        latest = {r["time"]: r["values"] for r in self._lines(self._series(source, horizon))}
        return [Bar(t, latest[t]) for t in sorted(latest)]

    def as_of(self, source: Source, when: datetime) -> list[Bar]:
        """A series as it was known at ``when``: no revision or release after it (#295).

        For each time, it takes the last line known by ``when``. A line's :data:`KNOWN`
        field says when its value became public, as for FRED's vintages. A line without one
        was known when the tick saw it, its ``seen_at``. A time with no line known by then
        is left out.

        Args:
            source: The series.
            when: The moment of the reading, with a time zone.

        Returns:
            The bars, in time order, each with the values known at ``when``.
        """
        latest = known_lines(self.records(source), when)
        return [Bar(t, latest[t]["values"]) for t in sorted(latest)]

    def records(self, source: Source, horizon: str = DAILY) -> list[dict[str, Any]]:
        """Every line of a series, in the order the tick wrote them, with its ``seen_at``.

        Args:
            source: The series.
            horizon: Its bars' horizon.

        Returns:
            The lines: ``{"time", "values", "seen_at"}``. A revision is a later line.
        """
        return self._lines(self._series(source, horizon))

    def record(self, source: Source, bars: list[Bar], now: datetime,
               horizon: str = DAILY) -> tuple[int, int]:  # fmt: skip
        """Add the bars of a pull that are new, or whose values changed, with ``now``.

        Args:
            source: The series.
            bars: The bars that the pull returned.
            now: When the tick saw them.
            horizon: Their horizon, which picks the series' file.

        Returns:
            How many bars were new, and how many were revised.

        Raises:
            ValueError: Any bar holds a non-finite number.
        """
        known = {b.time: b.values for b in self.bars(source, horizon)}
        vintages: dict[str, list[dict[str, float]]] = {}
        for line in self.records(source, horizon):
            vintages.setdefault(line["time"], []).append(line["values"])
        new = revised = 0
        for bar in sorted(bars, key=lambda b: b.time):
            if not all(math.isfinite(v) for v in bar.values.values()):
                raise ValueError(f"{source.dataset}/{source.symbol} {bar.time}: non-finite value")
            if known.get(bar.time) == bar.values:
                continue
            if KNOWN in bar.values and bar.values in vintages.get(bar.time, []):
                continue  # a vintage kept already, which an older one follows in the pull
            vintages.setdefault(bar.time, []).append(bar.values)
            new, revised = (new + 1, revised) if bar.time not in known else (new, revised + 1)
            known[bar.time] = bar.values
            self._append(
                self._series(source, horizon),
                {"time": bar.time, "values": bar.values, "seen_at": now.isoformat()},
            )
        return new, revised

    def log_pull(self, source: Source, now: datetime, status: str, new: int = 0,
                 revised: int = 0, horizon: str = DAILY) -> None:  # fmt: skip
        """Log one pull: what, when, its status, and how many values were new or revised.

        Args:
            source: The series.
            now: When the tick pulled it.
            status: "ok", or why it failed or was skipped.
            new: How many values were new.
            revised: How many values changed.
            horizon: The bars' horizon.
        """
        self._append(Path(PULLS), {"at": now.isoformat(), "dataset": source.dataset,
                     "symbol": source.symbol, "horizon": horizon, "status": status,
                     "new": new, "revised": revised})  # fmt: skip

    def pulls(self) -> list[dict[str, Any]]:
        """Every logged pull, in order.

        Returns:
            The records of ``pulls.jsonl``.
        """
        return self._lines(Path(PULLS))

    def act(self, kind: str, unit: str, now: datetime, targets: dict[str, float],
            prices: dict[str, float]) -> None:  # fmt: skip
        """Record one paper-trading action: the unit's target weights, and the prices.

        Args:
            kind: "strategies" or "portfolios".
            unit: The unit's id.
            now: When the tick acted.
            targets: The share of the unit's capital in each ticker.
            prices: Each ticker's latest price when the tick acted.
        """
        self._append(Path(LEDGERS) / kind / f"{unit}.jsonl",
                     {"at": now.isoformat(), "targets": targets, "prices": prices})  # fmt: skip

    def evaluate(self, evaluation: Evaluation) -> None:
        """Keep one evaluation, after the unit's earlier ones.

        Args:
            evaluation: The evaluation. Its kind and unit say whose it is.
        """
        path = Path(EVALUATIONS) / evaluation.kind / f"{evaluation.unit}.jsonl"
        self._append(path, evaluation.to_dict())

    def evaluations(self, kind: str, unit: str) -> list[Evaluation]:
        """Every evaluation of a unit, oldest first.

        Args:
            kind: "strategies" or "portfolios".
            unit: The unit's id.

        Returns:
            The evaluations. A unit that was never evaluated has none.
        """
        lines = self._lines(Path(EVALUATIONS) / kind / f"{unit}.jsonl")
        return [Evaluation.from_dict(line) for line in lines]

    def save_graph(self, name: str, as_of: datetime, edges: list[Edge]) -> None:
        """Keep one version of a dependency graph, after its earlier ones.

        Args:
            name: The graph's name, such as "macro".
            as_of: The time whose data the graph was estimated on, with a time zone.
            edges: Every edge of the search, the unusable ones too.

        Raises:
            ValueError: ``as_of`` has no time zone, or a version as of that time or later
                is kept already.
        """
        if as_of.tzinfo is None:
            raise ValueError("as_of needs a time zone")
        kept = [datetime.fromisoformat(line["as_of"]) for line in self._lines(self._graph(name))]
        if kept and max(kept) >= as_of:
            raise ValueError(f"{name} has a version as of {max(kept).isoformat()} already")
        for edge in edges:
            self._append(self._graph(name), {"as_of": as_of.isoformat(), **edge.to_dict()})

    def graph(self, name: str, when: datetime) -> tuple[datetime | None, list[Edge]]:
        """The latest version of a dependency graph as of ``when``.

        Args:
            name: The graph's name.
            when: The moment of the reading, with a time zone.

        Returns:
            The version's "as of" time and its edges, or None and no edges when no version
            is as of ``when`` or earlier.
        """
        lines = [line for line in self._lines(self._graph(name))
                 if datetime.fromisoformat(line["as_of"]) <= when]  # fmt: skip
        if not lines:
            return None, []
        latest = max(datetime.fromisoformat(line["as_of"]) for line in lines)
        return latest, [Edge.from_dict(line) for line in lines
                        if datetime.fromisoformat(line["as_of"]) == latest]  # fmt: skip

    def _graph(self, name: str) -> Path:
        """The file of a graph's versions.

        Args:
            name: The graph's name.

        Returns:
            The path, relative to the root.
        """
        # Every reserved character is escaped, "/" too, so a name is one file.
        return Path(GRAPHS) / f"{quote(name, safe='')}.jsonl"  # pragma: no mutate

    def ledger(self, kind: str, unit: str) -> list[dict[str, Any]]:
        """Every action of a unit, in order.

        Args:
            kind: "strategies" or "portfolios".
            unit: The unit's id.

        Returns:
            The records of its ledger.

        Raises:
            ValueError: ``kind`` is not one of :data:`evaluation.KINDS`. A wrong name would
                read nothing, or, on a file system that ignores case, the right file.
        """
        if kind not in KINDS:
            raise ValueError(f"no ledgers of kind {kind!r}: one of {', '.join(KINDS)}")
        return self._lines(Path(LEDGERS) / kind / f"{unit}.jsonl")

    def _state(self) -> dict[str, dict[str, str]]:
        """The contents of ``state.json``, or an empty state.

        Returns:
            ``{"pulls": {series: time}, "actions": {kind/unit: time}}``.
        """
        path = self.root / STATE
        if not path.is_file():
            return {"pulls": {}, "actions": {}}
        text = path.read_text(encoding="utf-8")
        return cast(
            dict[str, dict[str, str]], json.loads(text)
        )  # pragma: no mutate, equivalent: cast only types

    def _set(self, section: str, key: str, now: datetime) -> None:
        """Set one time in ``state.json``.

        Args:
            section: "pulls" or "actions".
            key: The series' or the unit's key.
            now: The time.
        """
        state = self._state()
        state[section][key] = now.isoformat()
        self.root.mkdir(parents=True, exist_ok=True)
        # Write a whole new file, then swap it in, so a tick cut off mid-write leaves the old one.
        part = self.root / f"{STATE}.part"
        text = json.dumps(state, indent=1, sort_keys=True) + "\n"  # ASCII: json escapes the rest
        part.write_text(text, encoding="utf-8")  # pragma: no mutate, equivalent: the text is ASCII
        os.replace(part, self.root / STATE)

    def _get(self, section: str, key: str) -> datetime | None:
        """One time from ``state.json``, or None.

        Args:
            section: "pulls" or "actions".
            key: The series' or the unit's key.

        Returns:
            The time, or None if it was never set.
        """
        value = self._state()[section].get(key)
        return None if value is None else datetime.fromisoformat(value)

    def last_pull(self, source: Source, horizon: str = DAILY) -> datetime | None:
        """When the series was last pulled, or None.

        Args:
            source: The series.
            horizon: Its bars' horizon.

        Returns:
            The time.
        """
        return self._get("pulls", series_key(source, horizon))

    def pulled(self, source: Source, now: datetime, horizon: str = DAILY) -> None:
        """Note that the series was pulled at ``now``.

        Args:
            source: The series.
            now: The time.
            horizon: Its bars' horizon.
        """
        self._set("pulls", series_key(source, horizon), now)

    def last_action(self, kind: str, unit: str) -> datetime | None:
        """When the unit last acted, or None.

        Args:
            kind: "strategies" or "portfolios".
            unit: The unit's id.

        Returns:
            The time.
        """
        return self._get("actions", f"{kind}/{unit}")

    def acted(self, kind: str, unit: str, now: datetime) -> None:
        """Note that the unit acted at ``now``.

        Args:
            kind: "strategies" or "portfolios".
            unit: The unit's id.
            now: The time.
        """
        self._set("actions", f"{kind}/{unit}", now)
