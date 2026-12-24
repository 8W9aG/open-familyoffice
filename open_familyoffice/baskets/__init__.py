"""Baskets: named groups of tickers that strategies share, such as the S&P 100 (#3327).

A basket is one file, ``registry/baskets/<slug>.yaml``. A strategy names a basket in place of a
list of tickers. Before the loader reads the strategy, :func:`expand` writes the basket's members
into its ``tickers``. So the rest of the package sees the same tickers as for a written
list, and ``backtests.fingerprint`` hashes the same value. A change to a basket's members makes
the backtest of each of its strategies stale, because their universe changed.

An index basket lists each ticker that was a member of its index at any time. It doesn't say
when. The rule's ``member`` input reads that from the index's history (:mod:`membership`).

The members of a sector or a theme are somebody's choice on a date. A backtest from before that
date looks ahead, and the harness can't start a backtest at the date yet. So :func:`expand`
refuses a strategy on such a basket.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING, Any

from open_familyoffice import fields
from open_familyoffice.fields import RegistryError, check_ids, choice, ids, read_fields

if TYPE_CHECKING:
    from open_familyoffice.units import Registry

FOLDER = "baskets"  # the registry's folder of baskets
INDEX, SECTOR, THEME, SET = "index", "sector", "theme", "set"
# The fields that a kind needs beyond a name, a description, a kind and members. A set is a
# fixed list that needs none, such as the football divisions.
NEEDS: dict[str, frozenset[str]] = {
    INDEX: frozenset({"index"}),
    SECTOR: frozenset({"source", "formed"}),
    THEME: frozenset({"source", "formed"}),
    SET: frozenset(),
}
# The JSON Schema rule that a strategy gives one of the two fields, and not both.
EITHER = [{"required": ["tickers"]}, {"required": ["basket"]}]


@dataclass
class Basket:
    """A named group of tickers.

    Attributes:
        id: The file's name, which a strategy's ``basket`` gives.
        name: Its name as people read it.
        description: What it holds, and why.
        kind: One of :data:`NEEDS`.
        members: The tickers, in the order that a strategy gets them.
        index: An index basket's key in ``membership.ARTICLES``, else None.
        source: The page that states a sector's or a theme's members, else None.
        formed: The day that a sector's or a theme's members were chosen, else None.
        proxy: The ticker of a fund that tracks the basket, or None.
        strategies: The strategies on the basket. The loader fills it in.
    """

    id: str
    name: str
    description: str
    kind: str
    members: tuple[str, ...]
    index: str | None = None
    source: str | None = None
    formed: date | None = None
    proxy: str | None = None
    strategies: list[str] = field(default_factory=list)


def parse(path: Path, data: Any) -> Basket:
    """Read one basket.

    Args:
        path: The basket's file.
        data: The parsed YAML.

    Returns:
        The basket.

    Raises:
        RegistryError: A field is missing, unknown or wrong, or the basket has no member.
    """
    from open_familyoffice.data.macro.membership import (
        ARTICLES,  # it reads the store, which reads units
    )

    kind = choice(path, "kind", data.get("kind") if isinstance(data, dict) else None, tuple(NEEDS))
    f = read_fields(path, data, {"name", "description", "kind", "members"} | NEEDS[kind], {"proxy"})
    members = ids(path, "members", f["members"])
    if not members:
        raise RegistryError(f"{path}: members names no ticker")
    formed = f.get("formed")
    if "formed" in f and not isinstance(formed, date):
        raise RegistryError(f"{path}: formed {formed!r} is not a date")
    return Basket(path.stem, f["name"], f["description"], kind, members,
                  choice(path, "index", f["index"], tuple(ARTICLES)) if "index" in f else None,
                  fields.https(path, f["source"]) if "source" in f else None, formed,
                  f.get("proxy"))  # fmt: skip


def expand(path: Path, data: Any, baskets: Mapping[str, Basket]) -> Any:
    """A strategy's fields, with ``tickers`` from its baskets when it names any.

    Two baskets can share a ticker. The strategy then gets it once, at its first place.

    Args:
        path: The strategy's file, for the error.
        data: The parsed YAML.
        baskets: Every basket, by id.

    Returns:
        ``data`` itself when it names no basket. Else a copy with ``tickers``, and with
        ``basket`` as a tuple of ids.

    Raises:
        RegistryError: The strategy gives both fields, or names no basket, a basket that
            doesn't exist, or a sector or a theme.
    """
    if not isinstance(data, dict) or "basket" not in data:
        return data
    if "tickers" in data:
        raise RegistryError(f"{path}: give tickers or basket, not both")
    given = data["basket"]
    names = ids(path, "basket", [given] if isinstance(given, str) else given)
    if not names:
        raise RegistryError(f"{path}: basket names no basket")
    check_ids("strategies", path.stem, "basket", names, baskets)
    for name in names:
        if baskets[name].formed is not None:
            raise RegistryError(f"{path}: basket {name!r} is a {baskets[name].kind}: the harness "
                                "can't start a backtest at its formed date yet")  # fmt: skip
    tickers = list(dict.fromkeys(t for name in names for t in baskets[name].members))
    return {**data, "basket": names, "tickers": tickers}


def schema(text: dict[str, Any]) -> dict[str, Any]:
    """The JSON Schema of a strategy's ``tickers`` and ``basket`` fields.

    Args:
        text: The schema of a text that isn't empty.

    Returns:
        The two fields' schemas, by name. :data:`EITHER` says that a strategy gives one.
    """
    several = {"type": "array", "minItems": 1, "items": text}
    return {"tickers": several, "basket": {"oneOf": [text, several]}}


def check(reg: Registry) -> None:
    """Check each basket's tickers, and list each strategy on its baskets.

    Args:
        reg: The registry, whose baskets get their strategies.

    Raises:
        RegistryError: A member or the proxy isn't registered, or the proxy can't be traded.
    """
    for b in reg.baskets.values():
        check_ids(FOLDER, b.id, "member", b.members, reg.tickers)
        if b.proxy is not None:
            check_ids(FOLDER, b.id, "proxy", [b.proxy], reg.tickers)
            if not reg.tickers[b.proxy].tradable:
                raise RegistryError(f"{FOLDER}/{b.id}: proxy {b.proxy} can't be traded")
    for s in reg.strategies.values():
        for name in s.baskets:
            reg.baskets[name].strategies.append(s.id)
