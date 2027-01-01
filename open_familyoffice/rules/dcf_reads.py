"""Interpreter read helpers and parameter validation for the ``narrative`` operator (#800)."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING, Any

from open_familyoffice.data.filings import stale_facts
from open_familyoffice.rules import dcf
from open_familyoffice.rules.spec import NARRATIVE_FIELDS as FIELDS
from open_familyoffice.rules.spec import Parameters, SpecError
from open_familyoffice.storage.symbol_windows import symbols, window
from open_familyoffice.store.store import Bar

if TYPE_CHECKING:
    from open_familyoffice.rules.interpreter_context import Context


def check_params(args: Mapping[str, Any], parameters: Parameters, where: str) -> None:
    """Validate ``narrative`` node parameter bounds for :mod:`open_familyoffice.rules.spec`.

    Args:
        args: Node fields (``field``, ``terminal_growth``, ``forecast_years``).
        parameters: Strategy parameters mapping.
        where: Node path for error messages.

    Raises:
        SpecError: ``terminal_growth`` is outside ``[0, MAX_TERMINAL_GROWTH)`` or
            ``forecast_years`` is not an integer >= 2.
    """
    tg = float(parameters[args["terminal_growth"]])
    if not math.isfinite(tg) or not 0.0 <= tg < dcf.MAX_TERMINAL_GROWTH:
        raise SpecError(
            f"{where}.narrative.terminal_growth: {args['terminal_growth']} must be in "
            f"[0, {dcf.MAX_TERMINAL_GROWTH:g})"
        )
    yrs = float(parameters[args["forecast_years"]])
    if not yrs.is_integer() or yrs < 2:
        raise SpecError(
            f"{where}.narrative.forecast_years: {args['forecast_years']} must be a whole number, "
            "at least 2"
        )


def _latest(bars: Sequence[Bar]) -> float | None:
    """Return the latest numeric ``value`` in ``bars``, or None when absent.

    Args:
        bars: Stored XBRL bars in time order.

    Returns:
        Most recent float value, or None.
    """
    for bar in reversed(bars):
        if "value" in bar.values:
            return float(bar.values["value"])
    return None


def base_year_from_xbrl(by_field: Mapping[str, Sequence[Bar]]) -> dcf.BaseYear | None:
    """Assemble a :class:`dcf.BaseYear` from point-in-time ``sec-xbrl`` bars.

    A stale field counts as absent, but not a stale debt (:func:`stale_facts.fresh`, #5132).

    Args:
        by_field: Mapping from XBRL field name to point-in-time bars.

    Returns:
        :class:`dcf.BaseYear`, or None when revenue, operating income or positive shares are absent.
    """
    by_field = stale_facts.fresh(by_field)
    revenue = _latest(by_field.get("revenue", ()))
    operating_income = _latest(by_field.get("operating_income", ()))
    shares = _latest(by_field.get("shares_diluted", ())) or _latest(
        by_field.get("shares_outstanding", ())
    )
    if revenue is None or revenue <= 0.0 or operating_income is None:
        return None
    if shares is None or shares <= 0.0:
        return None
    # Sum cash, investments and debt components; missing optional lines default to zero.
    pretax = _latest(by_field.get("pretax_income", ()))
    net = _latest(by_field.get("net_income", ()))
    cash = (_latest(by_field.get("cash", ())) or 0.0) + (
        _latest(by_field.get("short_term_investments", ())) or 0.0
    )
    debt = (_latest(by_field.get("long_term_debt", ())) or 0.0) + (
        _latest(by_field.get("short_term_debt", ())) or 0.0
    )
    preferred = _latest(by_field.get("preferred_stock", ())) or 0.0
    minority = _latest(by_field.get("minority_interest", ())) or 0.0
    return dcf.BaseYear(
        revenue=revenue,
        operating_income=operating_income,
        tax_rate=dcf.tax_rate(pretax, net),
        cash=cash,
        debt=debt,
        preferred=preferred,
        minority=minority,
        shares=shares,
    )


def stories_from_bar(values: Mapping[str, float]) -> tuple[dcf.StoryInputs, ...] | None:
    """Decode the three :class:`dcf.StoryInputs` from one stored ``sec-narrative`` bar.

    Args:
        values: Numeric fields of one ``sec-narrative`` bar.

    Returns:
        Tuple of ``(bear, base, bull)`` stories, or None when required fields are missing or bad.
    """
    out: list[dcf.StoryInputs] = []
    # Reconstruct bear, base and bull scenarios from flat numeric bar keys.
    for name in dcf.SCENARIOS:
        keys = (
            f"p_{name}",
            f"{name}_growth",
            f"{name}_margin",
            f"{name}_stc",
            f"{name}_wacc",
            f"{name}_fail",
        )
        if not all(k in values and math.isfinite(values[k]) for k in keys):
            return None
        prob, growth, margin, stc, wacc, fail = (float(values[k]) for k in keys)
        if not 0.0 <= prob <= 1.0 or stc <= 0.0 or wacc <= 0.0 or not 0.0 <= fail < 1.0:
            return None
        out.append(dcf.StoryInputs(name, prob, growth, margin, stc, wacc, fail))
    if abs(sum(s.probability for s in out) - 1.0) > 1e-4:
        return None
    return tuple(out)


def field_value(
    valuation: dcf.DCFValuation, field: str, price: float | None = None
) -> float | None:
    """Extract one numeric field from a :class:`dcf.DCFValuation`.

    Args:
        valuation: Evaluated DCF valuation.
        field: One of :data:`FIELDS`.
        price: Latest market close, required only for ``upside``.

    Returns:
        Numeric value, or None when unavailable.

    Raises:
        ValueError: ``field`` is not in :data:`FIELDS`.
    """
    if field == "value":
        return valuation.expected_value
    if field == "base_value":
        return valuation.base_value
    if field == "upside":
        if price is None or price <= 0.0 or valuation.expected_value <= 0.0:
            return None
        return 1.0 - price / valuation.expected_value
    if field == "failure_prob":
        return valuation.failure_prob
    if field == "p_bull":
        return valuation.p_bull
    if field == "p_bear":
        return valuation.p_bear
    raise ValueError(f"unknown narrative field {field!r}: one of {', '.join(FIELDS)}")


def _ciks_for(ctx: Context) -> list[str]:
    """Return the current ticker's ``sec-xbrl`` CIKs from ``ctx.data.registry``.

    A company that a new holding company took over has a CIK for each, each with a window of
    dates (#2531). A narrative series is named by the CIK without its window.

    Args:
        ctx: Interpreter reading context.

    Returns:
        The CIKs without their windows, the earliest window first. An empty list when the
        ticker has no ``sec-xbrl`` source.
    """
    ticker = ctx.data.registry.tickers.get(ctx.ticker)
    if ticker is None:
        return []
    return [window(cik)[0] for cik in symbols(ticker, "sec-xbrl")]


def _narrative_bars(ctx: Context, cik: str) -> Sequence[Bar]:
    """Find the point-in-time ``sec-narrative`` bars for ``cik`` in ``ctx.data.series``.

    Args:
        ctx: Interpreter reading context.
        cik: Company central index key.

    Returns:
        Visible bars in time order, or an empty tuple when absent.
    """
    index_key = ("narrative_index",)  # pragma: no mutate, equivalent: cache key
    if index_key not in ctx.arrays:
        mapping: dict[str, Any] = {}
        for src in ctx.data.series:
            if src.dataset == dcf.DATASET:
                prefix, _, _ = src.symbol.partition(".")
                mapping.setdefault(prefix, src)
        ctx.arrays[index_key] = mapping
    found = ctx.arrays[index_key].get(cik)
    return ctx.data.series[found] if found is not None else ()


def read(ctx: Context, args: Mapping[str, Any]) -> list[float]:
    """Read one ``narrative`` rule input on ``ctx``'s current ticker (#800).

    Args:
        ctx: Interpreter reading context at the current rebalance.
        args: Node fields: ``field``, ``terminal_growth`` and ``forecast_years``.

    Returns:
        One-element list holding the field's value, or empty when unavailable.
    """
    tg = ctx.number(args["terminal_growth"])
    years = int(ctx.number(args["forecast_years"]))
    key = ("narrative", ctx.ticker, str(tg), str(years))  # pragma: no mutate, equivalent
    if key not in ctx.arrays:
        # The newest CIK with a visible story: the older CIK's until the new one files.
        found = [b for cik in reversed(_ciks_for(ctx)) if (b := _narrative_bars(ctx, cik))]
        stories = stories_from_bar(found[0][-1].values) if found else None
        by_field = {fld: ctx.data.filed(ctx.ticker, fld) for fld in dcf.XBRL_FIELDS}
        base = base_year_from_xbrl(by_field) if stories is not None else None
        ctx.arrays[key] = (
            dcf.expected_value(base, stories, years, tg)
            if base is not None and stories is not None
            else None
        )
    valuation: dcf.DCFValuation | None = ctx.arrays[key]
    if valuation is None:
        return []
    price = None
    if args["field"] == "upside":
        closes = [
            float(b.values["Close"]) for b in ctx.data.ticker(ctx.ticker) if "Close" in b.values
        ]
        price = closes[-1] if closes else None
    val = field_value(valuation, args["field"], price)
    return [] if val is None else [val]
