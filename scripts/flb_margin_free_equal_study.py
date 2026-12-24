"""Run the experiments of the paper on a portfolio of three betting rules (#3172).

The recorded backtest is ``backtests/portfolios/football-flb-margin-free-equal.json``. It
holds the portfolio's return on each of its 5,226 dates, and the bill rate's. It also holds
each sleeve's return alone on the same dates. So the study needs no replay of the matches.
It first rebuilds the record's summary and deflated Sharpe ratio from the series, and stops
if they differ. The results go to
``papers/football-flb-margin-free-equal/results.jsonl``:

    uv run python scripts/flb_margin_free_equal_study.py

The factor fit reads the French library's factors from the shared local cache, which
``scripts/backtest.py`` fills. Every number is a description of the recorded portfolio: no
weighting here is a new trial.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import flb_margin_free_equal_measures as fm  # noqa: E402

from open_familyoffice.evaluation.stats import sharpe_test  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "football-flb-margin-free-equal"
RECORD = ROOT / "backtests" / "portfolios" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
SPLIT = datetime(2017, 12, 31, tzinfo=UTC)  # the source's sample end, as the members split it
BEST = "football-flb-calibration-portugal"
FAMILY = ("football-three-rules-hrp", "football-three-rules-equal", "football-three-rules-invvol",
          "football-price-beats-reference-equal", "football-quarterly-rules-hrp", UNIT)  # fmt: skip
BLOCK, REPS, SEED = 10, 1999, 3172  # the bootstrap of the Sharpe ratios' difference
WEIGHTS = [i / 20 for i in range(21)]  # the Portuguese sleeve's weights on the curve


def load(path: Path) -> dict[str, Any]:  # pragma: no cover (local file)
    """A recorded backtest.

    Args:
        path: Its file.

    Returns:
        The record.
    """
    return json.loads(path.read_text())


def rows(record: Mapping[str, Any]) -> tuple[list[datetime], list[float], list[float],
                                             dict[str, list[float]]]:  # fmt: skip
    """The record's dates, returns, bills and sleeves.

    Args:
        record: A portfolio's recorded backtest.

    Returns:
        (the dates, the portfolio's returns, the bills, each sleeve's returns).
    """
    times = [datetime.fromisoformat(r[0]) for r in record["series"]]
    returns = [float(r[1]) for r in record["series"]]
    bills = [float(r[2]) for r in record["series"]]
    sleeves = {k: [float(x) for x in v] for k, v in record["members"].items()}
    return times, returns, bills, sleeves


def cut(times: Sequence[datetime], series: Sequence[Sequence[float]], start: datetime | None,
        end: datetime | None) -> tuple[list[datetime], list[list[float]]]:  # fmt: skip
    """The dates in ``(start, end]``, with each series on them.

    Args:
        times: The dates.
        series: Series on those dates.
        start: The bound before the first date kept, or none.
        end: The last date kept, or none.

    Returns:
        (the dates kept, each series on them).
    """
    keep = [i for i, t in enumerate(times)
            if (start is None or t > start) and (end is None or t <= end)]  # fmt: skip
    return [times[i] for i in keep], [[s[i] for i in keep] for s in series]


def first_bet(sleeve: Sequence[float], bills: Sequence[float]) -> int:
    """The index of a sleeve's first date that is not the bill rate.

    Args:
        sleeve: The sleeve's returns.
        bills: The bills.

    Returns:
        The index.
    """
    return next(i for i, (r, b) in enumerate(zip(sleeve, bills, strict=True)) if abs(r - b) > 1e-12)


def check(record: Mapping[str, Any]) -> dict[str, Any]:  # pragma: no cover (local file)
    """Rebuild the record's summary and DSR from its series, and stop if they differ.

    Args:
        record: The portfolio's record.

    Returns:
        The line of the check.
    """
    times, returns, bills, _ = rows(record)
    mine = fm.summarise(returns, bills, times)
    dsr = fm.deflated(fm.excess(returns, bills), [fm.excess(returns, bills)])
    theirs = record["strategy, net"]
    gaps = {k: abs(mine[k] - theirs[k]) for k in ("total", "a year", "sharpe", "max drawdown")}
    gaps["dsr"] = abs(dsr - record["metrics"]["dsr"])
    worst = max(gaps.values())
    if worst > TOLERANCE * 100:
        raise SystemExit(f"the series does not rebuild the record: {gaps}")
    return {"experiment": "check", "dates": len(times), "largest_difference": worst,
            "run": record["run"]}  # fmt: skip


def run_line(name: str, returns: Sequence[float], bills: Sequence[float],
             times: Sequence[datetime]) -> dict[str, Any]:  # fmt: skip
    """One series' summary, whole and split at the source's sample end.

    Args:
        name: The series' name.
        returns: Its returns.
        bills: The bills.
        times: The dates.

    Returns:
        The line.
    """
    line = {"experiment": "run", "run": name, "start": times[0].date().isoformat(),
            **fm.summarise(returns, bills, times)}  # fmt: skip
    for part, (lo, hi) in {"before": (None, SPLIT), "after": (SPLIT, None)}.items():
        t, (r, b) = cut(times, [returns, bills], lo, hi)
        line[part] = fm.summarise(r, b, t)
    years = fm.by_year(returns, times)
    worst = min(years, key=years.__getitem__)
    line["worst_year"] = [worst, years[worst]]
    return line


def sleeve_lines(times: list[datetime], returns: list[float], bills: list[float],
                 sleeves: dict[str, list[float]],
                 record: Mapping[str, Any]) -> list[dict[str, Any]]:  # fmt: skip
    """The mix and each sleeve: on the whole calendar and from the last sleeve's first bet.

    Args:
        times: The dates.
        returns: The portfolio's returns.
        bills: The bills.
        sleeves: Each sleeve's returns.
        record: The portfolio's record.

    Returns:
        The lines.
    """
    out = [run_line("portfolio", returns, bills, times)]
    out += [run_line(n, s, bills, times) for n, s in sleeves.items()]
    start = max(first_bet(s, bills) for s in sleeves.values())
    common = {"portfolio": returns, **sleeves}
    for name, s in common.items():
        line = {"experiment": "common", "run": name, "start": times[start].date().isoformat(),
                **fm.summarise(s[start:], bills[start:], times[start:])}  # fmt: skip
        out.append(line)
    ex = {n: fm.excess(s, bills) for n, s in sleeves.items()}
    names = list(sleeves)
    out.append({"experiment": "correlations",
                "pairs": [[a, b, fm.correlation(ex[a], ex[b])]
                          for i, a in enumerate(names) for b in names[i + 1:]]})  # fmt: skip
    third = {n: 1 / 3 for n in names}
    out.append({"experiment": "shares", "risk": fm.risk_shares(ex, third),
                "return": record["contributions"], "weights": record["weights"]})  # fmt: skip
    years = {n: fm.by_year(s, times) for n, s in common.items()}
    out.append({"experiment": "years", "rows": [[y, *(years[n][y] for n in common)]
                                                for y in sorted(years["portfolio"])],
                "columns": list(common)})  # fmt: skip
    return out


def weight_lines(times: list[datetime], bills: list[float],
                 sleeves: dict[str, list[float]]) -> list[dict[str, Any]]:  # fmt: skip
    """The Sharpe ratio of fixed mixes: the curve on the Portuguese weight, and named mixes.

    Args:
        times: The dates.
        bills: The bills.
        sleeves: Each sleeve's returns.

    Returns:
        The lines.
    """
    others = [n for n in sleeves if n != BEST]
    curve = []
    for w in WEIGHTS:
        weights = {BEST: w, **{n: (1 - w) / len(others) for n in others}}
        s = fm.summarise(fm.mix(sleeves, weights), bills, times)
        curve.append([w, s["sharpe"], s["a year"], s["max drawdown"]])
    ex = {n: fm.excess(s, bills) for n, s in sleeves.items()}
    vols = {n: statistics.pstdev(s) for n, s in sleeves.items()}
    named = {
        "equal": {n: 1 / 3 for n in sleeves},
        "inverse volatility": {
            n: (1 / v) / sum(1 / x for x in vols.values()) for n, v in vols.items()
        },  # fmt: skip
        "hindsight best": fm.tangency(ex),
        "without Portugal": {n: (0.5 if n in others else 0.0) for n in sleeves},
        "Portugal alone": {n: (1.0 if n == BEST else 0.0) for n in sleeves},
    }
    mixes = []
    for name, weights in named.items():
        r = fm.mix(sleeves, weights)
        s = fm.summarise(r, bills, times)
        mixes.append(
            {
                "mix": name,
                "weights": weights,
                **s,
                "dsr_one": fm.deflated(fm.excess(r, bills), [fm.excess(r, bills)]),
            }
        )
    alone = [fm.summarise(s, bills, times)["sharpe"] for s in sleeves.values()]
    return [
        {"experiment": "curve", "rows": curve},
        {"experiment": "mixes", "rows": mixes, "bound": fm.bound(alone)},
    ]


def difference_line(
    returns: list[float], bills: list[float], sleeves: dict[str, list[float]]
) -> dict[str, Any]:
    """Ledoit and Wolf's test of the mix's Sharpe ratio against the best sleeve's.

    Args:
        returns: The portfolio's returns.
        bills: The bills.
        sleeves: Each sleeve's returns.

    Returns:
        The line, with the HAC test and the block bootstrap.
    """
    mine, best = fm.excess(returns, bills), fm.excess(sleeves[BEST], bills)
    hac = sharpe_test.hac_test(mine, best)
    boot = sharpe_test.bootstrap_test(mine, best, BLOCK, reps=REPS, seed=SEED)
    return {
        "experiment": "difference",
        "delta": hac.delta,
        "se": hac.se,
        "p_hac": hac.p_value,
        "p_bootstrap": boot.p_value,
        "block": BLOCK,
        "reps": REPS,
    }


def trial_lines(  # pragma: no cover (local files)
    returns: list[float], bills: list[float]
) -> list[dict[str, Any]]:
    """The DSR at the recorded trial, the family's six, and every football portfolio's.

    Args:
        returns: The portfolio's returns.
        bills: The bills.

    Returns:
        The line.
    """
    mine = fm.excess(returns, bills)
    folder = RECORD.parent
    football = sorted(p.stem for p in folder.glob("football-*.json"))
    sets = {"recorded": [UNIT], "family": list(FAMILY), "football portfolios": football}
    out = []
    for name, units in sets.items():
        trials = []
        for u in units:
            rec = load(folder / f"{u}.json")
            trials.append([float(r[1]) - float(r[2]) for r in rec["series"]])
        verdicts = {u: load(folder / f"{u}.json")["verdict"] for u in units}
        out.append({"experiment": "dsr", "set": name, "trials": len(trials),
                    "dsr": fm.deflated(mine, trials), "verdicts": verdicts})  # fmt: skip
    return out


def length_line(lines: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """The years that a fixed paper trade needs, for the mix and for its best sleeve.

    Args:
        lines: The run lines.

    Returns:
        The line.
    """
    runs = {x["run"]: x["sharpe"] for x in lines if x.get("experiment") == "run"}
    rows_ = []
    for name in ("portfolio", BEST):
        s = runs[name]
        rows_.append([name, s, fm.years_needed(s), fm.years_needed(s / 2)])
    return {"experiment": "length", "rows": rows_}


def wealth_line(times: list[datetime], returns: list[float], bills: list[float],
                sleeves: dict[str, list[float]]) -> dict[str, Any]:  # fmt: skip
    """The wealth of the mix, each sleeve and the bills, at each month's last date.

    Args:
        times: The dates.
        returns: The portfolio's returns.
        bills: The bills.
        sleeves: Each sleeve's returns.

    Returns:
        The line.
    """
    series = {"portfolio": returns, **sleeves, "bills": bills}
    paths = {n: fm.wealth(s) for n, s in series.items()}
    keep = [i for i in range(len(times))
            if i == len(times) - 1 or (times[i + 1].year, times[i + 1].month)
            != (times[i].year, times[i].month)]  # fmt: skip
    return {"experiment": "wealth", "columns": list(series),
            "rows": [[times[i].date().isoformat(), *(round(paths[n][i], 5) for n in series)]
                     for i in keep]}  # fmt: skip


def member_lines() -> list[dict[str, Any]]:  # pragma: no cover (local file)
    """Each member's own record: its bets, return a bet, DSR and verdict in its family.

    Returns:
        The line.
    """
    out = []
    for name in load(RECORD)["members"]:
        rec = load(ROOT / "backtests" / f"{name}.json")
        m = rec["metrics"]
        dsr = next(c["reason"] for c in rec["checks"] if c["name"] == "deflated Sharpe ratio")
        out.append({"name": name, "verdict": rec["verdict"], "bets": m["bets"], "roi": m["roi"],
                    "clv": m.get("clv"), "dsr": m["dsr"], "dsr_reason": dsr,
                    "start": rec["start"][:10], "sharpe": rec["net"]["sharpe"]
                    if "net" in rec else rec.get("strategy, net", {}).get("sharpe")})  # fmt: skip
    return [{"experiment": "members", "rows": out}]


def main() -> None:  # pragma: no cover (local file)
    """Run every experiment and write the results."""
    record = load(RECORD)
    print("checking the record", flush=True)
    lines: list[dict[str, Any]] = [check(record)]
    times, returns, bills, sleeves = rows(record)
    print("sleeves", flush=True)
    lines += sleeve_lines(times, returns, bills, sleeves, record)
    print("weights", flush=True)
    lines += weight_lines(times, bills, sleeves)
    print("difference", flush=True)
    lines.append(difference_line(returns, bills, sleeves))
    print("trials", flush=True)
    lines += trial_lines(returns, bills)
    lines.append(length_line(lines))
    lines += member_lines()
    lines.append(wealth_line(times, returns, bills, sleeves))
    print("factors", flush=True)
    try:
        from taker_flow_fade_study import factor_line

        lines.append(factor_line(record, datetime.now(UTC))[1])
    except Exception as e:  # noqa: BLE001 (a missing cache leaves the line out, and says so)
        print(f"no factor fit: {e}", flush=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True, default=_plain) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", flush=True)


def _plain(x: Any) -> Any:
    """A JSON form for a value that ``json`` can't write.

    Args:
        x: The value.

    Returns:
        A float for a NaN or a number type, or its string.
    """
    if isinstance(x, float) and math.isnan(x):
        return None
    return str(x)


if __name__ == "__main__":  # pragma: no cover
    main()
