"""The checks of a registry unit's fields, shared by each kind of unit (:mod:`units`).

Each check takes the unit's file, so that its :class:`RegistryError` names the file.
"""

from __future__ import annotations

import re
from collections.abc import Container, Iterable, Mapping
from pathlib import Path
from typing import Any, cast

# The lifecycle of a strategy or a portfolio: worked on, paper traded, or stopped.
PRELIVE, LIVE, RETIRED = "prelive", "live", "retired"
# The most characters of a field that the site draws as a tag, such as a ticker's venue. A tag
# of this length fits a phone's width (#3120).
MAX_TAG = 40


class RegistryError(ValueError):
    """A unit's file is wrong: a missing or unknown field, a bad value, or a bad reference."""


def read_fields(path: Path, data: Any, required: set[str], optional: set[str]) -> dict[str, Any]:
    """The unit's fields, after a check that each required one is there and none is unknown.

    Args:
        path: The unit's file, for the error.
        data: The parsed YAML.
        required: The fields that the kind must have.
        optional: The fields that the kind may have.

    Returns:
        The fields.

    Raises:
        RegistryError: The file isn't a mapping, lacks a field, or has an unknown one.
    """
    if not isinstance(data, dict):
        raise RegistryError(f"{path}: not a mapping of fields")
    missing, unknown = required - set(data), set(data) - required - optional
    if missing:
        raise RegistryError(f"{path}: missing {', '.join(sorted(missing))}")
    if unknown:
        raise RegistryError(f"{path}: unknown {', '.join(sorted(unknown))}")
    return data


def choice(path: Path, name: str, value: Any, allowed: tuple[str, ...]) -> str:
    """``value``, after a check that it is one of ``allowed``.

    Args:
        path: The unit's file, for the error.
        name: The field's name, for the error.
        value: The field's value.
        allowed: The values that the field may have.

    Returns:
        The value.

    Raises:
        RegistryError: The value isn't one of ``allowed``.
    """
    if value not in allowed:
        raise RegistryError(f"{path}: {name} {value!r} is not one of {', '.join(allowed)}")
    return cast(str, value)  # pragma: no mutate, equivalent: cast only types


def tag(path: Path, name: str, value: Any) -> str:
    """A field that the site draws as a tag, after a check that it is short (#3120).

    Args:
        path: The unit's file, for the error.
        name: The field's name, for the error.
        value: The field's value.

    Returns:
        The text.

    Raises:
        RegistryError: It isn't a string, it is blank, it has a line break, or it is longer
            than :data:`MAX_TAG`.
    """
    if not isinstance(value, str) or not value.strip() or "\n" in value:
        raise RegistryError(f"{path}: {name} {value!r} must be one line of text")
    if len(value) > MAX_TAG:
        raise RegistryError(
            f"{path}: {name} has {len(value)} characters, and the site shows it as a tag of at "
            f"most {MAX_TAG}: put the details in the dataset's description"
        )
    return value


def https(path: Path, value: Any) -> str:
    """A unit's ``url``, after a check that it starts with ``https://``.

    Args:
        path: The unit's file, for the error.
        value: The field's value.

    Returns:
        The URL.

    Raises:
        RegistryError: It doesn't start with ``https://``.
    """
    if not str(value).startswith("https://"):
        raise RegistryError(f"{path}: url {value!r} must start with https://")
    return str(value)


def title(path: Path, value: Any) -> str:
    """A ticker's ``wikipedia``: the title of its article, with underscores for spaces (#964).

    Args:
        path: The ticker's file, for the error.
        value: The field's value.

    Returns:
        The title, such as "Apple_Inc.".

    Raises:
        RegistryError: It isn't a string with a character other than a space.
    """
    if not isinstance(value, str) or not value.strip():
        raise RegistryError(f"{path}: wikipedia {value!r} must be an article's title")
    return value.strip().replace(" ", "_")


def team(path: Path, value: Any) -> str:
    """A ticker's ``team``: its country's national team, as ``cups`` names it (#1912).

    Args:
        path: The ticker's file, for the error.
        value: The field's value.

    Returns:
        The team's name, such as "South Korea".

    Raises:
        RegistryError: It isn't a string with a character other than a space.
    """
    if not isinstance(value, str) or not value.strip():
        raise RegistryError(f"{path}: team {value!r} must be a national team's name")
    return value.strip()


def key(path: Path, name: str, fields: Mapping[str, Any]) -> str | None:
    """An optional field that names a key of a series' values, such as ``noncomm_net`` (#2661).

    Args:
        path: The unit's file, for the error.
        name: The field's name.
        fields: The unit's fields.

    Returns:
        The key, or None when the unit has no such field.

    Raises:
        RegistryError: It isn't lower-case letters, digits and underscores, from a letter.
    """
    if name not in fields:
        return None
    value = fields[name]
    if not isinstance(value, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", value):
        raise RegistryError(f"{path}: {name} {value!r} must be a key such as noncomm_net")
    return value


def country(path: Path, name: str, fields: Mapping[str, Any]) -> str | None:
    """An optional field that names a country by its ISO 3166 code, such as "CH" (#2475).

    Args:
        path: The unit's file, for the error.
        name: The field's name.
        fields: The unit's fields.

    Returns:
        The code, or None when the unit has no such field.

    Raises:
        RegistryError: It isn't two capital letters.
    """
    if name not in fields:
        return None
    value = fields[name]
    if not isinstance(value, str) or not re.fullmatch(r"[A-Z]{2}", value):
        raise RegistryError(f"{path}: {name} {value!r} must be an ISO 3166 country code, "
                            "such as CH")  # fmt: skip
    return value


def share_class(path: Path, fields: Mapping[str, Any], name: str = "share_class") -> str | None:
    """An optional ticker field naming a share class, such as "A" or "B" (#4565).

    Args:
        path: The ticker's file, for the error.
        fields: The ticker's fields.
        name: The field: ``share_class``, or ``share_count``, which can also be ``ALL`` (#2723).

    Returns:
        The share class code, or None when the ticker has no such field.

    Raises:
        RegistryError: It isn't a non-empty code of capital letters and digits.
    """
    if name not in fields:
        return None
    value = fields[name]
    if not isinstance(value, str) or not re.fullmatch(r"[A-Z][A-Z0-9]*", value):
        raise RegistryError(
            f"{path}: {name} {value!r} must be capital letters and digits, such as A or B"
        )
    return value


def flag(path: Path, name: str, value: Any) -> bool:
    """``value`` as a yes or no: YAML's true or false, and nothing else.

    Args:
        path: The unit's file, for the error.
        name: The field's name, for the error.
        value: The field's value.

    Returns:
        The value.

    Raises:
        RegistryError: The value isn't true or false.
    """
    if not isinstance(value, bool):
        raise RegistryError(f"{path}: {name} {value!r} is not true or false")
    return value


def positive(path: Path, name: str, value: Any) -> float:
    """``value`` as a number above 0.

    Args:
        path: The unit's file, for the error.
        name: The field's name, for the error.
        value: The field's value.

    Returns:
        The number.

    Raises:
        RegistryError: The value isn't a number above 0.
    """
    if isinstance(value, bool) or not isinstance(value, int | float) or value <= 0:
        raise RegistryError(f"{path}: {name} {value!r} is not a number above 0")
    return float(value)


def parameters(path: Path, value: Any) -> dict[str, str | int | float | bool]:
    """``value`` as a strategy's parameters: a mapping of names to single values.

    Args:
        path: The unit's file, for the error.
        value: The field's value.

    Returns:
        The parameters, in the file's order.

    Raises:
        RegistryError: The value isn't a mapping, a name isn't a string, or a value is a
            list, a mapping or empty.

    Examples:
        >>> parameters(Path("s.yaml"), {"lookback": 20, "hedge": True})
        {'lookback': 20, 'hedge': True}
    """
    if not isinstance(value, dict):
        raise RegistryError(f"{path}: parameters is not a mapping of names to values")
    for name, v in value.items():
        if not isinstance(name, str):
            raise RegistryError(f"{path}: the parameter name {name!r} is not a string")
        if not isinstance(v, str | int | float | bool):
            raise RegistryError(f"{path}: parameter {name} is {v!r}: give one value")
    return dict(value)


def ids(path: Path, name: str, value: Any) -> tuple[str, ...]:
    """``value`` as a tuple of ids, after a check that it is a list of strings.

    Args:
        path: The unit's file, for the error.
        name: The field's name, for the error.
        value: The field's value.

    Returns:
        The ids, in the file's order.

    Raises:
        RegistryError: The value isn't a list of strings, or names an id twice.
    """
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise RegistryError(f"{path}: {name} is not a list of ids")
    if len(set(value)) != len(value):
        raise RegistryError(f"{path}: {name} names an id twice")
    return tuple(value)


def aliases(path: Path, value: Any, name: str = "aliases") -> tuple[str, ...]:
    """A ticker's news names, each in lower case (#963, #3447, #4316).

    Args:
        path: The ticker's file.
        value: The parsed ``aliases``, ``title_names`` or ``exact_aliases`` field.
        name: The field's name, for the error.

    Returns:
        The names.

    Raises:
        RegistryError: The value isn't a list of non-empty strings in lower case.
    """
    if not isinstance(value, list) or not all(isinstance(a, str) and a and a == a.lower()
                                              for a in value):  # fmt: skip
        raise RegistryError(f"{path}: {name} is not a list of names in lower case")
    return tuple(value)


def check_ids(
    kind: str, unit: str, field_name: str, names: Iterable[str], known: Container[str]
) -> None:
    """Check that each id a unit names is a unit of the kind it should be.

    Args:
        kind: The unit's kind, for the error.
        unit: The unit's id, for the error.
        field_name: The field that names the ids, for the error.
        names: The ids that the unit names.
        known: The ids that exist.

    Raises:
        RegistryError: An id names no unit.
    """
    for name in names:
        if name not in known:
            raise RegistryError(f"{kind}/{unit}: {field_name} {name!r} is not in the registry")
