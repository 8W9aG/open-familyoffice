"""Run the experiments of the paper on ``sports-weekly-afl-credit-dollar-hrp`` (#3997).

The recorded backtest is ``backtests/portfolios/sports-weekly-afl-credit-dollar-hrp.json``. It
holds the portfolio's net return on each date, the bill rate's, and each sleeve's return
alone on the same dates. The study first rebuilds the record's summary and deflated Sharpe
ratio from them, and stops if they differ. It then replays the weekly weights with the
harness's own weighting code. The results go to
``papers/sports-weekly-afl-credit-dollar-hrp/results.jsonl``:

    uv run python scripts/afl_credit_dollar_study.py

Every number describes the recorded portfolio: no weighting here is a new trial.
"""

from __future__ import annotations

import json
import math
import re
import statistics
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import afl_credit_dollar_measures as am  # noqa: E402
import flb_margin_free_equal_measures as fm  # noqa: E402
from earning_families_hrp_study import _plain, load, rows, run_line  # noqa: E402

from open_familyoffice.bootstrap_blocks import gap_test  # noqa: E402
from open_familyoffice.evaluation.stats import sharpe_test  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "sports-weekly-afl-credit-dollar-hrp"
PORTFOLIOS = ROOT / "backtests" / "portfolios"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
TOLERANCE = 1e-4  # the recorded returns keep 7 decimals
WINDOW = 600  # the spec's window, in rows of the calendar
CREDIT, DOLLAR = "vwehx-lending-standards", "fx-dollar-funding-band"
LUCK, RATING = "afl-conversion-luck", "afl-weekly-rating-value"
HOURS = {CREDIT: (4, 5)}  # the UTC hours of the fund's close; no other sleeve closes then
YEAR = {CREDIT: 252.0, DOLLAR: 260.0}  # a market's dates a year; a betting sleeve's are counted
COMMON = datetime(2013, 3, 22, tzinfo=UTC)  # the first priced AFL match: every sleeve can trade
FITTED = datetime(1993, 2, 16, tzinfo=UTC)  # the first rebalance with a full window
LAST, LEAST = 250, 100  # the diagnostic weighting's returns, set before it ran
BLOCK, REPS, SEED = 3, 4999, 3997  # the bootstrap of the monthly Sharpe ratios' difference
QUIET = 5e-4  # a fund day's move above this shows a position; a day's bill return is far below it
ZOOM = ("2021-10-01", "2024-04-01")  # the weeks of the animated figure
LUCK_JUMP = ("2013-05-06", "2013-05-20")  # the two weeks of AFL luck's jump


def quarter(t: datetime) -> str:
    """A date's calendar quarter.

    Args:
        t: The date.

    Returns:
        The quarter, such as ``"2022Q1"``.
    """
    return f"{t.year}Q{(t.month - 1) // 3 + 1}"


def at_work_dates(
    ex: Mapping[str, Sequence[float]],
    credit: Sequence[bool],
    idle: Sequence[str],
    times: Sequence[datetime],
) -> tuple[dict[str, list[bool]], dict[str, float]]:
    """The dates on which each sleeve was at work, and how many it has in a year of work.

    The fund's price often does not move in a day. So the credit sleeve is at work on each of
    its own dates outside the quarters that it spent in bills.

    Args:
        ex: Each sleeve's excess returns.
        credit: The credit sleeve's own dates.
        idle: The quarters that it spent in bills, from :func:`idle_quarters`.
        times: The dates.

    Returns:
        Each sleeve's dates at work, and the dates in a year. A betting sleeve's rate is its
        count from the first priced match to the end, over the years.
    """
    waits = set(idle)
    working = {n: [x != 0.0 for x in xs] for n, xs in ex.items()}
    working[CREDIT] = [
        mine and quarter(t) not in waits for mine, t in zip(credit, times, strict=True)
    ]
    years = fm.span_years([t for t in times if t >= COMMON])
    return working, {n: YEAR.get(n, sum(w) / years) for n, w in working.items()}


def replays(times: list[datetime], bills: list[float],
            sleeves: dict[str, list[float]]) -> dict[str, am.Replay]:  # fmt: skip
    """The portfolio's own weighting, the two diagnostics, and HRP with each sleeve left out.

    Args:
        times: The dates.
        bills: The bills.
        sleeves: Each sleeve's returns.

    Returns:
        Each replay, by its name.
    """
    own = {n: am.own_dates(s, times, HOURS.get(n, ())) for n, s in sleeves.items()}
    ex = {n: am.own_excess(s, bills, own[n]) for n, s in sleeves.items()}
    working, rates = at_work_dates(ex, own[CREDIT], idle_quarters(sleeves[CREDIT], bills, times),
                                   times)  # fmt: skip
    out = {
        "hrp": am.replay(sleeves, times, am.windowed("hrp", ex, WINDOW)),
        "inverse variance": am.replay(sleeves, times, am.inverse_variance(ex, WINDOW)),
        "at work": am.replay(
            sleeves, times, am.at_work(ex, working, rates, last=LAST, least=LEAST)
        ),
    }
    for n in sleeves:
        some = {k: s for k, s in sleeves.items() if k != n}
        rule = am.windowed("hrp", {k: ex[k] for k in some}, WINDOW)
        out[f"without {n}"] = am.replay(some, times, rule)
    return out


def check_line(record: Mapping[str, Any], hrp: am.Replay) -> dict[str, Any]:
    """Rebuild the record's summary, DSR and weights, and stop if the summary or DSR differ.

    Args:
        record: The portfolio's record.
        hrp: The replay of its own weighting.

    Returns:
        The line of the check, with how close the replay is to the record.

    Raises:
        SystemExit: The recorded series doesn't give the recorded summary or DSR.
    """
    times, returns, bills, _, _ = rows(record)
    mine = fm.summarise(returns, bills, times)
    dsr = fm.deflated(fm.excess(returns, bills), [fm.excess(returns, bills)])
    keys = ("total", "a year", "volatility", "sharpe", "sortino", "max drawdown")
    gaps = {k: abs(mine[k] - record["strategy, net"][k]) for k in keys}
    gaps["dsr"] = abs(dsr - record["metrics"]["dsr"])
    if max(gaps.values()) > TOLERANCE:
        raise SystemExit(f"the series does not rebuild the record: {gaps}")
    mean = {n: statistics.fmean(w) for n, w in hrp.path.items()}
    return {"experiment": "check", "dates": len(times), "run": record["run"],
            "start": times[0].date().isoformat(), "end": times[-1].date().isoformat(),
            "largest_difference": max(gaps.values()), "dsr": dsr,
            "verdict": record["verdict"],
            "rows_a_year": len(times) / fm.span_years(times),
            "rows_by_span": {f"{a} to {b - 1}": sum(a <= t.year < b for t in times) / (b - a)
                             for a, b in ((1991, 2004), (2004, 2013), (2014, 2026))},
            "replay_weights": mean, "recorded_weights": record["weights"],
            "largest_weight_gap": max(abs(mean[n] - record["weights"][n]) for n in mean),
            "correlation": fm.correlation(hrp.returns, returns),
            "largest_return_gap": max(abs(a - b)
                                      for a, b in zip(hrp.returns, returns, strict=True)),
            "moving_cost_a_year": sum(a - b for a, b in zip(hrp.returns, returns, strict=True))
            / fm.span_years(times),
            "checks": {c["name"]: [c["passed"], c["reason"]]
                       for c in record["checks"]}}  # fmt: skip


def tested(returns: Sequence[float], bills: Sequence[float],
           times: Sequence[datetime]) -> dict[str, float]:  # fmt: skip
    """A series' monthly Sharpe ratio, its PSR and the verdict's monthly test, before tax.

    Args:
        returns: Its returns.
        bills: The bills.
        times: The dates.

    Returns:
        The measures.
    """
    gap = gap_test.against([t.isoformat() for t in times], returns, bills, bills, 0)
    ex = fm.excess(returns, bills)
    return {"monthly_sharpe": am.monthly_sharpe(returns, bills, times),
            "psr": fm.deflated(ex, [ex]), "monthly_p": gap.p_value,
            "raw_sharpe": statistics.fmean(ex) / statistics.stdev(ex)
            * math.sqrt(len(ex) / fm.span_years(times))}  # fmt: skip


def span_lines(series: Mapping[str, Sequence[float]], bills: list[float],
               times: list[datetime]) -> list[dict[str, Any]]:  # fmt: skip
    """Each series on the whole run, on its parts, with and without 2023.

    Args:
        series: The portfolio's returns and each sleeve's, by name.
        bills: The bills.
        times: The dates.

    Returns:
        One line for each series and span.
    """
    second = datetime(2004, 1, 1, tzinfo=UTC)
    spans = {"full": lambda t: t >= times[0], "after the warm-up": lambda t: t >= FITTED,
             "from 2004": lambda t: t >= second, "to 2003": lambda t: t < second,
             "2004 to 2013": lambda t: second <= t < COMMON, "common": lambda t: t >= COMMON,
             "common without 2023": lambda t: t >= COMMON and t.year != 2023,
             "common without the jumps": lambda t: t >= COMMON and t.year != 2023
             and not LUCK_JUMP[0] <= t.date().isoformat() < LUCK_JUMP[1]}  # fmt: skip
    out = []
    for span, inside in spans.items():
        keep = [i for i, t in enumerate(times) if inside(t)]
        b, t = [bills[i] for i in keep], [times[i] for i in keep]
        for name, s in series.items():
            x = [s[i] for i in keep]
            if not x or max(abs(v) for v in fm.excess(x, b)) <= am.IDLE:
                continue  # the sleeve only held bills
            out.append({"span": span, **run_line("span", name, x, b, t), **tested(x, b, t)})
    return out


def share_line(hrp: am.Replay, sleeves: dict[str, list[float]], bills: list[float],
               times: list[datetime], record: Mapping[str, Any]) -> dict[str, Any]:  # fmt: skip
    """Each sleeve's share of the weight, the return and the risk, whole run and from 2013.

    Args:
        hrp: The replay of the portfolio.
        sleeves: Each sleeve's returns.
        bills: The bills.
        times: The dates.
        record: The portfolio's record.

    Returns:
        The line.
    """
    out: dict[str, Any] = {"experiment": "shares"}
    late = [i for i, t in enumerate(times) if t >= COMMON]
    for span, keep in (("full", list(range(len(times)))), ("common", late)):
        got = am.parts(hrp.path, sleeves, bills, keep)
        ex = {n: [hrp.path[n][i] * (s[i] - bills[i]) for i in keep] for n, s in sleeves.items()}
        out[span] = {"weight": {n: statistics.fmean(hrp.path[n][i] for i in keep) for n in sleeves},
                     "return": {n: v / sum(got.values()) for n, v in got.items()},
                     "risk": fm.risk_shares(ex, dict.fromkeys(ex, 1.0))}  # fmt: skip
    total = sum(record["contributions"].values())
    out["recorded_return"] = {n: v / total for n, v in record["contributions"].items()}
    out["correlations"] = [[a, b, fm.correlation(fm.excess([sleeves[a][i] for i in late],
                                                           [bills[i] for i in late]),
                                                 fm.excess([sleeves[b][i] for i in late],
                                                           [bills[i] for i in late]))]
                           for k, a in enumerate(sleeves)
                           for b in list(sleeves)[k + 1:]]  # fmt: skip
    return out


def idle_quarters(sleeve: Sequence[float], bills: Sequence[float],
                  times: Sequence[datetime]) -> list[str]:  # fmt: skip
    """The calendar quarters in which the credit sleeve held bills.

    The rule acts after a quarter's first close. So a quarter in bills can still hold up to two
    moves of the fund's price from the position before. A quarter in the fund has at least 11.

    Args:
        sleeve: The sleeve's returns.
        bills: The bills.
        times: The dates.

    Returns:
        Each quarter, such as ``"2022Q1"``.
    """
    ex = am.own_excess(sleeve, bills, am.own_dates(sleeve, times, HOURS[CREDIT]))
    moves: dict[str, int] = {}
    for x, t in zip(ex, times, strict=True):
        key = quarter(t)
        moves[key] = moves.get(key, 0) + (abs(x) > QUIET)
    return [q for q, n in moves.items() if n <= 2]


def spell_line(hrp: am.Replay, sleeves: dict[str, list[float]], bills: list[float],
               times: list[datetime]) -> dict[str, Any]:  # fmt: skip
    """The spells in which HRP gave the credit sleeve nothing, and what the others then earned.

    Args:
        hrp: The replay of the portfolio.
        sleeves: Each sleeve's returns.
        bills: The bills.
        times: The dates.

    Returns:
        The line, with a row for each spell. The returns are over the bills, and summed.
    """
    whole = am.parts(hrp.path, sleeves, bills, range(len(times)))
    out = []
    for a, b, weeks in am.zero_spells(hrp.path[CREDIT], hrp.rebalances, WINDOW):
        keep = range(a, b)
        got = am.parts(hrp.path, sleeves, bills, keep)
        back = [i for i in hrp.rebalances if i >= b][:1]  # the first week with a weight again
        out.append({"from": times[a].date().isoformat(), "to": times[b - 1].date().isoformat(),
                    "before": hrp.path[CREDIT][a - 1],
                    "after": hrp.path[CREDIT][back[0]] if back else None, "weeks": weeks,
                    "days": (times[b - 1] - times[a]).days,
                    "mean_weights": {n: statistics.fmean(hrp.path[n][a:b]) for n in sleeves},
                    "excess": got, "book_excess": sum(got.values()),
                    "book": fm.wealth(hrp.returns[a:b])[-1] - 1,
                    "bills": fm.wealth(bills[a:b])[-1] - 1})  # fmt: skip
    late = [i for i, t in enumerate(times) if t >= COMMON]
    return {"experiment": "spells", "rows": out, "book_excess_full": sum(whole.values()),
            "excess_common": am.parts(hrp.path, sleeves, bills, late),
            "book_excess_common": sum(am.parts(hrp.path, sleeves, bills, late).values()),
            "first_fit": times[next(i for i in hrp.rebalances if i >= WINDOW)].date().isoformat(),
            "credit_idle": idle_quarters(sleeves[CREDIT], bills, times)}  # fmt: skip


def rule_lines(runs: Mapping[str, am.Replay], returns: list[float], bills: list[float],
               times: list[datetime]) -> list[dict[str, Any]]:  # fmt: skip
    """Each replay on the whole run and from 2013, and how far inverse variance is from HRP.

    Args:
        runs: The replays of :func:`replays`.
        returns: The portfolio's recorded returns.
        bills: The bills.
        times: The dates.

    Returns:
        The lines. The replays pay no cost of moving money, and the recorded returns do.
    """
    late = [i for i, t in enumerate(times) if t >= COMMON]
    spans = {"full": list(range(len(times))), "from 2004": [i for i, t in enumerate(times)
             if t.year >= 2004], "common": late,
             "after the warm-up": [i for i, t in enumerate(times) if t >= FITTED],
             "common without 2023": [i for i in late if times[i].year != 2023]}  # fmt: skip
    out = []
    for name, r in {"recorded": returns, **{k: v.returns for k, v in runs.items()}}.items():
        for span, keep in spans.items():
            x, b, t = ([s[i] for i in keep] for s in (r, bills, times))
            out.append({"span": span, **run_line("rule", name, x, b, t), **tested(x, b, t)})
    hrp, plain = runs["hrp"], runs["inverse variance"]
    gaps = [sum(abs(hrp.path[n][i] - plain.path[n][i]) for n in hrp.path) / 2
            for i in hrp.rebalances if times[i] >= COMMON]  # fmt: skip
    out.append({"experiment": "clustering", "mean_weight_moved": statistics.fmean(gaps),
                "largest_weight_moved": max(gaps),
                "correlation": fm.correlation(hrp.returns, plain.returns),
                "at_work_weights": {n: statistics.fmean(w[i] for i in late)
                                    for n, w in runs["at work"].path.items()}})  # fmt: skip
    return out


def difference_line(returns: list[float], sleeves: dict[str, list[float]], bills: list[float],
                    times: list[datetime]) -> dict[str, Any]:  # fmt: skip
    """Ledoit and Wolf's test of the book's monthly Sharpe ratio against credit alone.

    Args:
        returns: The portfolio's returns.
        sleeves: Each sleeve's returns.
        bills: The bills.
        times: The dates.

    Returns:
        The line, for the whole run and from 2013. The differences are of ratios a month.
    """
    out: dict[str, Any] = {"experiment": "difference", "block": BLOCK, "reps": REPS}
    late = [i for i, t in enumerate(times) if t >= COMMON]
    for span, keep in (("full", list(range(len(times)))), ("common", late)):
        t = [times[i] for i in keep]
        b = am.monthly([bills[i] for i in keep], t)
        mine = fm.excess(am.monthly([returns[i] for i in keep], t), b)
        best = fm.excess(am.monthly([sleeves[CREDIT][i] for i in keep], t), b)
        hac = sharpe_test.hac_test(mine, best)
        boot = sharpe_test.bootstrap_test(mine, best, BLOCK, reps=REPS, seed=SEED)
        out[span] = {"months": len(b), "delta": hac.delta, "se": hac.se, "p_hac": hac.p_value,
                     "p_bootstrap": boot.p_value,
                     "correlation": fm.correlation(mine, best)}  # fmt: skip
    return out


def after_tax(record: Mapping[str, Any]) -> float:
    """The book's Sharpe ratio a year after tax, from the monthly gap over cash of its check.

    Args:
        record: The portfolio's record.

    Returns:
        The check's monthly gap times √12. Cash has a ratio of 0, so the gap is the book's.
    """
    name = "excess after costs and tax"
    reason = next(c["reason"] for c in record["checks"] if c["name"] == name)
    return float(re.search(r"benchmark's by (-?[\d.]+),", reason)[1]) * math.sqrt(am.MONTHS)


def length_line(lines: Sequence[Mapping[str, Any]], taxed: float) -> dict[str, Any]:
    """The years that a fixed paper trade needs at the monthly Sharpe ratios.

    Args:
        lines: The span lines.
        taxed: The book's ratio after tax, from :func:`after_tax`.

    Returns:
        The line: the name, the span, the ratio, the years at it and at half of it.
    """
    return {"experiment": "length", "rows": [
        [x["run"], x["span"], s, fm.years_needed(s), fm.years_needed(s / 2)]
        for x in lines if x.get("experiment") == "span" and x["span"] in ("full", "common")
        and x["run"] in ("portfolio", CREDIT) and (s := x["monthly_sharpe"]) > 0]
        + [["portfolio after tax", "full", taxed, fm.years_needed(taxed),
            fm.years_needed(taxed / 2)]]}  # fmt: skip


def path_lines(hrp: am.Replay, returns: list[float], sleeves: dict[str, list[float]],
               bills: list[float], times: list[datetime]) -> list[dict[str, Any]]:  # fmt: skip
    """The figures' series: the weights at each month's start and week's, wealth, and the years.

    Args:
        hrp: The replay of the portfolio.
        returns: The portfolio's returns.
        sleeves: Each sleeve's returns.
        bills: The bills.
        times: The dates.

    Returns:
        The lines.
    """
    names = list(sleeves)

    def weights(keep: Sequence[int]) -> list[list[Any]]:
        """The weights on some dates.

        Args:
            keep: The dates' indices.

        Returns:
            A row for each date.
        """
        return [[times[i].date().isoformat(), *(round(hrp.path[n][i], 4) for n in names)]
                for i in keep]  # fmt: skip

    first = [i for i in hrp.rebalances if i == 0 or (times[i].year, times[i].month)
             != (times[i - 1].year, times[i - 1].month) or times[i].day <= 7]  # fmt: skip
    zoom = [i for i in hrp.rebalances if ZOOM[0] <= times[i].date().isoformat() < ZOOM[1]]
    series = {"portfolio": returns, **sleeves, "bills": bills}
    wealth = {n: fm.wealth(s) for n, s in series.items()}
    ends = [i for i, t in enumerate(times) if i == len(times) - 1
            or (times[i + 1].year, times[i + 1].month) != (t.year, t.month)]  # fmt: skip
    years = {n: fm.by_year(s, times) for n, s in series.items()}
    mean = {y: {n: statistics.fmean(hrp.path[n][i] for i, t in enumerate(times) if t.year == y)
                for n in names} for y in years["portfolio"]}  # fmt: skip
    return [
        {"experiment": "path", "columns": names, "rows": weights(first)},
        {"experiment": "zoom", "columns": names, "rows": weights(zoom)},
        {"experiment": "wealth", "columns": list(series), "rows": [
            [times[i].date().isoformat(), *(round(wealth[n][i], 5) for n in series)]
            for i in ends]},
        {"experiment": "years", "columns": list(series), "rows": [
            [y, *(years[n][y] for n in series)] for y in years["portfolio"]],
         "weights": [[y, *(mean[y][n] for n in names)] for y in mean]},
    ]  # fmt: skip


def main() -> None:  # pragma: no cover (local files)
    """Run every experiment and write the results."""
    import afl_credit_dollar_records as records  # it reads this module's constants

    record = load(PORTFOLIOS / f"{UNIT}.json")
    times, returns, bills, _, sleeves = rows(record)
    print("replaying the weekly weights, and six diagnostics", flush=True)
    runs = replays(times, bills, sleeves)
    hrp = runs["hrp"]
    lines = [check_line(record, hrp)]
    print("spans, shares, spells and starts", flush=True)
    lines += span_lines({"portfolio": returns, **sleeves}, bills, times)
    lines += [share_line(hrp, sleeves, bills, times, record),
              spell_line(hrp, sleeves, bills, times),
              records.start_line(hrp, sleeves, bills, times)]  # fmt: skip
    lines += rule_lines(runs, returns, bills, times)
    print(f"the Sharpe ratios' difference, {REPS} draws", flush=True)
    lines.append(difference_line(returns, sleeves, bills, times))
    print("trials, members and paths", flush=True)
    lines += [
        records.trial_line(returns, bills, times),
        length_line(lines, after_tax(record)),
        records.member_line(list(sleeves)),
    ]
    lines += path_lines(hrp, returns, sleeves, bills, times)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True, default=_plain) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", flush=True)


if __name__ == "__main__":  # pragma: no cover
    main()
