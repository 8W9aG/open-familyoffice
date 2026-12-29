"""The measures of the paper on ``iyr-ief-lending-standards`` (#4891).

``scripts/iyr_lending_study.py`` runs the evaluator and gives these functions its daily
returns. Each function reads plain series, so ``tests/test_iyr_lending.py`` can check it on
small ones. A squeeze is a quarter in which the rule holds ``IEF``, and in every other
quarter it holds ``IYR``.
"""

from __future__ import annotations

import math
import random
import statistics
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402
import lending_experiments as le  # noqa: E402
import lending_model as lm  # noqa: E402

from open_familyoffice.bootstrap_blocks.gap_test import against  # noqa: E402
from open_familyoffice.evaluation.stats import metrics  # noqa: E402

SURVEY = "DRTSCILM"  # the survey's series, which the search's other strategies read too
CRISIS = ("2007-07-01", "2009-12-31")  # the financial crisis, as the write-up leaves it out
COVID = ("2020-01-01", "2020-03-31")  # the quarter whose exit no bank could have foreseen
# The spans that the paper reports: a label, the days kept, and the windows left out.
ALL = ("2002-01-01", "2026-12-31")
LATER = ("2010-01-01", "2026-12-31")
SPANS: tuple[tuple[str, tuple[str, str], tuple[tuple[str, str], ...]], ...] = (
    ("all", ALL, ()),
    ("without 2020Q1", ALL, (COVID,)),
    ("without the crisis", ALL, (CRISIS,)),
    ("without both", ALL, (CRISIS, COVID)),
    ("from 2010", LATER, ()),
    ("from 2010 without 2020Q1", LATER, (COVID,)),
)
NAMES = ("rule", "equal", "iyr", "ief", "mix", "bills refuge", "late")  # the runs each span reports
AGAINST = ("equal", "iyr", "mix")  # the runs that the monthly gap test sets the rule against
COUNTS = (1, 2, 5, 9, 13, 25, 50, 100)  # the counts of trials for the deflated Sharpe ratio

Rows = Sequence[Mapping[str, Any]]


def kept(times: Sequence[str], span: tuple[str, str],
         left_out: Sequence[tuple[str, str]]) -> np.ndarray:  # fmt: skip
    """The days inside a span and outside each window left out of it.

    Args:
        times: The end of each period, as ISO 8601 times.
        span: The first and the last day of the span.
        left_out: The first and the last day of each window to leave out.

    Returns:
        One flag for each period.
    """
    days = np.array([t[:10] for t in times])
    keep = (days >= span[0]) & (days <= span[1])
    for first, last in left_out:
        keep &= ~((days >= first) & (days <= last))
    return keep


def span_line(times: Sequence[str], runs: Mapping[str, Sequence[float]],
              bills: Sequence[float], ann: float,
              part_of: tuple[str, tuple[str, str], tuple[tuple[str, str], ...]],
              ) -> dict[str, Any]:  # fmt: skip
    """Each run's Sharpe ratio over bills in one span, and the monthly gap tests.

    Args:
        times: The end of each period.
        runs: The runs' daily returns, by name.
        bills: The daily bill returns.
        ann: The periods in a year.
        part_of: The span, one of :data:`SPANS`.

    Returns:
        The line. ``gaps`` gives the rule's monthly Sharpe ratio less each other
        run's, with the harness's one-sided p-value, before tax.
    """
    label, span, left_out = part_of
    keep = np.flatnonzero(kept(times, span, left_out))
    when, cash = [times[i] for i in keep], [bills[i] for i in keep]
    part = {k: [v[i] for i in keep] for k, v in runs.items()}
    gaps = {}
    for other in AGAINST:
        got = against(when, part["rule"], part[other], cash, 0)
        gaps[other] = {"gap": got.gap, "p_value": got.p_value, "months": got.months,
                       "block": got.block}  # fmt: skip
    return {"experiment": "span", "span": label, "days": len(keep),
            "sharpe": {k: lm.excess_sharpe(v, cash, ann) for k, v in part.items()},
            "gaps": gaps}  # fmt: skip


def quarter_rows(times: Sequence[str], iyr: Sequence[float], ief: Sequence[float],
                 bills: Sequence[float], segs: Sequence[lm.Segment],
                 squeezed: Sequence[bool]) -> list[dict[str, Any]]:  # fmt: skip
    """One row for each quarter: its state, and each fund's compound return over bills.

    Args:
        times: The end of each period.
        iyr: The daily returns of ``IYR`` held.
        ief: The daily returns of ``IEF`` held.
        bills: The daily bill returns.
        segs: The quarters.
        squeezed: Whether the rule holds ``IEF`` in each quarter.

    Returns:
        The rows. ``episode`` marks a quarter that starts in one of the two episodes.
    """
    out = []
    for (start, stop), squeeze in zip(segs, squeezed, strict=True):
        shares, bonds, cash = (math.prod(1 + r for r in x[start:stop]) - 1
                               for x in (iyr, ief, bills))  # fmt: skip
        day = times[start][:10]
        out.append({"start": day, "squeeze": squeeze, "iyr": shares - cash, "ief": bonds - cash,
                    "episode": any(a <= day <= b for a, b in (CRISIS, COVID)),
                    "log gap": math.log((1 + bonds) / (1 + shares))})  # fmt: skip
    return out


def surveyed(rows: Rows, values: Mapping[str, float]) -> list[dict[str, Any]]:
    """The quarters' rows with the two surveys that each decision reads.

    A decision at the start of a quarter reads the survey dated the quarter before it. The
    Fed publishes a survey four to six weeks after its date.

    Args:
        rows: The quarters (:func:`quarter_rows`).
        values: Each survey's first published value, by its date, ``YYYY-MM-DD``.

    Returns:
        The rows, each with ``survey`` and ``survey before``.

    Raises:
        ValueError: The surveys give another state than the rule's in a quarter.
    """
    dates = sorted(values)
    out = []
    for r in rows:
        month = int(r["start"][5:7])
        quarter = f"{r['start'][:4]}-{month - (month - 1) % 3:02d}-01"
        i = dates.index(quarter) if quarter in values else len(dates)
        now, before = values[dates[i - 1]], values[dates[i - 2]]
        if (now > 0 and now >= before) is not r["squeeze"]:
            raise ValueError(f"the surveys {before} and {now} don't give the state of {quarter}")
        out.append({**r, "survey": now, "survey before": before})
    return out


def mean_error(xs: Sequence[float]) -> dict[str, float]:
    """The mean of a sample, its standard error and its count.

    Args:
        xs: The sample, of two values or more.
    """
    return {"mean": statistics.fmean(xs), "se": statistics.stdev(xs) / math.sqrt(len(xs)),
            "quarters": len(xs)}  # fmt: skip


def state_line(rows: Rows, label: str) -> dict[str, Any]:
    """Each fund's mean return over bills in the quarters of each state.

    Args:
        rows: The quarters (:func:`quarter_rows`).
        label: The name of the sample.

    Returns:
        The line. For each state it gives both funds and ``IEF`` less ``IYR``. ``iyr fall``
        is the mean of ``IYR`` outside a squeeze less its mean in one, with Welch's t.
    """
    out: dict[str, Any] = {"experiment": "states", "sample": label}
    for name, squeeze in (("calm", False), ("squeeze", True)):
        part = [r for r in rows if r["squeeze"] is squeeze]
        out[name] = {k: mean_error([r[k] for r in part]) for k in ("iyr", "ief")}
        out[name]["ief less iyr"] = mean_error([r["ief"] - r["iyr"] for r in part])
    calm, tight = out["calm"]["iyr"], out["squeeze"]["iyr"]
    error = math.hypot(calm["se"], tight["se"])
    gap = calm["mean"] - tight["mean"]
    out["iyr fall"] = {"mean": gap, "se": error, "t": gap / error}
    return out


def spell_lines(rows: Rows) -> list[dict[str, Any]]:
    """Each run of quarters in ``IEF``, with what the refuge gained over ``IYR``.

    Args:
        rows: The quarters, in time order.

    Returns:
        One line a spell. ``log gap`` sums the log growth of ``IEF`` over that of ``IYR``,
        before costs, so the spells' gaps add up to the rule's whole gain over ``IYR``.
    """
    out: list[dict[str, Any]] = []
    before = False
    for r in rows:
        if r["squeeze"]:
            if not before:
                out.append({"experiment": "spell", "start": r["start"], "quarters": 0,
                            "log gap": 0.0})  # fmt: skip
            out[-1]["quarters"] += 1
            out[-1]["log gap"] += r["log gap"]
        before = r["squeeze"]
    return out


def switch_sharpes(iyr: np.ndarray, ief: np.ndarray, segs: Sequence[lm.Segment],
                   states: np.ndarray, ann: float) -> np.ndarray:  # fmt: skip
    """The Sharpe ratio of many timings of a switch between two funds, before costs.

    It sums each quarter's excess returns and their squares once, so the time does not grow
    with the days in each timing.

    Args:
        iyr: The daily returns of ``IYR`` over bills.
        ief: The daily returns of ``IEF`` over bills.
        segs: The quarters.
        states: One timing in each row: whether each quarter holds ``IEF``.
        ann: The periods in a year.

    Returns:
        One yearly ratio for each row.
    """

    def sums(x: np.ndarray) -> np.ndarray:
        """Each quarter's sum.

        Args:
            x: The daily values.
        """
        return np.array([x[a:b].sum() for a, b in segs])

    days = sum(b - a for a, b in segs)
    tight = states.astype(float)
    first = tight @ sums(ief) + (1 - tight) @ sums(iyr)
    second = tight @ sums(ief**2) + (1 - tight) @ sums(iyr**2)
    mean = first / days
    spread = np.sqrt((second / days - mean**2) * days / (days - 1))
    return mean / spread * math.sqrt(ann)


def null_lines(iyr: np.ndarray, ief: np.ndarray, segs: Sequence[lm.Segment],
               squeezed: Sequence[bool], ann: float,
               label: str) -> list[dict[str, Any]]:  # fmt: skip
    """The rule's Sharpe ratio before costs among shifted and random timings.

    Args:
        iyr: The daily returns of ``IYR`` over bills.
        ief: The daily returns of ``IEF`` over bills.
        segs: The quarters.
        squeezed: Whether the rule holds ``IEF`` in each quarter.
        ann: The periods in a year.
        label: The name of the sample that the quarters make.

    Returns:
        One line for the circular shifts and one for the random orders.
    """
    own = np.array([squeezed], dtype=bool)
    rule = float(switch_sharpes(iyr, ief, segs, own, ann)[0])
    shifts = np.array([np.roll(own[0], k) for k in range(1, len(squeezed))])
    rng, order = random.Random(le.SEED), list(squeezed)
    orders = []
    for _ in range(le.REPS):
        rng.shuffle(order)
        orders.append(list(order))
    out = []
    for name, states in (("shift", shifts), ("permutation", np.array(orders))):
        values = switch_sharpes(iyr, ief, segs, states, ann).tolist()
        line = {"experiment": "null", "null": name, "sample": label, "rule": rule, "seed": le.SEED,
                **lm.null_summary(rule, values)}  # fmt: skip
        out.append(line | ({"values": [round(v, 4) for v in values]} if name == "shift" else {}))
    return out


def reads_survey(spec: str) -> bool:
    """Whether a strategy's spec names the survey as one of its datasets.

    Args:
        spec: The text of its YAML file.
    """
    return f"symbol: {SURVEY}}}" in spec


def search_lines(records: Mapping[str, Mapping[str, Any]], excess: Sequence[float],
                 p_value: float) -> list[dict[str, Any]]:  # fmt: skip
    """The strategies that read the survey, and the deflated ratio at each count of trials.

    Args:
        records: The recorded backtest of each strategy that reads the survey.
        excess: The rule's daily returns over bills.
        p_value: The one-sided p-value of the harness's check against the benchmark.

    Returns:
        One ``searched`` line a strategy, then one ``count`` line for each count. ``dsr``
        takes the variance of all the strategies' daily ratios over bills, and ``dsr, funds``
        that of the strategies that hold funds or coins, without the two on event markets.
        ``p, bonferroni`` multiplies the p-value by the count, up to 1.
    """
    out, ratios = [], []
    for name, record in sorted(records.items()):
        over = [row[1] - b for row, b in zip(record["series"], record["bills"], strict=True)]
        ratio = metrics.sharpe(over).value
        ratios.append(ratio)
        hold = record["buy and hold"].get("sharpe")
        out.append({"experiment": "searched", "strategy": name, "verdict": record["verdict"],
                    "start": record["start"][:10], "sharpe": record["strategy, net"]["sharpe"],
                    # A strategy on event markets has no fund to hold, and JSON has no NaN.
                    "benchmark sharpe": hold if hold is not None and hold == hold else None,
                    "daily ratio": ratio})  # fmt: skip
    # A strategy on event markets holds almost nothing, so its ratio is of another kind.
    funds = [x["daily ratio"] for x in out if x["benchmark sharpe"] is not None]
    wide, narrow = statistics.variance(ratios), statistics.variance(funds)
    for n in COUNTS:
        one = metrics.psr(excess) if n == 1 else None
        out.append({"experiment": "count", "trials": n, "variance": wide, "fund variance": narrow,
                    "dsr": one or metrics.dsr(excess, n, wide),
                    "dsr, funds": one or metrics.dsr(excess, n, narrow),
                    "p, bonferroni": min(1.0, p_value * n)})  # fmt: skip
    return out


def year_lines(times: Sequence[str], runs: Mapping[str, Sequence[float]]) -> list[dict[str, Any]]:
    """Each calendar year's compound return of the rule, its benchmark and each fund.

    Args:
        times: The end of each period.
        runs: The runs' daily returns, by name.
    """
    years = sorted({t[:4] for t in times})
    return [{"experiment": "year", "year": int(y)}
            | {k: cm.window_return(times, runs[k], f"{y}-01-01", f"{y}-12-31")["total"]
               for k in ("rule", "equal", "iyr", "ief")} for y in years]  # fmt: skip


def paper_trade_lines(runs: Mapping[str, Sequence[float]], bills: Sequence[float],
                      ann: float) -> list[dict[str, Any]]:  # fmt: skip
    """The years of paper trade that each yearly ratio found would need.

    Args:
        runs: The runs' daily returns, by name.
        bills: The daily bill returns.
        ann: The periods in a year.

    Returns:
        One line for the rule over bills, one for half of that ratio, and one for the rule
        less each run of :data:`AGAINST`. A ratio of 0 or less has no length.
    """
    over = lm.excess_sharpe(runs["rule"], bills, ann)
    ratios = {"over bills": over, "half of it": over / 2}
    for other in AGAINST:
        ratios[f"less {other}"] = lm.excess_sharpe(runs["rule"], runs[other], ann)
    return [{"experiment": "paper trade", "of": k, "ratio": v,
             "years": cm.paper_trade_years(v) if v > 0 else None}
            for k, v in ratios.items()]  # fmt: skip
