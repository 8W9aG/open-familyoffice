"""Run the experiments of the paper on ``futures-monthly-earning-families-hrp`` (#3206).

The recorded backtest is ``backtests/portfolios/futures-monthly-earning-families-hrp.json``.
It holds the portfolio's net return on each of its dates, and the bill rate's and the
benchmark's. It also holds each sleeve's net return alone on the same dates. So the study
needs no replay of the futures. It first rebuilds the record's summary and deflated Sharpe
ratio from the series, and stops if they differ. The results go to
``papers/futures-monthly-earning-families-hrp/results.jsonl``:

    uv run python scripts/earning_families_hrp_study.py

Every number is a description of the recorded portfolio: no weighting here is a new trial.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from collections.abc import Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import earning_families_hrp_measures as hm  # noqa: E402
import flb_margin_free_equal_measures as fm  # noqa: E402

from open_familyoffice.evaluation.stats import sharpe_test  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "futures-monthly-earning-families-hrp"
PORTFOLIOS = ROOT / "backtests" / "portfolios"
RECORD = PORTFOLIOS / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
TOLERANCE = 1e-4  # the recorded returns keep 7 decimals
BEST = "time-series-momentum-futures-slots"
WINDOW = 252  # the spec's window, in daily returns
FAMILY = ("hierarchical-risk-parity", "hrp-long-trend-four-sleeves", UNIT)  # by the write-ups
SAME_SLEEVES = ("futures-monthly-four-sources-invvol", "futures-monthly-trend-sides-equal", UNIT)
BLOCK, REPS, SEED = 10, 1999, 3206  # the bootstrap of the Sharpe ratios' difference
WEIGHTS = [i / 20 for i in range(21)]  # the slots sleeve's weights on the curve
CRISES = {"2008": ("2008-01-01", "2008-12-31"), "2022": ("2022-01-01", "2022-12-31")}


def load(path: Path) -> dict[str, Any]:  # pragma: no cover (local file)
    """A recorded backtest.

    Args:
        path: Its file.

    Returns:
        The record.
    """
    return json.loads(path.read_text())


def rows(record: Mapping[str, Any]) -> tuple[list[datetime], list[float], list[float],
                                             list[float], dict[str, list[float]]]:  # fmt: skip
    """The record's dates, returns, bills, benchmark and sleeves.

    Args:
        record: A portfolio's recorded backtest.

    Returns:
        (the dates, the portfolio's returns, the bills, the benchmark's returns, each
        sleeve's returns).
    """
    times = [datetime.fromisoformat(r[0]) for r in record["series"]]
    returns = [float(r[1]) for r in record["series"]]
    benchmark = [float(r[2]) for r in record["series"]]
    bills = [float(x) for x in record["bills"]]
    sleeves = {k: [float(x) for x in v] for k, v in record["members"].items()}
    return times, returns, bills, benchmark, sleeves


def first_trade(sleeves: Mapping[str, Sequence[float]], bills: Sequence[float]) -> dict[str, int]:
    """The index of each sleeve's first date with a position.

    Args:
        sleeves: Each sleeve's returns.
        bills: The bills.

    Returns:
        Each sleeve's index.
    """
    return {n: hm.in_market(s, bills).index(True) for n, s in sleeves.items()}


def check(record: Mapping[str, Any]) -> dict[str, Any]:  # pragma: no cover (local file)
    """Rebuild the record's summary and DSR from its series, and stop if they differ.

    Args:
        record: The portfolio's record.

    Returns:
        The line of the check.
    """
    times, returns, bills, benchmark, _ = rows(record)
    mine = fm.summarise(returns, bills, times)
    hold = fm.summarise(benchmark, bills, times)
    dsr = fm.deflated(fm.excess(returns, bills), [fm.excess(returns, bills)])
    keys = ("total", "a year", "sharpe", "max drawdown")
    gaps = {k: abs(mine[k] - record["strategy, net"][k]) for k in keys}
    gaps |= {f"benchmark {k}": abs(hold[k] - record["buy and hold"][k]) for k in keys}
    gaps["dsr"] = abs(dsr - record["metrics"]["dsr"])
    worst = max(gaps.values())
    if worst > TOLERANCE:
        raise SystemExit(f"the series does not rebuild the record: {gaps}")
    return {"experiment": "check", "dates": len(times), "largest_difference": worst,
            "run": record["run"], "start": times[0].date().isoformat(),
            "end": times[-1].date().isoformat(), "dsr": dsr}  # fmt: skip


def run_line(experiment: str, name: str, returns: Sequence[float], bills: Sequence[float],
             times: Sequence[datetime]) -> dict[str, Any]:  # fmt: skip
    """One series' summary, with its worst calendar year.

    Args:
        experiment: The line's experiment.
        name: The series' name.
        returns: Its returns.
        bills: The bills.
        times: The dates.

    Returns:
        The line.
    """
    years = fm.by_year(returns, times)
    worst = min(years, key=years.__getitem__)
    return {"experiment": experiment, "run": name, "start": times[0].date().isoformat(),
            **fm.summarise(returns, bills, times), "worst_year": [worst, years[worst]]}  # fmt: skip


def run_lines(times: list[datetime], returns: list[float], bills: list[float],
              benchmark: list[float], sleeves: dict[str, list[float]],
              start: int) -> list[dict[str, Any]]:  # fmt: skip
    """The book, each sleeve and the benchmark: on the whole calendar, and from ``start``.

    Args:
        times: The dates.
        returns: The portfolio's returns.
        bills: The bills.
        benchmark: The benchmark's returns.
        sleeves: Each sleeve's returns.
        start: The index of the first date on which every sleeve has traded.

    Returns:
        The lines.
    """
    series = {"portfolio": returns, **sleeves, "buy and hold": benchmark}
    out = [run_line("run", n, s, bills, times) for n, s in series.items()]
    out += [run_line("common", n, s[start:], bills[start:], times[start:])
            for n, s in series.items()]  # fmt: skip
    firsts = first_trade(sleeves, bills)
    out.append({"experiment": "starts",
                "first_trade": {n: times[i].date().isoformat() for n, i in firsts.items()},
                "bills": fm.wealth(bills[start:])[-1] - 1,
                "bills_full": fm.wealth(bills)[-1] - 1})  # fmt: skip
    return out


def correlation_line(returns: list[float], bills: list[float], sleeves: dict[str, list[float]],
                     start: int) -> dict[str, Any]:  # fmt: skip
    """The sleeves' correlations with each other and with the book, from ``start``.

    Args:
        returns: The portfolio's returns.
        bills: The bills.
        sleeves: Each sleeve's returns.
        start: The index of the first date on which every sleeve has traded.

    Returns:
        The line, with each pair's share of dates on which both hold a position.
    """
    ex = {n: fm.excess(s[start:], bills[start:]) for n, s in sleeves.items()}
    names = list(sleeves)
    return {
        "experiment": "correlations",
        "pairs": [[a, b, fm.correlation(ex[a], ex[b])] for i, a in enumerate(names)
                  for b in names[i + 1:]],
        "with_book": {n: fm.correlation(ex[n], fm.excess(returns[start:], bills[start:]))
                      for n in names},
        "held_together": {f"{a} | {b}": _together(sleeves[a][start:], sleeves[b][start:],
                                                  bills[start:])
                          for i, a in enumerate(names) for b in names[i + 1:]},
    }  # fmt: skip


def structure_lines(times: list[datetime], returns: list[float], bills: list[float],
                    sleeves: dict[str, list[float]], record: Mapping[str, Any],
                    start: int) -> list[dict[str, Any]]:  # fmt: skip
    """Correlations, risk shares, HRP's rebuilt weights and its monthly path, from ``start``.

    Args:
        times: The dates.
        returns: The portfolio's returns.
        bills: The bills.
        sleeves: Each sleeve's returns.
        record: The portfolio's record.
        start: The index of the first date on which every sleeve has traded.

    Returns:
        The lines.
    """
    ex = {n: fm.excess(s[start:], bills[start:]) for n, s in sleeves.items()}
    names = list(sleeves)
    out = [correlation_line(returns, bills, sleeves, start)]
    path = hm.hrp_path(sleeves, bills, times, WINDOW)
    rebuilt = hm.applied(sleeves, path, bills)
    weights = hm.mean_weights(path, start)
    out.append(
        {
            "experiment": "rebuilt",
            "mean_weights_full": hm.mean_weights(path),
            "mean_weights_common": weights,
            "recorded_mean_weights": record["weights"],
            "sharpe_full": fm.summarise(rebuilt, bills, times)["sharpe"],
            "sharpe_common": fm.summarise(rebuilt[start:], bills[start:], times[start:])["sharpe"],
            "correlation_with_record": fm.correlation(rebuilt[start:], returns[start:]),
        }
    )
    total = sum(record["contributions"].values())
    parts = {n: weights[n] * statistics.fmean(x) for n, x in ex.items()}
    out.append({"experiment": "shares",
                "risk": fm.risk_shares(ex, weights),
                "return": {n: v / sum(parts.values()) for n, v in parts.items()},
                "recorded_return": {n: v / total for n, v in record["contributions"].items()},
                "weights": weights})  # fmt: skip
    keep = hm.month_starts(times[start:])
    out.append(
        {
            "experiment": "path",
            "columns": names,
            "rows": [
                [
                    times[start + i].date().isoformat(),
                    *(round(path[n][start + i], 4) for n in names),
                ]
                for i in keep
            ],
        }
    )
    return out


def _together(a: Sequence[float], b: Sequence[float], bills: Sequence[float]) -> float:
    """The share of dates on which two sleeves both hold a position.

    Args:
        a: The first sleeve's returns.
        b: The second's.
        bills: The bills.

    Returns:
        The share of dates.
    """
    both = [x and y for x, y in zip(hm.in_market(a, bills), hm.in_market(b, bills), strict=True)]
    return sum(both) / len(both)


def weight_lines(times: list[datetime], returns: list[float], bills: list[float],
                 sleeves: dict[str, list[float]], start: int) -> list[dict[str, Any]]:  # fmt: skip
    """Fixed mixes from ``start``: the curve on the slots sleeve's weight, and named mixes.

    Args:
        times: The dates.
        returns: The portfolio's returns.
        bills: The bills.
        sleeves: Each sleeve's returns.
        start: The index of the first date on which every sleeve has traded.

    Returns:
        The lines.
    """
    t, b = times[start:], bills[start:]
    s = {n: x[start:] for n, x in sleeves.items()}
    others = [n for n in s if n != BEST]
    curve = []
    for w in WEIGHTS:
        weights = {BEST: w, **{n: (1 - w) / len(others) for n in others}}
        r = fm.summarise(fm.mix(s, weights), b, t)
        curve.append([w, r["sharpe"], r["a year"], r["max drawdown"]])
    ex = {n: fm.excess(x, b) for n, x in s.items()}
    named = {
        "equal": {n: 1 / len(s) for n in s},
        "inverse volatility": hm.static_weights("inverse volatility", s),
        "hrp": hm.static_weights("hrp", s),
        "hindsight best": fm.tangency(ex),
        "slots alone": {n: float(n == BEST) for n in s},
    }
    mixes = [
        {
            "mix": "recorded",
            "weights": None,
            **fm.summarise(returns[start:], b, t),
            "psr": fm.deflated(fm.excess(returns[start:], b), [fm.excess(returns[start:], b)]),
        }
    ]
    for name, weights in named.items():
        r = fm.mix(s, weights)
        mixes.append({"mix": name, "weights": weights, **fm.summarise(r, b, t),
                      "psr": fm.deflated(fm.excess(r, b), [fm.excess(r, b)])})  # fmt: skip
    return [{"experiment": "curve", "rows": curve}, {"experiment": "mixes", "rows": mixes}]


def difference_line(returns: list[float], bills: list[float], sleeves: dict[str, list[float]],
                    start: int) -> dict[str, Any]:  # fmt: skip
    """Ledoit and Wolf's test of the book's Sharpe ratio against the slots sleeve's.

    Args:
        returns: The portfolio's returns.
        bills: The bills.
        sleeves: Each sleeve's returns.
        start: The index of the first date on which every sleeve has traded.

    Returns:
        The line, with the HAC test and the block bootstrap.
    """
    mine = fm.excess(returns[start:], bills[start:])
    best = fm.excess(sleeves[BEST][start:], bills[start:])
    hac = sharpe_test.hac_test(mine, best)
    boot = sharpe_test.bootstrap_test(mine, best, BLOCK, reps=REPS, seed=SEED)
    return {"experiment": "difference", "delta": hac.delta, "se": hac.se, "p_hac": hac.p_value,
            "p_bootstrap": boot.p_value, "block": BLOCK, "reps": REPS,
            "correlation": fm.correlation(mine, best)}  # fmt: skip


def regime_lines(times: list[datetime], returns: list[float], bills: list[float],
                 benchmark: list[float], sleeves: dict[str, list[float]],
                 start: int) -> list[dict[str, Any]]:  # fmt: skip
    """Each calendar year from ``start``, and the two crisis years.

    Args:
        times: The dates.
        returns: The portfolio's returns.
        bills: The bills.
        benchmark: The benchmark's returns.
        sleeves: Each sleeve's returns.
        start: The index of the first date on which every sleeve has traded.

    Returns:
        The lines.
    """
    series = {"portfolio": returns, **sleeves, "buy and hold": benchmark, "bills": bills}
    years = {n: fm.by_year(s[start:], times[start:]) for n, s in series.items()}
    book, best = years["portfolio"], years[BEST]
    full = [y for y in book if y != times[-1].year]
    return [{"experiment": "years", "columns": list(series),
             "rows": [[y, *(years[n][y] for n in series)] for y in sorted(book)],
             "book_beats_slots": sum(book[y] > best[y] for y in full), "full_years": len(full),
             "book_losing_years": sum(book[y] < 0 for y in full),
             "slots_losing_years": sum(best[y] < 0 for y in full)}]  # fmt: skip


def length_line(lines: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """The years that a fixed paper trade needs, for the book and for the slots sleeve.

    Args:
        lines: The run lines.

    Returns:
        The line.
    """
    common = {x["run"]: x["sharpe"] for x in lines if x.get("experiment") == "common"}
    full = {x["run"]: x["sharpe"] for x in lines if x.get("experiment") == "run"}
    out = []
    for name in ("portfolio", BEST):
        for span, s in (("full", full[name]), ("common", common[name])):
            out.append([name, span, s, fm.years_needed(s), fm.years_needed(s / 2)])
    return {"experiment": "length", "rows": out}


def wealth_line(times: list[datetime], returns: list[float], bills: list[float],
                sleeves: dict[str, list[float]], start: int) -> dict[str, Any]:  # fmt: skip
    """The wealth from 1 of the book, each sleeve and the bills, at each month's last date.

    Args:
        times: The dates.
        returns: The portfolio's returns.
        bills: The bills.
        sleeves: Each sleeve's returns.
        start: The index of the first date on which every sleeve has traded.

    Returns:
        The line.
    """
    series = {"portfolio": returns, **sleeves, "bills": bills}
    paths = {n: fm.wealth(s[start:]) for n, s in series.items()}
    t = times[start:]
    keep = [
        i
        for i in range(len(t))
        if i == len(t) - 1 or (t[i + 1].year, t[i + 1].month) != (t[i].year, t[i].month)
    ]
    return {"experiment": "wealth", "columns": list(series),
            "rows": [[t[i].date().isoformat(), *(round(paths[n][i], 5) for n in series)]
                     for i in keep]}  # fmt: skip


def record_line(record: Mapping[str, Any]) -> dict[str, Any]:
    """The record's own metrics, checks and factor fit, as the paper quotes them.

    Args:
        record: The portfolio's record.

    Returns:
        The line.
    """
    m = record["metrics"]
    keys = ("turnover", "costs", "mean gross exposure", "time in market", "capital efficiency")
    return {"experiment": "record", "verdict": record["verdict"],
            "metrics": {k: m[k] for k in keys if k in m},
            "checks": {c["name"]: [c["passed"], c["reason"]] for c in record["checks"]},
            "factors": record.get("factors", {}).get("FF5 + momentum")}  # fmt: skip


def main() -> None:  # pragma: no cover (local file)
    """Run every experiment and write the results."""
    import earning_families_hrp_records as records  # it reads this module's constants

    record = load(RECORD)
    print("checking the record", flush=True)
    lines: list[dict[str, Any]] = [check(record), record_line(record)]
    times, returns, bills, benchmark, sleeves = rows(record)
    start = max(first_trade(sleeves, bills).values())
    print(f"runs; every sleeve trades from {times[start].date()}", flush=True)
    lines += run_lines(times, returns, bills, benchmark, sleeves, start)
    print("structure: correlations, weights and shares", flush=True)
    lines += structure_lines(times, returns, bills, sleeves, record, start)
    print("fixed mixes", flush=True)
    lines += weight_lines(times, returns, bills, sleeves, start)
    print(f"Sharpe difference, bootstrap of {REPS} draws", flush=True)
    lines.append(difference_line(returns, bills, sleeves, start))
    print("years, trials and peers", flush=True)
    lines += regime_lines(times, returns, bills, benchmark, sleeves, start)
    lines += records.trial_lines(returns, bills)
    lines += records.peer_lines(times[start])
    lines.append(length_line(lines))
    lines += records.member_lines(record)
    lines.append(wealth_line(times, returns, bills, sleeves, start))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True, default=_plain) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", flush=True)


def _plain(x: Any) -> Any:
    """A JSON form for a value that ``json`` can't write.

    Args:
        x: The value.

    Returns:
        None for a NaN, or the value's string.
    """
    if isinstance(x, float) and math.isnan(x):
        return None
    return str(x)


if __name__ == "__main__":  # pragma: no cover
    main()
