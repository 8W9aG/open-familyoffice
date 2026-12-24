"""Screen the rejected strategies for a reverse that makes money after costs (#2267).

A strategy that loses money is a candidate for the reverse trade only if it loses before
its costs. The reverse pays the same costs again, so a loss that comes from costs doesn't
become a gain. This script reads the records in ``backtests/`` and runs no new trial.

A record gives three values for each period. r is the net return, and b is the bill return.
d is the trading cost in return units (``Run.drags``). The cash, 1 − Σw, earns
the bill. So the position's excess over the bills before costs is E = r + d − b = Σw(r_asset −
b). The reverse holds −w and pays the same d. Before any borrow fee, its excess over the bills
after costs is −E − d, and its sum is Σb − Σr − 2Σd.

The record doesn't keep Σd, but its "trading speed" check (#391) gives the share
s = Σd / (Σr + Σd). So Σd = s·Σr / (1 − s). The check rounds s to 1%, so the script keeps
the interval of Σd that the rounding allows. When the sum before costs isn't positive, the
check gives no share. Then the script reads the drags from the simulation cache (#3196), when
the cache holds the record's run. Otherwise it bounds Σd: at least the costs in currency
over the highest wealth, and at most −Σr.

A record is a candidate when two conditions hold at each end of the interval of Σd. E's
t-statistic is at or below :data:`T_LEVEL`. The reverse's summed excess after costs is above
zero. A record is out when either condition fails at the low end of Σd. Otherwise it is undecided.

The flips are one new family, "reversals". Its trial count is every record screened, not
only the candidates (#2267, step 2). Each candidate's reversed Sharpe ratio is deflated with
that count. The variance of the trials' Sharpe ratios is taken over the screened records'
reversed Sharpe ratios a year, because the records have different period lengths. A robust
variance gives a second DSR (:func:`robust_variance`).

Usage::

    uv run python scripts/reversal_screen.py

It writes :data:`OUT`, one line a screened record, and prints the counts.
"""

from __future__ import annotations

import json
import math
import re
import statistics
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import Any

from open_familyoffice.evaluation.stats.metrics import expected_max, psr

ROOT = Path(__file__).resolve().parents[1]
RECORDS = ROOT / "backtests"
OUT = ROOT / "docs" / "analyses" / "reversal-screen.jsonl"
REJECTED = "rejected"  # verdict.py's verdict for a strategy that fails
SPEED = "trading speed"  # harness_checks.speed's check
NOT_POSITIVE = "isn't positive"  # harness_checks.speed's text when the sum before costs is <= 0
SHARE = re.compile(r"take ([\d,]+)% of")  # harness_checks.speed's share, rounded to 1%
ROUNDING = 0.005  # half of the 1% to which the check rounds the share
T_LEVEL = -1.96  # this repo's choice: significant at 5%, two-sided, once the sign is flipped
MATCH = 1e-6  # a record keeps 7 significant digits: a cached return this near is the same
# this repo's choice: up to this share of periods may differ. A rerun at the record's time can
# read a few bars that the source revised later, such as the last days' closes.
REVISED = 0.001
MAD_TO_SD = 1.4826  # the normal's sd over its median absolute deviation
YEAR = 365.25 * 24 * 3600  # seconds in a year, for the periods a year


@dataclass(frozen=True)
class Costs:
    """The summed costs of a run in return units (Σd), or the interval that holds them.

    Attributes:
        low: The least value that the record allows.
        high: The largest value that the record allows.
        source: "check" (from the trading speed share), "cache" (the drags themselves) or
            "bounds" (from the costs in currency and the sum before costs).
    """

    low: float
    high: float
    source: str


@dataclass(frozen=True)
class Row:
    """One screened record.

    Attributes:
        id: The strategy.
        periods: The number of periods.
        years: The span, in years.
        gross: E's mean a period at the low and the high ends of the costs.
        t: E's t-statistic at the low and the high ends of the costs.
        costs: The summed costs.
        reversed: The reverse's summed excess over the bills after costs, at the high and the
            low ends of the costs.
        sharpe: The reverse's Sharpe ratio a year at the costs' midpoint.
        status: "candidate", "undecided" or "out".
        dsr: The reverse's deflated Sharpe ratio with the plain and the robust variance of
            the trials' Sharpe ratios (:func:`robust_variance`), for a candidate with cached
            drags, else None.
        trades: For the same candidates, the original's trades before costs
            (:func:`per_trade`), else None.
    """

    id: str
    periods: int
    years: float
    gross: tuple[float, float]
    t: tuple[float, float]
    costs: Costs
    reversed: tuple[float, float]
    sharpe: float
    status: str
    dsr: tuple[float, float] | None = None
    trades: tuple[int, float, float] | None = None


def costs_from_share(share: float, net: float) -> float:
    """Σd from the trading speed share s = Σd / (Σr + Σd).

    Args:
        share: The share, s, not 1.
        net: The summed net return, Σr.

    Returns:
        Σd = s·Σr / (1 − s).

    Examples:
        >>> round(costs_from_share(0.5, 1.0), 6)
        1.0
    """
    return share * net / (1 - share)


def from_check(reason: str, net: float) -> Costs | None:
    """Σd's interval from the trading speed check's text.

    Args:
        reason: The check's reason.
        net: The summed net return, Σr.

    Returns:
        The interval, or None when the sum before costs isn't positive, so the check gives
        no share.
    """
    found = SHARE.search(reason)
    if NOT_POSITIVE in reason or found is None:
        return None
    share = float(found.group(1).replace(",", "")) / 100
    ends = [costs_from_share(s, net) for s in (share - ROUNDING, share + ROUNDING) if s != 1]
    return Costs(max(0.0, min(ends)), max(ends), "check")


def bounds(returns: Sequence[float], in_currency: float) -> Costs:
    """Σd's interval when the sum before costs isn't positive and no cache holds the drags.

    Each cost in currency is d_t times the wealth before it, so their sum is at most Σd
    times the highest wealth. And Σr + Σd <= 0 gives Σd <= −Σr.

    Args:
        returns: The net returns, r.
        in_currency: The costs in currency as a share of the starting capital.

    Returns:
        The interval.
    """
    wealth, top = 1.0, 1.0
    for r in returns:
        wealth *= 1 + r
        top = max(top, wealth)
    low = in_currency / top
    return Costs(low, max(low, -math.fsum(returns)), "bounds")


def years(times: Sequence[str]) -> float:
    """The span of the times, in years.

    Args:
        times: ISO 8601 times, in order.

    Returns:
        The years from the first to the last.
    """
    first, last = datetime.fromisoformat(times[0]), datetime.fromisoformat(times[-1])
    return (last - first).total_seconds() / YEAR


def screen(name: str, returns: Sequence[float], bills: Sequence[float], costs: Costs,
           span: float) -> Row:  # fmt: skip
    """Screen one record.

    Args:
        name: The strategy.
        returns: The net returns, r.
        bills: The bill returns, b.
        costs: Σd or its interval.
        span: The span in years.

    Returns:
        The row, with no DSR yet.
    """
    n = len(returns)
    net, cash = math.fsum(returns), math.fsum(bills)
    excess = [r - b for r, b in zip(returns, bills, strict=True)]
    sd = statistics.stdev(excess) if n > 1 else 0.0
    gross = ((net + costs.low - cash) / n, (net + costs.high - cash) / n)
    se = sd / math.sqrt(n)
    t = (gross[0] / se, gross[1] / se) if se > 0 else (0.0, 0.0)
    flipped = (cash - net - 2 * costs.high, cash - net - 2 * costs.low)
    middle = (flipped[0] + flipped[1]) / 2 / n
    sharpe = middle / sd * math.sqrt(n / span) if sd > 0 and span > 0 else 0.0
    if t[0] > T_LEVEL or flipped[1] <= 0:  # fails even at the costs' low end
        status = "out"
    else:
        status = "candidate" if t[1] <= T_LEVEL and flipped[0] > 0 else "undecided"
    return Row(name, n, span, gross, t, costs, flipped, sharpe, status)


def reversed_returns(returns: Sequence[float], bills: Sequence[float],
                     drags: Sequence[float]) -> list[float]:  # fmt: skip
    """The reverse's excess over the bills after costs, each period: −E − d = b − r − 2d.

    Args:
        returns: The net returns, r.
        bills: The bill returns, b.
        drags: The costs of each period, d.

    Returns:
        The reverse's excess of each period.
    """
    return [b - r - 2 * d for r, b, d in zip(returns, bills, drags, strict=True)]


def deflated(values: Sequence[float], trials: int, variance: float, span: float) -> float:
    """The reverse's DSR, with SR₀ from a variance of yearly Sharpe ratios.

    Args:
        values: The reverse's excess of each period.
        trials: The trials in the family: every record screened.
        variance: The variance of the screened reverses' Sharpe ratios a year.
        span: The span of ``values`` in years.

    Returns:
        The DSR.
    """
    per_year = len(values) / span
    return psr(values, expected_max(trials, variance / per_year))


def cached_drags(record: Mapping[str, Any]) -> list[float] | None:
    """The drags of the record's own run, from the simulation cache, if it holds that run.

    Args:
        record: The record.

    Returns:
        The drags at the record's times, or None when no cache file is at the record's time,
        or its spec isn't the record's, or it lacks one of the record's times, or more than
        :data:`REVISED` of its returns differ from the record's. A rerun may hold a period
        more than the record, after the record's end.
    """
    from open_familyoffice.phases import simulated

    found = simulated.load("strategies", record["strategy"],
                           datetime.fromisoformat(record["run"]))  # fmt: skip
    if found is None or found.fingerprint != record["fingerprint"]:
        return None
    run = found.simulated.run
    at = {t: (r, d) for t, r, d in zip(run.times, run.returns, run.drags, strict=True)}
    pairs = [at.get(t) for t, _, _ in record["series"]]
    if any(p is None for p in pairs):
        return None
    rows = zip(pairs, record["series"], strict=True)
    moved = sum(abs(p[0] - r) > MATCH for p, (_, r, _) in rows)
    return [p[1] for p in pairs] if moved <= REVISED * len(pairs) else None


def costs_of(record: Mapping[str, Any], drags: Sequence[float] | None) -> Costs | None:
    """Σd of a record, from its drags, its trading speed check, or the bounds.

    Args:
        record: The record.
        drags: Its cached drags, or None.

    Returns:
        Σd or its interval, or None when the record has no trading speed check.
    """
    if drags is not None:
        total = math.fsum(drags)
        return Costs(total, total, "cache")
    check = next((c for c in record["checks"] if c["name"] == SPEED), None)
    if check is None:
        return None
    returns = [p[1] for p in record["series"]]
    found = from_check(check["reason"], math.fsum(returns))
    return found or bounds(returns, record["metrics"]["costs"])


def priced(records: Iterable[Mapping[str, Any]]) -> Iterable[Mapping[str, Any]]:
    """The rejected records with a trading speed check: price strategies, not bets.

    A bet's reverse is a lay or a NO at another price, not −w of the same return. So the
    screen leaves out the betting and contract records (#2267).

    Args:
        records: Every record.

    Returns:
        The records to screen.
    """
    for record in records:
        if (
            record.get("verdict") == REJECTED
            and record.get("series")
            and any(c["name"] == SPEED for c in record["checks"])
        ):
            yield record


def run(records: Iterable[Mapping[str, Any]],
        drags_of: Any = cached_drags) -> list[Row]:  # fmt: skip
    """Screen every rejected price record, then deflate each candidate whose drags are known.

    Args:
        records: Every record.
        drags_of: Gives a record's cached drags, or None (:func:`cached_drags`).

    Returns:
        The rows, in the records' order.
    """
    rows, kept, spells = [], {}, {}  # spells: each record, by id
    for record in priced(records):
        returns = [p[1] for p in record["series"]]
        costs = costs_of(record, None)
        drags = drags_of(record) if costs is None or costs.source == "bounds" else None
        if drags is not None:
            costs = costs_of(record, drags)
        span = years([p[0] for p in record["series"]])
        rows.append(screen(record["strategy"], returns, record["bills"], costs, span))
        kept[record["strategy"]] = (returns, record["bills"], drags, span)
        spells[record["strategy"]] = record
    sharpes = [r.sharpe for r in rows]
    variances = (statistics.pvariance(sharpes), robust_variance(sharpes)) if len(rows) > 1 else ()
    out = []
    for row in rows:
        returns, bills, drags, span = kept[row.id]
        if row.status == "candidate" and drags is None:  # the check gave its costs
            drags = drags_of(spells[row.id])
        if row.status == "candidate" and drags is not None and variances:
            values = reversed_returns(returns, bills, drags)
            row = replace(row, dsr=tuple(deflated(values, len(rows), v, span) for v in variances),
                          trades=per_trade(returns, bills, drags,
                                           spells[row.id].get("trades") or []))  # fmt: skip
        out.append(row)
    return out


def per_trade(returns: Sequence[float], bills: Sequence[float], drags: Sequence[float],
              spells: Sequence[Sequence[int]]) -> tuple[int, float, float]:  # fmt: skip
    """The original's trades before costs: their count, mean E summed over a trade, hit rate.

    Args:
        returns: The net returns, r.
        bills: The bill returns, b.
        drags: The costs of each period, d.
        spells: The first and the last period of each trade, as the record's ``trades``.

    Returns:
        The count, the mean of E summed over each trade, and the share of trades whose sum
        is above zero. (0, 0.0, 0.0) with no trade.
    """
    sums = [math.fsum(returns[i] + drags[i] - bills[i] for i in range(a, b + 1)) for a, b in spells]
    if not sums:
        return 0, 0.0, 0.0
    return len(sums), statistics.fmean(sums), sum(x > 0 for x in sums) / len(sums)


def robust_variance(values: Sequence[float]) -> float:
    """The variance from the median absolute deviation: (1.4826·MAD)².

    The reverses that costs ruin have Sharpe ratios near −10 a year. They make the plain
    variance, and so SR₀, large. This variance gives a second, lower SR₀, to show whether a
    candidate fails the DSR only because of them.

    Args:
        values: The Sharpe ratios.

    Returns:
        The variance. 1.4826 makes it the normal variance for normal values.

    Examples:
        >>> round(robust_variance([0.0, 1.0, 2.0, 100.0]), 4)
        2.1981
    """
    middle = statistics.median(values)
    return (MAD_TO_SD * statistics.median(abs(v - middle) for v in values)) ** 2


def main() -> None:
    """Screen the records in ``backtests/``, write :data:`OUT` and print the counts."""
    records = [json.loads(p.read_text()) for p in sorted(RECORDS.glob("*.json"))]
    rows = run(records, cached_drags)
    OUT.write_text("".join(json.dumps(asdict(r)) + "\n" for r in rows))
    counts = {s: sum(r.status == s for r in rows) for s in ("candidate", "undecided", "out")}
    print(f"screened {len(rows)} rejected price records: {counts}")
    for row in rows:
        if row.status != "out":
            print(f"{row.status}: {row.id} t={row.t[1]:.2f} reversed sum={row.reversed[0]:.3f}"
                  f"..{row.reversed[1]:.3f} sharpe={row.sharpe:.2f} dsr={row.dsr}")  # fmt: skip


if __name__ == "__main__":
    main()
