"""The results of the paper on ``hog-corn-ratio-low`` (#2820), from its record and its store.

Yahoo's continuous lean hog future, ``HE=F``, puts one contract after another with no
adjustment. So the day after each contract's last trading day carries the gap between two
contract months as a price move. No trader could earn it. This study asks how much of
the rule's record those roll gaps give. It reads the recorded backtest,
``backtests/hog-corn-ratio-low.json``, and the strategy's local store (``backtest.py``
fills it). Then it runs the harness again, unchanged, on copies of the store's lines:

- ``raw``: the lines as stored. The study stops if this run differs from the record.
- ``hogs adjusted``: ``HE=F`` back-adjusted at each roll (:func:`adjusted`). Both the signal
  and the returns read the adjusted prices.
- ``both adjusted``: ``ZC=F`` back-adjusted at its rolls too.

These runs change no window and no threshold. So they are checks of one rule on cleaner
prices, not new trials of its family. The study also gives the rule's own positions the
adjusted returns (``returns adjusted``). Then the change of the returns and the change of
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
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from hog_corn_rolls import CORN, HOG_MONTHS, HOGS, UNIT, harness_runs  # noqa: E402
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
RECORD = ROOT / "backtests" / f"{UNIT}.json"
PAPER = ROOT / "papers" / UNIT
NULL_START = date(2005, 7, 1)  # the first quarter in which the record's benchmark holds HE
DRAWS = 10000  # the random quarters' draws
BIN = 0.05  # the width of the null's histogram bins, in annual Sharpe ratio


def column(run: dict, k: int) -> np.ndarray:
    """One column of a run's series.

    Args:
        run: The run's record.
        k: 1 for the rule's returns, 2 for the benchmark's.
    """
    return np.array([row[k] for row in run["series"]])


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
    """The rule's holding periods: each quarter's rows, from its second row on.

    The rule decides on the first bar of a quarter. Its position earns from the next row
    to the first row of the next quarter. So each row belongs to the quarter of the row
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
    # The paper quotes these from the record, so the study copies them, not recomputes them.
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


def quarter_returns(
    values: np.ndarray, bills: np.ndarray, spans: Sequence[tuple[str, int, int]]
) -> tuple[np.ndarray, np.ndarray]:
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
            for key, part in (("mean", mask), ("held mean", mask & chosen),
                              ("out mean", mask & ~chosen)):  # fmt: skip
                # A season that the rule always or never held has no mean on one side.
                line[f"{series} {key}"] = float(np.expm1(held[part]).mean()) if part.any() else None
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
    for month, values in ((m, v) for m, v in gaps.items() if v):  # a month with no roll
        lines.append({"kind": "roll month", "month": month, "rolls": len(values),
                      "mean gap": float(np.mean(values)), "median gap": float(np.median(values)),
                      "share up": float(np.mean(np.array(values) > 0))})  # fmt: skip
    return lines


def quarter_lines(days: list[date], rows: np.ndarray, bills: np.ndarray, hogs: np.ndarray,
                  hogs_adj: np.ndarray) -> list[dict]:  # fmt: skip
    """The ``season`` and ``null`` lines, from the quarters after ``NULL_START``.

    Args:
        days: The record's days.
        rows: The rows on which the rule holds HE.
        bills: The bills' daily returns.
        hogs: HE's daily returns on Yahoo's prices.
        hogs_adj: HE's daily returns with the roll gaps taken out.

    Returns:
        The lines.
    """
    spans = [b for b in blocks(days) if days[b[1]] >= NULL_START]
    names = [b[0] for b in spans]
    held_set = set(rows.tolist())
    chosen = np.array([a in held_set for _, a, _ in spans])
    returns = {"raw": quarter_returns(hogs, bills, spans),
               "adjusted": quarter_returns(hogs_adj, bills, spans)}  # fmt: skip
    return season_lines(chosen, names, returns) + null_lines(chosen, names, returns)


def stored_hogs() -> list[dict]:  # pragma: no cover (the local store)
    """HE's stored lines, raw, from the strategy's local store."""
    from open_familyoffice.store.pullcache import CACHE

    path = Path(CACHE) / UNIT / "observations" / "yahoo-finance" / "HE%3DF.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines()]


def study() -> list[dict]:  # pragma: no cover (harness)
    """Every result of the paper, in the order of ``results.jsonl``."""
    record = load(RECORD)
    runs, rolls = harness_runs(record)
    days = [date.fromisoformat(row[0][:10]) for row in record["series"]]
    bills = np.array(record["bills"])

    rule, hogs = column(runs["raw"], 1), column(runs["raw"], 2)
    # The harness sizes a future's position by its price, so a back-adjusted price changes
    # every row's return a little. Only the roll days' rows carry the gap.
    rolled = np.array([d in set(rolls[HOGS]) for d in days])
    gap = np.where(rolled, hogs - column(runs["hogs adjusted"], 2), 0.0)
    hogs_adj = hogs - gap
    rows = held_rows(record["trades"])
    # The rule's own positions, with the adjusted returns on the roll days that it holds.
    returns_adjusted = rule.copy()
    returns_adjusted[rows] -= gap[rows]
    series = {"rule": rule, "hogs": hogs, "returns adjusted": returns_adjusted,
              "rule, hogs adjusted": column(runs["hogs adjusted"], 1),
              "hogs adjusted": hogs_adj}  # fmt: skip
    lines = [record_line(record, days)]
    lines += roll_lines(record, {"rule": rule, "hogs": hogs}, rolls, stored_hogs(), rolled, rows)
    lines += [
        variant_line("raw", runs["raw"], rule, hogs, bills, days),
        variant_line("returns adjusted", runs["raw"], returns_adjusted, hogs_adj, bills, days),
        variant_line("hogs adjusted", runs["hogs adjusted"], series["rule, hogs adjusted"],
                     column(runs["hogs adjusted"], 2), bills, days),
        variant_line("both adjusted", runs["both adjusted"], column(runs["both adjusted"], 1),
                     column(runs["both adjusted"], 2), bills, days),
    ]  # fmt: skip
    lines += run_lines(record["trades"], series, days, rolled)
    lines += quarter_lines(days, rows, bills, hogs, hogs_adj)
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
