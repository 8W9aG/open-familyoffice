"""The strategies' and the portfolios' index pages: the best and the newest (#1056, #1356).

``<kind>/index.html`` shows the top 10 by performance and the 10 newest. Each has a link to a
page of every unit in that order: :data:`BEST` and :data:`NEWEST`. Every unit tried is on
both, the rejected ones too, so the whole search shows. With :data:`SHOWN` units or fewer,
the index shows one table of them all, best first.

The numbers come from the record that counts (``judged.choose``). That is the evaluation on the
Volume or the backtest in the repo, whichever the newer decision rule judged (#3942). A unit's
date is when its YAML first landed in git. A portfolio's row also sets its Sharpe ratio against its
best member's (#1356).

:mod:`ticker_index` uses :func:`added`, :func:`newest`, :func:`shown` and :data:`SHOWN` for
the tickers' index (#1364). :mod:`research.ticker_units` uses :class:`Row` and the formats for each
ticker's page (#3121).
"""

from __future__ import annotations

import math
import subprocess
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any, Protocol, TypeVar

from open_familyoffice import backtests as recorded
from open_familyoffice.climb import Climbs
from open_familyoffice.evaluation.evaluation import REFERENCE
from open_familyoffice.phases import judged, portfolio_backtests
from open_familyoffice.site import hindsight, labels, tearsheet_view

KINDS = ("strategies", "portfolios")  # the kinds with these index pages
INDEX = "index"  # the name of each kind's overview page: <kind>/index.html
BEST = "top"  # the page of every unit, best first: <kind>/top.html
NEWEST = "newest"  # the page of every unit, newest first: <kind>/newest.html
SHOWN = 10  # the units in each table of the index, and the most it shows in one table
# The verdicts' order in the ranking, best first. Anything else, or none, comes after.
TIERS = ("paper trade", "candidate", "rejected", REFERENCE)  # a reference is no trial (#3933)
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


@dataclass(frozen=True)
class Row:
    """One strategy's or portfolio's line in the index.

    Attributes:
        unit: The strategy or the portfolio.
        verdict: Its verdict, or None with no record.
        source: "backtest" when the verdict comes from the backtest in the repo, else "".
        trials: The trials its evaluation counted, or None.
        score: Its last score in the pool's climb, or None.
        a_year: Its net return a year, or None.
        sharpe: Its net Sharpe ratio, or None.
        drawdown: Its maximum drawdown, or None.
        time_in_market: Its share of periods with a position, or None.
        capital_efficiency: Its annualised excess return per unit of capital in use, or None.
        dsr: Its deflated Sharpe ratio, or None.
        added: The time its YAML first landed, ISO 8601, or None.
        best: A portfolio's best member: the id of the strategy with the highest Sharpe ratio
            alone, on the portfolio's periods. None for a strategy, or with no members' returns.
        best_sharpe: That member's Sharpe ratio, or None.
        role: On a ticker's page (#3121), "held" when the strategy trades the ticker, or
            "signal" when it only reads it. None elsewhere.
    """

    unit: Any
    verdict: str | None
    source: str
    trials: int | None
    score: float | None
    a_year: float | None
    sharpe: float | None
    drawdown: float | None
    time_in_market: float | None
    capital_efficiency: float | None
    dsr: float | None
    added: str | None
    best: str | None = None
    best_sharpe: float | None = None
    role: str | None = None

    @property
    def over(self) -> float | None:
        """The Sharpe ratio less the best member's, or None when either is missing (#1356)."""
        if self.sharpe is None or self.best_sharpe is None:
            return None
        return self.sharpe - self.best_sharpe


class _Ranked(Protocol):
    """A row with a unit, a verdict and a Sharpe ratio, which :func:`best` sorts (#1708)."""

    @property
    def unit(self) -> Any:
        """The strategy or the portfolio."""

    @property
    def verdict(self) -> str | None:
        """Its verdict, or None."""

    @property
    def sharpe(self) -> float | None:
        """Its net Sharpe ratio, or None."""


Ranked = TypeVar("Ranked", bound=_Ranked)


class _Dated(Protocol):
    """A row with a unit and the time it was added, which :func:`newest` sorts (#1364)."""

    unit: Any
    added: str | None


Dated = TypeVar("Dated", bound=_Dated)


def _number(values: dict[str, float], name: str) -> float | None:
    """A summary's value, or None when it is missing or NaN.

    Args:
        values: The summary.
        name: The value's name.

    Returns:
        The value, or None.
    """
    value = values.get(name)
    return None if value is None or math.isnan(value) else float(value)


def _metric(record: Any, kept: Any, name: str) -> float | None:
    """A metric's value from the record that counts, or None when missing or NaN.

    Args:
        record: The store's latest evaluation, or None.
        kept: The recorded backtest, or None.
        name: The metric's code name (``labels.METRICS``).

    Returns:
        The metric's value, or None.
    """
    if record is not None:
        found = record.metrics.get(name)
        value = None if found is None else float(found.value)
    elif kept is not None and name in kept.record.get("metrics", {}):
        value = float(kept.record["metrics"][name])
    else:
        value = None
    return None if value is None or math.isnan(value) else value


def metric_text(name: str, value: float | None) -> str:
    """Format a table metric using :mod:`open_familyoffice.site.labels`, or a dash when missing.

    Args:
        name: The metric's code name (``labels.METRICS``).
        value: The metric's value, or None.

    Returns:
        The formatted string, or "—".
    """
    return "—" if value is None else labels.text(name, value)


def member_sharpes(record: Any, kept: Any, cash: bool) -> dict[str, float]:
    """Each strategy of a portfolio alone: its Sharpe ratio a year (#1356).

    ``tearsheet_view._sides`` gives the portfolio's own ratio in the same way: over the same
    bills and the same span. So the portfolio's ratio less a member's tells whether the mix
    beats that member.

    Args:
        record: The store's latest evaluation, or None.
        kept: The recorded backtest, read only when ``record`` is None.
        cash: Whether the benchmark is cash (``tearsheet_view._paid``).

    Returns:
        Each member's ratio, by its id. Empty with no record, no members, no series or no
        span. A member whose returns have no spread has no ratio, so it isn't in the result.
    """
    source: Any = record if record is not None else kept
    if source is None or not source.members or not source.series:
        return {}
    years = tearsheet_view._years(record, kept)  # noqa: SLF001 (the span of _sides)
    if years <= 0:
        return {}
    paid = tearsheet_view._paid(list(source.series), source.bills, cash)  # noqa: SLF001
    found = {sid: labels.summary(list(rs), years, paid)["sharpe"]
             for sid, rs in source.members.items()}  # fmt: skip
    return {sid: ratio for sid, ratio in found.items() if not math.isnan(ratio)}


def _mine(unit: Any, record: Any, kept: Any) -> tuple[Any, dict[str, float]]:
    """A unit's badge and its own summary, from the record that counts.

    Args:
        unit: The strategy or the portfolio.
        record: The store's latest evaluation, or None.
        kept: The recorded backtest, or None.

    Returns:
        The badge (``tearsheet_view.chosen``), or None, and the summary that the tiles show,
        empty with no record.
    """
    cash = getattr(unit, "benchmark", None) == "cash"  # its returns are the bills (#1534)
    sides = tearsheet_view._sides(record, kept, cash)  # noqa: SLF001 (the tiles' own numbers)
    return tearsheet_view.chosen(record, kept), sides[0] if sides is not None else {}


@dataclass(frozen=True)
class Standing:
    """A unit's place in the ranking at one time: what :func:`best` reads (#1708).

    Attributes:
        unit: The strategy or the portfolio.
        verdict: Its verdict, or None with no record.
        sharpe: Its net Sharpe ratio, or None.
    """

    unit: Any
    verdict: str | None
    sharpe: float | None


def standing(unit: Any, record: Any, kept: Any) -> Standing:
    """A unit's verdict and net Sharpe ratio from one record, as its :class:`Row` has them.

    Args:
        unit: The strategy or the portfolio.
        record: An evaluation from the store, or None.
        kept: The recorded backtest, read only when ``record`` is None.

    Returns:
        The standing.
    """
    badge, mine = _mine(unit, record, kept)
    return Standing(unit, badge.verdict if badge else None, _number(mine, "sharpe"))


def row(unit: Any, record: Any, kept: Any, score: float | None, added: str | None) -> Row:
    """A strategy's or a portfolio's row, from the record that counts.

    Args:
        unit: The strategy or the portfolio.
        record: The store's latest evaluation, or None.
        kept: The recorded backtest, or None.
        score: Its last pool score, or None.
        added: The date it was added, or None.

    Returns:
        The row.
    """
    badge, mine = _mine(unit, record, kept)
    cash = getattr(unit, "benchmark", None) == "cash"  # its returns are the bills (#1534)
    alone = member_sharpes(record, kept, cash)
    top = max(sorted(alone), key=alone.__getitem__) if alone else None  # ties go to the first id
    return Row(unit, badge.verdict if badge else None,
               "backtest" if badge is not None and badge.source == tearsheet_view.REPO else "",
               record.trials if record is not None else None, score,
               _number(mine, "a year"), _number(mine, "sharpe"),
               _number(mine, "max drawdown"),
               _metric(record, kept, "time in market"),
               _metric(record, kept, "capital efficiency"),
               _metric(record, kept, "dsr"), added,
               top, alone[top] if top is not None else None)  # fmt: skip


def kept(kind: str, unit: Any, folder: Path, registry: Any) -> Any:
    """A strategy's or a portfolio's recorded backtest, or None.

    Args:
        kind: "strategies" or "portfolios".
        unit: The unit.
        folder: The folder of the recorded backtests.
        registry: Loaded registry for verifying portfolio fingerprints.

    Returns:
        The recorded backtest, when it is current.
    """
    if kind == "strategies":
        return recorded.load(unit, folder)
    return portfolio_backtests.load_portfolio(
        unit, registry, folder / recorded.PORTFOLIO_BACKTESTS.name
    )


def facts(kind: str, units: list[Any], store: Path | None, folder: Path, registry: Any,
          root: Path) -> dict[str, dict[str, Any]]:  # fmt: skip
    """Each strategy's or portfolio's index row, with its verdict (#598, #1056).

    Every unit is listed, whatever its verdict, so the failures show too. The verdict comes from
    the store's latest evaluation or the recorded backtest, as ``judged.choose`` says (#3942).

    Args:
        kind: The units' kind.
        units: The units.
        store: The store folder, or None.
        folder: The folder of the recorded backtests.
        registry: Loaded registry for verifying portfolio fingerprints.
        root: The registry's folder, whose git history dates each unit.

    Returns:
        For a strategy or a portfolio: ``row`` (:class:`Row`), which has its verdict and the
        verdict's source, and ``judged``, the choice of its record without the periods' values
        (:meth:`judged.Choice.without_rows`). Empty for the other kinds.
    """
    if kind not in KINDS:
        return {}
    climbs = Climbs(store) if store is not None else None
    scores = climbs.scores() if climbs is not None else {}
    dates = added(root, kind)
    out = {}
    for unit in units:
        found = climbs.evaluations(kind, unit.id) if climbs is not None else []
        record = found[-1] if found else None
        saved = kept(kind, unit, folder, registry)
        choice = judged.choose(record, saved, registry, unit)
        line = row(unit, choice.record, saved, scores.get(unit.id), dates.get(unit.id))
        out[unit.id] = {"row": line, "judged": choice.without_rows()}
    return out


def utc(when: str) -> str:
    """An ISO 8601 time in UTC, so that times sort as text whatever zone git wrote them in.

    Args:
        when: The time, with any offset, or "Z" as some versions of git write it.

    Returns:
        The same time in UTC, with "+00:00".
    """
    return datetime.fromisoformat(when).astimezone(UTC).isoformat()


def added(root: Path, kind: str = "strategies") -> dict[str, str]:
    """When each unit's YAML first landed, from one ``git log`` over the registry.

    Args:
        root: The registry's folder, inside the git checkout.
        kind: The units' kind, which is their folder in the registry.

    Returns:
        Each unit's id and its first commit's time, ISO 8601 in UTC. Empty when git or its
        history isn't there, such as in a shallow clone.
    """
    try:
        out = subprocess.run(  # noqa: S603 (fixed arguments, no shell)
            [
                "git",
                "log",
                "--diff-filter=A",
                "--format=%x00%aI",  # pragma: no mutate, equivalent: fromisoformat reads %ai too
                "--name-only",
                "--",  # noqa: S607
                f"{kind}/*.yaml",
            ],
            cwd=root,
            capture_output=True,
            text=True,
            check=True,  # pragma: no mutate, equivalent: a failed git prints nothing anyway
            timeout=60,  # pragma: no mutate, equivalent: a local git log ends well within it
        ).stdout
    except (OSError, subprocess.SubprocessError):
        return {}
    found: dict[str, str] = {}
    for commit in out.split("\0")[1:]:  # newest first, so the last date seen is the first
        when, *paths = commit.strip().split("\n")
        for path in filter(None, paths):  # the pathspec keeps only the kind's YAML files
            found[Path(path).stem] = utc(when)  # the time, so a day's strategies keep order
    return found


def best(rows: list[Ranked]) -> list[Ranked]:
    """Every row, best first: by the verdict's tier, then by net Sharpe ratio, highest first.

    A portfolio whose pool has fixed sizes ranks by its past-only revision's Sharpe ratio
    (:func:`hindsight.past_only`, #4439).

    Args:
        rows: The rows.

    Returns:
        The rows in order. A row with no Sharpe ratio to rank by comes last in its tier. On a
        tie, a portfolio with fixed sizes comes before its revision, and other ties go by id.
    """
    revisions = hindsight.past_only(rows)

    def key(r: Ranked) -> tuple[int, bool, float, bool, str]:
        """A row's place in the ranking.

        Args:
            r: The row.

        Returns:
            The verdict's tier, whether the Sharpe ratio is missing, minus the ratio, whether the
            row has no fixed sizes, and the id.
        """
        tier = TIERS.index(r.verdict) if r.verdict in TIERS else len(TIERS)
        fixed = r.unit.id in revisions
        counted = revisions[r.unit.id] if fixed else r
        sharpe = None if counted is None else counted.sharpe
        return (tier, sharpe is None, -(sharpe or 0.0), not fixed, r.unit.id)

    return sorted(rows, key=key)


def newest(rows: list[Dated]) -> list[Dated]:
    """Every row, newest first. A row with no date comes last, and ties go by id.

    Args:
        rows: The rows.

    Returns:
        The rows in order.
    """
    dated = sorted((r for r in rows if r.added), key=lambda r: r.unit.id)
    dated.sort(key=lambda r: str(r.added), reverse=True)  # each one has a date
    return dated + sorted((r for r in rows if not r.added), key=lambda r: r.unit.id)


def shown(day: str | None) -> str:
    """A date as the site shows it, such as "1 Dec 2026", or a dash.

    Args:
        day: An ISO 8601 date, or None.

    Returns:
        The text.
    """
    if not day:
        return "—"
    d = date.fromisoformat(day[:10])
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def counts(rows: list[Row]) -> dict[str, int]:
    """How many units have each verdict, and none, for the overview.

    Args:
        rows: The rows.

    Returns:
        Each verdict's count, with "not evaluated" for none, in :data:`TIERS`' order first.
    """
    out = {t: 0 for t in TIERS}
    for r in rows:
        name = r.verdict or "not evaluated"
        out[name] = out.get(name, 0) + 1
    return {k: v for k, v in out.items() if v}


def pages(units: list[Any], found: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """A kind's three index pages, each with the context its template reads.

    Args:
        units: The strategies or the portfolios.
        found: Their facts (:func:`facts`).

    Returns:
        Each page's path under ``<kind>/`` and its context: "view", "rows", "counts",
        "shown" and "past_only" (:func:`hindsight.past_only`). The index also has
        "split": True with more than :data:`SHOWN` units, and then "recent". Without it, its
        "rows" are every unit, best first, in one table.

    Raises:
        ValueError: A unit's id is the name of one of the pages.
    """
    clash = sorted({u.id for u in units} & {BEST, NEWEST})
    if clash:
        raise ValueError(f"a unit can't be called {', '.join(clash)}: that page lists them")
    rows = [found[u.id]["row"] for u in units]
    ranked, recent = best(rows), newest(rows)
    common = {
        "counts": counts(rows),
        "shown": shown,
        "metric_label": labels.label,
        "metric_text": metric_text,
        "past_only": hindsight.past_only(rows),
    }
    split = len(rows) > SHOWN
    index = {"rows": ranked[:SHOWN], "recent": recent[:SHOWN]} if split else {"rows": ranked}
    return {"index.html": {"view": "index", "split": split, **index, **common},
            f"{BEST}.html": {"view": BEST, "rows": ranked, **common},
            f"{NEWEST}.html": {"view": NEWEST, "rows": recent, **common}}  # fmt: skip
