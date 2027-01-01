"""Greenwald's earnings power value (EPV) against asset value screen on ``sec-xbrl`` (#806).

Computes asset value as book equity and net current assets from ``sec-xbrl``.
Reproduction cost beyond the balance sheet needs judgement and is left out.
Computes EPV as level adjusted operating earnings over the cost of capital, bridged to equity.
Classifies each stock as below, near or above book value, and checks five-year ROC.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime
from typing import TYPE_CHECKING, Any

from open_familyoffice.data.filings import stale_facts, xbrl
from open_familyoffice.rules.spec import GREENWALD_FIELDS as FIELDS
from open_familyoffice.rules.spec import Parameters, SpecError
from open_familyoffice.storage.symbol_windows import joined, symbols
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Registry, Source

if TYPE_CHECKING:
    from open_familyoffice.rules.interpreter_context import Context

# Annual flows and point-in-time balances read from sec-xbrl (#589, #806).
XBRL_FIELDS = (
    "operating_income", "pretax_income", "net_income", "depreciation", "capex", "equity",
    "current_assets", "liabilities", "cash", "short_term_investments", "long_term_debt",
    "short_term_debt", "preferred_stock", "minority_interest", "shares_outstanding",
    "shares_diluted",
)  # fmt: skip
EARNINGS_FIELDS = ("operating_income", "depreciation", "capex")  # each year's EPV needs all three
DEFAULT_TAX_RATE = 0.25  # fallback when pretax_income is non-positive or unfiled
MAX_TAX_RATE = 0.50  # cap on one-year effective tax spikes
DEFAULT_NEAR = 0.15  # EPV within ±15% of book value counts as "near"
BALANCE_MATCH_DAYS = 10  # tolerance matching an annual flow to its fiscal-year-end balance
CASES = ("below", "near", "above")
NOTE = (
    "Asset value uses book equity and net current assets as filed; reproduction cost "
    "beyond the balance sheet requires judgement and is omitted."
)


@dataclass(frozen=True)
class Valuation:
    """Greenwald's point-in-time EPV and asset-value screen for one company.

    Attributes:
        ticker: Company ticker id, or empty when evaluated without one.
        price: Latest close known at evaluation, or None.
        shares: Latest positive share count as filed.
        book_per_share: Book value per share.
        ncav_per_share: Net current asset value per share, or None.
        epv_per_share: Equity EPV per share.
        floor_per_share: Smaller of ``epv_per_share`` and ``book_per_share``.
        epv_to_book: Ratio ``epv_equity / book_value`` when ``book_value > 0``, else None.
        case: One of ``below``, ``near`` or ``above``.
        rocs: Annual returns on invested capital over the trailing window, oldest first.
        franchise: True when every year in the trailing window has ``ROC > cost_of_capital``.
        price_to_floor: ``price / floor_per_share`` when both exist and floor is positive.
    """

    ticker: str
    price: float | None
    shares: float
    book_per_share: float
    ncav_per_share: float | None
    epv_per_share: float
    floor_per_share: float
    epv_to_book: float | None
    case: str
    rocs: tuple[float, ...]
    franchise: bool
    price_to_floor: float | None


def check_params(args: Mapping[str, Any], parameters: Parameters, where: str) -> None:
    """Validate ``greenwald`` node parameter bounds for :mod:`open_familyoffice.rules.spec`.

    Args:
        args: Node fields (``field``, ``cost_of_capital``, ``years``).
        parameters: Strategy parameters mapping.
        where: Node path for error messages.

    Raises:
        SpecError: ``cost_of_capital`` is not positive/finite, or ``years`` is not an int >= 1.
    """
    cost = float(parameters[args["cost_of_capital"]])
    if not math.isfinite(cost) or cost <= 0.0:
        raise SpecError(
            f"{where}.greenwald.cost_of_capital: {args['cost_of_capital']} must be positive"
        )
    yrs = float(parameters[args["years"]])
    if not yrs.is_integer() or yrs < 1:
        raise SpecError(
            f"{where}.greenwald.years: {args['years']} must be a whole number, at least 1"
        )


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


def tax_rate(pretax: float | None, net: float | None) -> float:
    """Effective tax rate from filed pretax and net income, bounded to ``[0, MAX_TAX_RATE]``.

    Args:
        pretax: Filed annual pretax income, or None.
        net: Filed annual net income, or None.

    Returns:
        Effective tax rate, or :data:`DEFAULT_TAX_RATE` when pretax is non-positive or missing.
    """
    if pretax is None or pretax <= 0.0 or net is None:
        return DEFAULT_TAX_RATE
    return min(MAX_TAX_RATE, max(0.0, 1.0 - net / pretax))


def classify(epv: float, book: float, near: float = DEFAULT_NEAR) -> str:
    """Classify equity EPV against book value into Greenwald's three cases.

    Args:
        epv: Equity EPV, in dollars.
        book: Book value (stockholders' equity), in dollars.
        near: Relative band around ``book`` counted as ``near``, in ``[0, 1)``.

    Returns:
        One of ``below``, ``near`` or ``above``.

    Raises:
        ValueError: ``near`` is not finite or lies outside ``[0, 1)``.
    """
    if not math.isfinite(near) or not 0.0 <= near < 1.0:
        raise ValueError(f"near band must be in [0, 1): {near}")
    if book <= 0.0:
        return "above" if epv > 0.0 else "below"
    ratio = epv / book
    if ratio < 1.0 - near:
        return "below"
    if ratio > 1.0 + near:
        return "above"
    return "near"


def _yearly_earnings(
    by_field: Mapping[str, Sequence[Bar]], years: int
) -> tuple[float, list[tuple[date, float]]] | None:
    """Compute mean adjusted operating earnings and annual NOPAT over the last ``years`` filings.

    Args:
        by_field: Point-in-time ``sec-xbrl`` bars keyed by field name.
        years: Number of trailing annual filings required.

    Returns:
        ``(mean_adjusted_earnings, [(period_end, nopat), ...])`` oldest first, or None.
    """
    opinc = _by_date(by_field.get("operating_income", ()))
    dep = _by_date(by_field.get("depreciation", ()))
    capex = _by_date(by_field.get("capex", ()))
    pretax = _by_date(by_field.get("pretax_income", ()))
    net = _by_date(by_field.get("net_income", ()))
    # Require all three core EPV flow lines on each annual period end.
    common = sorted(opinc.keys() & dep.keys() & capex.keys())
    if len(common) < years:
        return None
    adjusted: list[float] = []
    nopats: list[tuple[date, float]] = []
    for day in common[-years:]:
        nopat = opinc[day] * (1.0 - tax_rate(pretax.get(day), net.get(day)))
        adjusted.append(nopat + dep[day] - capex[day])
        nopats.append((day, nopat))
    return statistics.fmean(adjusted), nopats


def _franchise_rocs(
    by_field: Mapping[str, Sequence[Bar]], nopats: Sequence[tuple[date, float]]
) -> tuple[float, ...]:
    """Compute annual return on invested capital for each fiscal year in ``nopats``.

    Args:
        by_field: Point-in-time ``sec-xbrl`` bars keyed by field name.
        nopats: ``(period_end, nopat)`` pairs for the trailing fiscal years.

    Returns:
        Tuple of computed annual ROC values, oldest first.
    """
    equity = _by_date(by_field["equity"])
    lt_debt = _by_date(by_field.get("long_term_debt", ()))
    st_debt = _by_date(by_field.get("short_term_debt", ()))
    pref = _by_date(by_field.get("preferred_stock", ()))
    minor = _by_date(by_field.get("minority_interest", ()))
    cash = _by_date(by_field.get("cash", ()))
    st_inv = _by_date(by_field.get("short_term_investments", ()))
    rocs: list[float] = []
    # Align each annual NOPAT with its same-fiscal-year-end invested capital.
    for day, nopat in nopats:
        eq = _match_balance(equity, day)
        if eq is None:
            continue
        debt = (_match_balance(lt_debt, day) or 0.0) + (_match_balance(st_debt, day) or 0.0)
        claims = (_match_balance(pref, day) or 0.0) + (_match_balance(minor, day) or 0.0)
        liquid = (_match_balance(cash, day) or 0.0) + (_match_balance(st_inv, day) or 0.0)
        invested = eq + debt + claims - liquid
        if invested > 0.0:
            rocs.append(nopat / invested)
    return tuple(rocs)


def _shares(by_field: Mapping[str, Sequence[Bar]]) -> float | None:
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


def _bridge(by_field: Mapping[str, Sequence[Bar]]) -> tuple[float, float | None]:
    """Latest equity bridge (net cash less debt and claims) and net current assets.

    Args:
        by_field: Point-in-time ``sec-xbrl`` bars keyed by field name.

    Returns:
        ``(equity_bridge, net_current_assets)`` in dollars.
    """
    cash = (_latest(by_field.get("cash", ())) or 0.0) + (
        _latest(by_field.get("short_term_investments", ())) or 0.0
    )
    debt = (_latest(by_field.get("long_term_debt", ())) or 0.0) + (
        _latest(by_field.get("short_term_debt", ())) or 0.0
    )
    pref = _latest(by_field.get("preferred_stock", ())) or 0.0
    minor = _latest(by_field.get("minority_interest", ())) or 0.0
    ca, liab = _latest(by_field.get("current_assets", ())), _latest(by_field.get("liabilities", ()))
    ncav = (ca - liab - pref) if (ca is not None and liab is not None) else None
    return cash - debt - pref - minor, ncav


def evaluate(
    by_field: Mapping[str, Sequence[Bar]],
    cost_of_capital: float = 0.08,
    years: int = 5,
    *,
    near: float = DEFAULT_NEAR,
    ticker: str = "",
    price: float | None = None,
) -> Valuation | None:
    """Evaluate Greenwald's EPV, asset value and franchise screen from filed XBRL bars.

    Args:
        by_field: Point-in-time ``sec-xbrl`` bars keyed by field name.
        cost_of_capital: Required return ``R``, strictly positive.
        years: Number of trailing annual filings averaged for EPV and checked for ROC.
        near: Relative band around book value counted as ``near``.
        ticker: Optional ticker label for the result.
        price: Optional latest share price for ``price_to_floor``.

    Returns:
        The company's :class:`Valuation`, or None when required filings are missing or stale
        (:func:`stale_facts.fresh`).

    Raises:
        ValueError: ``cost_of_capital`` is not positive/finite, ``years < 1``, or ``near`` is bad.
    """
    if not math.isfinite(cost_of_capital) or cost_of_capital <= 0.0:
        raise ValueError(f"cost_of_capital must be positive and finite: {cost_of_capital}")
    if years < 1:
        raise ValueError(f"years must be at least 1: {years}")
    # Validate near eagerly even when filings are incomplete.
    classify(1.0, 1.0, near)
    earned = _yearly_earnings(by_field, years)
    # The newest balances leave out an asset that was last filed years ago (#5132).
    latest = stale_facts.fresh(by_field)
    book, shares = _latest(latest.get("equity", ())), _shares(latest)
    if earned is None or book is None or shares is None:
        return None
    if not all(latest.get(field) for field in EARNINGS_FIELDS):
        return None  # its earnings stop years ago, so they don't say what it earns now
    adj_earnings, nopats = earned
    net_bridge, ncav = _bridge(latest)
    epv_ops = adj_earnings / cost_of_capital
    epv_eq = epv_ops + net_bridge
    epv_ps, book_ps = epv_eq / shares, book / shares
    floor_ps = min(epv_ps, book_ps)
    rocs = _franchise_rocs(by_field, nopats)
    return Valuation(
        ticker=ticker, price=price, shares=shares, book_per_share=book_ps,
        ncav_per_share=ncav / shares if ncav is not None else None, epv_per_share=epv_ps,
        floor_per_share=floor_ps, epv_to_book=epv_eq / book if book > 0.0 else None,
        case=classify(epv_eq, book, near), rocs=rocs,
        franchise=len(rocs) == years and all(r > cost_of_capital for r in rocs),
        price_to_floor=price / floor_ps if (price is not None and floor_ps > 0.0) else None,
    )  # fmt: skip


def field_value(valuation: Valuation, field: str) -> float | None:
    """Extract one rule field from a :class:`Valuation`.

    Args:
        valuation: Evaluated Greenwald metrics for one ticker.
        field: One of :data:`FIELDS`.

    Returns:
        Numeric value, or None when that field is unavailable for the company.

    Raises:
        ValueError: ``field`` is not in :data:`FIELDS`.
    """
    mapping: dict[str, float | None] = {
        "epv": valuation.epv_per_share,
        "book": valuation.book_per_share,
        "ncav": valuation.ncav_per_share,
        "floor": valuation.floor_per_share,
        "epv_to_book": valuation.epv_to_book,
        "franchise": float(valuation.franchise),
    }
    if field not in mapping:
        raise ValueError(f"unknown greenwald field {field!r}: one of {', '.join(FIELDS)}")
    return mapping[field]


def read(ctx: Context, args: Mapping[str, Any]) -> list[float]:
    """Read one ``greenwald`` rule input on ``ctx``'s current ticker (#806).

    Args:
        ctx: Interpreter reading context at the current rebalance.
        args: Node fields: ``field``, ``cost_of_capital`` and ``years``.

    Returns:
        One-element list holding the field's value, or empty when unavailable.
    """
    cost, years = ctx.number(args["cost_of_capital"]), int(ctx.number(args["years"]))
    key = (
        "greenwald",
        ctx.ticker,
        str(cost),
        str(years),
    )  # pragma: no mutate, equivalent: cache key
    # Cache per rebalance inside ctx.arrays, which is created fresh each rebalance.
    if key not in ctx.arrays:
        by_field = {fld: ctx.data.filed(ctx.ticker, fld) for fld in XBRL_FIELDS}
        ctx.arrays[key] = evaluate(by_field, cost, years, ticker=ctx.ticker)
    valuation: Valuation | None = ctx.arrays[key]
    if valuation is None:
        return []
    val = field_value(valuation, args["field"])
    return [] if val is None else [val]


def screen(
    store: Store,
    registry: Registry,
    tickers: Sequence[str],
    at: datetime,
    cost_of_capital: float = 0.08,
    years: int = 5,
    *,
    near: float = DEFAULT_NEAR,
) -> list[Valuation]:
    """Run Greenwald's screen across ``tickers`` using only observations known at ``at``.

    Args:
        store: Local observation store holding ``sec-xbrl`` and price series.
        registry: Loaded registry mapping tickers to their ``sec-xbrl`` CIK and price source.
        tickers: Ticker ids to evaluate.
        at: Point-in-time cutoff (timezone-aware).
        cost_of_capital: Required return ``R``.
        years: Trailing annual filings averaged for EPV and checked for ROC.
        near: Relative band around book value counted as ``near``.

    Returns:
        Scored :class:`Valuation` rows sorted by ticker id.
    """
    rows: list[Valuation] = []
    # Read each ticker's filings and latest close strictly as known at ``at``.
    for ticker in sorted(tickers):
        if ticker not in registry.tickers:
            continue
        info = registry.tickers[ticker]
        ciks = symbols(info, "sec-xbrl")  # a CIK for each dated window (#2531)
        if not ciks:
            continue
        by_field = {
            fld: joined([store.as_of(Source("sec-xbrl", xbrl.symbol(
                cik, fld, info.share_class, info.share_count)), at) for cik in ciks])
            for fld in XBRL_FIELDS
        }  # fmt: skip
        price_bars = store.as_of(info.sources[0], at) if info.sources else []
        price = next(
            (float(b.values["Close"]) for b in reversed(price_bars) if "Close" in b.values), None
        )
        result = evaluate(by_field, cost_of_capital, years, near=near, ticker=ticker, price=price)
        if result is not None:
            rows.append(result)
    return rows


def format_report(
    rows: Sequence[Valuation],
    cost_of_capital: float = 0.08,
    years: int = 5,
    near: float = DEFAULT_NEAR,
) -> str:
    """Format Greenwald screen results as a Markdown summary and table.

    Args:
        rows: Evaluated :class:`Valuation` rows.
        cost_of_capital: Cost of capital used in the screen.
        years: Trailing years used for EPV and the franchise check.
        near: Relative band around book value used for ``near``.

    Returns:
        Markdown text reporting summary counts, the omitted reproduction-cost note, and one
        row per scored stock.
    """
    counts = {case: sum(r.case == case for r in rows) for case in CASES}
    franchises = sum(r.franchise for r in rows)
    lines = [
        f"Greenwald EPV screen: {len(rows)} stocks "
        f"(R={cost_of_capital:.0%}, {years}y window, near ±{near:.0%}).",
        f"Cases: below={counts['below']}, near={counts['near']}, above={counts['above']}; "
        f"franchise ({years}y ROC > R)={franchises}.",
        NOTE,
        "",
        "| Ticker | Price | Book/sh | NCAV/sh | EPV/sh | EPV/Book | Case | Franchise | P/Floor |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: |",
    ]
    # List every scored stock in ticker order with its case, EPV and franchise check.
    for r in rows:
        price = "-" if r.price is None else f"{r.price:,.2f}"
        ncav = "-" if r.ncav_per_share is None else f"{r.ncav_per_share:,.2f}"
        e_to_b = "-" if r.epv_to_book is None else f"{r.epv_to_book:.2f}x"
        p_to_f = "-" if r.price_to_floor is None else f"{r.price_to_floor:.2f}x"
        lines.append(
            f"| {r.ticker} | {price} | {r.book_per_share:,.2f} | {ncav} | "
            f"{r.epv_per_share:,.2f} | {e_to_b} | {r.case} | "
            f"{'yes' if r.franchise else 'no'} | {p_to_f} |"
        )
    return "\n".join(lines)
