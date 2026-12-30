"""The site's pages of the units, and the build that adds them to labinacan's site.

Each kind of unit gets an index page, ``<kind>/index.html``, and one page for each unit,
``<kind>/<id>.html``. ``make build`` runs this module (``BUILD_COMMAND`` in the Makefile).
It passes :func:`units_section` to labinacan's build, which writes the rest of the site.
"""

from __future__ import annotations

import math
import os
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from typing import Any

from labinacan.progress import Progress
from labinacan.site import build

from open_familyoffice import autoeval
from open_familyoffice import backtests as recorded
from open_familyoffice.baskets import pages as basket_pages
from open_familyoffice.betting import contract_paper
from open_familyoffice.charts import path_sweep, strategy_map, zoom
from open_familyoffice.climb import Climb, Climbs
from open_familyoffice.costs.capital import used_by
from open_familyoffice.costs.costs import PAPER_VENUE, VENUES
from open_familyoffice.data.macro import (
    emotions,
)
from open_familyoffice.evaluation import factors
from open_familyoffice.graph.graph import FDR, Edge
from open_familyoffice.graph.graph_versions import Builds, merged
from open_familyoffice.graph.graphs import MACRO, NAME, Graph, graph
from open_familyoffice.phases import judged, portfolio_backtests, statuses
from open_familyoffice.pooling import climb_report
from open_familyoffice.portfolios import weight
from open_familyoffice.research import profile, profile_format
from open_familyoffice.research import reports as ticker_reports
from open_familyoffice.site import (
    home,
    literature,
    paper_index,
    portfolio_fit,
    tearsheet_view,
    ticker_index,
    unit_index,
    unit_papers,
    wanted,
    writeup,
)
from open_familyoffice.site.tearsheet import backtest
from open_familyoffice.site.tearsheet import recorded as from_repo
from open_familyoffice.site.tearsheet_members import in_market
from open_familyoffice.site_cache import caches as site_caches
from open_familyoffice.site_parts import graph as site_graph
from open_familyoffice.site_parts import stages as site_stages
from open_familyoffice.store.store import Store
from open_familyoffice.units import KINDS, REGISTRY, load

STORE_ENV = "OPENFAMILYOFFICE_STORE"  # the store folder whose records the tearsheets show
# The file of a store copied from the Volume, with the time of the copy (#300).
STORE_READ_AT = "read_at.txt"

# The headline of each kind's pages, and the template of its index page and its unit pages.
TITLES = {"datasets": "Datasets", "tickers": "Tickers", "strategies": "Strategies",
          "portfolios": "Portfolios"}  # fmt: skip
UNIT_TEMPLATE = {"datasets": "_dataset.html", "tickers": "_ticker.html",
                 "strategies": "_strategy.html", "portfolios": "_portfolio.html"}  # fmt: skip

GRAPHS_TITLE = "Graphs"  # the headline of the dependency graphs' pages (#429)
SIZE = 720  # the width and height of a graph's drawing, in SVG units
RADIUS = 250  # the radius of the circle that the members sit on
NODE = 5  # the radius of a member's dot, where an arrow stops
LABEL = 12  # the gap from a member's dot to its label
HEAD = 9  # the length of an arrow's head


def units_section(  # long-function: one pass over the facts writes the units and the home page
    root: Path = REGISTRY,
    store: Path | None = None,
    backtests: Path | None = None,
    now: datetime | None = None,
    papers: Path = unit_papers.PAPERS,
    reports: Path | None = None,
) -> Callable[[Any], None]:
    """The section that writes every kind's index page, each unit's page, and the home page.

    labinacan writes ``index.html`` first, with no context. This section writes it again with
    the newest strategies and portfolios and the portfolio we paper trade (:func:`home.page`).

    The registry is read when the section runs, so a bad unit stops the build. So does a
    malformed evaluation record or ledger in the store.

    Args:
        root: The registry's folder.
        store: The store folder with the evaluations and ledgers, or None when the build has
            none. Each tearsheet then says that it has no data yet.
        backtests: The folder of the strategies' recorded backtests (#874), or None for
            the repo's (:data:`backtests.BACKTESTS`).
        now: The time to judge the promotion rule at when the store has no copy time, or
            None for the clock.
        papers: The papers' folder, where a unit's paper is ``<id>/`` (#1846).
        reports: The ticker research reports folder, or None for ``docs/tickers/`` beside
            ``root`` (#1706).

    Returns:
        The section, which takes labinacan's renderer.
    """

    def section(render: Any) -> None:  # long-function: renders every kind's index, unit and home
        """Write the units' pages.

        Args:
            render: labinacan's renderer.
        """
        registry = load(root)
        as_of = _as_of(store, now)
        found = site_graph.nodes(registry, graph(registry))
        # The edges have no name here, so their memory is free before the pages build (#5018).
        links = site_graph.by_ticker(found, site_graph.usable(
            merged(_builds(store, NAME, now))[1], found))  # fmt: skip
        loaded_reports = ticker_reports.load(reports or root.parent / ticker_reports.REPORTS)
        prof_ctx = (
            profile.context(registry, Store(store), as_of, links)  # pragma: no mutate, equivalent
            if store else None)  # fmt: skip
        folder = backtests if backtests is not None else recorded.BACKTESTS
        # Every strategy's and portfolio's row, before a ticker's page ranks them (#3121).
        found_facts = {k: unit_index.facts(k, list(getattr(registry, k).values()), store, folder,
                                           registry, root) for k in KINDS}  # fmt: skip
        rows = {k: [f["row"] for f in found.values()] for k, found in found_facts.items()}
        for kind in unit_index.KINDS:  # no verdict from an older rule than the repo's (#3942)
            judged.check({i: f["judged"] for i, f in found_facts[kind].items()})
        # Each strategy whose status and verdict disagree, by its id (#3942).
        standings = {s.strategy: s for s in statuses.review(
            registry, {r.unit.id: r.verdict for r in rows["strategies"]}, as_of,
            partial(statuses.changed, folder=folder))}  # fmt: skip
        # What each strategy adds to the live portfolio, from the records (#4437).
        returns = portfolio_fit.strategy_days(registry, folder)
        fitted = portfolio_fit.fits(registry, folder, returns)
        # Drawn here, so that the returns aren't held in memory while the pages build (#4987).
        mapped = strategy_map.chart(rows["strategies"], registry.tickers, list(returns),
                                    portfolio_fit.weekly_matrix(returns))  # fmt: skip
        del returns
        fit_rank = portfolio_fit.ranked(fitted, {r.unit.id: r.verdict for r in rows["strategies"]})
        # Each strategy's and portfolio's published paper (#1846), by its id.
        linked = unit_papers.links([u for k in unit_index.KINDS for u in found_facts[k]], papers)
        site_caches.warm(registry, store, folder)  # compute cold bootstraps in parallel (#5013)
        # The unit pages take minutes, so a bar or a line a minute says how far they are (#2803).
        progress = Progress("unit pages written", sum(len(getattr(registry, k)) for k in KINDS))
        for kind in KINDS:
            units = getattr(registry, kind)
            context = {"registry": registry, "kind": kind, "title": TITLES[kind]}
            items = list(units.values())
            views = (unit_index.pages(items, found_facts[kind]) if kind in unit_index.KINDS
                     else ticker_index.pages(items, ticker_index.facts(items, root,
                                                                       loaded_reports, as_of),
                                             rows["strategies"])
                     if kind == ticker_index.KIND else {"index.html": {}})  # fmt: skip
            for page, view in views.items():
                ranked = fit_rank if kind == "strategies" and page == "index.html" else None
                render(f"{kind}/{page}", f"_{kind}.html", units=items, **view,
                       fit_rank=ranked, **context)  # fmt: skip
            if kind == "datasets":
                render("datasets/wanted/index.html", "_wanted.html",
                       rows=wanted.rank(registry), **context)  # fmt: skip
            for unit in units.values():
                parts = _tearsheet(kind, unit, store, folder, registry)
                extra = profile_format.ticker_extras(kind, unit, loaded_reports, prof_ctx, as_of,
                                                     (registry, folder), rows)  # fmt: skip
                render(f"{kind}/{unit.id}.html", UNIT_TEMPLATE[kind], unit=unit, **parts,
                       unit_paper=linked.get(unit.id),  # a strategy's or a portfolio's
                       standing=standings.get(unit.id) if kind == "strategies" else None,
                       fit=fitted.get(unit.id) if kind == "strategies" else None,  # #4437
                       climb=_climb(kind, unit.id, store),
                       pool_climb=(climb_report.published(folder, unit.id)
                                   if kind == "portfolios" else None),
                       **writeup.render(root, kind, unit.id),
                       links=links.get(unit.id),  # only a ticker's page reads it
                       news=emotions.news(kind, unit, store),  # an equity's emotions (#965)
                       **extra, **context)  # fmt: skip
                progress.step()
        for page, view in basket_pages.pages(registry, rows, store).items():  # #3591
            # A mutant of a template's name is equivalent on a disk blind to case, as on macOS.
            name = "_baskets.html" if page == "index.html" else "_basket.html"  # pragma: no mutate
            render(f"baskets/{page}", name, **view)
        render("index.html", "index.html", papers=linked,
               **home.page(registry, rows, root, store, folder, as_of,
                           _tearsheet), mapped=mapped)  # fmt: skip

    return section


def _climb(kind: str, unit: str, store: Path | None) -> Climb | None:
    """A portfolio's latest climb, which its page shows in full (#598).

    Args:
        kind: The unit's kind.
        unit: Its id, which is the pool's name.
        store: The store folder, or None.

    Returns:
        The climb, or None for another kind, with no store, or before any climb.
    """
    if kind != "portfolios" or store is None:
        return None
    found = Climbs(store).climbs(unit)
    return found[-1] if found else None


def _tearsheet(
    kind: str, unit: Any, store: Path | None, folder: Path, registry: Any
) -> dict[str, Any]:
    """A strategy's or a portfolio's tearsheet parts, or nothing for the other kinds.

    Args:
        kind: The unit's kind.
        unit: The unit.
        store: The store folder, or None.
        folder: The folder of the strategies' recorded backtests.
        registry: The registry, used to check a recorded backtest's context (#988).

    Returns:
        ``backtest``, ``paper``, ``read_at``, ``recorded``, ``failure`` (each None when missing),
        ``capital_used`` (``capital.used_by``), ``factors``, ``in_market`` (#1535) and the parts of
        :func:`tearsheet_view.view`. ``read_at`` is when the store was copied from the Volume (its
        :data:`STORE_READ_AT` file). ``recorded`` is the repo's backtest (#874), also with no store.
    """
    if kind not in ("strategies", "portfolios"):
        return {}
    kept = (
        recorded.load(unit, folder, registry)
        if kind == "strategies"
        else portfolio_backtests.load_portfolio(
            unit, registry, folder / recorded.PORTFOLIO_BACKTESTS.name
        )
    )
    raw, read_at, traded, failure = None, None, None, None
    # A portfolio's strategies' weights, for its members' table (#1351). A rule other than "equal"
    # sets them again at each rebalance: the record gives their means and contributions (#1519).
    fixed = getattr(unit, "weighting", None) in (None, "equal")
    weights = ({h.strategy: weight(unit, h) if fixed else None for h in unit.holdings}
               if kind == "portfolios" else None)  # fmt: skip
    if store is not None:
        s = Store(store)
        records = s.evaluations(kind, unit.id)
        raw = records[-1] if records else None
        stamp = _read_at(store)
        read_at = tearsheet_view.when(stamp) if stamp else None
        traded = contract_paper.paper(registry, kind, unit, s, VENUES[PAPER_VENUE])
        failure = autoeval.failure(kind, unit, store, raw)
    choice = judged.choose(raw, kept, registry, unit)  # the record that counts (#3942)
    record = choice.record
    ran = backtest(record, weights) or from_repo(kept, weights)  # the repo's, if it has no series
    used = used_by(unit, kept.record["metrics"] if kept else {})  # a shared pool's (#1427)
    parts = {"backtest": ran, "paper": traded, "read_at": read_at, "recorded": kept,
             "failure": failure, "capital_used": used,
             "in_market": in_market(record, kept, tearsheet_view.benchmark(unit)[0]),  # #1535
             "factors": factors.view(factors.fits_of(record, kept))}  # #1842  # fmt: skip
    return parts | tearsheet_view.view(record, kept, ran, traded, unit, choice)


@dataclass(frozen=True)
class Node:
    """One member of a graph, where the drawing puts it.

    Attributes:
        key: The member's name, such as "fred/DGS10".
        label: What the drawing shows: the name without its dataset, such as "DGS10".
        x: The dot's centre.
        y: The dot's centre, down from the top.
        lx: The label's anchor point.
        ly: The label's anchor point, down from the top.
        anchor: The label's SVG ``text-anchor``: "start" on the right of the circle, "end"
            on its left, and "middle" at its top and bottom.
    """

    key: str
    label: str
    x: float
    y: float
    lx: float
    ly: float
    anchor: str


@dataclass(frozen=True)
class Arrow:
    """One usable edge, drawn from its source's dot to its target's dot.

    Attributes:
        edge: The edge.
        x1: Where the line starts, at the edge of the source's dot.
        y1: Where the line starts.
        x2: Where the line ends, at the base of the head.
        y2: Where the line ends.
        head: The head's three corners, as SVG ``points``.
    """

    edge: Edge
    x1: float
    y1: float
    x2: float
    y2: float
    head: str


@dataclass(frozen=True)
class GraphView:
    """What a graph's page shows (#429).

    Attributes:
        name: The graph's name.
        as_of: The time of the version shown, or None when no version is as of the reading.
        nodes: Each member, in the graph's order.
        arrows: Each usable edge between two members, the one with the lowest q for a pair.
        edges: Every edge of the version: the usable ones first, then by q.
    """

    name: str
    as_of: datetime | None
    nodes: tuple[Node, ...]
    arrows: tuple[Arrow, ...]
    edges: tuple[Edge, ...]

    @property
    def usable(self) -> int:
        """How many of the edges are usable."""
        return sum(e.usable for e in self.edges)


def _place(keys: Sequence[str]) -> dict[str, Node]:
    """Put the members on a circle, the first at the top, then clockwise.

    Args:
        keys: The members' names, in order.

    Returns:
        Each member's node, by its name.
    """
    nodes = {}
    for i, key in enumerate(keys):
        angle = 2 * math.pi * i / len(keys) - math.pi / 2
        cos, sin = math.cos(angle), math.sin(angle)
        x, y = SIZE / 2 + RADIUS * cos, SIZE / 2 + RADIUS * sin
        # A label sits outside its dot, set away from the circle.
        anchor = "start" if cos > 1e-9 else "end" if cos < -1e-9 else "middle"
        nodes[key] = Node(key, key.split("/", 1)[-1], round(x, 1), round(y, 1),
                          round(x + LABEL * cos, 1), round(y + LABEL * sin, 1), anchor)  # fmt: skip
    return nodes


def _arrow(edge: Edge, start: Node, end: Node) -> Arrow:
    """The arrow of an edge: from the edge of one dot to the edge of the other.

    Args:
        edge: The edge.
        start: Its source's node.
        end: Its target's node.

    Returns:
        The arrow, with its head at the target.
    """
    dx, dy = end.x - start.x, end.y - start.y
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    tip = (end.x - NODE * ux, end.y - NODE * uy)
    base = (tip[0] - HEAD * ux, tip[1] - HEAD * uy)
    half = HEAD / 2
    left = (base[0] - half * uy, base[1] + half * ux)
    right = (base[0] + half * uy, base[1] - half * ux)
    corners = (tip, left, right)
    head = " ".join(f"{x:.1f},{y:.1f}" for x, y in corners)
    return Arrow(edge, round(start.x + NODE * ux, 1), round(start.y + NODE * uy, 1),
                 round(base[0], 1), round(base[1], 1), head)  # fmt: skip


def graph_view(graph: Graph, as_of: datetime | None, edges: Sequence[Edge]) -> GraphView:
    """What a graph's page draws and lists, from one saved version of it.

    Only usable edges (:attr:`Edge.usable`) are drawn, one arrow for each ordered pair of
    members. The arrow is the edge with the lowest q, so its sign is the best supported.
    Every edge is listed, so the unusable ones show too.

    Args:
        graph: The graph, whose members are the nodes.
        as_of: The version's time, or None for no version.
        edges: The version's edges.

    Returns:
        The view.
    """
    nodes = _place([m.key for m in graph.members])
    ordered = sorted(edges, key=lambda e: (not e.usable, e.q, e.source, e.target, e.lag, e.method))
    best: dict[tuple[str, str], Edge] = {}
    for e in ordered:
        if e.usable and e.source in nodes and e.target in nodes and e.source != e.target:
            best.setdefault((e.source, e.target), e)
    arrows = tuple(_arrow(e, nodes[e.source], nodes[e.target]) for e in best.values())
    return GraphView(graph.name, as_of, tuple(nodes.values()), arrows, tuple(ordered))


def _read_at(store: Path) -> str | None:
    """When the store was copied from the Volume, from its :data:`STORE_READ_AT` file.

    Args:
        store: The store folder.

    Returns:
        The time, ISO 8601, or None when the folder has no such file.
    """
    stamp = store / STORE_READ_AT
    # The stamp is an ISO 8601 time, in ASCII, so any encoding reads it the same.
    text = stamp.read_text(encoding="utf-8") if stamp.is_file() else None  # pragma: no mutate
    return text.strip() if text is not None else None


def _builds(store: Path | None, name: str, now: datetime | None = None) -> Builds:
    """Each method's latest build of a graph, as of the store's copy or now (#1510).

    Args:
        store: The store folder, or None when the build has none.
        name: The graph's name.
        now: The time to read as of when the store has no copy time, or None for the clock.

    Returns:
        Each method's build time and edges (:meth:`Store.builds`), or none without a store.
    """
    return {} if store is None else Store(store).builds(name, _as_of(store, now))


def _as_of(store: Path | None, now: datetime | None) -> datetime:
    """The time a build reads as of: the store's copy time, else ``now``, else the clock.

    Args:
        store: The store folder, or None.
        now: The time to use when the store has no copy time, or None for the clock.

    Returns:
        The time.
    """
    stamp = _read_at(store) if store is not None else None
    return datetime.fromisoformat(stamp) if stamp else (now or datetime.now(UTC))


def graphs_section(store: Path | None = None, now: datetime | None = None) -> Callable[[Any], None]:
    """The section that writes the graphs' pages, which the tickers page links (#429, #770).

    It writes the page of the graph over every ticker, ``graph/index.html`` (#572,
    :mod:`site_parts.graph`). It also writes ``graphs/macro.html``, the page of the first graph,
    which the paper reports. Each page shows each method's latest build of its graph as of the
    store's copy (:data:`STORE_READ_AT`). When the copy has no time, it reads as of ``now``.

    Args:
        store: The store folder, or None when the build has none. Each page then says that
            its graph has no data yet.
        now: The time to read as of when the store has no copy time, or None for the clock.

    Returns:
        The section, which takes labinacan's renderer.
    """

    def section(render: Any) -> None:
        """Write the graphs' pages.

        Args:
            render: labinacan's renderer.
        """
        stamp = _read_at(store) if store is not None else None
        view = graph_view(MACRO, *merged(_builds(store, MACRO.name, now)))
        render(f"graphs/{view.name}.html", "_graph.html", view=view, title=GRAPHS_TITLE,
               size=SIZE, node=NODE, fdr=FDR, read_at=stamp)  # fmt: skip
        registry = load()
        site_graph.write(render, site_graph.nodes(registry, graph(registry)),
                         _builds(store, NAME, now), stamp)  # fmt: skip

    return section


def main(argv: list[str] | None = None) -> None:
    """Build the site, with the units' pages, from the command line.

    Args:
        argv: The arguments of labinacan's build, or None for the command line's.
    """
    if literature.LITERATURE.is_dir():
        literature.write_index()
    if paper_index.PAPERS.is_dir():
        paper_index.write_index()
    folder = Path(store) if (store := os.environ.get(STORE_ENV)) else None
    with site_caches.on():  # what earlier builds kept (#3353)
        sections = (units_section(store=folder), graphs_section(store=folder), zoom.section,
                    path_sweep.section)  # fmt: skip
        build.main(argv, sections=site_stages.staged(site_stages.BUILD_STAGES, sections))
    literature.patch_source_link(site_stages.output_dir(argv))


if __name__ == "__main__":
    main()
