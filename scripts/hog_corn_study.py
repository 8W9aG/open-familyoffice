"""The results of the paper on ``hog-corn-ratio-low`` (#2820), from its record and its store.

Yahoo's continuous lean hog future, ``HE=F``, puts one contract after another with no
adjustment. So the day after each contract's last trading day carries the gap between two
contract months as a price move, and no trader could earn it. This study asks how much of
the rule's record those roll gaps give. It reads the recorded backtest,
``backtests/hog-corn-ratio-low.json``, and the strategy's local store (``backtest.py``
fills it). Then it runs the harness again, unchanged, on copies of the store's lines:

- ``raw``: the lines as stored. The study stops if this run differs from the record.
- ``hogs adjusted``: ``HE=F`` back-adjusted at each roll (:func:`adjusted`). Both the signal
  and the returns read the adjusted prices.
- ``both adjusted``: ``ZC=F`` back-adjusted at its rolls too.

These runs change no window and no threshold, so they are checks of one rule on cleaner
prices, not new trials of its family. The study also gives the rule's own positions the
adjusted returns (``returns adjusted``), so that the change of the returns and the change of
the signal can be read apart. It writes ``papers/hog-corn-ratio-low/results.jsonl``, one
JSON object a line, each with a ``kind``:

- ``record``: the verdict, the deflated Sharpe ratio, the split at the source's date, the
  factor loadings and the other numbers that the harness recorded.
- ``rolls``: the roll calendar, how many of the harness's suspect moves fall on it, and the
  rule's log return on the roll days.
- ``roll month``: Yahoo's mean roll gap of ``HE=F`` in each contract month.
- ``variant``: each run's table against ``HE`` held on the same prices.
- ``run``: each run of quarters in the market, raw and adjusted.
- ``season``: the quarters that the rule held, by calendar quarter.
- ``null``: the rule's quarters against random quarters, on raw and adjusted returns.
- ``paper trade``: the years that a paper trade needs to confirm each Sharpe ratio.
- ``path``: the growth of 1 at each month end, for the figures.

Run it after the record changes, then ``scripts/paper_figures.py``:

    uv run python scripts/backtest.py hog-corn-ratio-low
    uv run python scripts/hog_corn_study.py
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Sequence
from datetime import date, datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from hyg_lending_study import (  # noqa: E402
    PERIODS_A_YEAR,
    SEED,
    annual_sharpe,
    load,
    paper_years,
    paths,
    summary,
)

ROOT = Path(__file__).resolve().parents[1]
UNIT = "hog-corn-ratio-low"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
PAPER = ROOT / "papers" / UNIT
HOGS, CORN = "HE=F", "ZC=F"  # the store's symbols of the held and the read future
# The contract months of CME lean hogs (G J K M N Q V Z). The last trading day is the tenth
# business day of the contract month, so Yahoo's series rolls on the next trading day.
HOG_MONTHS = (2, 4, 5, 6, 7, 8, 10, 12)
HOG_LAST_DAY = 10  # the business day of the contract month on which a hog contract ends
# The contract months of CBOT corn (H K N U Z). The last trading day is the business day
# before the 15th of the contract month, so Yahoo's series rolls on the next trading day.
CORN_MONTHS = (3, 5, 7, 9, 12)
CORN_DAY = 15  # the day of the month before which a corn contract ends
PRICES = ("Open", "High", "Low", "Close", "Adj Close")  # the fields that a roll scales
NULL_START = date(2005, 7, 1)  # the first quarter in which the record's benchmark holds HE
DRAWS = 10000  # the random quarters' draws
BIN = 0.05  # the width of the null's histogram bins, in annual Sharpe ratio
VENUE, REGIME = "ibkr-us-stocks", "uk"  # backtest.py's defaults, as the record ran


def business_days(days: Sequence[date], year: int, month: int) -> list[date]:
    """The days of one month on which the series has a bar.

    A bar is missing on a holiday of the exchange, so the bars count its business days.

    Args:
        days: The series' days, in order.
        year: The year.
        month: The month.

    Returns:
        The month's days with a bar, in order.
    """
    return [d for d in days if d.year == year and d.month == month]


def hog_rolls(days: Sequence[date]) -> list[date]:
    """The days on which Yahoo's lean hog series moves to the next contract.

    Args:
        days: The series' days, in order.

    Returns:
        The first trading day after each contract's last trading day, in order.
    """
    out = []
    for year in sorted({d.year for d in days}):
        for month in HOG_MONTHS:
            bars = business_days(days, year, month)
            if len(bars) > HOG_LAST_DAY:
                out.append(bars[HOG_LAST_DAY])  # the bar after the tenth one
    return out


def corn_rolls(days: Sequence[date]) -> list[date]:
    """The days on which Yahoo's corn series moves to the next contract.

    Args:
        days: The series' days, in order.

    Returns:
        The first trading day on or after the 15th of each contract month, in order.
    """
    out = []
    for year in sorted({d.year for d in days}):
        for month in CORN_MONTHS:
            late = [d for d in business_days(days, year, month) if d.day >= CORN_DAY]
            if late:
                out.append(late[0])
    return out


def adjusted(lines: Sequence[dict[str, Any]], rolls: Sequence[date]) -> list[dict[str, Any]]:
    """A series' stored lines, back-adjusted at each roll.

    On a roll day, the open is the new contract's first price. So the gap from the last
    close to that open holds the difference between the two contracts. Each bar before the
    roll is scaled by the ratio of the open to the last close, so that the gap goes away.
    The roll day's move from its open to its close stays. The adjustment also drops the
    move of the old contract from its last close to the time of the new open, which a
    trader could have earned. That move is small next to the gap.

    Args:
        lines: The stored lines, in time order, each with a ``time`` and ``values``.
        rolls: The roll days.

    Returns:
        New lines, with each price field scaled.
    """
    days = [date.fromisoformat(line["time"][:10]) for line in lines]
    factor = np.ones(len(lines))
    for i in [k for k, d in enumerate(days) if d in set(rolls) and k > 0]:
        gap = lines[i]["values"]["Open"] / lines[i - 1]["values"]["Close"]
        factor[:i] *= gap  # a later roll scales every bar before it too
    out = []
    for line, f in zip(lines, factor, strict=True):
        values = dict(line["values"])
        for key in PRICES:
            if values.get(key) is not None:
                values[key] = values[key] * f
        out.append(dict(line) | {"values": values})
    return out


def harness_runs(record: dict) -> tuple[dict[str, dict], dict[str, list[date]]]:  # pragma: no cover
    """Run the harness on the store's lines, raw and adjusted, at the record's time.

    Args:
        record: The rule's recorded backtest.

    Returns:
        Each run's record, by name, and each future's roll days.

    Raises:
        SystemExit: The raw run differs from the record, so the store has changed.
    """
    from backtest import record as as_record

    from open_familyoffice import units
    from open_familyoffice.costs import VENUES
    from open_familyoffice.harness import Settings, evaluate
    from open_familyoffice.pullcache import CACHE
    from open_familyoffice.store import Store
    from open_familyoffice.strategies import records, targets_for

    registry = units.load()
    unit = registry.strategies[UNIT]
    data = records(registry, Store(Path(CACHE) / UNIT), [unit])
    by_symbol = {source.symbol: source for source in data}
    hogs, corn = by_symbol[HOGS], by_symbol[CORN]
    days = {s: [date.fromisoformat(x["time"][:10]) for x in data[by_symbol[s]]] for s in (HOGS, CORN)}
    rolls = {HOGS: hog_rolls(days[HOGS]), CORN: corn_rolls(days[CORN])}
    copies = {
        "raw": data,
        "hogs adjusted": data | {hogs: adjusted(data[hogs], rolls[HOGS])},
        "both adjusted": data | {hogs: adjusted(data[hogs], rolls[HOGS]),
                                 corn: adjusted(data[corn], rolls[CORN])},
    }  # fmt: skip
    at = datetime.fromisoformat(record["run"])
    settings = Settings(VENUES[VENUE], REGIME)
    out = {}
    for name, lines in copies.items():
        print(f"running the harness on {UNIT}, {name}", file=sys.stderr, flush=True)
        result = evaluate(registry, lines, unit, targets_for(unit), at, settings)
        out[name] = as_record(unit, result.to_dict(), at, registry)
    if out["raw"]["series"] != record["series"]:
        raise SystemExit("the raw run differs from the record: rerun backtest.py first")
    return out, rolls


def held_rows(trades: Sequence[Sequence[int]]) -> np.ndarray:
    """The rows on which the rule holds HE.

    Args:
        trades: Each spell in the market, as its first and last row.

    Returns:
        The rows' indices, in order.
    """
    return np.array([i for first, last in trades for i in range(first, last + 1)], dtype=int)


def quarter_of(day: date) -> str:
    """A day's calendar quarter, such as ``2006Q2``.

    Args:
        day: The day.
    """
    return f"{day.year}Q{(day.month - 1) // 3 + 1}"


def blocks(days: Sequence[date]) -> list[tuple[str, int, int]]:
    """The rule's holding periods: each quarter's rows, from its second row to the next first.

    The rule decides on the first bar of a quarter, and its position earns from the next
    row to the first row of the next quarter. So each row belongs to the quarter of the row
    before it.

    Args:
        days: The record's days.

    Returns:
        Each quarter's name, first row and last row, in order.
    """
    out: list[tuple[str, int, int]] = []
    for i in range(1, len(days)):
        q = quarter_of(days[i - 1])
        if out and out[-1][0] == q:
            out[-1] = (q, out[-1][1], i)
        else:
            out.append((q, i, i))
    return out


def record_line(record: dict, days: list[date]) -> dict:
    """The numbers that the harness recorded, with the verdict and the checks that warn.

    Args:
        record: The rule's recorded backtest.
        days: Its days.

    Returns:
        The ``record`` line.
    """
    metrics = record["metrics"]
    return {
        "kind": "record",
        "run": record["run"],
        "start": days[0].isoformat(),
        "end": days[-1].isoformat(),
        "periods": record["periods"],
        "verdict": record["verdict"],
        "dsr": metrics["dsr"],
        "trials": 1,
        "costs": metrics["costs"],
        "turnover": metrics["turnover"],
        "exposure": metrics["mean gross exposure"],
        "beta": metrics["beta, benchmark"],
        "beta, market": metrics["beta, market"],
        "capital efficiency": metrics["capital efficiency"],
        "exposure null p": metrics["exposure null p-value"],
        "factors": record["factors"],
        "split": record["out of sample"]["split"],
        "before": record["out of sample"]["before"],
        "after": record["out of sample"]["after"],
        "checks failed": sorted({c["name"] for c in record["checks"] if not c["passed"]}),
        "suspect ticks": sum(c["name"] == "bad tick" for c in record["checks"]),
    }


def suspect_days(record: dict) -> list[date]:
    """The days of the harness's suspect moves of HE, from the record's warnings.

    Args:
        record: The rule's recorded backtest.

    Returns:
        The days, in order.
    """
    out = []
    for check in record["checks"]:
        if check["name"] == "bad tick" and " bar " in check["reason"]:
            out.append(date.fromisoformat(check["reason"].split(" bar ")[1][:10]))
    return out


def variant_line(name: str, record: dict, rule: np.ndarray, hogs: np.ndarray,
                 bills: np.ndarray, days: list[date]) -> dict:  # fmt: skip
    """One run's table: the rule, and HE held on the same prices.

    Args:
        name: The run's name.
        record: Its harness record, or the raw record for ``returns adjusted``.
        rule: The rule's daily returns, net of costs.
        hogs: HE's daily returns, as the harness's benchmark holds it.
        bills: The bills' daily returns.
        days: The days.

    Returns:
        The ``variant`` line.
    """
    split = record["out of sample"]["split"]
    after = np.array([d > date.fromisoformat(split) for d in days])
    line = {"kind": "variant", "name": name, "rule": summary(rule, bills, days),
            "hogs": summary(hogs, bills, days),
            "rule after split": annual_sharpe(list((rule - bills)[after])),
            "hogs after split": annual_sharpe(list((hogs - bills)[after])),
            "mean excess": float((rule - hogs).mean())}  # fmt: skip
    if name != "returns adjusted":  # only a harness run has its own verdict and checks
        metrics = record["metrics"]
        line |= {"verdict": record["verdict"], "dsr": metrics["dsr"],
                 "exposure null p": metrics["exposure null p-value"],
                 "time in market": metrics["time in market"],
                 "spells": len(record["trades"]),
                 "checks failed": sorted({c["name"] for c in record["checks"]
                                          if not c["passed"]})}  # fmt: skip
    return line


def run_lines(trades: Sequence[Sequence[int]], series: dict[str, np.ndarray],
              days: list[date], rolled: np.ndarray) -> list[dict]:  # fmt: skip
    """Each run of quarters in the market, with its return raw and adjusted.

    Args:
        trades: The raw rule's spells in the market.
        series: The daily returns of ``rule`` and ``returns adjusted``.
        days: The days.
        rolled: Whether each row carries a hog roll.

    Returns:
        One ``run`` line a spell.
    """
    total = float(np.log1p(series["rule"]).sum())
    out = []
    for first, last in trades:
        part = slice(first, last + 1)
        raw = float(np.log1p(series["rule"][part]).sum())
        out.append({"kind": "run", "start": days[first].isoformat(),
                    "end": days[last].isoformat(), "days": last - first + 1,
                    "rolls": int(rolled[part].sum()),
                    "raw": math.expm1(raw), "adjusted":
                    math.expm1(float(np.log1p(series["returns adjusted"][part]).sum())),
                    "share of log return": raw / total})  # fmt: skip
    return out


def quarter_returns(values: np.ndarray, bills: np.ndarray,
                    spans: Sequence[tuple[str, int, int]]) -> tuple[np.ndarray, np.ndarray]:  # fmt: skip
    """The log return of each quarter, held and in bills.

    Args:
        values: The daily returns of HE.
        bills: The bills' daily returns.
        spans: The quarters, from :func:`blocks`.

    Returns:
        Each quarter's log return in HE, and in bills.
    """
    held = np.array([np.log1p(values[a : b + 1]).sum() for _, a, b in spans])
    cash = np.array([np.log1p(bills[a : b + 1]).sum() for _, a, b in spans])
    return held, cash


def sharpe_of(chosen: np.ndarray, held: np.ndarray, cash: np.ndarray) -> np.ndarray:
    """The annual Sharpe ratio over bills of quarterly holdings, one row of choices at a time.

    Args:
        chosen: Whether each path holds HE in each quarter, one path a row.
        held: Each quarter's log return in HE.
        cash: Each quarter's log return in bills.

    Returns:
        Each path's Sharpe ratio, from quarterly excess returns times √4.
    """
    excess = np.where(chosen, np.expm1(held) - np.expm1(cash), 0.0)
    sd = excess.std(axis=-1, ddof=1)
    return excess.mean(axis=-1) / np.where(sd > 0, sd, np.nan) * 2.0


def null_lines(chosen: np.ndarray, names: Sequence[str],
               returns: dict[str, tuple[np.ndarray, np.ndarray]]) -> list[dict]:  # fmt: skip
    """The rule's quarters against random quarters, with and without the season kept.

    The random paths hold HE in as many quarters as the rule does, before costs. A
    ``season`` path also holds it in as many first, second, third and fourth quarters of
    the year as the rule does. So it keeps any gain that the season alone gives.

    Args:
        chosen: Whether the rule held HE in each quarter.
        names: Each quarter's name.
        returns: Each series' quarterly log returns in HE and in bills, by name.

    Returns:
        One ``null`` line for each series and each kind of draw.
    """
    rng = np.random.default_rng(SEED)
    season = np.array([int(n[-1]) for n in names])
    draws = {"any": np.zeros((DRAWS, len(chosen)), dtype=bool),
             "season": np.zeros((DRAWS, len(chosen)), dtype=bool)}  # fmt: skip
    for k in range(DRAWS):
        draws["any"][k, rng.permutation(len(chosen))[: chosen.sum()]] = True
        for q in range(1, 5):
            slots = np.flatnonzero(season == q)
            picked = rng.permutation(slots)[: chosen[slots].sum()]
            draws["season"][k, picked] = True
    out = []
    for series, (held, cash) in returns.items():
        own = float(sharpe_of(chosen, held, cash))
        for kind, paths_ in draws.items():
            values = sharpe_of(paths_, held, cash)
            low = math.floor(values.min() / BIN) * BIN
            counts = np.histogram(values, bins=np.arange(low, values.max() + 2 * BIN, BIN))[0]
            out.append({"kind": "null", "series": series, "draws": kind, "count": DRAWS,
                        "quarters": len(chosen), "held": int(chosen.sum()), "rule": own,
                        "median": float(np.median(values)),
                        "at or above": float((values >= own).mean()),
                        "bin": BIN, "bins": [[round(low + BIN * i, 6), int(n)]
                                             for i, n in enumerate(counts)]})  # fmt: skip
    return out


def season_lines(chosen: np.ndarray, names: Sequence[str],
                 returns: dict[str, tuple[np.ndarray, np.ndarray]]) -> list[dict]:  # fmt: skip
    """The quarters that the rule held, and HE's mean quarter, by calendar quarter.

    Args:
        chosen: Whether the rule held HE in each quarter.
        names: Each quarter's name.
        returns: Each series' quarterly log returns in HE and in bills, by name.

    Returns:
        One ``season`` line a calendar quarter.
    """
    season = np.array([int(n[-1]) for n in names])
    out = []
    for q in range(1, 5):
        mask = season == q
        line = {"kind": "season", "quarter": q, "quarters": int(mask.sum()),
                "held": int(chosen[mask].sum())}  # fmt: skip
        for series, (held, _) in returns.items():
            line[f"{series} mean"] = float(np.expm1(held[mask]).mean())
            line[f"{series} held mean"] = float(np.expm1(held[mask & chosen]).mean())
            line[f"{series} out mean"] = float(np.expm1(held[mask & ~chosen]).mean())
        out.append(line)
    return out


def roll_lines(record: dict, raw: dict, rolls: dict[str, list[date]], hogs_lines: list[dict],
               rolled: np.ndarray, rows: np.ndarray) -> list[dict]:  # fmt: skip
    """The roll calendar's fit to the suspect moves, and the rule's return on roll days.

    Args:
        record: The rule's recorded backtest.
        raw: The raw run's daily returns of the ``rule`` and ``hogs``.
        rolls: Each future's roll days.
        hogs_lines: HE's stored lines, raw.
        rolled: Whether each row carries a hog roll.
        rows: The rows on which the rule holds HE.

    Returns:
        The ``rolls`` line, then one ``roll month`` line per contract month.
    """
    suspects = suspect_days(record)
    on = sum(d in set(rolls[HOGS]) for d in suspects)
    rule_log = np.log1p(raw["rule"])
    held_rolls = np.zeros(len(rolled), dtype=bool)
    held_rolls[rows] = True
    held_rolls &= rolled
    lines = [{"kind": "rolls", "hog rolls": len(rolls[HOGS]), "corn rolls": len(rolls[CORN]),
              "suspect moves": len(suspects), "suspect moves on rolls": on,
              "rows with a roll": int(rolled.sum()), "held rows with a roll":
              int(held_rolls.sum()), "rule log return": float(rule_log.sum()),
              "rule log return on held rolls": float(rule_log[held_rolls].sum()),
              "hogs log return on rolls": float(np.log1p(raw["hogs"])[rolled].sum())}]  # fmt: skip
    days = [date.fromisoformat(x["time"][:10]) for x in hogs_lines]
    index = {d: i for i, d in enumerate(days)}
    gaps: dict[int, list[float]] = {m: [] for m in HOG_MONTHS}
    for d in rolls[HOGS]:
        i = index[d]
        gaps[d.month].append(hogs_lines[i]["values"]["Open"]
                             / hogs_lines[i - 1]["values"]["Close"] - 1)  # fmt: skip
    for month, values in gaps.items():
        lines.append({"kind": "roll month", "month": month, "rolls": len(values),
                      "mean gap": float(np.mean(values)), "median gap": float(np.median(values)),
                      "share up": float(np.mean(np.array(values) > 0))})  # fmt: skip
    return lines


def study() -> list[dict]:  # pragma: no cover (harness)
    """Every result of the paper, in the order of ``results.jsonl``."""
    from open_familyoffice.pullcache import CACHE

    record = load(RECORD)
    runs, rolls = harness_runs(record)
    days = [date.fromisoformat(row[0][:10]) for row in record["series"]]
    bills = np.array(record["bills"])

    def column(name: str, k: int) -> np.ndarray:
        return np.array([row[k] for row in runs[name]["series"]])

    rule, hogs = column("raw", 1), column("raw", 2)
    # The harness sizes a future's position by its price, so a back-adjusted price changes
    # every row's return a little. Only the roll days' rows carry the gap.
    rolled = np.array([d in set(rolls[HOGS]) for d in days])
    gap = np.where(rolled, hogs - column("hogs adjusted", 2), 0.0)
    hogs_adj = hogs - gap
    rows = held_rows(record["trades"])
    # The rule's own positions, with the adjusted returns on the roll days that it holds.
    returns_adjusted = rule.copy()
    returns_adjusted[rows] -= gap[rows]
    series = {"rule": rule, "hogs": hogs, "returns adjusted": returns_adjusted,
              "rule, hogs adjusted": column("hogs adjusted", 1), "hogs adjusted": hogs_adj}  # fmt: skip
    lines = [record_line(record, days)]
    hogs_lines = [json.loads(x) for x in (Path(CACHE) / UNIT / "observations" / "yahoo-finance"
                                          / "HE%3DF.jsonl").read_text().splitlines()]  # fmt: skip
    lines += roll_lines(record, {"rule": rule, "hogs": hogs}, rolls, hogs_lines, rolled, rows)
    lines += [
        variant_line("raw", runs["raw"], rule, hogs, bills, days),
        variant_line("returns adjusted", runs["raw"], returns_adjusted, hogs_adj, bills, days),
        variant_line("hogs adjusted", runs["hogs adjusted"], series["rule, hogs adjusted"],
                     column("hogs adjusted", 2), bills, days),
        variant_line("both adjusted", runs["both adjusted"], column("both adjusted", 1),
                     column("both adjusted", 2), bills, days),
    ]  # fmt: skip
    lines += run_lines(record["trades"], series, days, rolled)
    spans = [b for b in blocks(days) if days[b[1]] >= NULL_START]
    names = [b[0] for b in spans]
    held_set = set(rows.tolist())
    chosen = np.array([a in held_set for _, a, _ in spans])
    returns = {"raw": quarter_returns(hogs, bills, spans),
               "adjusted": quarter_returns(hogs_adj, bills, spans)}  # fmt: skip
    lines += season_lines(chosen, names, returns)
    lines += null_lines(chosen, names, returns)
    sharpes = {"raw": summary(rule, bills, days)["sharpe"],
               "returns adjusted": summary(returns_adjusted, bills, days)["sharpe"]}  # fmt: skip
    lines += [{"kind": "paper trade", "series": k, "sharpe": v,
               "years": paper_years(v) if v > 0 else None} for k, v in sharpes.items()]  # fmt: skip
    keep = ("rule", "hogs", "returns adjusted", "hogs adjusted")
    return lines + paths({k: series[k] for k in keep}, days)


def main() -> None:  # pragma: no cover (harness)
    """Write the paper's results."""
    PAPER.mkdir(parents=True, exist_ok=True)
    lines = study()
    text = "".join(json.dumps(line, sort_keys=False) + "\n" for line in lines)
    (PAPER / "results.jsonl").write_text(text)
    for line in lines:
        if line["kind"] != "path":
            print(json.dumps({k: v for k, v in line.items() if k not in ("bins", "factors")}))
    print(f"{len(lines)} lines, {PERIODS_A_YEAR} periods a year")


if __name__ == "__main__":
    main()
