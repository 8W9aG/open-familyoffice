"""The site's pages of the baskets: an index, and one page for each basket (#3591).

A basket is a named group of tickers that strategies share (:mod:`baskets`). Its page gives
its members and each strategy on it, in the table of a ticker's page (:mod:`unit_index`).

An index basket's page also gives the spans when each member was in the index. The spans
come from the member's ``index-history`` series in the store (:mod:`membership`). A member
with no series in the store has no spans, and the page says that its membership is unknown.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from open_familyoffice.baskets import FOLDER, Basket
from open_familyoffice.data.macro.membership import FIELD
from open_familyoffice.research.ticker_units import by_sharpe
from open_familyoffice.site import labels
from open_familyoffice.site.unit_index import Row, metric_text, shown
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.strategies.own import INDEX
from open_familyoffice.units import Registry, Source

TITLE = "Baskets"  # the headline of the baskets' pages


@dataclass(frozen=True)
class Span:
    """One stay of a ticker in an index.

    Attributes:
        start: The day it joined, as the record shows it (YYYY-MM-DD).
        end: The day it left, or None when it is still a member.
    """

    start: str
    end: str | None


def spans(bars: Sequence[Bar]) -> list[Span]:
    """The stays in the index that a membership series shows.

    Args:
        bars: The ``index-history`` bars, in time order. Each has :data:`membership.FIELD`,
            1 from the time the ticker is a member, else 0.

    Returns:
        The stays, in time order. The last one has no end while the ticker is a member.
    """
    out: list[Span] = []
    start: str | None = None
    for bar in bars:
        day = bar.time[:10]
        if bar.values.get(FIELD, 0.0) > 0.0:
            start = start or day
        elif start is not None:
            out.append(Span(start, day))
            start = None
    if start is not None:
        out.append(Span(start, None))
    return out


def source(registry: Registry, basket: Basket, ticker: str) -> Source | None:
    """The ``index-history`` series of one member of an index basket.

    Args:
        registry: The registry.
        basket: The basket.
        ticker: The member's id.

    Returns:
        The series, or None when the basket is not an index basket or the ticker has no
        ``index-history`` symbol.
    """
    symbol = next((s.symbol for s in registry.tickers[ticker].sources if s.dataset == INDEX),
                  None)  # fmt: skip
    if basket.index is None or symbol is None:
        return None
    return Source(INDEX, f"{basket.index}.{symbol}")


def inputs(registry: Registry) -> list[Source]:
    """The membership series that the pages of the index baskets read.

    The deploy copies them from the Volume (``scripts/store_from_volume.py``).

    Args:
        registry: The registry.

    Returns:
        Each series once, in the order of the baskets and their members.
    """
    found = (source(registry, b, t) for b in registry.baskets.values() for t in b.members)
    return list(dict.fromkeys(s for s in found if s is not None))


def members(registry: Registry, basket: Basket, store: Path | None) -> list[dict[str, Any]]:
    """Each member of a basket, with its name and, for an index basket, its stays.

    Args:
        registry: The registry.
        basket: The basket.
        store: The store folder, or None when the build has none.

    Returns:
        One dict for each member, in the basket's order: ``id``, ``name``, ``known`` and
        ``spans``. ``known`` is True when the store has bars of the member's membership.
        ``spans`` is the stays that those bars show, empty when ``known`` is False.
    """
    out = []
    for ticker in basket.members:
        series = source(registry, basket, ticker)
        bars = Store(store).bars(series) if store and series else []
        out.append({"id": ticker, "name": registry.tickers[ticker].name, "known": bool(bars),
                    "spans": spans(bars)})  # fmt: skip
    return out


def pages(
    registry: Registry, rows: Mapping[str, list[Row]], store: Path | None
) -> dict[str, dict[str, Any]]:
    """The view of each basket page, by its file in ``baskets/``.

    Args:
        registry: The registry, whose baskets list their strategies.
        rows: The index rows (:func:`unit_index.facts`) by kind. Only "strategies" is read.
        store: The store folder, or None when the build has none.

    Returns:
        ``index.html`` with ``baskets``, and ``<id>.html`` for each basket with ``unit``,
        ``members`` and ``strategy_rows``. Each view also has the page's ``kind``, its
        ``title`` and the formats that the index table reads.
    """
    common = {"kind": FOLDER, "title": TITLE, "shown": shown, "metric_label": labels.label,
              "metric_text": metric_text}  # fmt: skip
    baskets = list(registry.baskets.values())
    views: dict[str, dict[str, Any]] = {"index.html": {"baskets": baskets, **common}}
    for b in baskets:
        on = set(b.strategies)
        strategy_rows = by_sharpe([r for r in rows["strategies"] if r.unit.id in on])
        views[f"{b.id}.html"] = {"unit": b, "members": members(registry, b, store),
                                 "strategy_rows": strategy_rows, **common}  # fmt: skip
    return views
