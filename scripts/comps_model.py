"""The pure parts of the comps study (``scripts/comps_study.py``, #1976).

It finds each firm's log P/S and log P/B at a quarter-end, from what was filed by then. Then
it fits the multiples with four kinds of comps: financial, industry, random and all firms. The
fit is the paper's Eq. 2.
"""

from __future__ import annotations

import math
import random
import statistics
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any

INDEX = "sp100"
K = 5  # the count of comps, fixed in advance (#1976)
CLIP = 3.0  # a standardised ratio is clipped to this many standard deviations
DRAWS = 200  # the random comps' draws each quarter
SEED = 0
FIRST, LAST = date(2010, 3, 31), date(2026, 9, 30)  # the quarter-ends tried
STALE = 456  # days: a 10-K value older than about 15 months is not used
PRICE_DAYS = 7  # days: the close used is the last one this near the quarter-end
YEAR_GAP = (300, 430)  # days between two annual period ends that count as consecutive
FINANCIAL = (6000, 6999)  # the paper leaves out these SIC codes
# The SIC divisions, by the first two digits. A firm with no other firm in its two-digit
# group takes its industry comps from its division.
DIVISIONS = ((1, 9), (10, 14), (15, 17), (20, 39), (40, 49), (50, 51), (52, 59), (60, 67),
             (70, 89), (91, 99))  # fmt: skip
SCALED = ("revenue", "operating_income", "net_income", "operating_cash_flow", "equity",
          "long_term_debt")  # fmt: skip # the ratios over assets
FIELDS = (*SCALED, "assets", "shares_diluted", "shares_outstanding")
MIN_SHARES = 1e6  # a share count below this was filed in thousands or millions, so it is not used
RATIOS = (*SCALED, "revenue_growth")
MULTIPLES = {"ps": "revenue", "pb": "equity"}  # each multiple, by the 10-K value it divides
METHODS = ("financial", "industry", "random", "all")


@dataclass(frozen=True)
class Filing:
    """One 10-K value as filed.

    Attributes:
        end: The period's end.
        known: When it became public.
        value: The value.
    """

    end: date
    known: datetime
    value: float


@dataclass(frozen=True)
class Firm:
    """A firm of the universe, with the series that the study reads.

    Attributes:
        ticker: Its ticker.
        cik: Its central index key.
        sic: Its SIC code today, or 0 when EDGAR gives none.
        member: Its membership bars: ``(time, member)``.
        closes: Its closes on the share basis of today, by day.
        splits: Its splits: ``(ex-date, ratio)``.
        filings: Each field's 10-K values.
    """

    ticker: str
    cik: str
    sic: int
    member: list[tuple[datetime, float]]
    closes: dict[date, float]
    splits: list[tuple[datetime, float]]
    filings: dict[str, list[Filing]]


def latest(filings: Sequence[Filing], at: datetime, stale: int = STALE) -> Filing | None:
    """The value of the newest period known by ``at``, in its newest vintage known by then.

    Args:
        filings: A field's values.
        at: The time of the reading.
        stale: Days after which a period's end is too old to use.

    Returns:
        The filing, or None when no period known by then ended in the last ``stale`` days.
    """
    known = [f for f in filings if f.known <= at]
    if not known:
        return None
    best = max(known, key=lambda f: (f.end, f.known))
    return best if (at.date() - best.end).days <= stale else None


def growth(filings: Sequence[Filing], at: datetime) -> float | None:
    """This year's value over the year before's, each as known at ``at``, less one.

    Args:
        filings: An annual field's values, such as revenue.
        at: The time of the reading.

    Returns:
        The growth, or None without a positive value a year before the latest.
    """
    now = latest(filings, at)
    if now is None:
        return None
    before = [f for f in filings if f.known <= at
              and YEAR_GAP[0] <= (now.end - f.end).days <= YEAR_GAP[1]]  # fmt: skip
    if not before:
        return None
    prior = max(before, key=lambda f: (f.end, f.known))
    return now.value / prior.value - 1 if prior.value > 0 else None


def split_factor(splits: Sequence[tuple[datetime, float]], after: datetime) -> float:
    """The product of the splits that went ex after ``after``.

    A share count filed at ``after``, times this, is on the share basis of today, which is
    the basis of the closes.

    Args:
        splits: ``(ex-date, ratio)``.
        after: The time of the count.

    Returns:
        The factor.
    """
    return math.prod(r for ex, r in splits if ex > after)


def close_at(closes: dict[date, float], day: date, days: int = PRICE_DAYS) -> float | None:
    """The last close on or before ``day``, no more than ``days`` before it.

    Args:
        closes: Closes by day.
        day: The day.
        days: How far back to look.

    Returns:
        The close, or None.
    """
    for back in range(days + 1):
        got = closes.get(day - timedelta(days=back))
        if got is not None:
            return got
    return None


def is_member(bars: Sequence[tuple[datetime, float]], at: datetime) -> bool:
    """Whether the newest membership bar at or before ``at`` says the firm is in the index.

    Args:
        bars: ``(time, member)``, in time order.
        at: The time.

    Returns:
        True for a member.
    """
    now = [m for t, m in bars if t <= at]
    return bool(now) and now[-1] > 0


def standardised(rows: Sequence[Sequence[float | None]], clip: float = CLIP) -> list[list[float]]:
    """Each column as z-scores across the rows, clipped, with a missing value at zero.

    Args:
        rows: One row a firm, one column a ratio. None is missing.
        clip: The bound of each z-score.

    Returns:
        The z-scores. A column with fewer than two values, or no spread, is all zero.
    """
    out = [[0.0] * len(r) for r in rows]
    for j in range(len(rows[0]) if rows else 0):
        got = [r[j] for r in rows if r[j] is not None]
        if len(got) < 2 or statistics.pstdev(got) == 0:
            continue
        mu, sd = statistics.fmean(got), statistics.pstdev(got)
        for i, r in enumerate(rows):
            if r[j] is not None:
                out[i][j] = max(-clip, min(clip, (r[j] - mu) / sd))
    return out


def nearest(z: Sequence[Sequence[float]], i: int, among: Sequence[int], k: int = K) -> list[int]:
    """The ``k`` rows of ``among`` nearest row ``i`` by Euclidean distance, ``i`` left out.

    Args:
        z: The standardised rows.
        i: The target's row.
        among: The rows that may be comps.
        k: How many.

    Returns:
        The comps' rows, nearest first; ties go to the lower row.
    """
    others = [j for j in among if j != i]
    return sorted(others, key=lambda j: (math.dist(z[i], z[j]), j))[:k]


def division(sic: int) -> int | None:
    """The SIC division of a code, by its first two digits.

    Args:
        sic: The SIC code.

    Returns:
        The division's index in :data:`DIVISIONS`, or None.
    """
    two = sic // 100
    return next((n for n, (lo, hi) in enumerate(DIVISIONS) if lo <= two <= hi), None)


def industry(sics: Sequence[int], i: int, among: Sequence[int]) -> list[int]:
    """Row ``i``'s industry comps: the others with its two-digit SIC, else its division.

    Args:
        sics: Each row's SIC code.
        i: The target's row.
        among: The rows that may be comps.

    Returns:
        The comps' rows, or every other row when its division has none.
    """
    others = [j for j in among if j != i]
    same = [j for j in others if sics[j] // 100 == sics[i] // 100]
    if same:
        return same
    near = [j for j in others if division(sics[j]) == division(sics[i])]
    return near or others


def r2(y: Sequence[float], estimate: Sequence[float]) -> float:
    """The paper's Eq. 2: one less the squared errors over the squares about the mean.

    Args:
        y: The log multiples.
        estimate: Their estimates.

    Returns:
        The R², which is negative when the estimate fits worse than the mean.
    """
    mean = statistics.fmean(y)
    total = sum((v - mean) ** 2 for v in y)
    return 1 - sum((v - e) ** 2 for v, e in zip(y, estimate, strict=True)) / total


def estimates(y: Sequence[float], comps: Callable[[int], Sequence[int]]) -> list[float]:
    """Each row's estimate: the mean of its comps' values.

    Args:
        y: The values.
        comps: Each row's comps.

    Returns:
        The estimates.
    """
    return [statistics.fmean(y[j] for j in comps(i)) for i in range(len(y))]


@dataclass(frozen=True)
class Row:
    """One firm at one quarter-end.

    Attributes:
        firm: The firm.
        ratios: Its ratios, in :data:`RATIOS` order; None where missing.
        logs: Its log multiples by name (:data:`MULTIPLES`), where positive.
    """

    firm: Firm
    ratios: list[float | None]
    logs: dict[str, float]


def share_count(got: dict[str, Filing | None]) -> Filing | None:
    """The share count of the market cap: diluted shares, else the cover page's count.

    The 10-K's weighted-average diluted shares count every class. The cover page's count
    (``dei``) keeps one class only, so it halves a firm with two. Some filers tag diluted
    shares in millions, such as McDonald's 721.9 for 2024: such a count is not used.

    Args:
        got: Each field's latest filing.

    Returns:
        The count's filing, or None.
    """
    for field in ("shares_diluted", "shares_outstanding"):
        found = got.get(field)
        if found is not None and found.value >= MIN_SHARES:
            return found
    return None


def row(firm: Firm, at: datetime) -> Row | None:
    """A firm's ratios and log multiples at a quarter-end, from what was filed by then.

    Args:
        firm: The firm.
        at: The quarter-end.

    Returns:
        The row, or None when the firm is not a member, is financial, or lacks a close,
        assets, revenue or a share count.
    """
    if not is_member(firm.member, at) or FINANCIAL[0] <= firm.sic <= FINANCIAL[1]:
        return None
    got = {f: latest(firm.filings[f], at) for f in FIELDS}
    close = close_at(firm.closes, at.date())
    assets, shares, revenue = got["assets"], share_count(got), got["revenue"]
    if close is None or None in (assets, shares, revenue) or assets.value <= 0:
        return None
    cap = shares.value * split_factor(firm.splits, shares.known) * close
    ratios: list[float | None] = [None if got[f] is None else got[f].value / assets.value
                                  for f in SCALED]  # fmt: skip
    ratios.append(growth(firm.filings["revenue"], at))
    logs = {name: math.log(cap / got[f].value) for name, f in MULTIPLES.items()
            if got[f] is not None and got[f].value > 0}  # fmt: skip
    return Row(firm, ratios, logs)


def quarter_ends(first: date = FIRST, last: date = LAST) -> list[date]:
    """The calendar quarter-ends from ``first`` to ``last``.

    Args:
        first: The first, a quarter-end.
        last: The last.

    Returns:
        The days.
    """
    ends = (date(y, m % 12 + 1, 1) - timedelta(days=1) if m < 12 else date(y, 12, 31)
            for y in range(first.year, last.year + 1) for m in (3, 6, 9, 12))  # fmt: skip
    return [d for d in ends if first <= d <= last]


def quarter(rows: Sequence[Row], name: str, rng: random.Random) -> dict[str, Any] | None:
    """One multiple's fit by each method in one quarter's cross-section.

    Args:
        rows: The quarter's rows.
        name: The multiple.
        rng: The random comps' generator.

    Returns:
        The R² of each method (:data:`METHODS`), the count of firms, the share of the
        financial comps in the target's two-digit SIC group, and that share among all other
        firms; None with fewer than ``K + 2`` firms.
    """
    have = [r for r in rows if name in r.logs]
    if len(have) < K + 2:
        return None
    # The ratios are standardised over every firm of the quarter, so both multiples use the
    # same distances. A firm with no P/B is still in the scale, but is never a P/B comp.
    z = standardised([r.ratios for r in rows])
    index = [rows.index(r) for r in have]
    zz = [z[i] for i in index]
    y = [r.logs[name] for r in have]
    sics = [r.firm.sic for r in have]
    among = range(len(have))
    near = {i: nearest(zz, i, among) for i in among}
    same = [sics[j] // 100 == sics[i] // 100 for i in among for j in near[i]]
    draws = []  # the null: the R² of K random comps, over many draws
    for _ in range(DRAWS):
        picks = {i: rng.sample([j for j in among if j != i], K) for i in among}
        draws.append(r2(y, estimates(y, picks.__getitem__)))
    return {
        "firms": len(have),
        "financial": r2(y, estimates(y, near.__getitem__)),
        "industry": r2(y, estimates(y, lambda i: industry(sics, i, among))),
        "random": statistics.fmean(draws),
        "all": r2(y, estimates(y, lambda i: [j for j in among if j != i])),
        "same_industry": statistics.fmean(same),
        "same_industry_random": statistics.fmean(
            sics[j] // 100 == sics[i] // 100 for i in among for j in among if j != i
        ),
    }


def missing(rows: Sequence[Row]) -> dict[str, float]:
    """The share of rows that miss each ratio.

    Args:
        rows: The rows.

    Returns:
        The share by ratio (:data:`RATIOS`).
    """
    return {n: sum(r.ratios[j] is None for r in rows) / len(rows) for j, n in enumerate(RATIOS)}


def summary(lines: Sequence[dict[str, Any]], name: str) -> dict[str, Any]:
    """One multiple's mean and median R² by method over the quarters, with the span.

    Args:
        lines: The quarter lines of all multiples.
        name: The multiple.

    Returns:
        The summary line.
    """
    mine = [x for x in lines if x["multiple"] == name]
    return {
        "kind": "summary", "multiple": name, "quarters": len(mine),
        "first": mine[0]["at"], "last": mine[-1]["at"],
        "mean_firms": statistics.fmean(x["firms"] for x in mine),
        **{m: statistics.fmean(x[m] for x in mine) for m in METHODS},
        **{f"{m}_median": statistics.median(x[m] for x in mine) for m in METHODS},
        "financial_beats_industry": statistics.fmean(x["financial"] > x["industry"] for x in mine),
        "same_industry": statistics.fmean(x["same_industry"] for x in mine),
        "same_industry_random": statistics.fmean(x["same_industry_random"] for x in mine),
    }  # fmt: skip
