"""The home page: the newest strategies and portfolios, and the portfolio we paper trade (#1708).

The home page shows the :data:`NEWEST` strategies and portfolios added most recently, by
:func:`unit_index.newest`. The rejected ones show too, with their verdicts.

It also shows the one portfolio that the project paper trades: the portfolio whose status is
``live``. The ranking's best portfolio (:func:`unit_index.best`) replaces it only by rule (b),
which the maintainer chose on #1708. By that rule, the best portfolio's verdict is "paper
trade", and it has led the ranking for :data:`LEAD`. :func:`led_since` finds when the best
began to lead, and :func:`due` applies the rule. A live portfolio can miss "paper trade"
only because its members were chosen by their results. Then one with a lower Sharpe ratio
doesn't replace it (:func:`kept_live`). The maintainer chose that on #4834.

This module only reads. A promotion is a change to the registry, in a PR that sets the
portfolio and its strategies to ``live``.
``scripts/promote.py`` opens that PR when :func:`judge` says that it is due (#1835).

Above them, a chart shows the best net Sharpe ratio so far, over time (:mod:`charts.hill_climb`,
#4978). Below it, a map shows which strategies earn alike (:mod:`charts.strategy_map`, #4987).
``site.units_section`` draws the map, from the returns that it has read already.
"""

from __future__ import annotations

import subprocess
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from open_familyoffice.charts import hill_climb
from open_familyoffice.evaluation.evaluation import PROMOTED  # the verdict the best portfolio needs
from open_familyoffice.evaluation.out_of_sample import only_choice_fails
from open_familyoffice.phases import judged
from open_familyoffice.site import hindsight, unit_index
from open_familyoffice.store.store import Store
from open_familyoffice.units import LIVE

NEWEST = 5  # the strategies, and the portfolios, in each list of the newest
DESCRIBED = 200  # the most characters of a unit's description that the home page shows
LEAD = timedelta(weeks=4)  # how long the best portfolio leads the ranking before it is promoted


def newest(rows: list[unit_index.Dated]) -> list[unit_index.Dated]:
    """The :data:`NEWEST` rows added most recently, newest first.

    Args:
        rows: The rows.

    Returns:
        At most :data:`NEWEST` rows, in :func:`unit_index.newest`'s order.
    """
    return unit_index.newest(rows)[:NEWEST]


def led_since(
    units: Sequence[Any],
    added: Mapping[str, str | None],
    evaluations: Mapping[str, Iterable[Any]],
    kept: Mapping[str, Any],
    unit: str,
) -> str | None:
    """When a portfolio began its present lead of the ranking, from the records (#1708).

    The ranking is replayed at each time that it can change. A portfolio enters at the time it
    was added, with its recorded backtest. Each of its evaluations in the store then gives its
    standing from that evaluation's time. So the result needs no new record, and the same
    records give the same result.

    Args:
        units: The portfolios.
        added: Each portfolio's time of adding, ISO 8601 in UTC, or None. A portfolio with no
            date is in the ranking from the start.
        evaluations: Each portfolio's evaluations, oldest first. A missing id has none.
        kept: Each portfolio's recorded backtest, or None. A missing id has none.
        unit: The id of the portfolio to ask about.

    Returns:
        The time, ISO 8601 in UTC, from which ``unit`` has led at each change. None when it
        doesn't lead now, or when it has led from the start, before any dated change, so the
        time is unknown.
    """
    changes: dict[str, list[tuple[Any, unit_index.Standing | None]]] = {}
    for u in units:
        first = added.get(u.id)
        changes.setdefault(unit_index.utc(first) if first else "", []).append((u, None))
        for record in evaluations.get(u.id, ()):
            standing = unit_index.standing(u, record, None)
            changes.setdefault(unit_index.utc(record.at), []).append((u, standing))
    now: dict[str, unit_index.Standing] = {}
    leader, since = None, None
    for when in sorted(changes):
        for u, rank in changes[when]:
            if rank is not None:
                now[u.id] = rank
            elif u.id not in now:  # an evaluation that came first stays
                now[u.id] = unit_index.standing(u, None, kept.get(u.id))
        top = unit_index.best(list(now.values()))[0].unit.id
        if top != leader:
            leader, since = top, when or None
    return since if leader == unit else None


def due(best: Any, live: str | None, since: str | None, now: datetime) -> bool:
    """Whether the best portfolio replaces the live one, by rule (b) on #1708.

    Args:
        best: The ranking's best portfolio's row, or None with no portfolio.
        live: The id of the live portfolio, or None when none is live.
        since: When the best began to lead (:func:`led_since`), or None when it is unknown.
        now: The time to judge at. A time with no zone is read as UTC.

    Returns:
        True when the best is not the live one, its verdict is :data:`PROMOTED`, and it has
        led for :data:`LEAD` or longer.
    """
    if best is None or best.unit.id == live or best.verdict != PROMOTED or since is None:
        return False
    when = now if now.tzinfo is not None else now.replace(tzinfo=UTC)  # a stamp with no zone
    return when - datetime.fromisoformat(since) >= LEAD


def kept_live(best: Any, live: Any, capped: bool, revisions: Mapping[str, Any]) -> bool:
    """Whether the live portfolio keeps its place against a weaker best one (#4834).

    The ranking sorts by verdict first. The choice of its members alone can make a live portfolio
    a candidate (``out_of_sample.only_choice_fails``). It then ranks below each portfolio with
    the verdict :data:`PROMOTED`, however weak. That label alone doesn't change what we paper
    trade.

    Args:
        best: The ranking's best portfolio's row, or None with no portfolio.
        live: The live portfolio's row, or None when none is live.
        capped: Whether only the choice of its members keeps the live one from :data:`PROMOTED`.
        revisions: :func:`hindsight.past_only` of the ranking's rows.

    Returns:
        True when the live one is capped, isn't the best, and has the higher Sharpe ratio. Each
        ratio is the one that the ranking counts, so a pool with fixed sizes has its past-only
        revision's. A portfolio with no such ratio has nothing to compare, so the result is False.
    """
    if not capped or best is None or live is None or best.unit.id == live.unit.id:
        return False
    ours, theirs = (revisions.get(r.unit.id, r) for r in (live, best))
    if ours is None or theirs is None or ours.sharpe is None or theirs.sharpe is None:
        return False
    return bool(theirs.sharpe < ours.sharpe)


def _capped(unit: Any, evaluations: Sequence[Any], kept: Any, registry: Any) -> bool:
    """Whether only the choice of a portfolio's members keeps it from :data:`PROMOTED`.

    Args:
        unit: The portfolio.
        evaluations: Its evaluations in the store, oldest first.
        kept: Its recorded backtest, or None.
        registry: The registry.

    Returns:
        ``out_of_sample.only_choice_fails`` of the record that counts (``judged.choose``). False
        with no record.
    """
    last = evaluations[-1] if evaluations else None
    record = judged.choose(last, kept, registry, unit).record
    if record is not None:
        return only_choice_fails(record.verdict, [(c.name, c.passed) for c in record.checks])
    if kept is None:
        return False
    checks = [(c["name"], c["passed"]) for c in kept.record.get("checks", ())]
    return only_choice_fails(kept.record["verdict"], checks)


def went_live(root: Path, unit: str) -> str | None:
    """When a portfolio's YAML last changed its status line, which is when a live one went live.

    Args:
        root: The registry's folder, inside the git checkout.
        unit: The portfolio's id.

    Returns:
        The newest commit's time that added or took out a ``status: live`` line, ISO 8601 in
        UTC. None when git or its history isn't there, or no commit did.
    """
    try:
        out = subprocess.run(  # noqa: S603 (fixed arguments, no shell)
            [
                "git",
                "log",
                "-1",
                "--format=%aI",  # pragma: no mutate, equivalent: fromisoformat reads %ai too
                "-G^status: *live",  # noqa: S607
                "--",
                f"portfolios/{unit}.yaml",
            ],  # fmt: skip
            cwd=root,
            capture_output=True,
            text=True,
            check=True,  # pragma: no mutate, equivalent: a failed git prints nothing anyway
            timeout=60,  # pragma: no mutate, equivalent: a local git log ends well within it
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return unit_index.utc(out) if out else None


@dataclass(frozen=True)
class PaperTrade:
    """What the home page shows of the portfolio we paper trade (#1708).

    Attributes:
        live: The live portfolio's row, or None when none is live. With more than one, the
            best of them.
        live_since: When the live portfolio went live (:func:`went_live`), or None.
        best: The ranking's best portfolio's row, or None with no portfolio.
        since: When the best began to lead (:func:`led_since`), or None when it is unknown.
        due: Whether the best replaces the live one now (:func:`due`).
        held: Whether the live one keeps its place, whatever the lead (:func:`kept_live`).
    """

    live: Any
    live_since: str | None
    best: Any
    since: str | None
    due: bool
    held: bool = False

    @property
    def same(self) -> bool:
        """Whether the live portfolio is the best one."""
        return (
            self.live is not None
            and self.best is not None
            and self.live.unit.id == self.best.unit.id
        )

    @property
    def until(self) -> str | None:
        """When the best will have led for :data:`LEAD`, ISO 8601, or None when it is unknown."""
        return (
            None if self.since is None else (datetime.fromisoformat(self.since) + LEAD).isoformat()
        )


def paper_trade(
    rows: list[Any],
    live_since: Mapping[str, str | None],
    since: str | None,
    now: datetime,
    capped: Collection[str] = (),
) -> PaperTrade:
    """The home page's part on the portfolio we paper trade.

    Args:
        rows: Every portfolio's row (:class:`unit_index.Row`).
        live_since: When each live portfolio went live, by its id.
        since: When the best began to lead (:func:`led_since`), or None.
        now: The time to judge the rule at.
        capped: The ids of the live portfolios that only the choice of their members keeps from
            :data:`PROMOTED` (``out_of_sample.only_choice_fails``).

    Returns:
        The part.
    """
    ranked = unit_index.best(rows)
    top = ranked[0] if ranked else None
    live = next((r for r in ranked if r.unit.status == LIVE), None)
    live_id = live.unit.id if live is not None else None
    held = kept_live(top, live, live_id in capped, hindsight.past_only(rows))
    return PaperTrade(live, live_since.get(live_id) if live_id else None, top, since,
                      not held and due(top, live_id, since, now), held)  # fmt: skip


def judge(
    registry: Any,
    found: list[unit_index.Row],
    root: Path,
    store: Path | None,
    folder: Path,
    now: datetime,
) -> PaperTrade:
    """The live portfolio, the best one, and whether the best replaces it now (#1835).

    The home page and ``scripts/promote.py`` both use it, so one function makes the decision.

    Args:
        registry: The registry.
        found: Every portfolio's index row (:func:`unit_index.facts`).
        root: The registry's folder, whose git history dates when a portfolio went live.
        store: The store folder, or None.
        folder: The folder of the recorded backtests.
        now: The time to judge the promotion rule at.

    Returns:
        The decision and what it rests on.
    """
    portfolios = list(registry.portfolios.values())
    ranked = unit_index.best(found)
    since = None  # pragma: no mutate, equivalent: with no portfolio, the page never reads it
    capped: set[str] = set()
    if ranked:
        history = Store(store) if store is not None else None
        # A mutant of the kind is equivalent: kept reads a strategy's file only for "strategies".
        saved = {u.id: unit_index.kept("portfolios", u, folder, registry)  # pragma: no mutate
                 for u in portfolios}  # fmt: skip

        def accepted(u: Any) -> Iterable[Any]:
            """Read one history at a time, skipping evaluations the repo replaces (#3942)."""
            if history is not None:
                for e in history.evaluations("portfolios", u.id):
                    if judged.choose(e, saved[u.id], registry, u).record is not None:
                        yield e

        since = led_since(
            portfolios,
            {r.unit.id: r.added for r in found},
            {u.id: accepted(u) for u in portfolios},
            saved,
            ranked[0].unit.id,
        )
        capped = {
            u.id
            for u in portfolios
            if u.status == LIVE
            and _capped(u, history.evaluations("portfolios", u.id) if history else [],
                        saved[u.id], registry)
        }  # fmt: skip
    live = {u.id: went_live(root, u.id) for u in portfolios if u.status == LIVE}
    return paper_trade(found, live, since, now, capped)


def page(
    registry: Any,
    rows: Mapping[str, list[unit_index.Row]],
    root: Path,
    store: Path | None,
    folder: Path,
    now: datetime,
    tearsheet: Callable[..., dict[str, Any]],
) -> dict[str, Any]:
    """The home page's context: the newest units and the portfolio we paper trade.

    Args:
        registry: The registry.
        rows: Each kind's index rows (:func:`unit_index.facts`), by the kind.
        root: The registry's folder, whose git history dates when a portfolio went live.
        store: The store folder, or None.
        folder: The folder of the recorded backtests.
        now: The time to judge the promotion rule at.
        tearsheet: ``site._tearsheet``, which gives a portfolio's tearsheet parts.

    Returns:
        ``home``: True. ``newest``: the newest strategies and the newest portfolios, by the
        kind. ``trade``: the :class:`PaperTrade`. ``parts``: the tearsheet parts of its live
        and its best portfolio, by the id. ``lead``: :data:`LEAD` in weeks. ``described``:
        :data:`DESCRIBED`. ``shown``: :func:`unit_index.shown`, which formats a date.
        ``past_only``: :func:`hindsight.past_only` of the portfolios (#4439).
        ``climbed``: :func:`hill_climb.chart` of the rows, or None (#4978).
    """
    trade = judge(registry, rows["portfolios"], root, store, folder, now)
    ids = sorted({r.unit.id for r in (trade.live, trade.best) if r is not None})
    parts = {i: tearsheet("portfolios", registry.portfolios[i], store, folder, registry)
             for i in ids}  # fmt: skip
    return {"home": True, "trade": trade, "parts": parts, "lead": LEAD.days // 7,
            "described": DESCRIBED, "shown": unit_index.shown,
            "past_only": hindsight.past_only(rows["portfolios"]),
            "climbed": hill_climb.chart(rows),
            "newest": {kind: newest(rows[kind]) for kind in unit_index.KINDS}}  # fmt: skip
