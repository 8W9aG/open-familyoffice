"""Declarative strategies: a rule in the registry's YAML, run by one interpreter (#612).

A strategy's ``rule`` says everything it does, so no strategy needs code of its own. The rule
is data in a closed grammar (:data:`GRAMMAR`): there is no ``eval``, no expression in a
string, and no import. An unknown operator or field is a :class:`SpecError`. Every number in
a rule is the name of one of the strategy's parameters. So the ledger (#7) and the
sensitivity tests (#11) see each number.

A rule has four parts:

- ``score``: a node, read for each of the strategy's tickers.
- ``when``: a condition, optional. A ticker is held only where it is true.
- ``sizing``: how the scores become shares (:func:`interpreter.size`).
- ``scale``: a node, optional, that shrinks each share (:func:`regimes.scale.scaled`, #1532).

A node is a mapping with one key, its operator. ``price`` is the ticker's close (with
``days: weekdays`` for Mon–Fri in UTC, #823). ``series`` reads a dataset aligned on bars
(:func:`interpreter.clock_of`, #1074). ``clock`` gives the bar hour (#821), ``month_start``
and ``month_end`` count calendar days (#1203), and ``forecast`` fits past OLS (#824).
Ticker inputs read ``filed`` (#828), ``text`` (#1255), ``insider`` (#908), ``views`` (#1334),
``emotion`` (#1986) and ``cup`` (#1912). They also read ``carry`` (#1415), ``earnings`` (#915),
``greenwald`` (#806), ``piotroski`` (#811) and ``member`` (#865). ``regime`` and ``calm`` read
the market's condition from :mod:`conditions` (#1532). Each other node reads children
at offset ``back``. :func:`interpreter.interpret` reads only ``data`` up to ``now``, so no rule
looks ahead.

:func:`family` and :func:`trial` name a rule for the ledger. Two rules that differ only in a
parameter's value are two trials of one family.

To say something new, add an operator here, with tests, in its own PR. Don't write a module
for one strategy (``strategies/__init__.py`` gives the one exception).
"""

from __future__ import annotations

import hashlib
import importlib
import json
import math
from collections.abc import Mapping, Sequence
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from open_familyoffice.xbrl import NAMES

Parameters = Mapping[str, str | int | float | bool]

# Each operator's fields, by kind: a child node, a list of nodes, a parameter's name or a
# text. A field whose name ends in "?" is optional.
WINDOWED = ("return", "mean", "median", "min", "max", "sum", "zscore", "volatility",
            "skewness", "efficiency")  # fmt: skip
PAIRS = ("ratio", "difference", "gt", "lt", "ge", "le", "crosses_above", "crosses_below")
EVENT_WINDOWS = ("before", "after")
MONTH_DAYS = ("month_start", "month_end")  # a bar's place in its calendar month (#1203)
GRAMMAR: dict[str, dict[str, str]] = {
    "price": {"days?": "text", "dividends?": "text"},
    "ticker": {"id": "text"},  # another of the strategy's tickers' close (#1188)
    "series": {"dataset": "text", "symbol": "text", "field?": "text"},
    "clock": {"zone": "text"},
    **{op: {"days": "text"} for op in MONTH_DAYS},
    "filed": {"field": "text"},
    "insider": {"field": "text"},
    "text": {"field": "text"},  # a measure of the ticker's own 10-K and 10-Q text (#1255)
    "views": {},  # the ticker's own Wikipedia article's daily views (#1334)
    "emotion": {"name": "text"},  # a jump in one emotion in the ticker's news (#1986)
    "cup": {"field": "text"},  # the ticker's national team's cup matches (#1912)
    "regime": {"model": "text"},  # the market's condition, 0 the calmest (#1532)
    "calm": {"model": "text"},  # the filtered probability of the calmest condition (#1532)
    "carry": {},  # a currency pair's base short rate less its quote short rate (#1415)
    "cot": {"report": "text", "field": "text"},  # the ticker's own CFTC COT report
    "earnings": {"field": "text"},
    "greenwald": {"field": "text", "cost_of_capital": "param", "years": "param"},
    "narrative": {"field": "text", "terminal_growth": "param", "forecast_years": "param"},
    "piotroski": {"field": "text", "bm_quantile?": "param"},
    "member": {"index": "text"},
    "since": {"event": "text"},
    **{
        op: {"dataset": "text", "symbol": "text", "hours": "param", "field?": "text"}
        for op in EVENT_WINDOWS
    },  # fmt: skip
    "value": {"name": "param"},
    "lag": {"of": "node", "bars": "param"},
    "not": {"of": "node"},
    "and": {"of": "nodes"},
    "or": {"of": "nodes"},
    "rank": {"of": "node"},
    "percentile": {"of": "node"},
    **{op: {"of": "node", "window": "param"} for op in WINDOWED},
    **{op: {"a": "node", "b": "node"} for op in PAIRS},
    "forecast": {"y": "node", "x": "nodes", "window": "param", "ahead": "param", "step": "param"},
}
RULE = {"score": "node", "when?": "node", "sizing": "sizing", "scale?": "node"}
SIZING = {"weights": "text", "side": "text", "window?": "param", "top?": "param",
          "cap?": "param", "gross?": "param", "target_volatility?": "param",
          "target_variance?": "param"}  # fmt: skip
# The bars that price reads, and the days that the month inputs count: all, or Monday to Friday.
DAYS = ("all", "weekdays")
# What price does with a dividend: leave it out, or reinvest it on its ex-date (#1251).
DIVIDENDS = ("excluded", "reinvested")
EVENTS = ("distribution",)  # the spin-off events that ``since`` measures days from (#829)
CUP_FIELDS = ("plays", "loss")  # what cup reads of a team's matches (cup_reads, #1912)
GREENWALD_FIELDS = ("epv", "book", "ncav", "floor", "epv_to_book", "franchise")  # #806
NARRATIVE_FIELDS = ("value", "base_value", "upside", "failure_prob", "p_bull", "p_bear")  # #800
PIOTROSKI_FIELDS = ("score", "bm", "bm_cutoff", "cheap", "market_cap")  # #811
_FIELD_CHOICES = (("filed", NAMES), ("cup", CUP_FIELDS), ("greenwald", GREENWALD_FIELDS),
                  ("narrative", NARRATIVE_FIELDS), ("piotroski", PIOTROSKI_FIELDS))  # fmt: skip
WEIGHTS = ("equal", "score", "inverse_volatility")
SIDES = ("long", "long_short", "sign")
MAX_LEVERAGE = 10.0  # upper bound on a strategy's declared gross exposure cap (#962)


# Fields whose values a module lists that reads the store, so read at check time (#1255, #1532).
CHOICES_FROM = (
    ("text", "field", "filings", "FIELDS"), ("emotion", "name", "emotions", "EMOTIONS"),
    ("insider", "field", "insiders", "FIELDS"), ("earnings", "field", "earnings", "FIELDS"),
    ("member", "index", "membership", "ARTICLES"), ("regime", "model", "conditions", "MODELS"),
    ("calm", "model", "conditions", "MODELS"),
)  # fmt: skip


def choices_from() -> dict[tuple[str, str], list[str]]:
    """The allowed values of each field in :data:`CHOICES_FROM`, read from its module.

    Returns:
        The values, by ``(operator, field)``.
    """
    return {(op, key): list(getattr(importlib.import_module(f"open_familyoffice.{module}"), name))
            for op, key, module, name in CHOICES_FROM}  # fmt: skip


class SpecError(ValueError):
    """A rule breaks the grammar: an unknown operator or field, or a number with no name."""


# The grammar


def _fields(args: Any, fields: Mapping[str, str], parameters: Parameters, where: str) -> None:
    """Check the fields of a node, the rule or its sizing, each by its kind.

    Args:
        args: The mapping of fields.
        fields: The allowed fields and their kinds.
        parameters: The strategy's parameters.
        where: The place in the rule, for the error.

    Raises:
        SpecError: A field is unknown, missing or of the wrong kind.
    """
    if not isinstance(args, dict):
        raise SpecError(f"{where}: give its fields as a mapping")
    # A name that ends in "?" is optional, so strip the mark before comparing names.
    kinds = {name.rstrip("?"): kind for name, kind in fields.items()}
    if unknown := sorted(map(str, set(args) - set(kinds))):
        raise SpecError(f"{where}: unknown field {', '.join(unknown)}")
    if missing := [n for n in fields if not n.endswith("?") and n not in args]:
        raise SpecError(f"{where}: missing field {', '.join(missing)}")
    # Check each field by its kind. A parameter must name a number, so no literal reaches a rule.
    for name, value in args.items():
        kind, at = kinds[name], f"{where}.{name}"
        if kind == "node":
            node(value, parameters, at)
        elif kind == "sizing":
            _fields(value, SIZING, parameters, at)
        elif kind == "nodes":
            if not isinstance(value, list) or not value:
                raise SpecError(f"{at}: give a list of nodes")
            for i, child in enumerate(value):
                node(child, parameters, f"{at}[{i}]")
        elif kind == "param":
            number = parameters.get(value) if isinstance(value, str) else None
            if isinstance(number, bool) or not isinstance(number, int | float):
                raise SpecError(f"{at}: {value!r} is not the name of a numeric parameter")
        elif not isinstance(value, str):
            raise SpecError(f"{at}: give a text")


def _check_choice(op: str, args: Mapping[str, Any], where: str) -> None:
    """Check one operator's fixed text choices (days, field, index, event).

    Args:
        op: The operator name.
        args: Its fields.
        where: The node's place in the rule, for the error.

    Raises:
        SpecError: A text field is not one of the allowed choices.
    """
    # price and the month inputs share one list of day rules, so weekdays means one thing.
    if (op == "price" or op in MONTH_DAYS) and args.get("days", "all") not in DAYS:
        raise SpecError(f"{where}.{op}.days: one of {', '.join(DAYS)}")
    if op == "price" and args.get("dividends", "excluded") not in DIVIDENDS:
        raise SpecError(f"{where}.price.dividends: one of {', '.join(DIVIDENDS)}")
    for name, allowed in _FIELD_CHOICES:
        if op == name and args["field"] not in allowed:
            raise SpecError(f"{where}.{name}.field: one of {', '.join(allowed)}")
    for (name, key), choices in choices_from().items():
        if op == name and args[key] not in choices:
            raise SpecError(f"{where}.{name}.{key}: one of {', '.join(choices)}")
    if op == "since" and args["event"] not in EVENTS:
        # One event so far, so the join's separator never shows.
        names = ", ".join(EVENTS)  # pragma: no mutate
        raise SpecError(f"{where}.since.event: one of {names}")


def _check_op(op: str, args: Mapping[str, Any], parameters: Parameters, where: str) -> None:
    """Check one operator's allowed texts and parameter bounds beyond field kinds.

    Args:
        op: The operator name.
        args: Its fields.
        parameters: The strategy's parameters.
        where: The node's place in the rule, for the error.

    Raises:
        SpecError: A field's text or parameter value breaks the operator's constraint.
    """
    _check_choice(op, args, where)
    # Check parameter-value bounds that field kinds alone cannot express.
    if op == "forecast":
        window, ahead, step = (float(parameters[args[k]]) for k in ("window", "ahead", "step"))
        if not all(n.is_integer() and n >= 1 for n in (ahead, step)):
            raise SpecError(f"{where}.forecast: ahead and step must be whole numbers, at least 1")
        if not (window.is_integer() and window >= len(args["x"]) + 2):
            raise SpecError(f"{where}.forecast.window: at least 2 more samples than x has nodes")
    if op == "clock":
        try:
            ZoneInfo(args["zone"])
        except (ZoneInfoNotFoundError, ValueError):
            raise SpecError(f"{where}.clock.zone: no time zone {args['zone']!r}") from None
    if op in EVENT_WINDOWS:
        span = float(parameters[args["hours"]])
        if not math.isfinite(span) or span <= 0:
            raise SpecError(f"{where}.{op}.hours: {args['hours']} must be positive")
    if op == "greenwald":
        from open_familyoffice.greenwald import check_params

        check_params(args, parameters, where)
    if op == "narrative":
        from open_familyoffice.dcf_reads import check_params as check_narrative

        check_narrative(args, parameters, where)
    if op == "piotroski":
        from open_familyoffice.piotroski_reads import check_params as check_piotroski

        check_piotroski(args, parameters, where)
    if op == "cot":
        from open_familyoffice.cot import field_error  # cot imports units.Source

        if err := field_error(args["report"], args["field"], where):
            raise SpecError(err)


def node(value: Any, parameters: Parameters, where: str) -> None:
    """Check one node, and its children, against :data:`GRAMMAR`.

    Args:
        value: The node.
        parameters: The strategy's parameters.
        where: The node's place in the rule, for the error.

    Raises:
        SpecError: The node breaks the grammar.
    """
    if not isinstance(value, dict) or len(value) != 1:
        raise SpecError(f"{where}: a node is a mapping with one operator")
    [(op, args)] = value.items()
    if op not in GRAMMAR:
        raise SpecError(f"{where}: unknown operator {op!r}")
    mapping = {} if args is None else args
    _fields(mapping, GRAMMAR[op], parameters, f"{where}.{op}")
    _check_op(op, mapping, parameters, where)


def check(rule: Any, parameters: Parameters, tickers: Sequence[str] | None = None,
          reads: Sequence[str] = ()) -> dict[str, Any]:  # fmt: skip
    """Check a rule against the grammar.

    Args:
        rule: The parsed YAML of the rule.
        parameters: The strategy's parameters.
        tickers: Traded tickers a ``ticker`` node may name, or None to leave names unchecked.
        reads: Read-only tickers that ``ticker`` nodes may also name (#1411).

    Returns:
        The rule.

    Raises:
        SpecError: The rule breaks the grammar, or names a ticker outside ``tickers`` and ``reads``.
    """
    _fields(rule, RULE, parameters, "rule")
    # A ticker that a rule reads must be one the harness pulls: traded or in reads (#1411).
    allowed = (set(tickers) | set(reads)) if tickers is not None else None
    foreign = sorted(set(named_tickers(rule)) - allowed) if allowed is not None else []
    if foreign:
        raise SpecError(f"rule: ticker({foreign[0]}) isn't one of the strategy's tickers or reads")
    sizing = rule["sizing"]
    if sizing["weights"] not in WEIGHTS:
        raise SpecError(f"rule.sizing.weights: one of {', '.join(WEIGHTS)}")
    if sizing["side"] not in SIDES:
        raise SpecError(f"rule.sizing.side: one of {', '.join(SIDES)}")
    if "gross" in sizing and not 0 < float(parameters[sizing["gross"]]) <= MAX_LEVERAGE:
        raise SpecError(f"rule.sizing.gross: {sizing['gross']} must be in (0, {MAX_LEVERAGE:g}]")
    if "cap" in sizing and not 0 < float(parameters[sizing["cap"]]) <= 1:
        raise SpecError(f"rule.sizing.cap: {sizing['cap']} must be in (0, 1]")
    top = 1.0  # pragma: no mutate, equivalent: with no top, any whole default of at least 1 passes
    if "top" in sizing:
        top = float(parameters[sizing["top"]])
    if not (top.is_integer() and top >= 1):
        raise SpecError(f"rule.sizing.top: {sizing['top']} must be a whole number, at least 1")
    targets = [name for name in ("target_volatility", "target_variance") if name in sizing]
    if len(targets) > 1:
        raise SpecError("rule.sizing: target_volatility and target_variance can't both be set")
    if (sizing["weights"] == "inverse_volatility" or targets) and "window" not in sizing:
        raise SpecError("rule.sizing: inverse_volatility and a target need a window")
    return dict(rule)


def leverage(raw: Any, rule: Mapping[str, Any] | None, parameters: Parameters) -> float:
    """Validate a strategy's declared gross cap and check its rule's ``gross`` against it (#962).

    Args:
        raw: The strategy YAML's gross cap value (default 1.0).
        rule: The checked rule, or None for a code strategy.
        parameters: The strategy's parameters.

    Returns:
        The validated gross cap as a float.

    Raises:
        SpecError: ``raw`` is not a number in ``[1, MAX_LEVERAGE]``, or ``rule.sizing.gross``
            exceeds it.
    """
    if (
        isinstance(raw, bool)
        or not isinstance(raw, int | float)
        or not (1 <= float(raw) <= MAX_LEVERAGE)
    ):
        raise SpecError(f"leverage must be a number in [1, {MAX_LEVERAGE:g}]")
    cap = float(raw)
    if (
        rule is not None
        and "gross" in rule["sizing"]
        and float(parameters[rule["sizing"]["gross"]]) > cap
    ):
        raise SpecError(f"rule.sizing.gross exceeds leverage {cap:g}")
    return cap


def _found(rule: Any, op: str, key: str) -> set[str]:
    """The values of one field of every node of one operator in a rule.

    Args:
        rule: A checked rule, or any part of one.
        op: The operator, such as ``filed``.
        key: Its field, such as ``field``.

    Returns:
        The values.
    """
    if isinstance(rule, list):
        return set().union(*(_found(x, op, key) for x in rule))
    if not isinstance(rule, Mapping):
        return set()
    found = {rule[op][key]} if isinstance(rule.get(op), Mapping) else set()
    return found.union(*(_found(v, op, key) for v in rule.values()))


def text_fields(rule: Any) -> set[str]:
    """The ``sec-text`` measures that a rule's ``text`` inputs read (#1255).

    Args:
        rule: A checked rule, or any part of one.

    Returns:
        The measures' names.

    Examples:
        >>> sorted(text_fields({"rank": {"of": {"text": {"field": "jaccard_full"}}}}))
        ['jaccard_full']
    """
    return _found(rule, "text", "field")


def filed_fields(rule: Any) -> set[str]:
    """The ``sec-xbrl`` fields that a rule's ``filed`` inputs read (#828).

    Args:
        rule: A checked rule, or any part of one.

    Returns:
        The fields.
    """
    return _found(rule, "filed", "field")


def insider_fields(rule: Any) -> set[str]:
    """The ``sec-insiders`` fields that a rule's ``insider`` inputs read (#908).

    Args:
        rule: A checked rule, or any part of one.

    Returns:
        The fields.
    """
    return _found(rule, "insider", "field")


def earnings_fields(rule: Any) -> set[str]:
    """The ``earnings`` fields that a rule's ``earnings`` inputs read (#915).

    Args:
        rule: A checked rule, or any part of one.

    Returns:
        The fields.
    """
    return _found(rule, "earnings", "field")


def uses(rule: Any, op: str) -> bool:
    """Return whether a rule has a node of one operator anywhere, such as ``views`` (#1334).

    Args:
        rule: A checked rule, or any part of one.
        op: The operator.

    Returns:
        True when some node in the rule is ``op``.

    Examples:
        >>> uses({"score": {"mean": {"of": {"views": {}}, "window": "n"}}}, "views")
        True
        >>> uses([{"price": {}}], "views")
        False
        >>> uses("views", "views")
        False
    """
    if isinstance(rule, list):
        return any(uses(x, op) for x in rule)
    if not isinstance(rule, Mapping):
        return False
    return op in rule or any(uses(v, op) for v in rule.values())


def indexes(rule: Any) -> set[str]:
    """The indexes that a rule's ``member`` inputs read (#865).

    Args:
        rule: A checked rule, or any part of one.

    Returns:
        The indexes.
    """
    return _found(rule, "member", "index")


def named_tickers(value: Any) -> list[str]:
    """The ids that a rule's ``ticker`` nodes name, in the order they come (#1188).

    Args:
        value: A rule, a node, or any part of one.

    Returns:
        The ids, with repeats.
    """
    if isinstance(value, Mapping):
        if set(value) == {"ticker"} and isinstance(value["ticker"], Mapping):
            return [str(value["ticker"]["id"])]
        return [t for v in value.values() for t in named_tickers(v)]
    if isinstance(value, list):
        return [t for v in value for t in named_tickers(v)]
    return []


def family(rule: Mapping[str, Any]) -> str:
    """The rule's family: the SHA-256 of its normal form, with its parameters' names only.

    Args:
        rule: A checked rule.

    Returns:
        The hash, as hex.
    """
    text = json.dumps(rule, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def trial(rule: Mapping[str, Any], parameters: Parameters) -> str:
    """The rule's trial: its family's hash, with each parameter's value.

    Args:
        rule: A checked rule.
        parameters: The strategy's parameters.

    Returns:
        The hash, as hex.
    """
    text = json.dumps([family(rule), dict(parameters)], sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()
