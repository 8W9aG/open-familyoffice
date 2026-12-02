"""What a strategy's or a portfolio's page shows: the verdict and the numbers, then the evidence.

The page leads with a badge for the verdict and a row of numbers against buy and hold (#960).
A strategy can have two records: its backtest in the repo (#874) and its evaluation on the
Volume. The badge uses the evaluation on the Volume when there is one (:func:`chosen`), as
the strategies' index does. When both exist, :func:`compare` sets them side by side, so a
disagreement shows. The checks split into the verdict's checks and the warnings, which
start with :data:`evaluation.WARNING`.
"""

from __future__ import annotations

import math
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from open_familyoffice.backtests import BENCHMARK, NET, Recorded
from open_familyoffice.evaluation import WARNING, Evaluation
from open_familyoffice.labels import SUMMARY, label, summary, text
from open_familyoffice.tearsheet import CVAR, SORTINO, Part

REPO = "backtest in the repo"  # the badge's source for a recorded backtest (#874)
VOLUME = "evaluation on the Volume"  # the badge's source for the store's latest evaluation
TILES = ("a year", "volatility", "sharpe", "max drawdown")  # the summary numbers on the tiles
COMPARED = ("dsr", "costs", "excess after tax")  # the metrics that the comparison sets side by side
LONG = 120  # a reason longer than this many characters sits behind a summary
YEAR = 365.25  # a year, in days
# The heat table's bounds on a month's return, in either direction: each passed is a step.
STEPS = (0.005, 0.02, 0.05)
# Each step's fill in light and dark, from the dataviz skill's blue and red arms. A grey
# midpoint is under the first bound. The text stays in the page's text colours.
RISE = ("bg-[#cce3fd] dark:bg-[#174591]", "bg-[#9dc8f7] dark:bg-[#1b57a9]",
        "bg-[#6aabf1] dark:bg-[#1f63b8]")  # fmt: skip
FALL = ("bg-[#fdd5d5] dark:bg-[#6e2526]", "bg-[#f7a8a8] dark:bg-[#8c2a2b]",
        "bg-[#f17b7b] dark:bg-[#b33536]")  # fmt: skip
FLAT = "bg-[#efefef] dark:bg-[#383838]"
INK = "text-slate-900 dark:text-slate-100"  # the text in a filled cell


def when(time: str) -> str:
    """A time as people read it, in UTC and to the minute.

    Args:
        time: An ISO 8601 time with a time zone.

    Returns:
        Such as "30 Nov 2026, 06:30 UTC".
    """
    t = datetime.fromisoformat(time).astimezone(UTC)
    return f"{t.day} {t:%b %Y, %H:%M} UTC"


def day(time: str) -> str:
    """A time's day, such as "30 Nov 2026".

    Args:
        time: An ISO 8601 time with a time zone.

    Returns:
        The day, in UTC.
    """
    t = datetime.fromisoformat(time).astimezone(UTC)
    return f"{t.day} {t:%b %Y}"


@dataclass(frozen=True)
class Badge:
    """The verdict that the page leads with, and where it comes from."""

    verdict: str
    source: str  # :data:`VOLUME` or :data:`REPO`
    at: str  # when that record was made, as :func:`when` writes it


def chosen(record: Evaluation | None, kept: Recorded | None) -> Badge | None:
    """The record that counts: the evaluation on the Volume, else the backtest in the repo.

    The evaluation on the Volume runs on the project's data and counts the project's trials.
    The backtest in the repo runs on a local pull, and counts the trials of its own store.

    Args:
        record: The store's latest evaluation, or None.
        kept: The recorded backtest, or None.

    Returns:
        The badge, or None when there is no record.
    """
    if record is not None:
        return Badge(record.verdict, VOLUME, when(record.at))
    if kept is not None:
        return Badge(str(kept.record["verdict"]), REPO, when(kept.run))
    return None


@dataclass(frozen=True)
class Tile:
    """One number of the page's headline, with what it is set against."""

    label: str
    value: str
    note: str  # such as "Buy and hold: +10.3%"


def _shown(name: str, value: float) -> str:
    """A summary number in its format (:data:`labels.SUMMARY`), or a dash when it has none.

    Args:
        name: The summary's name.
        value: The value, NaN for none.

    Returns:
        The text.
    """
    return "—" if math.isnan(value) else SUMMARY[name][1].format(value)


def _sides(
    record: Evaluation | None, kept: Recorded | None
) -> tuple[dict[str, float], dict[str, float]] | None:
    """The strategy's and buy and hold's summaries, from the record that counts.

    Args:
        record: The store's latest evaluation, or None.
        kept: The recorded backtest, or None.

    Returns:
        Both summaries, or None when neither record has them.
    """
    if record is not None:
        series = record.series
        years = (datetime.fromisoformat(series[-1][0]) - datetime.fromisoformat(series[0][0])
                 ).days / YEAR if series else 0.0  # fmt: skip
        if years <= 0:
            return None
        return (summary([r[1] for r in series], years), summary([r[2] for r in series], years))
    if kept is not None:
        return dict(kept.record[NET]), dict(kept.record[BENCHMARK])
    return None


def _metric_value(values: Mapping[str, Any], name: str) -> float | None:
    """One metric's numeric value from a record, or None when absent.

    Args:
        values: The record's metrics: numbers, or estimates with a ``value``.
        name: The metric's code name.

    Returns:
        The float value, or None when ``name`` is not in ``values``.
    """
    if name not in values:
        return None
    found = values[name]
    return float(getattr(found, "value", found))


def _exposure_tiles(source: Mapping[str, Any]) -> list[Tile]:
    """Headline tiles for time in market (or legacy mean gross exposure) and capital efficiency.

    Args:
        source: The record's metrics mapping.

    Returns:
        Zero, one, or two tiles (#1057).
    """
    out: list[Tile] = []
    # Prefer time in market with mean gross as context; fall back for older records (#1057).
    tim = _metric_value(source, "time in market")
    gross = _metric_value(source, "mean gross exposure")
    if tim is not None:
        note = (
            f"Mean gross exposure: {text('mean gross exposure', gross)}"
            if gross is not None
            else "Buy and hold: 100.0%"
        )
        out.append(Tile(label("time in market"), text("time in market", tim), note))
    elif gross is not None:
        out.append(
            Tile(
                label("mean gross exposure"),
                text("mean gross exposure", gross),
                "Buy and hold: 100.0%",
            )
        )
    efficiency = _metric_value(source, "capital efficiency")
    if efficiency is not None:
        out.append(
            Tile(
                label("capital efficiency"),
                text("capital efficiency", efficiency),
                "Excess a year on capital locked",
            )
        )
    return out


def tiles(record: Evaluation | None, kept: Recorded | None) -> list[Tile]:
    """The headline numbers: return, volatility, Sharpe, drawdown, DSR, time in market, efficiency.

    Args:
        record: The store's latest evaluation, or None.
        kept: The recorded backtest, or None.

    Returns:
        The tiles, from the record that counts (:func:`chosen`), or empty when it has none.
    """
    sides = _sides(record, kept)
    if sides is None:
        return []
    mine, theirs = sides
    out = [Tile(SUMMARY[n][0], _shown(n, mine[n]), f"Buy and hold: {_shown(n, theirs[n])}")
           for n in TILES]  # fmt: skip
    source = record.metrics if record is not None else kept.record["metrics"]  # type: ignore[union-attr]
    if record is not None and "dsr" in record.metrics:
        out.append(Tile(label("dsr"), text("dsr", record.metrics["dsr"].value),
                        f"Over {record.trials:,} trial(s)"))  # fmt: skip
    elif record is None and kept is not None and "dsr" in kept.record["metrics"]:
        out.append(Tile(label("dsr"), text("dsr", kept.record["metrics"]["dsr"]),
                        "Over the trials of its own run"))  # fmt: skip
    return out + _exposure_tiles(source)


@dataclass(frozen=True)
class Row:
    """One row of the comparison of the two records."""

    label: str
    repo: str
    volume: str

    @property
    def differs(self) -> bool:
        """Whether the two records disagree on this row."""
        return self.repo != self.volume


def _metric(name: str, values: dict[str, Any]) -> str:
    """A metric of one record as text, or a dash when the record doesn't keep it.

    Args:
        name: The metric's code name.
        values: The record's metrics: numbers, or estimates with a ``value``.

    Returns:
        The text.
    """
    found = _metric_value(values, name)
    return "—" if found is None else text(name, found)


def compare(record: Evaluation | None, kept: Recorded | None) -> list[Row]:
    """The two records side by side, or nothing unless the strategy has both.

    Args:
        record: The store's latest evaluation, or None.
        kept: The recorded backtest, or None.

    Returns:
        A row for the verdict, the run, the span, the periods, the trials and each metric of
        :data:`COMPARED`.
    """
    if record is None or kept is None:
        return []
    k = kept.record
    return [
        Row("Verdict", str(k["verdict"]), record.verdict),
        Row("Run on", day(kept.run), day(record.at)),
        Row(
            "Span",
            f"{day(k['start'])} to {day(k['end'])}",
            f"{day(record.start)} to {day(record.end)}",
        ),  # fmt: skip
        Row("Periods", f"{k['periods']:,}", f"{len(record.series):,}"),
        Row("Trials", "Its own run's", f"{record.trials:,}"),
        *(Row(label(n), _metric(n, k["metrics"]), _metric(n, record.metrics)) for n in COMPARED),
    ]


@dataclass(frozen=True)
class Shown:
    """One check as the page shows it."""

    name: str
    passed: bool
    reason: str  # with a capital, and without the warning's words
    issue: str | None  # the issue of a warning, such as "#231"

    @property
    def long(self) -> bool:
        """Whether the reason is long enough to sit behind a summary."""
        return len(self.reason) > LONG

    @property
    def short(self) -> str:
        """The reason's first :data:`LONG` characters, cut at a word, for the summary."""
        return self.reason[:LONG].rsplit(" ", 1)[0] + " …"


def checks(found: Iterable[Any]) -> tuple[list[Shown], list[Shown]]:
    """The verdict's checks, then the warnings that don't change it.

    Args:
        found: The checks: ``evaluation.Check`` objects, or a recorded backtest's mappings
            with the same keys.

    Returns:
        Both lists, each in the record's order.
    """
    verdict: list[Shown] = []
    warnings: list[Shown] = []
    for c in found:
        get = c.get if isinstance(c, dict) else lambda key, c=c: getattr(c, key)
        reason, issue = str(get("reason")), None
        warning = reason.startswith(WARNING)
        if warning:
            match = re.match(r"\s*\((#\d+)\):?\s*", reason[len(WARNING) :])
            issue = match.group(1) if match else None
            reason = reason[len(WARNING) + (match.end() if match else 0) :].lstrip(" :")
        shown = Shown(str(get("name")), bool(get("passed")), reason[:1].upper() + reason[1:], issue)
        (warnings if warning else verdict).append(shown)
    return verdict, warnings


def metrics(record: Evaluation | None, kept: Recorded | None,
            backtest: Part | None = None) -> list[tuple[str, str]]:  # fmt: skip
    """The metrics of the record that counts, each with its label and its value.

    Args:
        record: The store's latest evaluation, or None.
        kept: The recorded backtest, or None.
        backtest: The backtest's part, whose Sortino ratio and CVaR the record doesn't keep.

    Returns:
        Each label and text, with "±" and the standard error where the record has one.
    """
    if record is None:
        return kept.metrics if kept is not None else []
    found = [(label(n), text(n, e.value, e.se)) for n, e in record.metrics.items()]
    extra = backtest.numbers if backtest is not None else ()
    return found + [(name, value) for name, value in extra if name in (SORTINO, CVAR)]


@dataclass(frozen=True)
class Cell:
    """One month of the heat table."""

    text: str
    style: str  # the cell's classes


def cell(value: float | None) -> Cell:
    """A month's return as a cell, filled by its size and its sign.

    Args:
        value: The month's compounded return, or None for a month outside the record.

    Returns:
        The cell. A month with no return at all, such as one in cash with no interest,
        shows "·".
    """
    if value is None:
        return Cell("", "")
    if value == 0:
        return Cell("·", "text-slate-500")
    step = sum(abs(value) >= bound for bound in STEPS)
    fill = FLAT if step == 0 else (RISE if value > 0 else FALL)[step - 1]
    return Cell(f"{value:.1%}", f"{fill} {INK}")


def heat(part: Part | None) -> list[tuple[int, list[Cell], Cell]]:
    """The heat table of a part: each year's months as cells, and the year's total.

    Args:
        part: The part, or None.

    Returns:
        One row per year, or none.
    """
    rows: Sequence[Any] = part.years if part is not None else ()
    return [(year, [cell(v) for v in months], cell(total)) for year, months, total in rows]


def view(record: Evaluation | None, kept: Recorded | None, backtest: Part | None,
         paper: Part | None) -> dict[str, Any]:  # fmt: skip
    """Everything the page shows from a unit's records, for its template.

    Args:
        record: The store's latest evaluation, or None.
        kept: The recorded backtest, or None.
        backtest: The backtest's part, from the evaluation's series, or None.
        paper: The paper record's part, or None.

    Returns:
        ``badge``, ``tiles``, ``rows`` (the comparison), ``verdict_checks``, ``warnings``,
        ``metrics``, ``backtest_heat`` and ``paper_heat``.
    """
    found = record.checks if record is not None else kept.record["checks"] if kept else []
    verdict, warnings = checks(found)
    return {"badge": chosen(record, kept), "tiles": tiles(record, kept),
            "rows": compare(record, kept), "verdict_checks": verdict, "warnings": warnings,
            "metrics": metrics(record, kept, backtest), "backtest_heat": heat(backtest),
            "paper_heat": heat(paper)}  # fmt: skip
