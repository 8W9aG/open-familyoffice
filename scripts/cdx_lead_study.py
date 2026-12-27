"""Does the CDX high yield index lead HYG, JNK and SPY? The runs of the paper (#4598).

The plan on #4598 fixed the six main tests before any of them ran. Each other run is a
diagnostic. The results go to ``papers/cdx-lead-credit-funds/results.jsonl``:

    uv run python scripts/cdx_lead_study.py --pull   # the funds' minute bars, about 3 minutes
    uv run python scripts/cdx_lead_study.py          # the study, under a minute

The study reads three inputs, and none is published. ``--raw`` is DTCC's daily files, which are on
the Modal Volume under ``dtcc-swaps/raw/``. ``--index`` is the daily bars of ``CDX-HY-5Y``, on
the Volume as ``observations/dtcc-swaps/CDX.NA.HY.jsonl``. ``--bars`` is where ``--pull`` puts
Alpha Vantage's bars, and it needs ALPHA_VANTAGE_API_KEY.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cdx_lead_measures as cm  # noqa: E402

from open_familyoffice.data.markets import alpha_vantage_intraday as av  # noqa: E402
from open_familyoffice.data.markets.alpha_vantage_prices import AV_DIVIDEND  # noqa: E402
from open_familyoffice.data.markets.credit import dtcc  # noqa: E402
from open_familyoffice.evaluation.stats.haircut import holm  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "cdx-lead-credit-funds" / "results.jsonl"
CACHE = Path.home() / ".cache" / "open-familyoffice" / "cdx-lead"
FUNDS = ("HYG", "JNK", "SPY")
COST = 1.0  # a trade in and out, in basis points: the quoted spread in the registry
DELAY = 15  # the minutes that US rules hold a block trade back
DELAYS = (0, 15, 30, 60)  # the diagnostic delays
LEVEL = 0.05  # the family's error rate
DRAWS = 2000  # the random orders of each power run
SEED = 4598
SPLIT = "2025-11-01"  # the first day of the second half
CRASH = "2025-04"  # the month that one diagnostic leaves out
STEP, REACH = 5, 60  # the lag curve's step and its largest lag, in minutes
FIRST_MONTH = date(2024, 9, 1)
WORKERS = 8

Row = dict[str, Any]


@dataclass(frozen=True)
class Data:
    """The aligned inputs.

    Attributes:
        days: The sessions that every market has, as YYYY-MM-DD.
        index: The index's prices, sessions by minutes.
        single: The same from the last trade alone, for the lag curve.
        last: The time of that trade, in minutes after the open.
        funds: Each fund's prices, sessions by minutes.
        daily: Each fund's daily table: signal, outcome, own day's return and overnight gap.
        dates: The signal's day of each row of the daily tables.
        late: The daily bars left out because they were not known by the next open.
    """

    days: list[str]
    index: cm.Array
    single: cm.Array
    last: cm.Array
    funds: dict[str, cm.Array]
    daily: dict[str, cm.Array]
    dates: list[str]
    late: int


def index_day(path: Path) -> tuple[str, list[float], list[float]]:
    """One day's usable trades of the on-the-run index, in its main version.

    Args:
        path: DTCC's file, named YYYY_MM_DD.zip.

    Returns:
        (the day, each trade's minutes after the fund's open, its price).
    """
    day = date.fromisoformat(path.stem.replace("_", "-"))
    newest = dtcc.on_the_run(day, dtcc.HIGH_YIELD)[0].isoformat()
    found = [p for p in dtcc.prints(dtcc.rows(path.read_bytes(), path.name), day)[dtcc.HIGH_YIELD]
             if p.maturity == newest]  # fmt: skip
    if not found:
        return day.isoformat(), [], []
    factor = statistics.mode(p.factor for p in found)
    found = [p for p in found if p.factor == factor]
    start = datetime(day.year, day.month, day.day, tzinfo=av.NEW_YORK).replace(
        hour=cm.OPEN // 60, minute=cm.OPEN % 60)  # fmt: skip
    at = [(datetime.fromisoformat(p.at) - start).total_seconds() / 60 for p in found]
    return day.isoformat(), at, [p.quote for p in found]


def fund_days(replies: Sequence[Mapping[str, Mapping[str, str]]]) -> dict[str, cm.Array]:
    """A fund's sessions, from its months of minute bars.

    Args:
        replies: Each month's bars, by start (``YYYY-MM-DD HH:MM:SS``, New York).

    Returns:
        Each session's prices (:func:`cdx_lead_measures.session`), by day.
    """
    days: dict[str, dict[int, tuple[float, float]]] = {}
    for reply in replies:
        for stamp, row in reply.items():
            minute = int(stamp[11:13]) * 60 + int(stamp[14:16]) - cm.OPEN
            if 0 <= minute < cm.MINUTES:
                bar = (float(row[av.FIELDS["Open"]]), float(row[av.FIELDS["Close"]]))
                days.setdefault(stamp[:10], {})[minute] = bar
    return {day: cm.session(bars) for day, bars in sorted(days.items())}


def daily_rows(bars: Sequence[Mapping[str, Any]], days: Mapping[str, Mapping[str, str]],
               other: Mapping[str, Mapping[str, str]] | None = None,
               ) -> tuple[list[str], list[list[float]], int]:  # fmt: skip
    """The daily test's observations for one fund.

    Args:
        bars: The index's daily bars, with ``change`` and ``known``.
        days: The fund's daily prices, by date.
        other: Another fund's, whose day and gap are two more controls.

    Returns:
        (the signal's days; the rows; the bars not known by the next open). A row has the
        index's move with its sign reversed, the next session's return from open to close, and
        each fund's return on the signal's day and its gap overnight, in basis points.
    """
    names = sorted(days)
    place = {name: i for i, name in enumerate(names)}
    dates, rows, late = [], [], 0
    for bar in bars:
        day, moved = bar["time"][:10], bar["values"].get("change")
        i = place.get(day)
        if moved is None or not i or i + 1 == len(names):
            continue
        following = names[i + 1]
        opens = datetime.fromisoformat(f"{following}T09:30").replace(tzinfo=av.NEW_YORK)
        if bar["values"]["known"] > opens.timestamp():
            late += 1
            continue
        row = [-moved, cm.BP * float(np.log(_price(days, following, "Close")
                                            / _price(days, following, "Open")))]  # fmt: skip
        for fund in (days, *([other] if other else [])):
            close = _price(fund, day, "Close")
            row += [_from(fund, names[i - 1], day, close),
                    _from(fund, day, following, _price(fund, following, "Open"))]  # fmt: skip
        dates.append(day)
        rows.append(row)
    return dates, rows, late


def _price(days: Mapping[str, Mapping[str, str]], day: str, name: str) -> float:
    """One of a day's prices, as traded.

    Args:
        days: A fund's daily prices.
        day: The day.
        name: "Open" or "Close".

    Returns:
        The price.
    """
    return float(days[day][av.FIELDS[name]])


def _from(days: Mapping[str, Mapping[str, str]], before: str, day: str, price: float) -> float:
    """The return from one close to a price of the next session, with that day's dividend.

    Args:
        days: A fund's daily prices.
        before: The day of the first close.
        day: The next session.
        price: Its price.

    Returns:
        The log return in basis points.
    """
    paid = float(days[day][AV_DIVIDEND])
    return cm.BP * float(np.log((price + paid) / _price(days, before, "Close")))


def table(data: Data, fund: str, horizon: str, keep: cm.Array | None = None) -> cm.Array:
    """One main test's observations.

    Args:
        data: The inputs.
        fund: The fund.
        horizon: "hour" or "day".
        keep: The rows to keep, or None for all of them.

    Returns:
        Sessions by slots by columns.
    """
    full = (data.daily[fund] if horizon == "day"
            else cm.hourly(data.index, data.funds[fund], DELAY))  # fmt: skip
    return full if keep is None else full[keep]


def main_lines(data: Data) -> list[Row]:
    """The six main tests, their sign rules, and their power.

    Args:
        data: The inputs.

    Returns:
        One ``main`` line and one ``power`` line a test.
    """
    tests = [(horizon, fund) for horizon in ("hour", "day") for fund in FUNDS]
    fits = {test: cm.fit(table(data, test[1], test[0])) for test in tests}
    adjusted = holm([fits[test].p for test in tests])
    strict = LEVEL / len(tests)
    lines = []
    for (horizon, fund), p in zip(tests, adjusted, strict=True):
        found, rows = fits[horizon, fund], table(data, fund, horizon)
        name = {"horizon": horizon, "fund": fund}
        rule = cm.sign_rule(rows, COST)
        full = cm.whole(rows)[0]
        lines.append({"experiment": "main", **name, **found.line(), "holm": p, "rule": rule,
                      "signal_sd": float(full[:, 0].std(ddof=1)),
                      "outcome_sd": float(full[:, 1].std(ddof=1))})  # fmt: skip
        slopes, errors = cm.shuffled(rows, DRAWS, SEED)
        least = cm.smallest(slopes, errors, strict, found.freedom)
        own = cm.own_smallest(found, strict)
        grid = [round(0.1 * k * own, 4) for k in range(21)]
        lines.append({"experiment": "power", **name, "smallest": least, "even": rule["even"],
                      "size": cm.power(slopes, errors, 0.0, LEVEL, found.freedom),
                      "at_even": cm.power(slopes, errors, rule["even"], strict, found.freedom),
                      "own_smallest": own,
                      "own_at_even": cm.own_power(found, rule["even"], strict),
                      "curve": [[b, cm.power(slopes, errors, b, strict, found.freedom),
                                 cm.own_power(found, b, strict)] for b in grid]})  # fmt: skip
    return lines


def diagnostic_lines(data: Data) -> list[Row]:  # long-function: one call a run, in a flat list
    """The runs that support no claim alone: delays, the reverse, SPY's control and the periods.

    Args:
        data: The inputs.

    Returns:
        One line a run.
    """
    lines: list[Row] = []

    def add(run: str, fund: str, horizon: str, rows: cm.Array, **more: Any) -> None:
        """Add one run's line.

        Args:
            run: The run's name.
            fund: The fund.
            horizon: "hour" or "day".
            rows: Its observations.
            more: More fields of the line.
        """
        lines.append({"experiment": "diagnostic", "run": run, "fund": fund, "horizon": horizon,
                      **cm.fit(rows).line(), **more})  # fmt: skip

    for fund in FUNDS:
        prices = data.funds[fund]
        for delay in DELAYS:
            forward = cm.hourly(data.index, prices, delay)
            add("delay", fund, "hour", forward, delay=delay, rule=cm.sign_rule(forward, COST))
            add("reverse", fund, "hour", cm.hourly(prices, data.index, delay), delay=delay)
        calm = ~np.char.startswith(np.array(data.days), CRASH)
        add("no delay, without April 2025", fund, "hour",
            cm.hourly(data.index, prices, 0)[calm])  # fmt: skip
        for delay in (0, DELAY):
            add("reverse, without April 2025", fund, "hour",
                cm.hourly(prices, data.index, delay)[calm], delay=delay)  # fmt: skip
        add("last trade", fund, "hour", cm.hourly(data.single, prices, DELAY))
        if fund != "SPY":
            add("with SPY", fund, "hour",
                cm.hourly(data.index, prices, DELAY, [data.funds["SPY"]]))  # fmt: skip
            add("with SPY", fund, "day", data.daily[f"{fund} with SPY"])
            add("SPY leads", fund, "hour", cm.hourly(data.funds["SPY"], prices, DELAY))
        for horizon, days in (("hour", data.days), ("day", data.dates)):
            when = np.array(days)
            outside = ~np.char.startswith(when, CRASH)
            for run, keep in (("first half", when < SPLIT), ("second half", when >= SPLIT),
                              ("without April 2025", outside)):  # fmt: skip
                add(run, fund, horizon, table(data, fund, horizon, keep))
    return lines


def curve_lines(data: Data) -> list[Row]:
    """The correlation of the index's and each fund's five-minute moves, at each lag.

    The control puts the fund's own price in the index's place, read only at the times of the
    index's trades. So a lag in the control comes from the times of the trades alone.

    Args:
        data: The inputs.

    Returns:
        Six lines a fund. They are the index, the control, and the share of the movement that
        comes early in each. Each has a line for all sessions and one outside April 2025.
    """
    calm = ~np.char.startswith(np.array(data.days), CRASH)
    lines = []
    for fund in FUNDS:
        prices = data.funds[fund]
        control = cm.sampled(prices, data.last)
        for name, keep in (("all", calm | True), ("without April 2025", calm)):
            share = cm.early_share(data.single[keep], control[keep], prices[keep], STEP,
                                   DRAWS, SEED)  # fmt: skip
            lines.append({"experiment": "early", "fund": fund, "sample": name, **share})
            for lead, first in (("index", data.single), ("control", control)):
                rows = cm.lag_curve(first[keep], prices[keep], STEP, REACH)
                lines.append({"experiment": "lags", "fund": fund, "lead": lead, "sample": name,
                              "rows": rows})  # fmt: skip
    return lines


def sample_line(data: Data) -> Row:
    """What the sample holds.

    Args:
        data: The inputs.

    Returns:
        The line.
    """
    return {"experiment": "sample", "sessions": len(data.days), "first": data.days[0],
            "last": data.days[-1], "daily": len(data.dates), "late": data.late,
            "age": float(np.nanmedian(np.arange(cm.MINUTES + 1) - data.last)),
            "priced": float(np.isfinite(data.index[:, cm.SLOTS]).mean()),
            "delay": DELAY, "cost": COST, "draws": DRAWS, "seed": SEED,
            "bound": float(stats.norm.isf(LEVEL / 12))}  # fmt: skip


def load(raw: Path, index: Path, bars: Path) -> Data:  # pragma: no cover (private inputs)
    """Read and align the inputs.

    Args:
        raw: The folder of DTCC's files.
        index: The index's daily bars.
        bars: The folder of the funds' bars.

    Returns:
        The data.
    """
    with ProcessPoolExecutor(WORKERS) as pool:
        trades = {d: (at, q) for d, at, q in pool.map(index_day, sorted(raw.glob("*.zip")),
                                                    chunksize=20)}  # fmt: skip
    funds = {f: fund_days([json.loads(p.read_text()) for p in sorted(bars.glob(f"{f}-2*.json"))])
             for f in FUNDS}  # fmt: skip
    days = sorted(d for d in set.intersection(*(set(f) for f in funds.values()))
                  if len(trades.get(d, ([], []))[0]) >= dtcc.LEAST)  # fmt: skip
    prices = {f: json.loads((bars / f"{f}-daily.json").read_text()) for f in FUNDS}
    lines = [json.loads(x) for x in index.read_text().splitlines()]
    daily, dates, late = {}, list[str](), 0
    for fund in FUNDS:
        dates, rows, late = daily_rows(lines, prices[fund])
        daily[fund] = np.array(rows)[:, None, :]
        if fund != "SPY":
            both = daily_rows(lines, prices[fund], prices["SPY"])[1]
            daily[f"{fund} with SPY"] = np.array(both)[:, None, :]
    return Data(days, np.array([cm.index_prices(*trades[d]) for d in days]),
                np.array([cm.index_prices(*trades[d], trades=1) for d in days]),
                np.array([cm.index_prices(trades[d][0], trades[d][0], trades=1) for d in days]),
                {f: np.array([funds[f][d] for d in days]) for f in FUNDS},
                daily, dates, late)  # fmt: skip


def pull(bars: Path) -> None:  # pragma: no cover (network)
    """Get the funds' minute bars and daily prices that ``bars`` lacks.

    Args:
        bars: The folder.
    """
    from labinacan.progress import Progress

    months = av.months(FIRST_MONTH, datetime.now(av.NEW_YORK).date())
    jobs = [(fund, month) for fund in FUNDS for month in ("daily", *months)]
    progress = Progress("Alpha Vantage replies", len(jobs))
    bars.mkdir(parents=True, exist_ok=True)
    for fund, month in jobs:
        progress.step()
        path = bars / f"{fund}-{month}.json"
        if path.exists():
            continue
        query = {"symbol": fund, "outputsize": "full"}
        if month == "daily":
            key, more = "Time Series (Daily)", {"function": "TIME_SERIES_DAILY_ADJUSTED"}
        else:
            key, more = "Time Series (1min)", {
                "function": "TIME_SERIES_INTRADAY", "interval": "1min", "month": month,
                "adjusted": "false", "extended_hours": "false"}  # fmt: skip
        reply = av.get(query | more)
        if key not in reply:
            raise SystemExit(f"{fund} {month}: no series")
        path.write_text(json.dumps(reply[key]))


def main() -> None:  # pragma: no cover (private inputs)
    """Pull the bars, or run the study and write its results."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pull", action="store_true", help="get the funds' minute bars, and stop")
    parser.add_argument("--raw", type=Path, default=CACHE / "raw")
    parser.add_argument("--index", type=Path, default=CACHE / "CDX.NA.HY.jsonl")
    parser.add_argument("--bars", type=Path, default=CACHE / "bars")
    args = parser.parse_args()
    if args.pull:
        pull(args.bars)
        return
    data = load(args.raw, args.index, args.bars)
    lines = [sample_line(data), *main_lines(data), *diagnostic_lines(data), *curve_lines(data)]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
