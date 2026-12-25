"""Compute the results of the paper on ``buy-write-pre-fomc-high-vix`` (#4213).

It reads the committed record and the stored series that the backtest pulled, and writes
``results.jsonl`` in the paper's folder:

    uv run python scripts/backtest.py buy-write-pre-fomc-high-vix --as-of record
    uv run python scripts/buy_write_fomc_study.py

It rebuilds the rule's days and returns, and stops if one differs from the record. Every other
split is a diagnostic, and none is a new trial.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from collections.abc import Callable, Mapping, Sequence
from datetime import date, datetime
from functools import partial
from multiprocessing import get_context
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import buy_write_fomc_model as bm  # noqa: E402
from buy_write_fomc_runs import OWN, UNIT, VARIANTS, judged  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.evaluation.stats import metrics  # noqa: E402
from open_familyoffice.schedule import DAILY  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FAMILY = "pre-fomc-drift"
PARENT, PARENT_FIRST = "put-write-pre-fomc", "2007-01-05"  # the rule it revises, and its start
OUT = ROOT / "papers" / UNIT / "results.jsonl"
BXM, BXMD, SPY = "BXM", "BXMD", "SPY"
SPREADS = {BXM: 4.4, BXMD: 3.2, SPY: 1.0}  # basis points, as the registry states them
LAG, WINDOW = 2, 20  # the clock and the window that the rule trades on
FIRST, LAST = "2002-03-26", "2026-12-24"  # the record's first and last days
SPANS = {"unseen": ("1994-01-01", "2002-03-25"), "record": (FIRST, LAST),
         "all": ("1994-01-01", LAST)}  # fmt: skip
PARTS = {
    "2002 to March 2011": (FIRST, "2011-03-31"),
    "April 2011 to 2015": ("2011-04-01", "2015-12-31"),
    "2016 to 2019": ("2016-01-01", "2019-12-31"),
    "2020 to 2026": ("2020-01-01", LAST),
    "April 2011 to 2026": ("2011-04-01", LAST),
}
# The calendar gives the meeting of September 2003 two statement days (#2170), so the rule skipped
# it. Neither day counts as an event or as another day.
MISDATED = frozenset({"2003-09-15", "2003-09-16"})
KNOWN = ("2008-03-18", "2011-08-09")  # the gains that the thesis named before the test
WINDOWS = (5, 10, 15, 20, 30, 40, 60, 120)
LAGS = range(5)
TOP = 0.2  # the source's high group: the fifth of its events with the largest rise
DROPS = range(11)
DRAWS, SEED = 20_000, 0
TOLERANCE = 0.02  # basis points: the record keeps 7 decimals
Split = tuple[list[float], list[float]]


class Data:  # pragma: no cover (the local store)
    """The stored series, as excess returns by day.

    Attributes:
        returns: Each instrument's excess over bills by day, in basis points.
        events: The days with a scheduled statement, from 1994.
        vix: The VIX's closes.
    """

    def __init__(self) -> None:
        """Read the series from the shared store."""
        source = type(units.load().tickers["CBOE-BXM"].sources[0])
        store = Store(CACHE / "shared")

        def series(dataset: str, symbol: str, field: str) -> dict[str, float]:
            """One field of a series by day.

            Args:
                dataset: The dataset.
                symbol: The symbol.
                field: The field.
            """
            rows = store.records(source(dataset, symbol), DAILY)
            return {r["time"][:10]: r["values"][field] for r in rows if r["time"][:10] <= LAST}

        rates = series("fred", "DTB3", "value")
        self.returns = {
            BXM: bm.excess(series("cboe-indices", BXM, "Close"), rates),
            BXMD: bm.excess(series("cboe-indices", BXMD, "Close"), rates),
            SPY: bm.excess(series("yahoo-finance", SPY, "Adj Close"), rates),
        }
        self.vix = bm.Vix(series("fred", "VIXCLS", "value"))
        self.events = statement_days(store.records(source("macro-calendar", "fomc.statement"),
                                                   DAILY))  # fmt: skip


def statement_days(rows: Sequence[Mapping[str, Any]]) -> list[str]:
    """New York's day of each scheduled statement that the calendar holds, up to the last day.

    Args:
        rows: The calendar's rows.
    """
    zone = ZoneInfo("America/New_York")
    days = [datetime.fromisoformat(r["time"]).astimezone(zone).date().isoformat() for r in rows
            if r["values"]["scheduled"] and r["values"]["statement"]]  # fmt: skip
    return sorted(d for d in days if d <= LAST and d not in MISDATED)


def split(returns: Mapping[str, float], days: Sequence[str], high: Callable[[str], bool],
          span: tuple[str, str]) -> Split:  # fmt: skip
    """The returns on the high days and on the low days of a span.

    Args:
        returns: The returns by day.
        days: The days to split. A day with no return is left out.
        high: Whether a day is high.
        span: The span's first and last days.
    """
    out: Split = ([], [])
    for day in days:
        if span[0] <= day <= span[1] and day in returns:
            out[0 if high(day) else 1].append(returns[day])
    return out


def compared(groups: Split, *, tested: bool = False) -> dict[str, Any]:
    """Both groups' summaries and their gap.

    Args:
        groups: The high group and the low group.
        tested: Whether to draw the labels again, and to compare the ratios.
    """
    out: dict[str, Any] = {"high": bm.summary(groups[0]), "low": bm.summary(groups[1]),
                           "all": bm.summary([*groups[0], *groups[1]]),
                           **bm.gap(*groups)}  # fmt: skip
    if tested:
        out["p"] = bm.relabelled(*groups, DRAWS, SEED)
        out["ratio_gap"] = bm.ratio_gap(*groups, DRAWS, SEED)
    return out


def matched(record: Mapping[str, Any], returns: Mapping[str, float],
            days: Sequence[str]) -> dict[str, float]:  # fmt: skip
    """Check that the rebuilt days are the record's, and give the cost of a round trip.

    Args:
        record: The committed record.
        returns: The ticker's excess returns by day, before costs.
        days: The days on which the rebuilt rule holds the ticker.

    Returns:
        The costs of the entry and of the exit, as means in basis points.

    Raises:
        SystemExit: A day differs, or a held day's cost is not the same as the others'.
    """
    net = [bm.BP * (r[1] - b) for r, b in zip(record["series"], record["bills"], strict=True)]
    held = [i for i, e in enumerate(record["exposures"]) if e > 0]
    if [record["series"][i][0][:10] for i in held] != list(days):
        raise SystemExit("the rebuilt days differ from the record's")
    entry = [returns[d] - net[i] for d, i in zip(days, held, strict=True)]
    leave = [-net[i + 1] for i in held]
    for name, costs in (("entry", entry), ("exit", leave)):
        if max(costs) - min(costs) > 0.5:
            raise SystemExit(f"the {name}'s cost is not steady: {min(costs)} to {max(costs)}")
    rest = [v for i, v in enumerate(net) if i not in {*held, *(h + 1 for h in held)}]
    if max(map(abs, rest)) > TOLERANCE:
        raise SystemExit("the record has a return over bills on a day with no trade")
    return {"entry": statistics.fmean(entry), "exit": statistics.fmean(leave)}


def always(calendar: Sequence[str], returns: Mapping[str, float], days: Sequence[str],
           cost: Mapping[str, float]) -> list[float]:  # fmt: skip
    """The daily excess of a rule that holds the ticker on the given days, net of costs.

    Args:
        calendar: The days that it runs on.
        returns: The ticker's excess returns by day.
        days: The days held.
        cost: The costs of an entry and of an exit.
    """
    held = set(days)
    out, left = [], False
    for day in calendar:
        value = returns[day] - cost["entry"] if day in held else 0.0
        out.append((value - (cost["exit"] if left else 0.0)) / bm.BP)
        left = day in held
    return out


def implied(record: Mapping[str, Any], excess: Sequence[float], trials: int) -> float:
    """The variance of the trials' ratios that gives the record's deflated Sharpe ratio.

    Args:
        record: The committed record.
        excess: The rule's daily excess returns, from the record.
        trials: The family's trials.
    """
    low, high = 0.0, 0.01
    for _ in range(80):
        middle = (low + high) / 2
        if metrics.dsr(excess, trials, middle) > record["metrics"]["dsr"]:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def trial_rows(record: Mapping[str, Any],
               others: Mapping[str, Sequence[float]]) -> list[dict[str, Any]]:  # fmt: skip
    """The deflated Sharpe ratio of the rule and of its variants, by trial count.

    Args:
        record: The committed record.
        others: Each variant's daily excess on the record's days, net of costs.
    """
    registry = units.load().strategies
    family = [k for k, s in registry.items() if s.family == FAMILY or k == FAMILY]
    fomc = [k for k, s in registry.items() if any(d.symbol.startswith("fomc.")
                                                  for d in s.datasets)]  # fmt: skip
    own = [r[1] - b for r, b in zip(record["series"], record["bills"], strict=True)]
    variance = implied(record, own, len(family))
    counts = {"the family": len(family), "and the family's misaligned run": len(family) + 1,
              "every trial on FOMC days": len({*fomc, *family})}  # fmt: skip
    return [{"kind": "trials", "counted": said, "trials": n, "rule": name,
             "dsr": metrics.dsr(ex, n, variance),
             "sharpe": (metrics.sharpe_ratio(ex) or 0) * math.sqrt(252)}
            for said, n in counts.items()
            for name, ex in ((OWN, own), *others.items())]  # fmt: skip


def variants(data: Data, record: Mapping[str, Any], held: Sequence[str],
             cost: Mapping[str, float]) -> dict[str, list[float]]:  # fmt: skip # pragma: no cover
    """The daily excess of each variant of the rule, after costs unless its name says before.

    Args:
        data: The series.
        record: The committed record.
        held: The rule's days.
        cost: The costs of an entry and of an exit.
    """
    ran = [r[0][:10] for r in record["series"]]
    inside = [d for d in data.events if FIRST <= d <= LAST]
    low = [d for d in inside if d not in set(held)]
    later = [d for d in ran if d >= PARENT_FIRST]
    free = {"entry": 0.0, "exit": 0.0}
    out = {}
    for name in (BXM, BXMD, SPY):
        side = cost["entry"] + (SPREADS[name] - SPREADS[BXM]) / 2
        paid = {"entry": side, "exit": side}
        returns = data.returns[name]
        for said, days in (("filter", held), ("no filter", inside), ("low VIX only", low)):
            out[f"{name}, {said}"] = always(ran, returns, days, paid)
            out[f"{name}, {said}, before costs"] = always(ran, returns, days, free)
        for said, days in (("filter", held), ("no filter", inside)):
            out[f"{name} from 2007, {said}"] = always(later, returns, days, paid)
    returns = data.returns[BXMD]
    long = [d for d in sorted(returns) if d >= SPANS["all"][0]]
    events = [d for d in data.events if d >= long[0]]
    side = cost["entry"] + (SPREADS[BXMD] - SPREADS[BXM]) / 2
    for said, days in (("filter", [d for d in events if data.vix.high(d, LAG, WINDOW)]),
                       ("no filter", events)):  # fmt: skip
        out[f"BXMD from 1994, {said}"] = always(long, returns, days, {"entry": side, "exit": side})
    parent = json.loads((ROOT / "backtests" / f"{PARENT}.json").read_text(encoding="utf-8"))
    out["the parent"] = [r[1] - b for r, b in zip(parent["series"], parent["bills"], strict=True)]
    return out


def filter_rows(data: Data) -> list[dict[str, Any]]:  # pragma: no cover (the local store)
    """The high and low groups by instrument and span, on events and on other days.

    Args:
        data: The series.
    """
    rows = []
    events = set(data.events)

    def high(day: str) -> bool:
        """Whether the rule's filter is on.

        Args:
            day: The day.
        """
        return data.vix.high(day, LAG, WINDOW)

    for name, returns in data.returns.items():
        others = [d for d in sorted(returns) if d not in events | MISDATED]
        for label, span in (SPANS | PARTS).items():
            if name == BXM and label in ("unseen", "all"):
                continue
            tested = label in SPANS
            rows.append({"kind": "split", "asset": name, "span": label, "days": "statement",
                         **compared(split(returns, data.events, high, span),
                                    tested=tested)})  # fmt: skip
            if tested:
                rows.append({"kind": "split", "asset": name, "span": label, "days": "other",
                             **compared(split(returns, others, high, span))})  # fmt: skip
    later, early = (next(r for r in rows if r["asset"] == BXMD and r["days"] == "statement"
                         and r["span"] == span) for span in ("record", "unseen"))  # fmt: skip
    both = [d for d in data.events if d >= FIRST and d in data.returns[BXM]]
    pair = [[data.returns[k][d] for d in both] for k in (BXM, BXMD)]
    z = (later["gap"] - early["gap"]) / math.hypot(later["se"], early["se"])
    rows.append({"kind": "standin", "corr": float(np.corrcoef(*pair)[0, 1]),
                 "power": bm.power(later["gap"], early["se"]), "change_z": z})  # fmt: skip
    return rows


def clock_rows(data: Data) -> list[dict[str, Any]]:  # pragma: no cover (the local store)
    """The gap by the age of the VIX and by the window, and under the source's own measure.

    Args:
        data: The series.
    """
    rows = []
    returns = data.returns[BXM]
    for lag in LAGS:
        for window in WINDOWS:
            on = partial(data.vix.high, lag=lag, window=window)
            groups = split(returns, data.events, on, SPANS["record"])
            rows.append({"kind": "clock", "lag": lag, "window": window, **compared(groups)})
    days = [d for d in data.events if d >= FIRST and d in returns]
    same = [data.vix.high(d, LAG, WINDOW) == data.vix.high(d, 0, WINDOW) for d in days]
    rows.append({"kind": "agree", "same": sum(same), "days": len(same)})
    for name, span in ((BXM, "record"), (BXMD, "all"), (SPY, "all")):
        inside = [d for d in data.events if SPANS[span][0] <= d <= LAST and d in data.returns[name]]
        cut = float(np.quantile([data.vix.rise(d) for d in inside], 1 - TOP))
        groups = split(data.returns[name], inside, lambda d, c=cut: data.vix.rise(d) > c,
                       SPANS[span])  # fmt: skip
        rows.append({"kind": "source", "asset": name, "span": span, "cut": cut,
                     **compared(groups, tested=True)})  # fmt: skip
    return rows


def premium_rows(data: Data, held: Sequence[str],
                 skipped: Sequence[str]) -> list[dict[str, Any]]:  # fmt: skip
    """The buy-write's return on the rule's days, less its beta times SPY's.

    Args:
        data: The series.
        held: The rule's days.
        skipped: The statement days that it leaves out.
    """
    bxm, spy = data.returns[BXM], data.returns[SPY]
    common = [d for d in sorted(bxm) if d in spy]
    events = {*held, *skipped, *MISDATED}
    quiet = [d for d in common if d not in events and FIRST <= d <= LAST]
    place = {d: i for i, d in enumerate(common)}

    def beta(days: Sequence[str]) -> float:
        """The buy-write's beta to SPY on some days.

        Args:
            days: The days.
        """
        return bm.slope([bxm[d] for d in days], [spy[d] for d in days])

    fixed = {"other days": beta(quiet), "the held days": beta(held)}
    recent = {d: beta(common[place[d] - 20 : place[d]]) for d in held}
    rows = []
    for name in (*fixed, "the 20 days before"):
        of = {d: fixed.get(name, recent[d]) for d in held}
        rows.append({"kind": "premium", "beta_from": name, "beta": statistics.fmean(of.values()),
                     "equity": statistics.fmean(of[d] * spy[d] for d in held),
                     **bm.summary([bxm[d] - of[d] * spy[d] for d in held])})  # fmt: skip
    return rows


def event_rows(data: Data, held: Sequence[str], skipped: Sequence[str],
               cost: Mapping[str, float], years: float) -> list[dict[str, Any]]:  # fmt: skip
    """Concentration, costs, the length of a paper trade and each event, for the tables.

    Args:
        data: The series.
        held: The rule's days.
        skipped: The statement days that it leaves out.
        cost: The costs of an entry and of an exit.
        years: The record's length.
    """
    bxm = data.returns[BXM]
    trip = cost["entry"] + cost["exit"]
    gross, low = [bxm[d] for d in held], [bxm[d] for d in skipped]
    net = [g - trip for g in gross]
    rows: list[dict[str, Any]] = []
    for count in DROPS:
        fewer = bm.without_best(gross, count)
        both = bm.gap(fewer, bm.without_best(low, count))
        rows.append({"kind": "drop", "count": count, **compared((fewer, low)),
                     "both_gap": both["gap"], "both_t": both["t"],
                     "net": statistics.fmean(fewer) - trip})  # fmt: skip
    kept = [bxm[d] for d in held if d not in KNOWN]
    rows.append({"kind": "known", "days": list(KNOWN), **compared((kept, low), tested=True),
                 "net": statistics.fmean(kept) - trip})  # fmt: skip
    rows.append({"kind": "cost", **cost, "trip": trip, "net": bm.summary(net),
                 "every": bm.summary([v - trip for v in (*gross, *low)]),
                 "breakeven": statistics.fmean(gross) / 2,
                 "a_year": statistics.fmean(net) * len(net) / years})  # fmt: skip
    after = [d for d in held if d > "2019-12-31"]
    span = (date.fromisoformat(LAST) - date(2019, 12, 31)).days / bm.YEAR
    for name, values, a_year in (("the rule", net, len(net) / years),
                                 ("no filter", [v - trip for v in (*gross, *low)],
                                  (len(gross) + len(low)) / years),
                                 ("the rule after 2019", [bxm[d] - trip for d in after],
                                  len(after) / span)):  # fmt: skip
        rows.append({"kind": "length", "of": name, "a_year": a_year,
                     **bm.years_needed(values, a_year)})  # fmt: skip
    rows.append({"kind": "length", "of": "the gap",
                 "years": bm.years_for_gap(bm.summary(gross), bm.summary(low), years)})  # fmt: skip
    for day in data.events:
        if day >= SPANS["all"][0] and day in data.returns[BXMD]:
            rows.append({"kind": "event", "day": day, "high": data.vix.high(day, LAG, WINDOW),
                         **{k.lower(): round(v[day], 1) for k, v in data.returns.items()
                            if day in v}})  # fmt: skip
    return rows


def main() -> None:  # pragma: no cover (the local store)
    """Rebuild the rule, then write every row."""
    record = json.loads((ROOT / "backtests" / f"{UNIT}.json").read_text(encoding="utf-8"))
    data = Data()
    bxm = data.returns[BXM]
    inside = [d for d in data.events if FIRST <= d <= LAST and d in bxm]
    held = [d for d in inside if data.vix.high(d, LAG, WINDOW)]
    skipped = [d for d in inside if d not in held]
    cost = matched(record, bxm, held)
    years = (date.fromisoformat(LAST) - date.fromisoformat(FIRST)).days / bm.YEAR
    rows: list[dict[str, Any]] = [{
        "kind": "record", "run": record["run"], "verdict": record["verdict"], "held": len(held),
        "skipped": len(skipped), "years": years, "net": record["strategy, net"],
        "bills": record["buy and hold"], "dsr": record["metrics"]["dsr"]}]  # fmt: skip
    rows += filter_rows(data)
    rows += clock_rows(data)
    rows += premium_rows(data, held, skipped)
    rows += event_rows(data, held, skipped, cost, years)
    rows += trial_rows(record, variants(data, record, held, cost))
    with get_context("spawn").Pool(len(VARIANTS)) as pool:
        for row in pool.imap(judged, [(name, record["run"]) for name in VARIANTS]):
            print(f"judged {row['run']}", flush=True)
            rows.append(row)
    own = next(r for r in rows if r["kind"] == "harness" and r["run"] == OWN)
    if abs(own["dsr"] - record["metrics"]["dsr"]) > 1e-6 or own["verdict"] != record["verdict"]:
        raise SystemExit("the harness's own run differs from the record")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    print(f"wrote {len(rows)} rows to {OUT}")


if __name__ == "__main__":
    main()
