"""Validation rules and venue margin caps for strategy sizing (#1429)."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from datetime import date
from typing import TYPE_CHECKING, Any

from open_familyoffice.fields import RegistryError
from open_familyoffice.sizing.sprt import MODES as SPRT_MODES

if TYPE_CHECKING:
    from open_familyoffice.units import Strategy, Ticker

Parameters = Mapping[str, str | int | float | bool]

SIZING: dict[str, str] = {
    "weights": "text",
    "side": "text",
    "window?": "param",
    "top?": "param",
    "cap?": "param",
    "gross?": "param",
    "leverage?": "param",
    "target_volatility?": "param",
    "target_variance?": "param",
    "forecast_cap?": "param",
    "buffer?": "param",
    "kelly?": "param",
    "sprt_sharpe?": "param",
    "sprt_min_obs?": "param",
    "sprt_mode?": "text",
    "sprt_start?": "text",
}
WEIGHTS = ("equal", "score", "inverse_volatility", "forecast", "share")
SIDES = ("long", "long_short", "sign", "balanced")
SCALERS = ("target_volatility", "target_variance", "kelly")
MAX_LEVERAGE = 10.0  # upper bound on a strategy's declared gross exposure cap (#962)

# The largest gross exposure that each market's venue margin rules allow (#1429).
MARKET_MARGIN: dict[str, float] = {
    "futures": MAX_LEVERAGE,
    "fx": MAX_LEVERAGE,
    "equities": 2.0,
    "bonds": 2.0,
    "commodities": 2.0,
    "real estate": 2.0,
    "crypto": 1.0,
    "options": 1.0,
    "futures options": 1.0,
    "prediction markets": 1.0,
    "sports betting": 1.0,
}


def margin_limit(markets: Iterable[str]) -> float:
    """Return the tightest venue gross exposure limit across ``markets`` (#1429).

    Args:
        markets: Market names of the strategy's tradable tickers.

    Returns:
        The minimum margin cap across the markets, or ``1.0`` when empty.
    """
    limits = [MARKET_MARGIN.get(m, 1.0) for m in markets]
    return min(limits) if limits else 1.0


def _check_bounds(
    sizing: Mapping[str, Any], parameters: Parameters, error: type[Exception]
) -> None:
    """Check numeric bounds on optional sizing parameters (#1429).

    Args:
        sizing: Checked sizing mapping.
        parameters: The strategy's named parameters.
        error: Exception class to raise on violation.

    Raises:
        Exception: A sizing parameter lies outside its allowed range.
    """
    if sizing["weights"] == "share" and (sizing["side"] != "sign" or "top" in sizing):
        raise error("rule.sizing: weights: share needs side: sign, and no top")
    # Enforce strict positivity and upper-bound invariants on each declared sizing parameter.
    if "gross" in sizing and not 0 < float(parameters[sizing["gross"]]) <= MAX_LEVERAGE:
        raise error(f"rule.sizing.gross: {sizing['gross']} must be in (0, {MAX_LEVERAGE:g}]")
    if "leverage" in sizing and not 0 < float(parameters[sizing["leverage"]]) <= MAX_LEVERAGE:
        raise error(f"rule.sizing.leverage: {sizing['leverage']} must be in (0, {MAX_LEVERAGE:g}]")
    if "cap" in sizing and not 0 < float(parameters[sizing["cap"]]) <= 1:
        raise error(f"rule.sizing.cap: {sizing['cap']} must be in (0, 1]")
    if "buffer" in sizing and not 0 < float(parameters[sizing["buffer"]]) <= 1:
        raise error(f"rule.sizing.buffer: {sizing['buffer']} must be in (0, 1]")
    if "kelly" in sizing and not 0 < float(parameters[sizing["kelly"]]) <= 1:
        raise error(f"rule.sizing.kelly: {sizing['kelly']} must be in (0, 1]")
    if "forecast_cap" in sizing and float(parameters[sizing["forecast_cap"]]) <= 0:
        raise error(f"rule.sizing.forecast_cap: {sizing['forecast_cap']} must be positive")
    # SPRT sizing needs a positive planned Sharpe ratio and at least two observations for variance.
    if "sprt_sharpe" in sizing and float(parameters[sizing["sprt_sharpe"]]) <= 0:
        raise error(f"rule.sizing.sprt_sharpe: {sizing['sprt_sharpe']} must be positive")
    if "sprt_min_obs" in sizing:
        obs = float(parameters[sizing["sprt_min_obs"]])
        if not (obs.is_integer() and obs >= 2):
            raise error(
                f"rule.sizing.sprt_min_obs: {sizing['sprt_min_obs']} must be an integer >= 2"
            )


def check_sizing(sizing: Mapping[str, Any], parameters: Parameters, error: type[Exception]) -> None:
    """Validate a rule's ``sizing`` block against the grammar's constraints (#612, #1429).

    Args:
        sizing: Parsed ``rule.sizing`` mapping.
        parameters: The strategy's named parameters.
        error: Exception class to raise on violation (``spec.SpecError``).

    Raises:
        error: A field choice, bound, or combination breaks the sizing rules.
    """
    if sizing["weights"] not in WEIGHTS:
        raise error(f"rule.sizing.weights: one of {', '.join(WEIGHTS)}")
    # Check side, numeric parameter bounds, and cross-field requirements.
    if sizing["side"] not in SIDES:
        raise error(f"rule.sizing.side: one of {', '.join(SIDES)}")
    _check_bounds(sizing, parameters, error)
    top = 1.0  # pragma: no mutate, equivalent: with no top, any whole default of at least 1 passes
    if "top" in sizing:
        top = float(parameters[sizing["top"]])
    if not (top.is_integer() and top >= 1):
        raise error(f"rule.sizing.top: {sizing['top']} must be a whole number, at least 1")
    targets = [name for name in ("target_volatility", "target_variance") if name in sizing]
    if len(targets) > 1:
        raise error("rule.sizing: target_volatility and target_variance can't both be set")
    if "kelly" in sizing and targets:
        raise error("rule.sizing: kelly can't be combined with a volatility or variance target")
    if "forecast_cap" in sizing and sizing["weights"] != "forecast":
        raise error("rule.sizing.forecast_cap: requires weights: forecast")
    needs_scaler = any(name in sizing for name in SCALERS) or sizing["weights"] == "forecast"
    if "leverage" in sizing and not needs_scaler:
        raise error("rule.sizing.leverage: requires a volatility target, kelly or forecast weights")
    needs_window = sizing["weights"] in ("inverse_volatility", "forecast") or any(
        name in sizing for name in SCALERS
    )
    if needs_window and "window" not in sizing:
        raise error("rule.sizing: inverse_volatility, forecast and a target need a window")
    if "sprt_mode" in sizing and sizing["sprt_mode"] not in SPRT_MODES:
        raise error(f"rule.sizing.sprt_mode: one of {', '.join(SPRT_MODES)}")
    if "sprt_start" in sizing:
        try:
            date.fromisoformat(str(sizing["sprt_start"]))
        except ValueError as exc:
            raise error(
                f"rule.sizing.sprt_start: invalid ISO date {sizing['sprt_start']!r}"
            ) from exc
    if any(k in sizing for k in ("sprt_mode", "sprt_min_obs", "sprt_start")) and (
        "sprt_sharpe" not in sizing
    ):
        raise error("rule.sizing: sprt_mode, sprt_min_obs and sprt_start require sprt_sharpe")


def check_leverage(
    raw: Any, rule: Mapping[str, Any] | None, parameters: Parameters, error: type[Exception]
) -> float:
    """Validate a strategy's gross cap against its sizing's gross caps (#962, #1429).

    Args:
        raw: The strategy YAML's gross cap value (default 1.0).
        rule: The checked rule, or None for a code strategy.
        parameters: The strategy's parameters.
        error: Exception class to raise on violation (``spec.SpecError``).

    Returns:
        The validated gross cap as a float.

    Raises:
        error: ``raw`` is out of bounds, or a sizing gross cap exceeds it.
    """
    if (
        isinstance(raw, bool)
        or not isinstance(raw, int | float)
        or not (1 <= float(raw) <= MAX_LEVERAGE)
    ):
        raise error(f"leverage must be a number in [1, {MAX_LEVERAGE:g}]")
    cap = float(raw)
    if rule is not None:
        sizing = rule["sizing"]
        for field in ("gross", "leverage"):
            if field in sizing and float(parameters[sizing[field]]) > cap:
                raise error(f"rule.sizing.{field} exceeds leverage {cap:g}")
    return cap


def check_margin(strategy: Strategy, tickers: Mapping[str, Ticker]) -> None:
    """Verify that the sizing's scale-up cap respects its markets' venue margin (#1429).

    Args:
        strategy: The loaded strategy unit.
        tickers: Registered tickers keyed by ticker id.

    Raises:
        RegistryError: The sizing's scale-up cap exceeds the venue margin cap for its tickers.
    """
    if strategy.rule is None or "leverage" not in strategy.rule["sizing"]:
        return
    lev = float(strategy.parameters[strategy.rule["sizing"]["leverage"]])
    limit = margin_limit(tickers[t].market for t in strategy.tickers)
    if lev > limit:
        raise RegistryError(
            f"strategies/{strategy.id}: rule.sizing.leverage {lev:g} exceeds "
            f"venue margin limit {limit:g}"
        )
