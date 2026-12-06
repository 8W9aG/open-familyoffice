"""Declarative strategies: a rule in the registry's YAML, run by one interpreter (#612).

A strategy's ``rule`` says everything it does, so no strategy needs code of its own. The rule
is data in a closed grammar (:data:`GRAMMAR`): there is no ``eval``, no expression in a
string, and no import. An unknown operator or field is a :class:`SpecError`. Every number in
a rule is the name of one of the strategy's parameters. So the ledger (#7) and the
sensitivity tests (#11) see each number.

A rule has three parts:

- ``score``: a node, read for each of the strategy's tickers.
- ``when``: a condition, optional. A ticker is held only where it is true.
- ``sizing``: how the scores become shares (:func:`interpreter.size`).

A node is a mapping with one key, its operator. An input reads a series. ``price`` is the
ticker's close, and ``series`` is one of the strategy's datasets. ``clock`` is the time each of
the ticker's bars starts, in hours of a named zone (14:30 is 14.5). With ``clock``, a rule can
act on one bar of the day (#821). ``month_end`` counts the days left in the month of each of
the ticker's bars, with the bar's own day. It is 1 on the month's last day. ``month_start``
counts the days of the month up to the bar's day, with the bar's own day. It is 1 on the
month's first day. With ``days: weekdays`` they count Monday to Friday, and
with ``days: all`` every day. They read only the calendar, never which bars come later
(#1203). ``price`` with ``days: weekdays`` reads only the bars of
Monday to Friday, in UTC. Then a window of bars spans the same time for a coin that trades
every day as for a stock (#823). ``forecast`` fits a regression on past samples only, and
forecasts with today's inputs (#824). ``filed`` is a field of the ticker's own filings in
``sec-xbrl``, such as its annual revenue, as filed by then (#828). ``text`` is a measure of
the ticker's own 10-K and 10-Q text in ``sec-text``, such as ``jaccard_full``. It too is as
filed by then (#1255). ``insider`` reads a field
of the ticker's Form 4 filings in ``sec-insiders``, summed onto each trading day (#908). A
rule can use it for net open-market purchases over a window (Lakonishok & Lee, 2001, #910;
Cohen, Malloy & Pomorski, 2012, #911). ``views`` reads the daily views of the ticker's own
English Wikipedia article in ``wikipedia-pageviews``, on the ticker's bars (#1334). At each
bar it is the last day's views visible then, and a day counts as known a day after it ends.
A ticker with no article has no value. ``emotion`` reads a jump in one emotion in the news
about the ticker, from its ``gdelt`` series (#1986). At each bar it is the largest jump made
public since the bar before (``emotions.jumps``), and 0 when there is none. It has no value
before the ticker's 60 days with a score are public. So
``sum(gt(emotion(fear), $z), n)`` counts the jumps over the last ``n`` bars. ``cup`` reads the
cup matches of the ticker's national team (:mod:`cup_reads`, #1912). ``carry`` is a
currency pair's base short rate less its quote short rate, in percent a year (#1415). The
ticker's ``rates`` names the two series.
Each rate is read as a ``series`` is: at each bar, the last value visible then. A ticker with
no ``rates``, or a bar with either rate unknown, has no value. ``member`` is 1 while the
ticker is a member of an index, as known then, else 0 (#865). Each other node reads its
children at an offset of ``back`` bars, so ``lag`` and the crossings need no state. Beside the
ticker's bars, a ``series`` is read on those bars, at each its last value visible then (#1074,
:func:`interpreter.clock_of`).
:func:`interpreter.interpret` gives the ``targets(data, now)`` function that the harness and
the tick call. It reads only ``data``, which holds the bars up to ``now``, so no rule can look
ahead.

:func:`family` and :func:`trial` name a rule for the ledger. Two rules that differ only in a
parameter's value are two trials of one family.

To say something new, add an operator here, with tests, in its own PR. Don't write a module
for one strategy (``strategies/__init__.py`` gives the one exception).
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Mapping, Sequence
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from open_familyoffice.xbrl import NAMES

Parameters = Mapping[str, str | int | float | bool]

# Each operator's fields, by kind: a child node, a list of nodes, a parameter's name or a
# text. A field whose name ends in "?" is optional.
WINDOWED = ("return", "mean", "median", "min", "sum", "zscore", "volatility", "skewness")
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
    "carry": {},  # a currency pair's base short rate less its quote short rate (#1415)
    "earnings": {"field": "text"},
    "member": {"index": "text"},
    "since": {"event": "text"},
    **{
        op: {"dataset": "text", "symbol": "text", "hours": "param", "field?": "text"}
        for op in EVENT_WINDOWS
    },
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
RULE = {"score": "node", "when?": "node", "sizing": "sizing"}
SIZING = {"weights": "text", "side": "text", "window?": "param", "top?": "param",
          "cap?": "param", "gross?": "param", "target_volatility?": "param",
          "target_variance?": "param"}  # fmt: skip
# The bars that price reads, and the days that the month inputs count: all, or Monday to Friday.
DAYS = ("all", "weekdays")
# What price does with a dividend: leave it out, or reinvest it on its ex-date (#1251).
DIVIDENDS = ("excluded", "reinvested")
EVENTS = ("distribution",)  # the spin-off events that ``since`` measures days from (#829)
CUP_FIELDS = ("plays", "loss")  # what cup reads of a team's matches (cup_reads, #1912)
WEIGHTS = ("equal", "score", "inverse_volatility")
SIDES = ("long", "long_short", "sign")
MAX_LEVERAGE = 10.0  # upper bound on a strategy's declared gross exposure cap (#962)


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
    for name, allowed in (("filed", NAMES), ("cup", CUP_FIELDS)):  # a fixed list of fields
        if op == name and args["field"] not in allowed:
            raise SpecError(f"{where}.{name}.field: one of {', '.join(allowed)}")
    if op == "text":
        from open_familyoffice.filings import FIELDS as TEXT_FIELDS  # filings reads the store

        if args["field"] not in TEXT_FIELDS:
            raise SpecError(f"{where}.text.field: one of {', '.join(TEXT_FIELDS)}")
    if op == "emotion":
        from open_familyoffice.emotions import EMOTIONS  # a cycle: emotions reads the store

        if args["name"] not in EMOTIONS:
            raise SpecError(f"{where}.emotion.name: one of {', '.join(EMOTIONS)}")
    if op == "insider":
        from open_familyoffice.insiders import FIELDS as INSIDER_FIELDS  # store reads units/spec

        if args["field"] not in INSIDER_FIELDS:
            raise SpecError(f"{where}.insider.field: one of {', '.join(INSIDER_FIELDS)}")
    if op == "earnings":
        from open_familyoffice.earnings import FIELDS as EARNINGS_FIELDS  # store reads units/spec

        if args["field"] not in EARNINGS_FIELDS:
            raise SpecError(f"{where}.earnings.field: one of {', '.join(EARNINGS_FIELDS)}")
    if op == "member":
        from open_familyoffice.membership import ARTICLES  # a cycle: store reads units and spec

        if args["index"] not in ARTICLES:
            # One index so far, so the join's separator never shows.
            names = ", ".join(ARTICLES)  # pragma: no mutate
            raise SpecError(f"{where}.member.index: one of {names}")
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
