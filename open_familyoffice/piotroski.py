"""Piotroski's (2000) point-in-time F-score screen on ``sec-xbrl`` (#811).

Computes nine binary accounting signals from SEC XBRL filings strictly as filed. Sums them
with unit weights into ``F_SCORE`` (0 to 9). Cuts the cheap universe on the prior year's
book-to-market distribution with no look-ahead, and assigns size terciles.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, datetime

from open_familyoffice.actions import CLOSE, SPLIT
from open_familyoffice.store import KNOWN, Bar

# Annual flows and balances read from sec-xbrl (#589, #811).
XBRL_FIELDS = (
    "net_income", "assets", "operating_cash_flow", "long_term_debt", "current_assets",
    "current_liabilities", "shares_outstanding", "shares_diluted", "revenue", "cogs", "equity",
)  # fmt: skip
DEFAULT_BM_QUANTILE = 0.80  # top book-to-market quintile, cut on the prior year's distribution
DEFAULT_HIGH_SCORE = 8  # Piotroski (2000) high F-score threshold (8-9)
DEFAULT_LOW_SCORE = 1  # Piotroski (2000) low F-score threshold (0-1)
BALANCE_MATCH_DAYS = 10  # tolerance matching an annual flow to its fiscal-year-end balance
YEAR_MIN_DAYS = 300  # minimum gap between consecutive fiscal year-ends
YEAR_MAX_DAYS = 430  # maximum gap between consecutive fiscal year-ends
SHARE_YEAR_MIN = 270  # minimum gap between consecutive cover-page share readings
SHARE_YEAR_MAX = 455  # maximum gap between consecutive cover-page share readings
PRIOR_YEAR_DAYS = 365  # lag for the prior year's book-to-market quintile cutoff
TERCILES = ("small", "medium", "large")
SURVIVORSHIP_WARNING = (
    "Survivorship warning: Yahoo Finance omits delisted stocks. Low F-score firms are more "
    "than five times as likely to delist (Piotroski, 2000), so missing delistings flatter "
    "long-only returns and depress long-short returns."
)


@dataclass(frozen=True)
class Score:
    """Piotroski's point-in-time F-score and valuation metrics for one company.

    Attributes:
        ticker: Company ticker id, or empty when evaluated without one.
        period_end: Latest fiscal year-end date scored.
        roa: 1 if ``net_income_t / assets_{t-1} > 0``, else 0.
        cfo: 1 if ``operating_cash_flow_t / assets_{t-1} > 0``, else 0.
        delta_roa: 1 if ``ROA_t > ROA_{t-1}``, else 0.
        accrual: 1 if ``CFO_t > ROA_t``, else 0.
        delta_lever: 1 if ``long_term_debt / avg_assets`` fell year-over-year, else 0.
        delta_liquid: 1 if ``current_assets / current_liabilities`` rose year-over-year, else 0.
        eq_offer: 1 if split-adjusted shares outstanding did not increase year-over-year, else 0.
        delta_margin: 1 if gross margin ``(revenue - cogs) / revenue`` rose, else 0.
        delta_turn: 1 if asset turnover ``revenue_t / assets_{t-1}`` rose, else 0.
        score: Unit-weighted sum of the nine binary signals (0 to 9).
        price: Latest close known at evaluation, or None.
        shares: Latest positive share count as filed, or None.
        market_cap: ``price * shares`` when both exist and are positive, else None.
        book_to_market: ``equity / market_cap`` when equity and market_cap exist, else None.
        cheap: Whether ``book_to_market`` meets the prior year's top-quintile cutoff, or None.
        size_tercile: ``small``, ``medium`` or ``large`` by market cap, or None.
    """

    ticker: str
    period_end: date
    roa: int
    cfo: int
    delta_roa: int
    accrual: int
    delta_lever: int
    delta_liquid: int
    eq_offer: int
    delta_margin: int
    delta_turn: int
    score: int
    price: float | None = None
    shares: float | None = None
    market_cap: float | None = None
    book_to_market: float | None = None
    cheap: bool | None = None
    size_tercile: str | None = None


def _by_date(bars: Sequence[Bar]) -> dict[date, float]:
    """Map each bar's period-end date to its numeric ``value``.

    Args:
        bars: Stored ``sec-xbrl`` bars, in time order.

    Returns:
        Mapping from period-end date to float value.
    """
    return {
        date.fromisoformat(bar.time[:10]): float(bar.values["value"])
        for bar in bars
        if "value" in bar.values
    }


def _latest(bars: Sequence[Bar]) -> float | None:
    """The newest bar's ``value``, or None when no bar carries one.

    Args:
        bars: Stored ``sec-xbrl`` bars, in time order.

    Returns:
        Latest float value, or None.
    """
    for bar in reversed(bars):
        if "value" in bar.values:
            return float(bar.values["value"])
    return None


def _match_balance(balances: Mapping[date, float], target: date) -> float | None:
    """Find the balance-sheet value for ``target`` fiscal year end.

    Args:
        balances: Balance-sheet values keyed by period-end date.
        target: Annual flow's period-end date.

    Returns:
        Exact match or closest balance within :data:`BALANCE_MATCH_DAYS` days, else None.
    """
    if target in balances:
        return balances[target]
    candidates = [
        (abs((day - target).days), day > target, val)
        for day, val in balances.items()
        if abs((day - target).days) <= BALANCE_MATCH_DAYS
    ]
    return min(candidates)[2] if candidates else None


def _prior_year_date(dates: Sequence[date], current: date) -> date | None:
    """Find the most recent fiscal year-end roughly one year before ``current``.

    Args:
        dates: Candidate period-end dates.
        current: Reference fiscal year-end date.

    Returns:
        Latest date within ``[YEAR_MIN_DAYS, YEAR_MAX_DAYS]`` before ``current``, or None.
    """
    valid = [d for d in dates if YEAR_MIN_DAYS <= (current - d).days <= YEAR_MAX_DAYS]
    return max(valid) if valid else None


def _split_factor(price_bars: Sequence[Bar], after_day: date, up_to_day: date) -> float:
    """Cumulative stock-split factor on bars with ``after_day < bar_date <= up_to_day``.

    Args:
        price_bars: Price bars visible at evaluation (strictly no future bars).
        after_day: Exclusive start date.
        up_to_day: Inclusive end date.

    Returns:
        Product of positive ``Stock Splits`` ratios in the interval, or ``1.0``.
    """
    factor = 1.0
    for bar in price_bars:
        ratio = bar.values.get(SPLIT, 0.0)
        if ratio <= 0.0:
            continue
        day = date.fromisoformat(bar.time[:10])
        if after_day < day <= up_to_day:
            factor *= float(ratio)
    return factor


def _eq_offer(by_field: Mapping[str, Sequence[Bar]], price_bars: Sequence[Bar]) -> int | None:
    """Compute ``EQ_OFFER`` (1 if no new equity issued year-over-year, else 0).

    Args:
        by_field: Point-in-time ``sec-xbrl`` bars keyed by field name.
        price_bars: Price bars known at evaluation, used for split adjustment.

    Returns:
        1 if shares did not increase, 0 if shares increased, or None when unavailable.
    """
    for field, lo, hi in (
        ("shares_outstanding", SHARE_YEAR_MIN, SHARE_YEAR_MAX),
        ("shares_diluted", YEAR_MIN_DAYS, YEAR_MAX_DAYS),
    ):
        series = {d: v for d, v in _by_date(by_field.get(field, ())).items() if v > 0.0}
        if len(series) < 2:
            continue
        curr_day = max(series)
        candidates = [
            (abs((curr_day - d).days - PRIOR_YEAR_DAYS), d)
            for d in series
            if lo <= (curr_day - d).days <= hi
        ]
        if not candidates:
            continue
        prev_day = min(candidates)[1]
        adjusted_prev = series[prev_day] * _split_factor(price_bars, prev_day, curr_day)
        return int(series[curr_day] <= adjusted_prev)
    return None


def _latest_shares(by_field: Mapping[str, Sequence[Bar]]) -> float | None:
    """Latest positive share count: ``shares_outstanding``, else ``shares_diluted``.

    Args:
        by_field: Point-in-time ``sec-xbrl`` bars keyed by field name.

    Returns:
        Positive share count, or None when unavailable.
    """
    for field in ("shares_outstanding", "shares_diluted"):
        val = _latest(by_field.get(field, ()))
        if val is not None and val > 0.0:
            return val
    return None


def _latest_close(price_bars: Sequence[Bar]) -> float | None:
    """Latest positive ``Close`` from ``price_bars``, or None.

    Args:
        price_bars: Price bars in time order.

    Returns:
        Latest positive close price, or None.
    """
    for bar in reversed(price_bars):
        close = bar.values.get(CLOSE)
        if close is not None and close > 0.0:
            return float(close)
    return None


def _flow_pair(
    by_field: Mapping[str, Sequence[Bar]],
) -> tuple[date, date, dict[str, dict[date, float]]] | None:
    """Find the newest consecutive pair of fiscal years with all four annual flows.

    Args:
        by_field: Point-in-time ``sec-xbrl`` bars keyed by field name.

    Returns:
        ``(d_t, d_prev, flows_by_name)`` or None when two consecutive filings lack data.
    """
    names = ("net_income", "operating_cash_flow", "revenue", "cogs")
    flows = {name: _by_date(by_field.get(name, ())) for name in names}
    common = sorted(
        flows["net_income"].keys()
        & flows["operating_cash_flow"].keys()
        & flows["revenue"].keys()
        & flows["cogs"].keys()
    )
    for d_t in reversed(common):
        d_prev = _prior_year_date(common, d_t)
        if d_prev is not None:
            return d_t, d_prev, flows
    return None


def _balances_for(
    by_field: Mapping[str, Sequence[Bar]], d_t: date, d_prev: date
) -> tuple[float, float, float, float, float, float, float, float, float] | None:
    """Match required assets, debt, current assets, and current liabilities across three years.

    Args:
        by_field: Point-in-time ``sec-xbrl`` bars keyed by field name.
        d_t: Current fiscal year-end date.
        d_prev: Prior fiscal year-end date.

    Returns:
        ``(a_t, a_1, a_2, debt_t, debt_prev, ca_t, ca_prev, cl_t, cl_prev)`` or None.
    """
    assets = _by_date(by_field.get("assets", ()))
    d_prev2 = _prior_year_date(sorted(assets), d_prev)
    if d_prev2 is None:
        return None
    a_t, a_1, a_2 = (
        _match_balance(assets, d_t),
        _match_balance(assets, d_prev),
        _match_balance(assets, d_prev2),
    )
    if a_t is None or a_1 is None or a_2 is None or a_1 <= 0.0 or a_2 <= 0.0:
        return None
    if (a_t + a_1) <= 0.0 or (a_1 + a_2) <= 0.0:
        return None
    debt = _by_date(by_field.get("long_term_debt", ()))
    ca = _by_date(by_field.get("current_assets", ()))
    cl = _by_date(by_field.get("current_liabilities", ()))
    vals = (
        _match_balance(debt, d_t),
        _match_balance(debt, d_prev),
        _match_balance(ca, d_t),
        _match_balance(ca, d_prev),
        _match_balance(cl, d_t),
        _match_balance(cl, d_prev),
    )
    if any(v is None for v in vals) or vals[4] <= 0.0 or vals[5] <= 0.0:  # type: ignore[operator]
        return None
    return (a_t, a_1, a_2, vals[0], vals[1], vals[2], vals[3], vals[4], vals[5])  # type: ignore[return-value]


def evaluate(
    by_field: Mapping[str, Sequence[Bar]],
    *,
    ticker: str = "",
    price: float | None = None,
    price_bars: Sequence[Bar] = (),
) -> Score | None:
    """Evaluate Piotroski's nine binary F-score signals from point-in-time XBRL bars.

    Args:
        by_field: Point-in-time ``sec-xbrl`` bars keyed by field name.
        ticker: Optional ticker label for the result.
        price: Optional latest share price; defaults to latest positive close in ``price_bars``.
        price_bars: Optional price bars known at evaluation.

    Returns:
        The company's :class:`Score`, or None when any required input is missing or non-positive.
    """
    pair = _flow_pair(by_field)
    if pair is None:
        return None
    d_t, d_prev, flows = pair
    bal = _balances_for(by_field, d_t, d_prev)
    rev_t, rev_prev = flows["revenue"][d_t], flows["revenue"][d_prev]
    eq_offer = _eq_offer(by_field, price_bars)
    if bal is None or rev_t <= 0.0 or rev_prev <= 0.0 or eq_offer is None:
        return None
    # Score all nine Piotroski (2000) binary signals strictly from point-in-time filings.
    a_t, a_1, a_2, debt_t, debt_prev, ca_t, ca_prev, cl_t, cl_prev = bal
    roa_t, roa_prev = flows["net_income"][d_t] / a_1, flows["net_income"][d_prev] / a_2
    cfo_t = flows["operating_cash_flow"][d_t] / a_1
    margin_t = (rev_t - flows["cogs"][d_t]) / rev_t
    margin_prev = (rev_prev - flows["cogs"][d_prev]) / rev_prev
    vals = (
        int(roa_t > 0.0),
        int(cfo_t > 0.0),
        int(roa_t > roa_prev),
        int(cfo_t > roa_t),
        int((debt_t / ((a_t + a_1) / 2.0)) < (debt_prev / ((a_1 + a_2) / 2.0))),
        int((ca_t / cl_t) > (ca_prev / cl_prev)),
        eq_offer,
        int(margin_t > margin_prev),
        int((rev_t / a_1) > (rev_prev / a_2)),
    )
    px = price if price is not None else _latest_close(price_bars)
    shares = _latest_shares(by_field)
    mcap = (px * shares) if (px is not None and px > 0.0 and shares is not None) else None
    equity = _latest(by_field.get("equity", ()))
    bm = (equity / mcap) if (equity is not None and mcap is not None and mcap > 0.0) else None
    return Score(ticker, d_t, *vals, sum(vals), px, shares, mcap, bm)


def bar_ts(bar: Bar) -> float:
    """POSIX timestamp of ``bar.time``.

    Args:
        bar: Observation bar with ISO 8601 ``time``.

    Returns:
        Seconds since Unix epoch.
    """
    return datetime.fromisoformat(bar.time).timestamp()


def _xbrl_as_of(bars: Sequence[Bar], cutoff_ts: float) -> tuple[date, float] | None:
    """Latest ``sec-xbrl`` bar known at or before ``cutoff_ts``.

    Args:
        bars: Stored ``sec-xbrl`` bars visible at ``now``.
        cutoff_ts: Point-in-time cutoff in POSIX seconds.

    Returns:
        ``(period_end_date, value)`` of the newest filing known by ``cutoff_ts``, or None.
    """
    best: tuple[date, float] | None = None
    for bar in bars:
        if "value" not in bar.values:
            continue
        known_ts = float(bar.values.get(KNOWN, bar_ts(bar)))
        if known_ts <= cutoff_ts:
            day = date.fromisoformat(bar.time[:10])
            if best is None or day >= best[0]:
                best = (day, float(bar.values["value"]))
    return best


def book_to_market_as_of(
    equity_bars: Sequence[Bar],
    shares_bars: Sequence[Bar],
    diluted_bars: Sequence[Bar],
    price_bars: Sequence[Bar],
    cutoff: datetime,
) -> float | None:
    """Positive book-to-market ratio as known at ``cutoff`` (no look-ahead).

    Args:
        equity_bars: ``sec-xbrl`` stockholders' equity bars known at ``now``.
        shares_bars: ``sec-xbrl`` ``shares_outstanding`` bars known at ``now``.
        diluted_bars: ``sec-xbrl`` ``shares_diluted`` bars known at ``now``.
        price_bars: Price bars known at ``now``.
        cutoff: Point-in-time timestamp (typically one year before evaluation).

    Returns:
        Positive ``equity / (close * split_adjusted_shares)``, or None when unavailable.
    """
    cutoff_ts = cutoff.timestamp()
    eq = _xbrl_as_of(equity_bars, cutoff_ts)
    if eq is None or eq[1] <= 0.0:
        return None
    sh = _xbrl_as_of(shares_bars, cutoff_ts)
    if sh is None or sh[1] <= 0.0:
        sh = _xbrl_as_of(diluted_bars, cutoff_ts)
    if sh is None or sh[1] <= 0.0:
        return None
    px: float | None = None
    latest_day: date | None = None
    for bar in price_bars:
        if CLOSE not in bar.values or bar.values[CLOSE] <= 0.0:
            continue
        latest_day = date.fromisoformat(bar.time[:10])
        if bar_ts(bar) <= cutoff_ts:
            px = float(bar.values[CLOSE])
    if px is None or latest_day is None:
        return None
    # Align historical filed shares to the current price share basis using observed splits only.
    adjusted_shares = sh[1] * _split_factor(price_bars, sh[0], latest_day)
    return eq[1] / (px * adjusted_shares)


def quantile(values: Sequence[float], q: float) -> float | None:
    """Linear-interpolation ``q``-quantile of ``values``, or None when empty.

    Args:
        values: Numeric observations.
        q: Quantile in ``(0, 1)``.

    Returns:
        Interpolated quantile value, or None when ``values`` is empty.

    Raises:
        ValueError: ``q`` is not finite or lies outside ``(0, 1)``.
    """
    if not math.isfinite(q) or not 0.0 < q < 1.0:
        raise ValueError(f"quantile must be in (0, 1): {q}")
    if not values:
        return None
    ordered = sorted(values)
    pos = q * (len(ordered) - 1)
    lo, hi = math.floor(pos), math.ceil(pos)
    return ordered[lo] if lo == hi else ordered[lo] + (pos - lo) * (ordered[hi] - ordered[lo])


def assign_size_terciles(rows: Sequence[Score]) -> list[Score]:
    """Label each row with ``small``, ``medium`` or ``large`` by market capitalisation.

    Args:
        rows: Scored companies.

    Returns:
        Copy of ``rows`` with ``size_tercile`` populated where ``market_cap`` is positive.
    """
    sized = sorted(
        (r.market_cap, r.ticker) for r in rows if r.market_cap is not None and r.market_cap > 0.0
    )
    if not sized:
        return list(rows)
    n = len(sized)
    tercile_of = {ticker: TERCILES[(3 * idx) // n] for idx, (_, ticker) in enumerate(sized)}
    return [replace(r, size_tercile=tercile_of.get(r.ticker)) for r in rows]
