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
from open_familyoffice.heat_table import heat
from open_familyoffice.labels import SUMMARY, label, periods_a_year, summary, text, yearly
from open_familyoffice.tearsheet import CVAR, SORTINO, Part

REPO = "backtest in the repo"  # the badge's source for a recorded backtest (#874)
VOLUME = "evaluation on the Volume"  # the badge's source for the store's latest evaluation
# The summary numbers on the tiles, in their order. The beta's tile comes after them (#1346).
TILES = ("a year", "volatility", "sharpe", "sortino", "max drawdown")
BETAS = ("beta, market", "beta, benchmark")  # the beta that the tile shows, the first known
COMPARED = ("dsr", "costs", "excess after tax")  # the metrics that the comparison sets side by side
LONG = 120  # a reason longer than this many characters sits behind a summary
YEAR = 365.25  # a year, in days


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


RATIOS = ("sharpe", "sortino")  # the tiles' numbers that are over the bills (#1348, #1534)
RAW = "raw: no bill series"  # a ratio's note when the record has no bills to set it over (#1534)


def _paid(series: Sequence[Sequence[Any]], bills: Sequence[float], cash: bool) -> list[float]:
    """The bill returns that the Sharpe and Sortino ratios are over, on the series' rows.

    A record keeps its bills from #1348 on. A betting record keeps none (#1534). Its
    benchmark is cash, and a cash benchmark's return in each period is the bill return
    (``betting.evaluate``). So with a cash benchmark, the series' benchmark column gives
    the bills.

    Args:
        series: The rows of the series: each period's end, net return and benchmark return.
        bills: The record's own bills, or none.
        cash: Whether the benchmark is cash.

    Returns:
        The bills, or none when the record has none and the benchmark isn't cash.
    """
    if bills:
        return list(bills)
    return [float(r[2]) for r in series] if cash else []


def _years(record: Evaluation | None, kept: Recorded | None) -> float:
    """The span in years that a record's ratios are a year over.

    Args:
        record: The store's latest evaluation, or None.
        kept: The recorded backtest, read only when ``record`` is None.

    Returns:
        The evaluation's span from its first to its last period end, else the recorded
        backtest's from its start to its end. 0 with no series, and with neither record.
    """
    if record is not None:
        series = record.series
        return (datetime.fromisoformat(series[-1][0]) - datetime.fromisoformat(series[0][0])
                ).days / YEAR if series else 0.0  # fmt: skip
    if kept is None:
        return 0.0
    return (datetime.fromisoformat(kept.record["end"]) -
            datetime.fromisoformat(kept.record["start"])).days / YEAR  # fmt: skip


def _sides(
    record: Evaluation | None, kept: Recorded | None, cash: bool
) -> tuple[dict[str, float], dict[str, float], bool] | None:
    """The strategy's and the benchmark's summaries, from the record that counts.

    Args:
        record: The store's latest evaluation, or None.
        kept: The recorded backtest, or None.
        cash: Whether the benchmark is cash (:func:`_paid`).

    Returns:
        Both summaries, and whether their Sharpe and Sortino ratios are over the bills. None
        when neither record has them.
    """
    if record is not None:
        series = record.series
        years = _years(record, kept)
        if years <= 0:
            return None
        bills = _paid(series, record.bills, cash)  # the ratios are over the bills (#1348)
        return (summary([r[1] for r in series], years, bills),
                summary([r[2] for r in series], years, bills), bool(bills))  # fmt: skip
    if kept is not None:
        mine, theirs = dict(kept.record[NET]), dict(kept.record[BENCHMARK])
        # The script writes the tables over the bills when the run has them (#1348).
        over = bool(kept.bills)
        # An older record has no Sortino ratio in its tables. Its series gives one (#1346).
        if kept_series := kept.series:
            years = _years(None, kept)
            if years > 0:
                paid = _paid(kept_series, kept.bills, cash)
                over = bool(paid)
                ours = summary([r[1] for r in kept_series], years, paid)
                held = summary([r[2] for r in kept_series], years, paid)
                # The table's own numbers win, but not its ratios when the series has bills:
                # a betting record's table has raw ratios (#1534).
                keep = RATIOS if paid else ()
                mine = ours | mine | {k: ours[k] for k in keep}
                theirs = held | theirs | {k: held[k] for k in keep}
        return mine, theirs, over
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


def _beta_tile(record: Evaluation | None, kept: Recorded | None) -> Tile | None:
    """The beta to the market, else to buy and hold, from the record that counts (#1346).

    A record that keeps no beta takes its beta to buy and hold from its series. It has the
    Newey–West error that ``betas.report`` gives, over raw returns.

    Args:
        record: The store's latest evaluation, or None.
        kept: The recorded backtest, or None.

    Returns:
        The tile, with the beta's kind and, when known, its down-market beta in the note.
        None when there is no beta and no series to find one.
    """
    from open_familyoffice import betas

    # The tiles ask only when one of the records exists.
    source: Mapping[str, Any] = record.metrics if record is not None else kept.record["metrics"]  # type: ignore[union-attr]
    series = list(record.series) if record is not None else kept.series  # type: ignore[union-attr]
    name = next((n for n in BETAS if n in source), None)
    if name is not None:
        found = source[name]
        value, se = float(getattr(found, "value", found)), getattr(found, "se", None)
    elif len(series) > 2:
        name = "beta, benchmark"
        fit = betas.beta([r[1] for r in series], [r[2] for r in series],
                         min(betas.LAGS, len(series) - 1))  # fmt: skip
        value, se = fit.value, fit.se
    else:
        return None
    note = label(name)
    down = _metric_value(source, "beta, market down")
    if name == "beta, market" and down is not None:
        note += f". When it falls: {text('beta, market down', down)}"
    return Tile("Beta", text(name, value, se), note)


HOLD = "Buy and hold"  # the benchmark's name when the strategy names none
CASH = "Cash"  # a cash benchmark's name: three-month bills (#961, #1348)


def benchmark(unit: Any) -> tuple[str, str]:
    """The benchmark's name, and the sentence that says what it is (#1348).

    Args:
        unit: The strategy or portfolio, whose ``benchmark`` is "cash", a ticker or None.

    Returns:
        The name for the tiles' notes, and the sentence under the tiles.
    """
    named = getattr(unit, "benchmark", None)
    if named == "cash":
        return CASH, "Cash is the benchmark: three-month Treasury bills."
    twin = " Reset at each period of the horizon instead, when that returns more (#1903)."
    if named:
        return str(named), f"{named}, bought and held, is the benchmark.{twin}"
    return HOLD, f"{HOLD} is the benchmark: the strategy's tickers, in equal shares, held.{twin}"


def tiles(
    record: Evaluation | None, kept: Recorded | None, against: str = HOLD, cash: bool = False
) -> list[Tile]:
    """The headline numbers: return, volatility, Sharpe, Sortino, drawdown, beta, DSR and the rest.

    Args:
        record: The store's latest evaluation, or None.
        kept: The recorded backtest, or None.
        against: The benchmark's name, for each tile's note (:func:`benchmark`).
        cash: Whether the benchmark is cash, whose returns are the bills (:func:`_paid`).

    Returns:
        The tiles, from the record that counts (:func:`chosen`), or empty when it has none.
        A Sharpe or Sortino ratio that isn't over the bills says so in its note (#1534).
    """
    sides = _sides(record, kept, cash)
    if sides is None:
        return []
    mine, theirs, over = sides
    nan = math.nan
    out = [Tile(SUMMARY[n][0], _shown(n, mine.get(n, nan)),
                f"{against}: {_shown(n, theirs.get(n, nan))}"
                + ("" if over or n not in RATIOS else f" ({RAW})")) for n in TILES]  # fmt: skip
    if (beta := _beta_tile(record, kept)) is not None:
        out.append(beta)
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
    per_year = periods_a_year(len(record.series), record.start, record.end)
    found = [yearly(n, e.value, e.se, per_year if record.series else None)
             for n, e in record.metrics.items()]  # fmt: skip
    extra = backtest.numbers if backtest is not None else ()
    return found + [(name, value) for name, value in extra if name in (SORTINO, CVAR)]


def view(record: Evaluation | None, kept: Recorded | None, backtest: Part | None,
         paper: Part | None, unit: Any = None) -> dict[str, Any]:  # fmt: skip
    """Everything the page shows from a unit's records, for its template.

    Args:
        record: The store's latest evaluation, or None.
        kept: The recorded backtest, or None.
        backtest: The backtest's part, from the evaluation's series, or None.
        paper: The paper record's part, or None.
        unit: The strategy or portfolio, for its benchmark's name, or None for buy and hold.

    Returns:
        ``badge``, ``tiles``, ``benchmark_note`` (what the benchmark is), ``over_bills``
        (whether the tiles' ratios are over the bills, #1534), ``rows`` (the comparison),
        ``verdict_checks``, ``warnings``, ``metrics``, ``backtest_heat`` and ``paper_heat``.
    """
    against, note = benchmark(unit)
    cash = getattr(unit, "benchmark", None) == "cash"
    found = record.checks if record is not None else kept.record["checks"] if kept else []
    verdict, warnings = checks(found)
    sides = _sides(record, kept, cash)
    return {"badge": chosen(record, kept), "tiles": tiles(record, kept, against, cash),
            "benchmark_note": note, "over_bills": sides is not None and sides[2],
            "rows": compare(record, kept), "verdict_checks": verdict, "warnings": warnings,
            "metrics": metrics(record, kept, backtest), "backtest_heat": heat(backtest),
            "paper_heat": heat(paper)}  # fmt: skip
