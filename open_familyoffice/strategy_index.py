"""The strategies' index pages: the best and the newest, and every strategy in each order (#1056).

``strategies/index.html`` shows the top 10 by performance and the 10 newest. Each has a link to
a page of every strategy in that order: :data:`BEST` and :data:`NEWEST`. Every strategy tried
is on both, the rejected ones too, so the whole search shows.

The numbers come from the record that counts (``tearsheet_view.chosen``): the evaluation on the
Volume, else the backtest in the repo. A strategy's date is when its YAML first landed in git.
"""

from __future__ import annotations

import math
import subprocess
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from open_familyoffice import backtests as recorded
from open_familyoffice import labels, tearsheet_view
from open_familyoffice.climb import Climbs

BEST = "top"  # the page of every strategy, best first: strategies/top.html
NEWEST = "newest"  # the page of every strategy, newest first: strategies/newest.html
SHOWN = 10  # the strategies in each table of the index
# The verdicts' order in the ranking, best first. Anything else, or none, comes after.
TIERS = ("paper trade", "candidate", "rejected")
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


@dataclass(frozen=True)
class Row:
    """One strategy's line in the index.

    Attributes:
        unit: The strategy.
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
    """Format a table metric using :mod:`open_familyoffice.labels`, or a dash when missing.

    Args:
        name: The metric's code name (``labels.METRICS``).
        value: The metric's value, or None.

    Returns:
        The formatted string, or "—".
    """
    return "—" if value is None else labels.text(name, value)


def row(unit: Any, record: Any, kept: Any, score: float | None, added: str | None) -> Row:
    """A strategy's row, from the record that counts.

    Args:
        unit: The strategy.
        record: The store's latest evaluation, or None.
        kept: The recorded backtest, or None.
        score: Its last pool score, or None.
        added: The date it was added, or None.

    Returns:
        The row.
    """
    badge = tearsheet_view.chosen(record, kept)
    cash = getattr(unit, "benchmark", None) == "cash"  # its returns are the bills (#1534)
    sides = tearsheet_view._sides(record, kept, cash)  # noqa: SLF001 (the tiles' own numbers)
    mine = sides[0] if sides is not None else {}
    return Row(unit, badge.verdict if badge else None,
               "backtest" if badge is not None and badge.source == tearsheet_view.REPO else "",
               record.trials if record is not None else None, score,
               _number(mine, "a year"), _number(mine, "sharpe"),
               _number(mine, "max drawdown"),
               _metric(record, kept, "time in market"),
               _metric(record, kept, "capital efficiency"),
               _metric(record, kept, "dsr"), added)  # fmt: skip


def _kept(kind: str, unit: Any, folder: Path, registry: Any) -> Any:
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
    return recorded.load_portfolio(unit, registry, folder / recorded.PORTFOLIO_BACKTESTS.name)


def facts(kind: str, units: list[Any], store: Path | None, folder: Path, registry: Any,
          root: Path) -> dict[str, dict[str, Any]]:  # fmt: skip
    """Each strategy's or portfolio's verdict label and index row (#598, #1056).

    Every unit is listed, whatever its label, so the failures show too. The label comes from
    the store's latest evaluation, or from the recorded backtest when the store has none (#874).

    Args:
        kind: The units' kind.
        units: The units.
        store: The store folder, or None.
        folder: The folder of the recorded backtests.
        registry: Loaded registry for verifying portfolio fingerprints.
        root: The registry's folder, whose git history dates each strategy.

    Returns:
        For a strategy or a portfolio: ``label`` and ``row`` (:class:`Row`), and ``source`` =
        "backtest" when the label comes from the recorded backtest. Empty for the other kinds.
    """
    if kind not in ("strategies", "portfolios"):
        return {}
    climbs = Climbs(store) if store is not None else None
    scores = climbs.scores() if climbs is not None else {}
    dates = added(root) if kind == "strategies" else {}
    out = {}
    for unit in units:
        found = climbs.evaluations(kind, unit.id) if climbs is not None else []
        record = found[-1] if found else None
        kept = None if record is not None else _kept(kind, unit, folder, registry)
        line = row(unit, record, kept, scores.get(unit.id), dates.get(unit.id))
        out[unit.id] = {"label": line.verdict, "row": line}
        if line.source:
            out[unit.id]["source"] = line.source
    return out


def utc(when: str) -> str:
    """An ISO 8601 time in UTC, so that times sort as text whatever zone git wrote them in.

    Args:
        when: The time, with any offset, or "Z" as some versions of git write it.

    Returns:
        The same time in UTC, with "+00:00".
    """
    return datetime.fromisoformat(when).astimezone(UTC).isoformat()


def added(root: Path) -> dict[str, str]:
    """When each strategy's YAML first landed, from one ``git log`` over the registry.

    Args:
        root: The registry's folder, inside the git checkout.

    Returns:
        Each strategy's id and its first commit's time, ISO 8601 in UTC. Empty when git or its
        history isn't there, such as in a shallow clone.
    """
    try:
        out = subprocess.run(  # noqa: S603 (fixed arguments, no shell)
            [
                "git",
                "log",
                "--diff-filter=A",
                "--format=%x00%aI",
                "--name-only",
                "--",  # noqa: S607
                "strategies/*.yaml",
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
        for path in filter(None, paths):  # the pathspec keeps only strategies' YAML files
            found[Path(path).stem] = utc(when)  # the time, so a day's strategies keep order
    return found


def best(rows: list[Row]) -> list[Row]:
    """Every row, best first: by the verdict's tier, then by net Sharpe ratio, highest first.

    Args:
        rows: The rows.

    Returns:
        The rows in order. A row with no Sharpe ratio comes last in its tier, and ties go by id.
    """

    def key(r: Row) -> tuple[int, int, float, str]:
        """A row's place in the ranking.

        Args:
            r: The row.

        Returns:
            The verdict's tier, whether the Sharpe ratio is missing, minus the ratio, and the id.
        """
        tier = TIERS.index(r.verdict) if r.verdict in TIERS else len(TIERS)
        return (tier, r.sharpe is None, -(r.sharpe or 0.0), r.unit.id)

    return sorted(rows, key=key)


def newest(rows: list[Row]) -> list[Row]:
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
    """How many strategies have each verdict, and none, for the overview.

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
    """The strategies' three index pages, each with the context its template reads.

    Args:
        units: The strategies.
        found: Their facts (:func:`facts`).

    Returns:
        Each page's path under ``strategies/`` and its context: "view", "rows", "counts" and
        "shown", with "recent" on the index.

    Raises:
        ValueError: A strategy's id is the name of one of the pages.
    """
    clash = sorted({u.id for u in units} & {BEST, NEWEST})
    if clash:
        raise ValueError(f"a strategy can't be called {', '.join(clash)}: that page lists them")
    rows = [found[u.id]["row"] for u in units]
    ranked, recent = best(rows), newest(rows)
    common = {
        "counts": counts(rows),
        "shown": shown,
        "metric_label": labels.label,
        "metric_text": metric_text,
    }
    return {"index.html": {"view": "index", "rows": ranked[:SHOWN], "recent": recent[:SHOWN],
                           **common},
            f"{BEST}.html": {"view": BEST, "rows": ranked, **common},
            f"{NEWEST}.html": {"view": NEWEST, "rows": recent, **common}}  # fmt: skip
