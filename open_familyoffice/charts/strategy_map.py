"""The home page's map of the strategies, by the correlation of their returns (#4987).

:func:`chart` gives each strategy a dot. Two strategies whose weekly net returns over the bill
rate move together sit close together (:mod:`charts.embedding`). Every strategy with a recorded
backtest is on the map, the rejected ones too, and each dot links to the strategy's page.

A dot's colour and size show the verdict, as in :mod:`charts.hill_climb`. A plane of dots can
carry only about three colours that every reader can tell apart, and there are more markets than
that. So each market has a small map of its own below, with the same places.
"""

from __future__ import annotations

import html
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
from labinacan.figures.svg import WIDTH, Figure
from markupsafe import Markup

from open_familyoffice.charts import embedding
from open_familyoffice.charts.hill_climb import CANDIDATE
from open_familyoffice.costs.pairs import FX
from open_familyoffice.evaluation.evaluation import PROMOTED
from open_familyoffice.site import unit_index
from open_familyoffice.site.portfolio_fit import MIN_WEEKS
from open_familyoffice.units import LIVE, MARKETS

FEWEST = 2 * embedding.NEIGHBOURS  # with fewer strategies, a map of near neighbours means little
STRONG = 0.7  # the correlation from which the page calls a pair alike
NEAREST = 10  # the near neighbours that the page counts, to say how good the map is
EDGE = 24  # the space around the map, in SVG pixels
HEIGHT = 480  # the most height of the large map
COLUMNS = 5  # the small maps in a row
GAP, HEAD = 12, 26  # the space between small maps, and the room for the name above each
# Each verdict's dots: the class, the radius and the name in the legend. Later ones are on top.
GROUPS = {"other": ("sm-other", 2.2, "Rejected or reference"),
          CANDIDATE: ("sm-candidate", 3.2, "Candidate"),
          PROMOTED: ("sm-paper", 6, "Paper trade or live")}  # fmt: skip
CSS = (
    ".sm-other{fill:var(--neutral)}a .sm-other{fill-opacity:.55}"
    ".sm-candidate{fill:var(--c2)}a .sm-candidate{fill-opacity:.8}"
    ".sm-paper{fill:var(--c3);stroke:var(--surface);stroke-width:2}"
    ".sm-all,.sm-here{fill:none;stroke-linecap:round;vector-effect:non-scaling-stroke}"
    ".sm-all{stroke:var(--wash);stroke-width:1.5}.sm-here{stroke:var(--c1);stroke-width:2.5}"
    "a:hover circle,a:focus-visible circle{stroke:var(--ink);stroke-width:2;fill-opacity:1}"
)


@dataclass(frozen=True)
class StrategyMap:
    """The map and the numbers that the text beside it needs.

    Attributes:
        svg: The map, with a link and a tooltip on each dot.
        drawn: How many strategies it shows.
        left_out: How many strategies with returns have no known correlation, and no dot.
        alike: The share of the pairs whose correlation is :data:`STRONG` or more.
        median: The median pair's correlation.
        kept: The share of each strategy's nearest that stay near on the map
            (:func:`embedding.kept`).
        strong: :data:`STRONG`.
        nearest: :data:`NEAREST`.
        weeks: The fewest common weeks of a known correlation.
    """

    svg: Markup
    drawn: int
    left_out: int
    alike: float
    median: float
    kept: float
    strong: float = STRONG
    nearest: int = NEAREST
    weeks: int = MIN_WEEKS


def group(row: unit_index.Row) -> str:
    """The group of dots that a strategy belongs to.

    Args:
        row: The strategy's row.

    Returns:
        A key of :data:`GROUPS`. A live strategy is with the paper trades.
    """
    if row.unit.status == LIVE:
        return PROMOTED
    return row.verdict if row.verdict in GROUPS else "other"


def markets(row: unit_index.Row, tickers: Mapping[str, Any]) -> list[str]:
    """The markets that a strategy trades, in the order of ``units.MARKETS``.

    Args:
        row: The strategy's row.
        tickers: The registry's tickers, by their id.

    Returns:
        The markets.
    """
    found = {tickers[t].market for t in row.unit.tickers}
    return [m for m in MARKETS if m in found]


def _dot(row: unit_index.Row, trades: Sequence[str], x: float, y: float) -> str:
    """A strategy's dot, which links to its page and has a tooltip.

    Only the dots of :data:`PROMOTED` are in the tab order and are read aloud. A stop at each of
    the others would block the page, and the strategies' own pages list every link.

    Args:
        row: The strategy's row.
        trades: The markets that it trades.
        x: The dot's place across.
        y: The dot's place down.

    Returns:
        The SVG.
    """
    name = group(row)
    cls, radius, _ = GROUPS[name]
    sharpe = "" if row.sharpe is None else f", Sharpe {row.sharpe:+.2f}"
    tip = html.escape(f"{row.unit.name}: {', '.join(trades)}, "
                      f"{row.verdict or 'no verdict'}{sharpe}")  # fmt: skip
    reach = f'aria-label="{tip}"' if name == PROMOTED else 'tabindex="-1" aria-hidden="true"'
    return (f'<a href="strategies/{row.unit.id}.html" {reach}><title>{tip}</title>'
            f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="{radius}"/></a>')  # fmt: skip


def _name(market: str) -> str:
    """A market's name above its small map.

    Args:
        market: One of ``units.MARKETS``.

    Returns:
        The name, with a capital first letter.

    >>> _name("fx"), _name("real estate")
    ('FX', 'Real estate')
    """
    return market.upper() if market == FX else market.capitalize()


def _path(spots: Sequence[tuple[float, float]]) -> str:
    """The path data of one round dot at each place.

    Args:
        spots: The places.

    Returns:
        The path's ``d``.
    """
    return "".join(f"M{x:.1f} {y:.1f}h.01" for x, y in spots)


def _fitted(places: np.ndarray) -> tuple[list[tuple[float, float]], float]:
    """The places in SVG pixels, from the map's own top left corner, at one scale on both axes.

    Args:
        places: Each strategy's x and y (:func:`embedding.project`).

    Returns:
        Each strategy's place, and the map's height.
    """
    low, span = places.min(axis=0), np.ptp(places, axis=0)
    room = np.array([WIDTH - 2 * EDGE, HEIGHT - 2 * EDGE])
    scale = float((room / np.maximum(span, 1e-9)).min())
    side = (WIDTH - span[0] * scale) / 2  # in the middle, when the height sets the scale
    spots = [(float(x), float(y)) for x, y in (places - low) * scale + (side, EDGE)]
    return spots, float(span[1]) * scale + 2 * EDGE


def _draw(rows: Sequence[unit_index.Row], tickers: Mapping[str, Any],
          places: np.ndarray) -> Markup:  # fmt: skip
    """Draw the large map, and one small map for each market.

    Args:
        rows: The strategies' rows.
        tickers: The registry's tickers.
        places: Each strategy's place, in the order of ``rows``.

    Returns:
        The SVG.
    """
    trades = [markets(r, tickers) for r in rows]
    fig = Figure(["The strategies, by how alike their returns are"],
                 ["Each dot is one strategy. The strategies in a tight cluster earn alike."],
                 "A map of the strategies by the correlation of their weekly net returns, "
                 "and a small map for each market.")  # fmt: skip
    fig.legend(fig.body_top + 12, [(cls, name) for cls, _, name in GROUPS.values()])
    spots, height = _fitted(places)
    # Each list has one item for each row, so a mutant of strict is equivalent.
    dots = list(zip(rows, trades, spots, strict=True))  # pragma: no mutate
    top = float(fig.body_top + 24)
    fig.marks.append(f'<g transform="translate(0 {top:.1f})">')
    for name in GROUPS:
        fig.marks += [_dot(r, t, *spot) for r, t, spot in dots if group(r) == name]  # fmt: skip
    fig.marks.append("</g>")
    top += height + HEAD
    # Every small map draws the same faint dots, so they are in the file once.
    fig.marks.append(f'<defs><path id="sm-all" class="sm-all" d="{_path(spots)}"/></defs>')
    width = (WIDTH - 40 - GAP * (COLUMNS - 1)) / COLUMNS
    scale = width / WIDTH
    shown = [m for m in MARKETS if any(m in t for t in trades)]
    for i, market in enumerate(shown):
        x = 20 + (i % COLUMNS) * (width + GAP)
        y = top + (i // COLUMNS) * (height * scale + HEAD)
        here = [spot for _, t, spot in dots if market in t]
        fig.text(x, y, f"{_name(market)}: {len(here)}", "small")
        fig.marks.append(f'<g transform="translate({x:.1f} {y:.1f}) scale({scale:.4f})">'
                         f'<use href="#sm-all"/><path class="sm-here" d="{_path(here)}"/>'
                         "</g>")  # fmt: skip
        fig.bottom = y + height * scale - EDGE  # the figure adds more room than it needs here
    fig.motion += CSS
    # An image's children are hidden from a screen reader, and this one has links.
    return Markup(fig.render().replace('role="img"', 'role="group"'))  # noqa: S704 (every text is escaped)


def chart(rows: Sequence[unit_index.Row], tickers: Mapping[str, Any], ids: Sequence[str],
          returns: np.ndarray) -> StrategyMap | None:  # fmt: skip
    """Draw the map of the strategies.

    Args:
        rows: The strategies' index rows.
        tickers: The registry's tickers, by their id.
        ids: The strategies that have returns.
        returns: Their weekly returns, one row for each id (``portfolio_fit.weekly_matrix``).

    Returns:
        The map, or None with fewer than :data:`FEWEST` strategies to draw.
    """
    if len(ids) < FEWEST:
        return None
    found = embedding.correlations(returns, MIN_WEEKS)
    known = (~np.isnan(found)).sum(axis=1) > 1  # each one knows its own
    if known.sum() < FEWEST:
        return None
    found = found[np.ix_(known, known)]
    distance = embedding.distances(found)
    places = embedding.project(distance)
    by_id = {r.unit.id: r for r in rows}
    # The matrix has one row for each id, so a mutant of strict is equivalent.
    marks = zip(ids, known, strict=True)  # pragma: no mutate
    drawn = [by_id[i] for i, k in marks if k]
    pairs = found[np.triu_indices(len(found), 1)]
    pairs = pairs[~np.isnan(pairs)]
    return StrategyMap(_draw(drawn, tickers, places), len(drawn), len(ids) - len(drawn),
                       float((pairs >= STRONG).mean()), float(np.median(pairs)),
                       embedding.kept(distance, places, NEAREST))  # fmt: skip
