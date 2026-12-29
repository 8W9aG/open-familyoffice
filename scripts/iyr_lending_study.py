"""Run the experiments of the paper on the strategy ``iyr-ief-lending-standards`` (#4891).

The rule holds ``IEF`` while banks squeeze credit, and ``IYR`` otherwise. Each run uses the
harness's own market, policy and simulation, on the bars that ``scripts/backtest.py`` pulled
into the local store. The net run must match ``backtests/iyr-ief-lending-standards.json`` on
each day. The runs that no verdict reads are diagnostics, not trials: the late rule, the rule
with bills as its refuge, and the funds in the rule's mean mix. The results go to
``papers/iyr-ief-lending-standards/results.jsonl``:

    uv run python scripts/backtest.py iyr-ief-lending-standards
    uv run python scripts/iyr_lending_study.py
"""

from __future__ import annotations

import json
import math
import random
import statistics
import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402
import lending_experiments as le  # noqa: E402
import lending_model as lm  # noqa: E402
from cryptovol_experiments import scaled  # noqa: E402

from open_familyoffice.bootstrap_blocks.gap_test import against  # noqa: E402
from open_familyoffice.evaluation.benchmarks import buy_and_hold  # noqa: E402
from open_familyoffice.evaluation.harness import Run  # noqa: E402
from open_familyoffice.evaluation.stats import metrics  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "iyr-ief-lending-standards"
BACKTESTS = ROOT / "backtests"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
SURVEY = "DRTSCILM"  # the survey's series, which the search's other strategies read too
CRISIS = ("2007-07-01", "2009-12-31")  # the financial crisis, as the write-up leaves it out
COVID = ("2020-01-01", "2020-03-31")  # the quarter whose exit no bank could have foreseen
# The spans that the paper reports: a label, the days kept, and the windows left out.
ALL = ("2002-01-01", "2026-12-31")
LATER = ("2010-01-01", "2026-12-31")
RECENT = ("2022-01-01", "2026-12-31")  # the years since the start of the largest fall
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
CURVES = ("rule", "equal", "iyr")  # the runs that the wealth figure draws
COUNTS = (1, 2, 5, 9, 13, 25, 50, 100)  # the counts of trials for the deflated Sharpe ratio
WORKERS = 4  # the processes that measure the runs and the spans
EVERY = 5  # the trading days between the points of the wealth figure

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

    A decision at the start of a quarter reads the survey dated the quarter before it, which
    the Fed publishes four to six weeks after that date.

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


def record_line(record: Mapping[str, Any]) -> dict[str, Any]:
    """The recorded verdict, checks, metrics and factor fit that the paper quotes.

    Args:
        record: The recorded backtest.

    Returns:
        The line. The bad-tick warnings are counted, not listed.
    """
    checks = [c for c in record["checks"] if c["name"] != "bad tick"]
    return {"experiment": "record", "verdict": record["verdict"], "run": record["run"][:10],
            "start": record["start"][:10], "end": record["end"][:10],
            "periods": record["periods"], "net": record["strategy, net"],
            "benchmark": record["buy and hold"], "metrics": record["metrics"],
            "factors": record["factors"], "out of sample": record["out of sample"],
            "checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in checks],
            "bad ticks": len(record["checks"]) - len(checks)}  # fmt: skip


def survey_records(folder: Path = ROOT) -> dict[str, dict[str, Any]]:
    """The recorded backtest of each registered strategy that reads the survey.

    Args:
        folder: The repository's root.
    """
    specs = sorted((folder / "registry" / "strategies").glob("*.yaml"))
    return {p.stem: json.loads((folder / "backtests" / f"{p.stem}.json").read_text())
            for p in specs if reads_survey(p.read_text())}  # fmt: skip


def first_values(lines: Sequence[str]) -> dict[str, float]:
    """The first value that the store keeps for each date of a series.

    Args:
        lines: The series' lines in the store, as JSON.

    Returns:
        Each value by its date, ``YYYY-MM-DD``. A later vintage does not replace the first.
    """
    out: dict[str, tuple[float, float]] = {}
    for x in map(json.loads, lines):
        day, known = x["time"][:10], x["values"]["known"]
        if day not in out or known < out[day][0]:
            out[day] = (known, float(x["values"]["value"]))
    return {day: value for day, (_, value) in out.items()}


def simulated(record: dict[str, Any]) -> tuple[dict[str, Run], list[str], list[bool]]:  # pragma: no cover (harness and local store)
    """Run the rule, its controls and its diagnostics on the unit's market.

    Args:
        record: The recorded backtest, which the rule and its benchmark must match.

    Returns:
        Each run by its name, the day of each decision, and whether it chose ``IEF``.

    Raises:
        SystemExit: A run differs from the record, or a run's days differ.
    """
    lab = le.lab(record, UNIT)
    decided: list[str] = []
    squeezed: list[bool] = []

    def spy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The rule's targets, with the decision kept.

        Args:
            now: The time.
            drifted: The weights drifted to now.
        """
        targets = lab.policy(now, drifted)
        decided.append(now.isoformat()[:10])
        squeezed.append("IEF" in targets)
        return targets

    def no_refuge(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The rule's targets with bills in place of ``IEF``.

        Args:
            now: The time.
            drifted: The weights drifted to now.
        """
        return {t: w for t, w in lab.policy(now, drifted).items() if t != "IEF"}

    runs = {"rule": lab.run(spy)}
    share = 1 - sum(squeezed) / len(squeezed)

    def mix(_now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """Both funds at the rule's mean weights.

        Args:
            _now: The time.
            _drifted: Unused: the weights are set afresh.
        """
        return {"IYR": share, "IEF": 1 - share}

    runs |= {"equal": lab.run(scaled(["IYR", "IEF"], lab.m, 1.0)), "mix": lab.run(mix),
             "bills refuge": lab.run(no_refuge), "late": lab.run(le.late(lab.policy))}  # fmt: skip
    for name in ("IYR", "IEF"):
        runs[name.lower()] = lab.run(buy_and_hold([name], lab.m), horizon=None)
    for column, name in ((1, "rule"), (2, "equal")):
        pairs = zip(runs[name].returns, record["series"], strict=True)
        worst = max(abs(a - b[column]) for a, b in pairs)
        if worst > le.TOLERANCE:
            raise SystemExit(f"the run {name} differs from the record by {worst:.2e}")
        print(f"{name} matches the record to {worst:.1e}", file=sys.stderr, flush=True)
    if any(run.times != runs["rule"].times for run in runs.values()):
        raise SystemExit("a run has other days than the rule")
    return runs, decided, squeezed


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write the results."""
    records = survey_records()
    record = records[UNIT]
    raw, decided, squeezed = simulated(record)
    times, bills = list(raw["rule"].times), list(raw["rule"].bills)
    ann = le.years_per(times)
    runs = {k: list(v.returns) for k, v in raw.items()}
    segs = lm.segments(times, decided)
    squeezed = squeezed[: len(segs)]
    # The surveys must give the rule's own states, so this check comes before the slow part.
    rows = quarter_rows(times, runs["iyr"], runs["ief"], bills, segs, squeezed)
    stored = CACHE / UNIT / "observations" / "fred" / f"{SURVEY}.jsonl"
    rows = surveyed(rows, first_values(stored.read_text().splitlines()))
    print("measuring the runs", file=sys.stderr, flush=True)
    lines: list[dict[str, Any]] = [record_line(record)]
    # Each span and each run is measured alone, so the processes share no state (#1120).
    with ProcessPoolExecutor(WORKERS) as pool:
        spans = [pool.submit(span_line, times, runs, bills, ann, s) for s in SPANS]
        risks = [pool.submit(partial(cm.risk, ann=ann), runs[k], bills) for k in NAMES]
        for name, got in zip(NAMES, risks, strict=True):
            lines.append({"experiment": "run", "name": name, "ann": ann,
                          "turnover": raw[name].turnover, **got.result()})  # fmt: skip
            print(f"measured {name}", file=sys.stderr, flush=True)
        measured = [x.result() for x in spans]
    over = {k: [r - b for r, b in zip(v, bills, strict=True)] for k, v in runs.items()}
    lines += [{"experiment": "spanning", "base": k,
               **cm.spanning(over["rule"], over[k], lags=le.SPAN_LAGS, ann=ann)}
              for k in AGAINST]  # fmt: skip
    lines += measured
    lines += [state_line(rows, "all"),
              state_line([r for r in rows if not r["episode"]], "without both")]  # fmt: skip
    lines += spell_lines(rows)
    iyr, ief = np.array(over["iyr"]), np.array(over["ief"])
    lines += null_lines(iyr, ief, segs, squeezed, ann, "all")
    quiet = [i for i, r in enumerate(rows) if not r["episode"]]
    lines += null_lines(iyr, ief, [segs[i] for i in quiet], [squeezed[i] for i in quiet], ann,
                        "without both")  # fmt: skip
    # The rule with IYR in the quarter of the pandemic: the exit that no bank could foresee.
    flipped = [s and not COVID[0] <= times[a][:10] <= COVID[1]
               for s, (a, _) in zip(squeezed, segs, strict=True)]  # fmt: skip
    both = np.array([squeezed, flipped], dtype=bool)
    own, without = switch_sharpes(iyr, ief, segs, both, ann).tolist()
    lines.append({"experiment": "covid flipped", "rule, no costs": own, "flipped": without,
                  "iyr": cm.window_return(times, runs["iyr"], *COVID),
                  "ief": cm.window_return(times, runs["ief"], *COVID)})  # fmt: skip
    tested = next(c["reason"] for c in record["checks"] if c["name"].startswith("excess after"))
    lines += search_lines(records, over["rule"], float(tested.split("one-sided p ")[1].split()[0]))
    lines += year_lines(times, runs) + paper_trade_lines(runs, bills, ann)
    lines.append({"experiment": "since 2021"}
                 | {k: cm.window_return(times, runs[k], *RECENT) for k in NAMES})  # fmt: skip
    lines.append({"experiment": "curves",
                  "states": [[r["start"], not r["squeeze"]] for r in rows]}
                 | {k: cm.weekly(times, runs[k], every=EVERY) for k in CURVES})  # fmt: skip
    lines.append({"experiment": "quarters", "rows": rows})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True, allow_nan=False) + "\n" for x in lines))
    for x in lines:
        if x["experiment"] not in ("curves", "quarters", "record"):
            print(json.dumps({k: v for k, v in x.items() if k != "values"}))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
