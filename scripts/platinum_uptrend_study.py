"""The results of the paper on ``platinum-cheap-against-gold-uptrend`` (#3074), from its records.

The study reads two records of the family ``platinum-cheap-against-gold``. Trial 2 is
``backtests/platinum-cheap-against-gold-uptrend.json``, and trial 1 is
``backtests/platinum-cheap-against-gold.json``. Trial 2 adds a twelve-month trend gate to
trial 1's gate on the gold-to-platinum ratio. The
two records have the same days, the same bills and the same platinum returns. The study runs
no harness and changes no parameter, so it adds no trial to the family. It writes
``papers/platinum-cheap-against-gold-uptrend/results.jsonl``, one JSON object a line, each
with a ``kind``:

- ``record``: the numbers that the harness recorded for trial 2. Examples are the verdict,
  the deflated Sharpe ratio, the split at the source's date and the factor loadings.
- ``full``: the rule, trial 1 and platinum held, each net of costs, over the whole record.
- ``period``: the same over each period of ``PERIODS``.
- ``year``: each calendar year's return of the three series, with the share of days in
  platinum of each rule.
- ``leave out``: the rule's Sharpe ratio less platinum's, with platinum's returns given to
  the rule in some years.
- ``signal``: platinum's mean monthly return over bills in the months held and the months
  out, with Welch's t-statistic.
- ``bootstrap``: block-bootstrap intervals on the rule's Sharpe ratio less platinum's, and
  less trial 1's.
- ``timing``: the rule's Sharpe ratio against random months in platinum, in the rule's count.
- ``gate``: platinum's returns on the days that trial 1 held and the rule did not.
- ``gate signal``: platinum's return in trial 1's months that the rule kept and dropped.
- ``gate timing``: random gates of the rule's size inside trial 1's months.
- ``hole``: platinum's one bar at the end of its 2008 hole, and each series' 2008 without it.
- ``drawdown``: the largest fall of each series, from the peak to the trough.
- ``scaled``: trial 1 held at the rule's volatility, with the rest of the book in bills.
- ``paper trade``: the years that a paper trade needs to confirm each Sharpe ratio found.
- ``path``: the growth of 1 at each month end, with each rule's position, for the figures.

Run it after either record changes, then ``scripts/paper_figures.py``:

    uv run python scripts/platinum_uptrend_study.py
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from hyg_ief_checks import bootstrap, leave_out_lines, timing  # noqa: E402
from hyg_ief_study import drawdown_line, record_line  # noqa: E402
from hyg_lending_study import annual_sharpe, load, paper_years, summary  # noqa: E402
from platinum_gold_gap import HOLE  # noqa: E402
from platinum_gold_study import held_flags, month_rows, period_lines, signal_line  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "platinum-cheap-against-gold-uptrend"
PARENT = "platinum-cheap-against-gold"  # trial 1 of the family
RECORD, PARENT_RECORD = (ROOT / "backtests" / f"{name}.json" for name in (UNIT, PARENT))
PAPER = ROOT / "papers" / UNIT
TRIALS = 2  # the trials of the family, as the record's deflated Sharpe ratio counts them
SPLIT = 2019  # the year of publication of Huang and Kilic (2019), where the harness splits
EPISODES = (2008, 2025, 2026)  # the years of platinum's largest swings, as in trial 1's paper
WITHOUT = "without 2008, 2025 and 2026"  # the name of the record without the episodes
# The years that the leave-out test gives platinum's returns, by name.
LEAVE_OUT = {"none": (), "2008": (2008,), "2025 and 2026": (2025, 2026),
             "2008, 2025 and 2026": EPISODES, "2015": (2015,), "2020": (2020,),
             "2008, 2015, 2025 and 2026": (2008, 2015, 2025, 2026)}  # fmt: skip


def year_lines(series: dict[str, np.ndarray], flags: dict[str, np.ndarray],
               days: list[date]) -> list[dict]:  # fmt: skip
    """Each calendar year's return of each series, and each rule's share of days in platinum.

    Args:
        series: The daily returns, by name.
        flags: One flag a day for each rule, by name: 1 on the days in platinum.
        days: The days.

    Returns:
        One ``year`` line a year.
    """
    years = np.array([d.year for d in days])
    return [{"kind": "year", "year": year, "days": int((years == year).sum())}
            | {f"{k} held": float(v[years == year].mean()) for k, v in flags.items()}
            | {k: float(np.prod(1 + v[years == year]) - 1) for k, v in series.items()}
            for year in sorted(set(years.tolist()))]  # fmt: skip


def gate_lines(series: dict[str, np.ndarray], flags: dict[str, np.ndarray], bills: np.ndarray,
               days: list[date]) -> list[dict]:  # fmt: skip
    """What the trend gate did: the days and months that trial 1 held and the rule did not.

    Args:
        series: The daily returns, by name, with ``platinum``.
        flags: One flag a day for ``rule`` and ``trial 1``.
        bills: The daily bill returns.
        days: The days.

    Returns:
        A ``gate`` line on the days, a ``gate signal`` line on trial 1's months, and a
        ``gate timing`` line. The last holds platinum in as many of trial 1's months as the
        rule did, chosen at random, and bills in the rest of them.
    """
    rule, parent = flags["rule"].astype(bool), flags["trial 1"].astype(bool)
    platinum = series["platinum"]
    cut = parent & ~rule
    over = platinum[cut] - bills[cut]
    lines = [{"kind": "gate", "days": int(cut.sum()), "rule only": int((rule & ~parent).sum()),
              "both": int((rule & parent).sum()), "trial 1 days": int(parent.sum()),
              "platinum": float(np.prod(1 + platinum[cut]) - 1),
              "bills": float(np.prod(1 + bills[cut]) - 1),
              "sharpe": annual_sharpe(list(over)),
              "kept sharpe": annual_sharpe(list((platinum - bills)[rule & parent]))}]  # fmt: skip
    with_bills = series | {"bills": bills}
    # Both lists have one row a month, in the same order; each row holds its rule's position.
    pairs = zip(month_rows(days, flags["rule"], with_bills),
                month_rows(days, flags["trial 1"], with_bills), strict=True)  # fmt: skip
    kept = [own for own, other in pairs if other["held"]]
    lines.append(signal_line(kept, "trial 1's months") | {"kind": "gate signal"})
    names = np.array([d.strftime("%Y-%m") for d in days])
    inside = np.isin(names, [m["month"] for m in kept])
    line = timing(list(names[inside]), flags["rule"][inside], platinum[inside], bills[inside],
                  bills[inside], "trial 1's months")  # fmt: skip
    line["held months"] = line.pop("hyg months")  # the helper names its asset HYG
    return lines + [line | {"kind": "gate timing"}]


def test_lines(series: dict[str, np.ndarray], held: np.ndarray, bills: np.ndarray,
               days: list[date]) -> list[dict]:  # fmt: skip
    """The leave-out test, the signal, the bootstraps and the random-timing null.

    Each test runs on the whole record, and without the years of ``EPISODES``.

    Args:
        series: The daily returns, by name: ``rule``, ``trial 1`` and ``platinum``.
        held: The rule's flag a day.
        bills: The daily bill returns.
        days: The days.

    Returns:
        The lines, in the order of ``results.jsonl``.
    """
    rule, platinum, parent = series["rule"], series["platinum"], series["trial 1"]
    years = np.array([d.year for d in days])
    lines = leave_out_lines(rule, platinum, bills, years, LEAVE_OUT)
    months = month_rows(days, held, series | {"bills": bills})
    lines += [
        signal_line(months, "all"),
        signal_line([m for m in months if int(m["month"][:4]) not in EPISODES], WITHOUT),
    ]
    rest, later = ~np.isin(years, EPISODES), years > SPLIT
    for of, other in (("platinum", platinum), ("trial 1", parent)):
        for name, part in (("all", rest | ~rest), (WITHOUT, rest), ("2020-2026", later),
                           ("2004-2019", ~later)):  # fmt: skip
            line = bootstrap((rule - bills)[part], (other - bills)[part], name)
            lines.append(line | {"against": of})
    names = np.array([d.strftime("%Y-%m") for d in days])
    for name, part in (("all", rest | ~rest), (WITHOUT, rest)):
        line = timing(list(names[part]), held[part], platinum[part], bills[part], bills[part], name)
        line["held months"] = line.pop("hyg months")  # the helper names its asset HYG
        lines.append(line)
    return lines


def hole_line(series: dict[str, np.ndarray], flags: dict[str, np.ndarray],
              days: list[date]) -> dict:  # fmt: skip
    """Platinum's bar at the end of its 2008 hole (``platinum_gold_gap.HOLE``), and 2008 without it.

    Args:
        series: The daily returns, by name.
        flags: One flag a day for each rule, by name.
        days: The days.

    Returns:
        The ``hole`` line: the bar's day and return, each rule's position on it, and each
        series' 2008 as recorded and with that day's return set to zero.
    """
    k = days.index(HOLE[1])
    in_2008 = np.array([d.year == 2008 for d in days])
    without = {name: np.where(np.arange(len(days)) == k, 0.0, v) for name, v in series.items()}
    return ({"kind": "hole", "first": HOLE[0].isoformat(), "last": HOLE[1].isoformat(),
             "bar": float(series["platinum"][k])}
            | {f"{name} held": int(v[k]) for name, v in flags.items()}
            | {"2008": {n: float(np.prod(1 + v[in_2008]) - 1) for n, v in series.items()},
               "2008 without the bar": {n: float(np.prod(1 + v[in_2008]) - 1)
                                        for n, v in without.items()}})  # fmt: skip


def risk_lines(series: dict[str, np.ndarray], bills: np.ndarray, days: list[date]) -> list[dict]:
    """The largest falls, and the paper trade's length at each Sharpe ratio found.

    Args:
        series: The daily returns, by name.
        bills: The daily bill returns.
        days: The days.

    Returns:
        The ``drawdown`` and ``paper trade`` lines.
    """
    lines = [drawdown_line(k, v, days) for k, v in series.items()]
    # Trial 1 at the rule's volatility: a share of the book in trial 1, the rest in bills.
    weight = float(np.std(series["rule"], ddof=1) / np.std(series["trial 1"], ddof=1))
    scaled = bills + weight * (series["trial 1"] - bills)
    lines.append({"kind": "scaled", "weight": weight} | summary(scaled, bills, days))
    years = np.array([d.year for d in days])
    parts = {"all": np.ones(len(days), dtype=bool), "2020-2026": years > SPLIT,
             WITHOUT: ~np.isin(years, EPISODES)}  # fmt: skip
    gaps = {"rule over bills": series["rule"] - bills,
            "rule less platinum": series["rule"] - series["platinum"],
            "rule less trial 1": series["rule"] - series["trial 1"]}  # fmt: skip
    for of, gap in gaps.items():
        for name, part in parts.items():
            sharpe = annual_sharpe(list(gap[part]))
            lines.append({"kind": "paper trade", "period": name, "of": of, "sharpe": sharpe,
                          "years": paper_years(sharpe) if sharpe > 0 else None})  # fmt: skip
    return lines


def paths(series: dict[str, np.ndarray], flags: dict[str, np.ndarray],
          days: list[date]) -> list[dict]:  # fmt: skip
    """The growth of 1 in each series at each month end, with each rule's position at that end.

    Args:
        series: The daily returns, by name.
        flags: One flag a day for each rule, by name.
        days: The days.

    Returns:
        One line a month, in time order.
    """
    growth = {k: np.cumprod(1 + v) for k, v in series.items()}
    return [{"kind": "path", "month": day.strftime("%Y-%m")}
            | {f"{k} held": int(v[i]) for k, v in flags.items()}
            | {k: float(g[i]) for k, g in growth.items()}
            for i, day in enumerate(days)
            if i == len(days) - 1 or days[i + 1].month != day.month]  # fmt: skip


def results(record: dict, parent: dict) -> list[dict]:
    """The paper's results, in the order of ``results.jsonl``.

    Args:
        record: The rule's recorded backtest (trial 2).
        parent: Trial 1's recorded backtest, on the same days.

    Returns:
        The lines, from ``record`` to ``paper trade``, then the ``path`` lines.

    Raises:
        ValueError: The two records differ in their days, bills or platinum returns.
    """
    if record["bills"] != parent["bills"]:
        raise ValueError("the two records differ in their bills")
    if [r[::2] for r in record["series"]] != [r[::2] for r in parent["series"]]:
        raise ValueError("the two records differ in their days or platinum's returns")
    days = [date.fromisoformat(row[0][:10]) for row in record["series"]]
    flags = {"rule": held_flags(record["trades"], len(days)),
             "trial 1": held_flags(parent["trades"], len(days))}  # fmt: skip
    bills = np.array(record["bills"])
    series = {"rule": np.array([row[1] for row in record["series"]]),
              "trial 1": np.array([row[1] for row in parent["series"]]),
              "platinum": np.array([row[2] for row in record["series"]])}  # fmt: skip
    lines = [record_line(record, days) | {"trials": TRIALS}]
    lines += period_lines(series, bills, days) + year_lines(series, flags, days)
    lines += test_lines(series, flags["rule"], bills, days)
    lines += gate_lines(series, flags, bills, days) + [hole_line(series, flags, days)]
    lines += risk_lines(series, bills, days)
    return lines + paths(series, flags, days)


def main() -> None:  # pragma: no cover (reads the records)
    """Write the paper's results."""
    lines = results(load(RECORD), load(PARENT_RECORD))
    PAPER.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(line, sort_keys=False) + "\n" for line in lines)
    (PAPER / "results.jsonl").write_text(text)
    for line in lines:
        if line["kind"] != "path":
            print(json.dumps({k: v for k, v in line.items() if k != "bins"}))
    print(f"{len(lines)} lines")


if __name__ == "__main__":
    main()
