"""The record of what the hourly tick pulls and does, kept on the Modal Volume.

Every file is append-only JSON lines, except the state's two files. Under the store's root:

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
  (:class:`open_familyoffice.evaluation.evaluation.Evaluation`), oldest first.
- ``graphs/<name>.jsonl``: each version of a dependency graph, one line per edge with its
  ``as_of`` (:class:`open_familyoffice.graph.graph.Edge`, #187).
- ``state.json``: the time of each series' last pull, and each unit's last action.
- ``state.jsonl``: the updates of ``state.json`` that a running batch has not folded in yet
  (:meth:`storage.state.TickState.batch`, #2229). It stays only when a run is
  cut off, and the next write to the state folds it in.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote

from open_familyoffice.data.filings import early_facts, equity_totals
from open_familyoffice.data.macro.energy import early_gas
from open_familyoffice.evaluation.evaluation import KINDS, Evaluation
from open_familyoffice.graph.graph_versions import GRAPHS as GRAPHS
from open_familyoffice.graph.graph_versions import GraphVersions
from open_familyoffice.schedule import BAR_HORIZONS, DAILY
from open_familyoffice.storage import (
    cot_weeks,
    false_bars,
    lapsed_forecasts,
    late_posts,
    proxy_facts,
    settled_bars,
    share_counts,
)
from open_familyoffice.storage.files import write_atomic
from open_familyoffice.storage.state import STATE as STATE
from open_familyoffice.storage.state import TickState
from open_familyoffice.storage.time_limit import held
from open_familyoffice.store import filed_payouts, rate_holes, rights_values
from open_familyoffice.store.records import KNOWN as KNOWN
from open_familyoffice.store.records import known_lines as known_lines
from open_familyoffice.store.records import known_times as known_times
from open_familyoffice.store.records import (
    latest_values,
    line_text,
    parsed_lines,
)
from open_familyoffice.store.records import public as public
from open_familyoffice.units import ID, Source

OBSERVATIONS = "observations"  # the folder of each series' values
PULLS = "pulls.jsonl"  # the log of each pull
LEDGERS = "ledgers"  # the folder of each unit's paper-trading actions
EVALUATIONS = "evaluations"  # the folder of each unit's evaluations
VOLUME = "open-familyoffice-data"  # the Modal Volume that holds the store (scripts/modal_app.py)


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


class Store(GraphVersions, TickState):
    """The files under one root: the Volume's mount in Modal, a folder in a test."""

    def __init__(self, root: Path, locked: bool = False) -> None:
        """Open the store at ``root``, which may not exist yet.

        Args:
            root: The store's folder.
            locked: True when other processes can write the state at the same time, as in a
                local backtest's shared cache (#3198). Then each write of ``state.json``
                holds a lock. The Modal Volume's store has one writer, so it has no lock.
        """
        self.root = root
        TickState.__init__(self, locked)

    def _append(self, path: Path, *records: dict[str, Any]) -> None:
        """Append one or more records to a JSON-lines file in a single write.

        Args:
            path: The file, relative to the root.
            records: The records, in order.
        """
        full = self.root / path
        full.parent.mkdir(parents=True, exist_ok=True)
        # held() stops a source's time limit from cutting a line in two (#3624).
        with held(), full.open("a", encoding="utf-8") as f:  # pragma: no mutate, UTF-8 hosts
            for record in records:
                f.write(line_text(record))

    def _lines(self, path: Path) -> list[dict[str, Any]]:
        """Every record of a JSON-lines file, in order, or none if it doesn't exist.

        Args:
            path: The file, relative to the root.

        Returns:
            The records. A broken line's error names the file and the line.
        """
        full = self.root / path
        if not full.is_file():
            return []
        text = full.read_text(encoding="utf-8")  # pragma: no mutate, equivalent: UTF-8
        return parsed_lines(text, str(path))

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

    def file(self, source: Source, horizon: str = DAILY) -> Path:
        """The observations file of a series, relative to the root, as the Volume lays it out.

        Args:
            source: The series.
            horizon: Its bars' horizon.

        Returns:
            The file, such as ``observations/fred/DTB3.jsonl``.
        """
        return self._series(source, horizon)

    def bars(self, source: Source, horizon: str = DAILY) -> list[Bar]:
        """The latest value of each time of a series, in time order.

        Args:
            source: The series.
            horizon: Its bars' horizon.

        Returns:
            The bars. A revised value replaces the one before it.
        """
        latest = latest_values(self.records(source, horizon))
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

        It leaves out the bars that are known to be false (:mod:`storage.false_bars`, #2292,
        #2625, #3275). It leaves out what was seen of a continuous future's daily bar before a
        later weekday bar existed (:mod:`storage.settled_bars`, #3741).
        It also corrects the :data:`KNOWN` of the series that FRED posts later than their
        vintage's date (:mod:`storage.late_posts`, #2297). It dates the interbank rates in a hole of
        ALFRED's record (:mod:`store.rate_holes`, #2764). It leaves out a share count that a
        filer tagged in thousands or millions (:mod:`storage.share_counts`, #2532). It leaves out
        a net income that a proxy statement gave (:mod:`storage.proxy_facts`, #2695). It leaves
        out a company fact whose period ends after its filing (:mod:`filings.early_facts`, #4816).
        It leaves out an equity that a wider total restated (:mod:`filings.equity_totals`, #5138).
        It keeps one Commitments of Traders report a week (:mod:`storage.cot_weeks`, #3979). It
        leaves out a surprise against a lapsed forecast (:mod:`storage.lapsed_forecasts`, #4342).
        It leaves out the lines of EIA's gas report that count too early (:mod:`energy.early_gas`,
        #4478). It adds the payments of a fund that Yahoo doesn't list
        (:mod:`store.filed_payouts`, #4813), and a right's value (:mod:`rights_values`, #5012).

        Args:
            source: The series.
            horizon: Its bars' horizon.

        Returns:
            The lines: ``{"time", "values", "seen_at"}``. A revision is a later line.
        """
        lines = late_posts.corrected(source, self.raw_records(source, horizon))
        lines = rate_holes.corrected(source, lines)
        lines = lapsed_forecasts.without(source, share_counts.without(source, lines))
        lines = cot_weeks.weekly(source, proxy_facts.without(source, lines))
        lines = early_facts.without(source, early_gas.without(source, lines))
        lines = equity_totals.without(source, lines)
        if horizon != DAILY:
            return lines
        lines = rights_values.scaled(source, false_bars.without(source, lines))
        lines = filed_payouts.added(source, lines)
        return settled_bars.settled(source, lines)

    def raw_records(self, source: Source, horizon: str = DAILY) -> list[dict[str, Any]]:
        """Every line of a series' file as the fetcher made it, for code that writes a file.

        It has the false bars and each week's two Commitments of Traders reports. It has the
        uncorrected times of the late posts and of the rates' holes (:meth:`records`).

        Args:
            source: The series.
            horizon: Its bars' horizon.

        Returns:
            The lines, as :meth:`records` gives them.
        """
        return self._lines(self._series(source, horizon))

    def record(self, source: Source, bars: list[Bar], now: datetime,
               horizon: str = DAILY, *, restore: bool = False) -> tuple[int, int]:  # fmt: skip
        """Add the bars of a pull that are new, or whose values changed, with ``now``.

        Args:
            source: The series.
            bars: The bars that the pull returned.
            now: When the tick saw them.
            horizon: Their horizon, which picks the series' file.
            restore: Whether to write replaced values again, as only a correction does (#5084).

        Returns:
            How many bars were new, and how many were revised.

        Raises:
            ValueError: Any bar holds a non-finite number, or a new one's time isn't ISO 8601.
        """
        existing = self.raw_records(source, horizon)
        known = latest_values(existing)
        vintages: dict[str, list[dict[str, float]]] = {}
        for line in existing:
            vintages.setdefault(line["time"], []).append(line["values"])
        new = revised = 0
        pending: list[dict[str, Any]] = []
        seen_at = now.isoformat()
        for bar in sorted(bars, key=lambda b: b.time):
            if not all(math.isfinite(v) for v in bar.values.values()):
                raise ValueError(f"{source.dataset}/{source.symbol} {bar.time}: non-finite value")
            if known.get(bar.time) == bar.values:
                continue
            if not restore and KNOWN in bar.values and bar.values in vintages.get(bar.time, []):
                continue  # a vintage kept already, which an older one follows in the pull
            try:  # a stored time that can't be read would stop every read of the series
                datetime.fromisoformat(bar.time)
            except ValueError as error:
                raise ValueError(f"{source.dataset}/{source.symbol}: {error}") from error
            vintages.setdefault(bar.time, []).append(bar.values)
            new, revised = (new + 1, revised) if bar.time not in known else (new, revised + 1)
            known[bar.time] = bar.values
            pending.append({"time": bar.time, "values": bar.values, "seen_at": seen_at})
        if pending:
            self._append(self._series(source, horizon), *pending)
        return new, revised

    def mirror(self, source: Source, lines: list[dict[str, Any]], horizon: str = DAILY) -> bool:
        """Make a series' file hold exactly ``lines``, each with its own ``seen_at`` (#3429).

        Only a local backtest calls this. Its shared cache takes the Volume's newer lines with it
        (``volume_seed.merged``, #2841). Its store copies a series of its shared cache with it. Then
        each run's store has the revision history of the shared cache. Before, each copied line
        got the time of the copy, so each store had a history of its own. A line that the
        shared cache dropped, such as in a repair (#1608), goes from the run's store too. The
        Volume's store stays append-only. The new file is written whole and then swapped in
        (:func:`storage.files.write_atomic`). So a run cut off mid-write leaves the old one,
        and a reader never sees a part.

        Args:
            source: The series.
            lines: The lines to hold, ``{"time", "values", "seen_at"}``, in order.
            horizon: Its bars' horizon, which picks the series' file.

        Returns:
            True when the file was written. When it holds the same lines already, it isn't.
        """
        if self.raw_records(source, horizon) == lines:
            return False
        write_atomic(self.root / self._series(source, horizon),
                     "".join(line_text(line) for line in lines))  # fmt: skip
        return True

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
            prices: dict[str, float], regime: dict[str, Any] | None = None) -> None:  # fmt: skip
        """Record one paper-trading action: the unit's target weights, and the prices.

        Args:
            kind: "strategies" or "portfolios".
            unit: The unit's id.
            now: When the tick acted.
            targets: The share of the unit's capital in each ticker.
            prices: Each ticker's latest price when the tick acted.
            regime: A regime portfolio's state (``switching.paper``, #3272), or None.
        """
        self._append(Path(LEDGERS) / kind / f"{unit}.jsonl",
                     {"at": now.isoformat(), "targets": targets, "prices": prices,
                      **({} if regime is None else {"regime": regime})})  # fmt: skip

    def act_contracts(self, kind: str, unit: str, now: datetime, orders: list[dict[str, Any]],
                      returns: list[list[Any]]) -> None:  # fmt: skip
        """Record one contract strategy's paper-trading decision and new periods (#1755).

        Args:
            kind: "strategies".
            unit: The unit's id.
            now: The time of the decision.
            orders: The orders and sales, from ``contract_paper.encode``.
            returns: The paper account's new periods, each ``[end, return, bill]``.
        """
        self._append(Path(LEDGERS) / kind / f"{unit}.jsonl",
                     {"at": now.isoformat(), "orders": orders, "returns": returns})  # fmt: skip

    def act_bets(self, kind: str, unit: str, now: datetime, bets: list[dict[str, Any]],
                 decided: list[str], settled: list[dict[str, Any]],
                 returns: list[list[Any]],
                 closed: list[dict[str, Any]] | None = None) -> None:  # fmt: skip
        """Record one betting strategy's paper-trading line (#3252).

        Args:
            kind: "strategies".
            unit: The unit's id.
            now: The tick's time.
            bets: The bets placed now (``paper_trading.betting.decide``).
            decided: The events decided now, with a bet or not.
            settled: The events settled now, each with its result, and the bookmakers that void
                its bets when the match ended early (``at_start.settle``, #3982).
            returns: The paper account's new periods, each ``[end, return, bill]``.
            closed: The closing records made now (``paper_trading.betting.close``, #3307).
        """
        self._append(Path(LEDGERS) / kind / f"{unit}.jsonl",
                     {"at": now.isoformat(), "bets": bets, "decided": decided,
                      "settled": settled, "closed": closed or [],
                      "returns": returns})  # fmt: skip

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
