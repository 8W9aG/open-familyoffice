"""A backtest split at its source's date, and the warning on the side after it (#1342).

:func:`split` cuts a backtest's series at the source's date (``source_dates.Source.split``).
That date is the sample end, or the publication when the source gives no sample end. The
split gives the numbers of each side. :func:`check` turns the side after the date into a
warning that doesn't change the verdict. :func:`table` gives both sides for
``scripts/backtest.py`` and the strategy's page. McLean and Pontiff find that a published
predictor earns 26% less after its sample ends. It earns 58% less after publication
(``docs/literature/post-publication-decay.md``).
"""

from __future__ import annotations

import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from datetime import date, datetime
from typing import Any

from open_familyoffice.evaluation.evaluation import WARNING, Check
from open_familyoffice.evaluation.one_over_n import YEAR
from open_familyoffice.evaluation.source_dates import Source
from open_familyoffice.evaluation.stats.metrics import annual

# The fewest periods after the date that the check judges: 3 years of a monthly strategy. The
# standard error of a Sharpe ratio a period is about 1/√T, so 0.17 at 36 periods.
MIN_PERIODS = 36
NAME = "after the source"  # the check's name
SELECTION = "member selection"  # the name of member_selection's check (#4253)
PAPER = slice(2, 5)  # the places in the checks of those that "paper trade" needs over "candidate"
SECTION = "out of sample"  # the record's key for the split (backtests.Recorded)
# Each number of a side: its label and its format, for the table.
ROWS = {"periods": ("Periods", "{:,}"), "sharpe": ("Sharpe ratio, net", "{:+.2f}"),
        "benchmark sharpe": ("The benchmark's Sharpe ratio", "{:+.2f}"),
        "mean excess": ("Mean excess over the benchmark, a period", "{:+.3%}")}  # fmt: skip
SIDES = ("before", "after")  # the two sides of a split, in the table's order


def _sharpe(values: Sequence[float], per_year: float) -> float | None:
    """The annualised Sharpe ratio of ``values``, or None.

    Args:
        values: The returns, in time order.
        per_year: Their periods a year. The ratio a period is multiplied by Lo's η(q) at the
            returns' lag-1 autocorrelation (``metrics.annual``, #2745).

    Returns:
        The ratio, or None with under 2 returns or returns that don't vary.

    Examples:
        >>> round(_sharpe([0.01, 0.03], 4.0), 6)
        4.0
        >>> _sharpe([0.01], 4.0) is None
        True
    """
    sd = statistics.pstdev(values) if len(values) > 1 else 0.0
    return statistics.fmean(values) / sd * annual(values, per_year) if sd else None


def _side(rows: Sequence[Sequence[Any]], per_year: float) -> dict[str, Any]:
    """One side of the split: its periods, both Sharpe ratios and the mean excess.

    Args:
        rows: The side's (time, net return, benchmark return) rows.
        per_year: The periods a year, which annualise a Sharpe ratio a period.

    Returns:
        ``periods``, ``sharpe``, ``benchmark sharpe`` and ``mean excess`` (a period). A value
        that the side can't give is None: a ratio with under 2 periods or returns that don't
        vary, and the mean excess with no period.

    Examples:
        >>> _side([], 1.0)
        {'periods': 0, 'sharpe': None, 'benchmark sharpe': None, 'mean excess': None}
    """
    mine, theirs = [float(r[1]) for r in rows], [float(r[2]) for r in rows]
    gaps = [float(r[1]) - float(r[2]) for r in rows]
    return {"periods": len(rows), "sharpe": _sharpe(mine, per_year),
            "benchmark sharpe": _sharpe(theirs, per_year),
            "mean excess": statistics.fmean(gaps) if gaps else None}  # fmt: skip


def first_after(day: date, times: Sequence[str]) -> int:
    """The index of the first period that ends on a day after ``day``.

    Args:
        day: The date, such as a source's split date.
        times: The periods' end times, as ISO 8601 times, in time order.

    Returns:
        The index, or ``len(times)`` when no period ends after the day.

    Examples:
        >>> first_after(date(2015, 12, 31), ["2015-06-30", "2015-12-31", "2016-06-30"])
        2
        >>> first_after(date(2016, 12, 31), ["2015-06-30"])
        1
    """
    later = (k for k, t in enumerate(times) if datetime.fromisoformat(str(t)).date() > day)
    return next(later, len(times))


def split(source: Source, series: Sequence[Sequence[Any]]) -> dict[str, Any]:
    """A backtest's numbers before and after its source's date.

    A period is after the date when it ends on a later day. The Sharpe ratios are annualised
    by the whole run's periods a year, as ``labels.summary`` annualises the summary's.

    Args:
        source: The strategy's source.
        series: The evaluation's rows: each period's end time, net return and benchmark
            return, in time order, at least one.

    Returns:
        ``cite``, the ``split`` date (ISO 8601), ``at`` (``source_dates.SAMPLE_END`` or
        ``source_dates.PUBLICATION``), the ``minimum`` periods (:data:`MIN_PERIODS`), the
        ``before`` and ``after`` sides (:func:`_side`), and ``too short``: True when the side
        after the date has fewer than the minimum periods.

    Examples:
        >>> from datetime import date
        >>> rows = [("2015-06-30", 0.02, 0.01), ("2016-06-30", 0.0, 0.01)]
        >>> s = split(Source("A (2015)", published=date(2015, 12, 31)), rows)
        >>> s["split"], s["at"], s["after"]["periods"], s["too short"]
        ('2015-12-31', 'publication', 1, True)
    """
    day, at = source.split
    first, last = (datetime.fromisoformat(str(series[i][0])) for i in (0, -1))
    years = (last - first).days / YEAR
    per_year = len(series) / years if years > 0 else 1.0
    cut = first_after(day, [r[0] for r in series])
    before, after = list(series[:cut]), list(series[cut:])
    return {"cite": source.cite, "split": day.isoformat(), "at": at, "minimum": MIN_PERIODS,
            "before": _side(before, per_year), "after": _side(after, per_year),
            "too short": len(after) < MIN_PERIODS}  # fmt: skip


def check(found: Mapping[str, Any]) -> Check:
    """The warning that reads the side after the source's date.

    It passes when the strategy's mean excess over its benchmark after the date is above 0.
    The verdict's excess check reads the same sign. With fewer than :data:`MIN_PERIODS`
    periods after the date, it passes with "too short to judge". It never changes the verdict.

    Args:
        found: The split (:func:`split`).

    Returns:
        The check.

    Examples:
        >>> from datetime import date
        >>> rows = [("2015-06-30", 0.02, 0.01), ("2016-06-30", 0.0, 0.01)]
        >>> check(split(Source("A (2015)", published=date(2015, 12, 31)), rows)).reason[-39:]
        'too short to judge, under the 36 needed'
    """
    after, day = found["after"], f"the {found['at']} of {found['cite']}, {found['split']}"
    head = f"{WARNING} (#1342): {after['periods']} periods after {day}"
    if found["too short"]:
        return Check(NAME, True, f"{head}, too short to judge, under the {found['minimum']} needed")
    mine, theirs = (_text(after[k]) for k in ("sharpe", "benchmark sharpe"))
    excess = after["mean excess"]
    return Check(NAME, excess > 0, f"{head}: Sharpe ratio {mine} against the benchmark's "
                 f"{theirs}, mean excess {excess:+.3%} a period")  # fmt: skip


def _text(value: float | None) -> str:
    """A Sharpe ratio as the check's reason writes it.

    Args:
        value: The ratio, or None.

    Returns:
        Such as "+0.47", or "—" for None.

    Examples:
        >>> _text(0.471), _text(None)
        ('+0.47', '—')
    """
    return "—" if value is None else f"{value:+.2f}"


def table(found: Mapping[str, Any]) -> list[tuple[str, str, str]]:
    """The two sides of a split as rows: each number's label, before the date and after it.

    Args:
        found: The split (:func:`split`), as a record keeps it.

    Returns:
        One row for each of :data:`ROWS`. A value that a side lacks is "—".

    Examples:
        >>> from datetime import date
        >>> rows = [("2015-06-30", 0.02, 0.01), ("2016-06-30", 0.0, 0.01)]
        >>> table(split(Source("A (2015)", published=date(2015, 12, 31)), rows))[0]
        ('Periods', '1', '1')
    """
    out = []
    for name, (shown, form) in ROWS.items():
        values = [found[side][name] for side in SIDES]
        before, after = ("—" if v is None else form.format(v) for v in values)
        out.append((shown, before, after))
    return out


def heading(found: Mapping[str, Any]) -> str:
    """What the split's table is of, in one line.

    Args:
        found: The split (:func:`split`).

    Returns:
        Such as "Split at the publication of A (2015), 2015-12-31". When the side after the
        date is too short, a second clause says so.

    Examples:
        >>> heading({"at": "publication", "cite": "A (2015)", "split": "2015-12-31",
        ...          "too short": False, "minimum": 36})
        'Split at the publication of A (2015), 2015-12-31'
    """
    head = f"Split at the {found['at']} of {found['cite']}, {found['split']}"
    if found["too short"]:
        return f"{head}: too short to judge after it, under {found['minimum']} periods"
    return head


def member_selection(case: Any, evaluator: Callable[[Any], Any]) -> Check:
    """Whether a portfolio's post-choice returns pass the paper-trade checks (#4253).

    Args:
        case: The portfolio's ``verdict.Case``, with ``chosen_on`` set.
        evaluator: The verdict function (``verdict.judge``).

    Returns:
        The ``member selection`` check. It passes only when at least 2 periods end after
        ``case.chosen_on`` and those periods earn ``"paper trade"`` on their own.
    """
    day = case.chosen_on
    first = first_after(day, case.times)
    after = len(case.times) - first
    if after < 2:
        return Check(
            SELECTION,
            False,
            f"only {after} period(s) end after the choice on {day}, so it can't be paper traded "
            "on the results that chose its members (#4253)",
        )
    post = replace(
        case,
        rows=[row[first:] for row in case.rows],
        benchmark=case.benchmark[first:],
        bills=case.bills[first:] if case.bills else (),
        times=case.times[first:],
        sharpe_gap=None,
        gap_test=None,
        exposure=None,
        bets=None,
        pbo_blocks=None,
        chosen_on=None,
        block=min(case.block, after),
        lags=min(case.lags, after - 1),
    )
    verdict = evaluator(post).verdict
    passed = verdict == "paper trade"
    if passed:
        reason = (f"its {after:,} periods after the choice on {day} pass the paper-trade checks "
                  "on their own (#4253)")  # fmt: skip
    else:
        reason = (f"its {after:,} periods after the choice on {day} are \"{verdict}\", not "
                  "\"paper trade\", so it can't be paper traded on the results that chose its "
                  "members (#4253)")  # fmt: skip
    return Check(SELECTION, passed, reason)


def only_choice_fails(verdict: str, checks: Sequence[tuple[str, bool]]) -> bool:
    """Whether the choice of its members alone keeps a portfolio from "paper trade" (#4834).

    Args:
        verdict: The portfolio's verdict.
        checks: Each of its record's checks, in ``verdict.judge``'s order: its name and whether it
            passed.

    Returns:
        True for a "candidate" that passed each check in :data:`PAPER` and failed
        ``member selection``. ``verdict.judge`` would give it "paper trade" with no
        ``chosen_by_results`` date.

    Examples:
        >>> passed = [("a", True), ("b", True), ("c", True), ("d", True), ("e", True)]
        >>> only_choice_fails("candidate", [*passed, ("member selection", False)])
        True
        >>> only_choice_fails("candidate", passed)
        False
    """
    return (verdict == "candidate" and all(passed for _, passed in checks[PAPER])
            and (SELECTION, False) in checks)  # fmt: skip
