"""Closed expression compiler and JSON Schema for strategy rules (#643).

A strategy's rule stays a canonical tree in :mod:`open_familyoffice.spec`. This module turns
a short expression string, such as ``return(price, lookback)`` or
``series(fred.VIXCLS) < $calm``, into that exact tree when the registry loads. Because it runs
at load time, :func:`spec.check`, :func:`spec.family`, :func:`spec.trial` and the interpreter
stay unchanged. An expression therefore hashes to the same value as its tree.

There is no ``eval``, no Python and no bare number: numbers come from ``$parameter`` or a
parameter-name argument. :func:`schema` builds ``registry/strategy.schema.json`` directly from
:data:`spec.GRAMMAR` so editors check and complete rules as they are typed.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

from open_familyoffice import spec

Token = tuple[str, str]
COMPARISONS = {"<": "lt", "<=": "le", ">": "gt", ">=": "ge"}
_TOKEN = re.compile(
    r"\s*(?:(?P<CMP><=|>=|<|>)|(?P<PUNCT>[()\[\],])|"
    r"\$(?P<PARAM>[A-Za-z_][A-Za-z0-9_]*)|"
    r"(?P<NUM>[0-9]+(?:\.[0-9]+)?)|"
    r"(?P<WORD>[A-Za-z_][A-Za-z0-9_./-]*))"
)


def _tokenize(text: str) -> list[Token]:
    """Split an expression into closed tokens, rejecting unknown characters.

    Args:
        text: The expression string.

    Returns:
        The tokens, each as ``(kind, value)``.

    Raises:
        spec.SpecError: The expression holds an unexpected character.
    """
    tokens: list[Token] = []
    pos, end = 0, len(text)
    while pos < end:
        match = _TOKEN.match(text, pos)
        if match is None:
            rest = text[pos:].lstrip()
            if not rest:
                break
            raise spec.SpecError(f"unexpected {rest[0]!r} in expression")
        kind = str(match.lastgroup)
        value = match.group(kind)
        tokens.append((value, value) if kind == "PUNCT" else (kind, value))
        pos = match.end()
    return tokens


class _Parser:
    """Recursive-descent parser from closed tokens to a canonical :data:`spec.GRAMMAR` tree."""

    def __init__(self, tokens: list[Token]) -> None:
        """Store the token stream at position zero.

        Args:
            tokens: The tokens from :func:`_tokenize`.
        """
        self.tokens = tokens
        self.pos = 0

    def _peek(self) -> Token | None:
        """The next token without advancing, or None at the end.

        Returns:
            The next token, or None.
        """
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def _take(self, expected: str, message: str) -> str:
        """Consume a token of kind ``expected``, or raise :class:`spec.SpecError`.

        Args:
            expected: The required token kind.
            message: The error message when another token sits here.

        Returns:
            The consumed token's text.

        Raises:
            spec.SpecError: The next token does not match ``expected``.
        """
        tok = self._peek()
        if tok is None or tok[0] != expected:
            raise spec.SpecError(message)
        self.pos += 1
        return tok[1]

    def parse(self) -> dict[str, Any]:
        """Parse one complete expression and refuse trailing tokens.

        Returns:
            The canonical node tree.

        Raises:
            spec.SpecError: The expression is empty or has trailing tokens.
        """
        node = self._or()
        if (rest := self._peek()) is not None:
            raise spec.SpecError(f"unexpected trailing {rest[1]!r} in expression")
        return node

    def _or(self) -> dict[str, Any]:
        """Parse ``and`` terms joined by ``or``.

        Returns:
            The node, or an ``or`` node when two or more terms appear.
        """
        items = [self._and()]
        while self._peek() == ("WORD", "or"):
            self.pos += 1
            items.append(self._and())
        return items[0] if len(items) == 1 else {"or": {"of": items}}

    def _and(self) -> dict[str, Any]:
        """Parse ``not`` terms joined by ``and``.

        Returns:
            The node, or an ``and`` node when two or more terms appear.
        """
        items = [self._not()]
        while self._peek() == ("WORD", "and"):
            self.pos += 1
            items.append(self._not())
        return items[0] if len(items) == 1 else {"and": {"of": items}}

    def _not(self) -> dict[str, Any]:
        """Parse prefix ``not`` or a comparison.

        Returns:
            The node.
        """
        if self._peek() == ("WORD", "not"):
            self.pos += 1
            return {"not": {"of": self._not()}}
        return self._cmp()

    def _cmp(self) -> dict[str, Any]:
        """Parse an atom, optionally compared with ``<``, ``<=``, ``>`` or ``>=``.

        Returns:
            The node.
        """
        left = self._atom()
        tok = self._peek()
        if tok is not None and tok[0] == "CMP":
            self.pos += 1
            return {COMPARISONS[tok[1]]: {"a": left, "b": self._atom()}}
        return left

    def _atom(self) -> dict[str, Any]:
        """Parse a parenthesized group, a ``$parameter``, a bare operator or an operator call.

        Returns:
            The node.

        Raises:
            spec.SpecError: The token is missing, a bare number or an unknown name.
        """
        tok = self._peek()
        if tok is None:
            raise spec.SpecError("unexpected end of expression")
        kind, text = tok
        if kind == "(":
            self.pos += 1
            inner = self._or()
            self._take(")", "unbalanced parentheses in expression")
            return inner
        if kind == "PARAM":
            self.pos += 1
            return {"value": {"name": text}}
        if kind == "NUM":
            raise spec.SpecError(f"bare number {text!r} is not allowed: use a $parameter")
        if kind != "WORD":
            raise spec.SpecError(f"unexpected {text!r} in expression")
        self.pos += 1
        if text not in spec.GRAMMAR:
            raise spec.SpecError(f"unknown operator {text!r}")
        # An operator with no required field, such as `price` or `views` (#1334), can be bare.
        # Every other operator needs `(...)`.
        if self._peek() != ("(", "(") and all(f.endswith("?") for f in spec.GRAMMAR[text]):
            return {text: {}}
        self._take("(", f"{text}: expected '('")
        return self._call(text)

    def _word(self, where: str, kind: str) -> str:
        """Consume a single identifier or text argument, refusing bare numbers.

        Args:
            where: The operator and field name for errors.
            kind: ``param`` or ``text``.

        Returns:
            The token's text.

        Raises:
            spec.SpecError: A bare number or wrong token sits in the slot.
        """
        tok = self._peek()
        if tok is not None and tok[0] == "NUM":
            raise spec.SpecError(f"{where}: bare number {tok[1]!r} is not allowed")
        return self._take("WORD", f"{where}: expected a {kind}")

    def _series(self) -> dict[str, Any]:
        """Parse ``series(dataset.symbol[, field])`` or ``series(dataset, symbol[, field])``.

        Returns:
            The ``series`` node.

        Raises:
            spec.SpecError: The arguments do not name a dataset and symbol.
        """
        args = [self._word("series", "text")]
        while self._peek() == (",", ","):
            self.pos += 1
            args.append(self._word("series", "text"))
        self._take(")", "series: expected ')'")
        # Accept dotted `dataset.symbol[, field]` as well as positional `dataset, symbol[, field]`.
        if len(args) == 1:
            if "." not in args[0]:
                raise spec.SpecError("series: give dataset.symbol or dataset, symbol")
            dataset, symbol = args[0].split(".", 1)
            out = {"dataset": dataset, "symbol": symbol}
        elif len(args) == 2:
            if "." in args[0]:
                dataset, symbol = args[0].split(".", 1)
                out = {"dataset": dataset, "symbol": symbol, "field": args[1]}
            else:
                out = {"dataset": args[0], "symbol": args[1]}
        elif len(args) == 3:
            out = {"dataset": args[0], "symbol": args[1], "field": args[2]}
        else:
            raise spec.SpecError("series: too many arguments")
        if not out["dataset"] or not out["symbol"]:
            raise spec.SpecError("series: give both dataset and symbol")
        return {"series": out}

    def _call(self, op: str) -> dict[str, Any]:
        """Parse one operator's call arguments using :data:`spec.GRAMMAR`.

        Args:
            op: The operator name, already verified to be in :data:`spec.GRAMMAR`.

        Returns:
            The canonical ``{op: args}`` node.

        Raises:
            spec.SpecError: Arguments are missing, extra or malformed.
        """
        if op == "series":
            return self._series()
        if op in ("and", "or"):
            items = [self._or()]
            while self._peek() == (",", ","):
                self.pos += 1
                items.append(self._or())
            self._take(")", f"{op}: expected ')'")
            return {op: {"of": items}}
        out: dict[str, Any] = {}
        # Match each positional argument against the operator's declared fields in order.
        for index, (raw, kind) in enumerate(spec.GRAMMAR[op].items()):
            name, optional = raw.rstrip("?"), raw.endswith("?")
            if self._peek() == (")", ")"):
                if optional:
                    break
                raise spec.SpecError(f"{op}: missing argument {name}")
            if index:
                self._take(",", f"{op}: expected ',' before {name}")
            out[name] = self._arg(f"{op}.{name}", kind)
        if self._peek() == (",", ","):
            raise spec.SpecError(f"{op}: too many arguments")
        self._take(")", f"{op}: unbalanced parentheses")
        return {op: out}

    def _arg(self, where: str, kind: str) -> Any:
        """Parse one call argument according to its :data:`spec.GRAMMAR` kind.

        Args:
            where: ``<op>.<field>`` for error messages.
            kind: ``node``, ``nodes``, ``param`` or ``text``.

        Returns:
            The compiled argument value.
        """
        if kind == "node":
            return self._or()
        if kind == "nodes":
            self._take("[", f"{where}: expected '['")
            items = [self._or()]
            while self._peek() == (",", ","):
                self.pos += 1
                items.append(self._or())
            self._take("]", f"{where}: expected ']'")
            return items
        return self._word(where, kind)


def parse(text: str) -> dict[str, Any]:
    """Compile one rule expression string to its canonical :data:`spec.GRAMMAR` tree (#643).

    Args:
        text: The expression string, such as ``return(price, lookback)``.

    Returns:
        The canonical node tree.
    """
    return _Parser(_tokenize(text)).parse()


def compile_rule(rule: Any) -> Any:
    """Turn expression strings in a rule's ``score`` and ``when`` fields into canonical trees.

    Tree values and non-mapping rules pass through unchanged for :func:`spec.check`.

    Args:
        rule: The parsed YAML of a strategy's ``rule``.

    Returns:
        A copy of ``rule`` with any string ``score`` or ``when`` compiled to a tree.
    """
    if not isinstance(rule, Mapping):
        return rule
    out = dict(rule)
    for key in ("score", "when"):
        if isinstance(out.get(key), str):
            out[key] = parse(out[key])
    return out


def _field_schema(
    op: str, name: str, kind: str, choices: Mapping[tuple[str, str], list[str]]
) -> Any:
    """JSON Schema for one operator field.

    Args:
        op: The operator name.
        name: The field name without any trailing ``?``.
        kind: Its kind in :data:`spec.GRAMMAR`.
        choices: Allowed string enums keyed by ``(op, field)``.

    Returns:
        A JSON Schema mapping.
    """
    if kind == "node":
        return {"$ref": "#/$defs/node"}
    if kind == "nodes":
        return {"type": "array", "minItems": 1, "items": {"$ref": "#/$defs/node"}}
    if (op, name) in choices:
        return {"type": "string", "enum": choices[(op, name)]}
    return {"type": "string", "minLength": 1}


def _operator_schema(op: str, fields: Mapping[str, str],
                     choices: Mapping[tuple[str, str], list[str]]) -> dict[str, Any]:  # fmt: skip
    """JSON Schema for one node operator in :data:`spec.GRAMMAR`.

    Args:
        op: The operator name.
        fields: Its declared fields and kinds.
        choices: Allowed string enums keyed by ``(op, field)``.

    Returns:
        A JSON Schema object matching ``{op: args}``.
    """
    props = {k.rstrip("?"): _field_schema(op, k.rstrip("?"), v, choices) for k, v in fields.items()}
    required = [k for k in fields if not k.endswith("?")]
    body: dict[str, Any] = {"type": "object", "properties": props, "additionalProperties": False}
    if required:
        body["required"] = required
    else:
        body = {"anyOf": [body, {"type": "null"}]}
    return {
        "type": "object",
        "properties": {op: body},
        "required": [op],
        "additionalProperties": False,
    }


def _choices() -> dict[tuple[str, str], list[str]]:
    """The allowed values of each text field that has a fixed list, by operator and field.

    Returns:
        The values, by ``(operator, field)``.
    """
    from open_familyoffice import cot
    from open_familyoffice.earnings import FIELDS as EARNINGS_FIELDS
    from open_familyoffice.emotions import EMOTIONS
    from open_familyoffice.filings import FIELDS as TEXT_FIELDS
    from open_familyoffice.insiders import FIELDS as INSIDER_FIELDS
    from open_familyoffice.membership import ARTICLES
    from open_familyoffice.xbrl import NAMES as XBRL_NAMES

    # Defer dataset imports above to avoid cycles, then map each enum field.
    return {
        **{(op, "days"): list(spec.DAYS) for op in ("price", *spec.MONTH_DAYS)},
        ("filed", "field"): list(XBRL_NAMES),
        ("insider", "field"): list(INSIDER_FIELDS),
        ("text", "field"): list(TEXT_FIELDS),
        ("emotion", "name"): list(EMOTIONS),
        ("cup", "field"): list(spec.CUP_FIELDS),
        ("cot", "report"): list(cot.REPORTS),
        ("cot", "field"): cot.all_fields(),
        ("earnings", "field"): list(EARNINGS_FIELDS),
        ("greenwald", "field"): list(spec.GREENWALD_FIELDS),
        ("narrative", "field"): list(spec.NARRATIVE_FIELDS),
        ("piotroski", "field"): list(spec.PIOTROSKI_FIELDS),
        ("member", "index"): list(ARTICLES),
        ("since", "event"): list(spec.EVENTS),
    }


def _rule_defs() -> dict[str, Any]:
    """Build ``$defs`` for ``rule`` and ``node`` directly from :data:`spec.GRAMMAR`.

    Returns:
        The ``$defs`` mapping for :func:`schema`.
    """
    choices = _choices()
    # Derive sizing and every node operator directly from spec so schema and grammar stay in sync.
    sizing_props: dict[str, Any] = {
        "weights": {"type": "string", "enum": list(spec.WEIGHTS)},
        "side": {"type": "string", "enum": list(spec.SIDES)},
        **{
            k.removesuffix("?"): {"type": "string", "minLength": 1}
            for k in spec.SIZING
            if k not in ("weights", "side")
        },  # fmt: skip
    }
    node_or_expr = {"oneOf": [{"$ref": "#/$defs/node"}, {"type": "string", "minLength": 1}]}
    sizing = {"type": "object", "required": ["weights", "side"], "additionalProperties": False,
              "properties": sizing_props}  # fmt: skip
    return {
        "rule": {
            "type": "object",
            "required": ["score", "sizing"],
            "additionalProperties": False,
            "properties": {"score": node_or_expr, "when": node_or_expr, "sizing": sizing},
        },  # fmt: skip
        "node": {
            "oneOf": [_operator_schema(op, fields, choices) for op, fields in spec.GRAMMAR.items()]
        },
    }


def schema() -> dict[str, Any]:
    """Generate the Draft 2020-12 JSON Schema for a strategy YAML from :data:`spec.GRAMMAR`.

    Returns:
        The JSON Schema mapping written to ``registry/strategy.schema.json``.
    """
    from open_familyoffice import model_spec, source_dates
    from open_familyoffice.units import HORIZONS, STATUSES
    from open_familyoffice.wanted import ACCESS, IMPACTS

    text = {"type": "string", "minLength": 1}
    scalar = {"type": ["string", "number", "boolean"]}
    source = {"type": "object", "required": ["dataset", "symbol"], "additionalProperties": False,
              "properties": {"dataset": text, "symbol": text}}  # fmt: skip
    wanted_props = {
        "dataset": text, "provider": text, "adds": text, "expected": text, "cost": text,
        "access": {"type": "string", "enum": list(ACCESS)},
        "impact": {"type": "string", "enum": list(IMPACTS)},
    }  # fmt: skip
    wanted = {
        "type": "object", "additionalProperties": False, "properties": wanted_props,
        "required": ["dataset", "provider", "access", "adds", "expected"],
    }  # fmt: skip
    # Top-level strategy properties mirror open_familyoffice.units._strategy.
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "Open Family Office strategy", "type": "object", "additionalProperties": False,
        "required": ["name", "description", "horizon", "status", "tickers"],
        "properties": {
            "name": text, "description": text, "benchmark": text, "family": text,
            "horizon": {"type": "string", "enum": list(HORIZONS)},
            "status": {"type": "string", "enum": list(STATUSES)},
            "tickers": {"type": "array", "minItems": 1, "items": text},
            "datasets": {"type": "array", "items": source},
            "parameters": {"type": "object", "additionalProperties": scalar},
            "reads": {"type": "array", "items": text}, "rule": {"$ref": "#/$defs/rule"},
            "edges": {"type": "array", "items": {"type": "object"}},
            "search": {"type": "object",
                       "additionalProperties": {"type": "array", "minItems": 2, "items": scalar}},
            "leverage": {"type": "number", "minimum": 1, "maximum": spec.MAX_LEVERAGE},
            "wanted": {"type": "array", "items": wanted},
            "source": source_dates.schema(text), "model": model_spec.schema(text),
        },
        "$defs": _rule_defs(),
    }  # fmt: skip
