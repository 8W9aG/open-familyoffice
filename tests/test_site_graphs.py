"""The dependency graphs' pages that open_familyoffice/site/site.py adds to the site (#429)."""

# Reads data: registry/graphs, site, units

import dataclasses
import math
from datetime import UTC, datetime

from labinacan.site import build as site_build

from open_familyoffice.graph.graph import FDR, Edge
from open_familyoffice.graph.graphs import MACRO, NAME, Graph, Member
from open_familyoffice.site import site
from open_familyoffice.store.store import Store
from open_familyoffice.units import Source
from tests.test_site_units import TEMPLATES

A, B, C = "fred/A", "fred/B", "fred/C"
SMALL = Graph("small", tuple(Member(Source("fred", s), "daily") for s in "ABCD"))
JUNE = datetime(2026, 6, 30, tzinfo=UTC)


def edge(source=A, target=B, *, q=0.01, sign=1, stable=True, held=True, method="granger", lag=1):
    """An edge with plain values, usable by default."""
    return Edge(source, target, method, lag, sign, 0.25 * sign, 0.05, 0.001, q, "daily",
                "2010-01-01", "2026-06-30", stable, held)  # fmt: skip


def test_the_members_sit_on_a_circle_from_the_top_clockwise():
    nodes = site._place(["n", "e", "s", "w"])
    centre, r, gap = site.SIZE / 2, site.RADIUS, site.LABEL
    top, right, bottom, left = centre - r, centre + r, centre + r, centre - r
    points = [(centre, top), (right, centre), (centre, bottom), (left, centre)]
    assert [(n.x, n.y) for n in nodes.values()] == points
    assert [n.anchor for n in nodes.values()] == ["middle", "start", "middle", "end"]
    assert site._place(["fred/DGS10", "x"])["fred/DGS10"].label == "DGS10"
    assert (nodes["n"].lx, nodes["n"].ly) == (centre, centre - r - gap)
    assert (nodes["e"].lx, nodes["e"].ly) == (centre + r + gap, centre)
    assert (nodes["w"].lx, nodes["w"].ly) == (centre - r - gap, centre)


def test_an_arrow_runs_from_dot_edge_to_dot_edge_with_its_head_at_the_target():
    start = site.Node("a", "a", 100.0, 200.0, 0, 0, "start")
    end = site.Node("b", "b", 300.0, 200.0, 0, 0, "start")
    arrow = site._arrow(edge(), start, end)
    tip = 300 - site.NODE
    assert (arrow.x1, arrow.y1) == (100 + site.NODE, 200.0)
    assert (arrow.x2, arrow.y2) == (tip - site.HEAD, 200.0)
    half = site.HEAD / 2
    assert arrow.head == (f"{tip:.1f},200.0 {tip - site.HEAD:.1f},{200 + half:.1f} "
                          f"{tip - site.HEAD:.1f},{200 - half:.1f}")  # fmt: skip


def test_an_upward_arrow_points_up():
    start = site.Node("a", "a", 50.0, 300.0, 0, 0, "start")
    end = site.Node("b", "b", 50.0, 100.0, 0, 0, "start")
    arrow = site._arrow(edge(), start, end)
    assert (arrow.x1, arrow.y1, arrow.x2) == (50.0, 300 - site.NODE, 50.0)
    assert math.isclose(arrow.y2, 100 + site.NODE + site.HEAD)
    assert arrow.head == "50.0,105.0 54.5,114.0 45.5,114.0"  # the tip, then its two corners


def test_the_view_draws_only_usable_edges_between_members_and_lists_every_edge():
    edges = [
        edge(A, B, q=0.05),
        edge(A, B, q=0.02, sign=-1, method="pcmci"),  # the same pair, a lower q: it is drawn
        edge(B, C, q=0.5),  # not a discovery
        edge(C, A, stable=False),
        edge(A, C, held=False),
        edge(A, "fred/Z"),  # usable, but Z is not a member
        edge(B, B),  # usable, but a loop
        edge(B, A, q=0.03),
    ]
    view = site.graph_view(SMALL, JUNE, edges)
    assert [n.key for n in view.nodes] == [m.key for m in SMALL.members]
    assert [(a.edge.source, a.edge.target, a.edge.sign) for a in view.arrows] == [
        (A, B, -1), (B, A, 1)]  # fmt: skip
    assert view.usable == 5 and len(view.edges) == len(edges)
    assert [e.usable for e in view.edges] == [True] * 5 + [False] * 3
    assert [e.q for e in view.edges[:5]] == [0.01, 0.01, 0.02, 0.03, 0.05]
    assert (view.name, view.as_of) == ("small", JUNE)


def test_ties_in_q_are_ordered_by_source_target_lag_and_method():
    edges = [edge(B, A, lag=2), edge(A, B, lag=2, method="pcmci"), edge(A, B, lag=2),
             edge(A, B, lag=1)]  # fmt: skip
    view = site.graph_view(SMALL, JUNE, edges)
    assert [(e.source, e.lag, e.method) for e in view.edges] == [
        (A, 1, "granger"), (A, 2, "granger"), (A, 2, "pcmci"), (B, 2, "granger")]  # fmt: skip
    assert view.arrows[0].edge.lag == 1


def test_a_build_with_no_store_says_each_graph_has_no_data_yet(tmp_path):
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.graphs_section(),))
    page = (out / "graphs" / f"{MACRO.name}.html").read_text()
    assert "No data yet: no version of this graph was saved as of this build" in page
    assert "<svg" not in page.split("</header>")[-1]
    # The graph sits under Tickers (#770), and has no index of its own.
    assert 'href="../tickers/index.html">Tickers</a> / <span class="font-mono">macro' in page
    assert not (out / "graphs" / "index.html").exists()
    # The graph over every ticker has its own page, with no data and no script yet (#572).
    assert not (out / "graphs" / f"{NAME}.html").exists()
    every = (out / "graph" / "index.html").read_text()
    assert "No data yet: no build of the graph was saved as of this build" in every
    assert "cytoscape.min.js" not in every.split("</main>")[-1]
    assert not (out / "graph" / "edges.json").exists()
    home = (out / "index.html").read_text()
    assert "graphs/index.html" not in home and ">Graphs</a>" not in home


def test_a_page_draws_the_version_as_of_the_store_copy(tmp_path):
    store = tmp_path / "store"
    s = Store(store)
    s.save_graph("macro", JUNE, [
        edge("fred/DGS10", "yahoo-finance/SPY", sign=-1),
        edge("fred/T10Y2Y", "yahoo-finance/SPY"),
        edge("fred/VIXCLS", "yahoo-finance/SPY"),  # 16:15 after 16:00 (#3882)
        edge("fred/GDP", "fred/UNRATE", q=0.4),
        edge("fred/M2SL", "fred/CPIAUCSL", stable=False),
        edge("fred/INDPRO", "fred/GDP", held=False),
        dataclasses.replace(edge("fred/UNRATE", "yahoo-finance/SPY"), frequency="monthly"),
        edge("yahoo-finance/SPY", "yahoo-finance/VWEHX"),
    ])  # fmt: skip
    s.save_graph("macro", datetime(2026, 9, 30, tzinfo=UTC), [edge("fred/GDP", "fred/M2SL")])
    (store / site.STORE_READ_AT).write_text("2026-07-01T09:00:00+00:00\n")
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.graphs_section(store),))
    page = (out / "graphs" / "macro.html").read_text()
    assert "The version as of 2026-06-30, the latest when the store was read on 2026-07-01" in page
    assert "8 edges were tested, and 2 are usable" in page
    assert f"false discovery rate of {FDR * 100:g}%" in page
    assert page.count("<polygon") == 2 and page.count('stroke-dasharray="5 3"') == 1
    assert page.count(f'r="{site.NODE}"') == len(MACRO.members)
    assert f'viewBox="0 0 {site.SIZE} {site.SIZE}"' in page
    assert f"q above {FDR * 100:g}%" in page
    assert "sign not stable" in page and "sign not held out of sample" in page
    assert page.count("No: the source closes later than the target") == 1
    assert page.count("No: the source is released too late") == 1  # (#4111)
    assert page.count("No: the target's price is stale") == 1  # (#4112)
    assert "−" in page and "0.25 ± 0.05" in page
    assert "fred/M2SL</td>" in page  # the unusable edges are listed


def test_a_store_with_no_copy_time_is_read_as_of_now(tmp_path):
    store = tmp_path / "store"
    Store(store).save_graph("macro", JUNE, [edge("fred/DGS10", "yahoo-finance/SPY")])
    out = tmp_path / "dist"
    before = datetime(2026, 6, 1, tzinfo=UTC)
    site_build.build(out, templates=TEMPLATES, sections=(site.graphs_section(store, before),))
    page = (out / "graphs" / "macro.html").read_text()
    assert "No data yet: no version of this graph was saved as of this build" in page
    site_build.build(out, templates=TEMPLATES, sections=(site.graphs_section(store),))
    assert "The version as of 2026-06-30." in (out / "graphs" / "macro.html").read_text()


def test_positions_are_rounded_to_one_decimal_place():
    node = site._place(list("abcdefg"))["b"]  # a seventh of the way round: no whole numbers
    assert (node.x, node.y, node.lx, node.ly) == (555.5, 204.1, 564.8, 196.6)
    start = site.Node("a", "a", 0.0, 0.0, 0, 0, "start")
    end = site.Node("b", "b", 100.0, 300.0, 0, 0, "start")
    arrow = site._arrow(edge(), start, end)
    assert (arrow.x1, arrow.y1, arrow.x2, arrow.y2) == (1.6, 4.7, 95.6, 286.7)
    assert arrow.head == "98.4,295.3 91.3,288.1 99.8,285.3"


def test_a_label_keeps_a_symbol_that_has_a_slash():
    assert site._place(["oanda/EUR/USD", "x"])["oanda/EUR/USD"].label == "EUR/USD"


def test_the_command_line_gives_the_store_to_the_graphs_section(monkeypatch, tmp_path):
    store = tmp_path / "store"
    Store(store).save_graph("macro", JUNE, [edge("fred/DGS10", "yahoo-finance/SPY")])
    (store / site.STORE_READ_AT).write_text("2026-07-01T00:00:00+00:00\n")
    monkeypatch.setenv(site.STORE_ENV, str(store))
    seen, pages = {}, {}
    monkeypatch.setattr(site.build, "main", lambda argv, sections: seen.update(s=sections))
    site.main([])

    class Render:
        output_dir = tmp_path / "dist"

        def __call__(self, path, template, **context):
            pages[path] = context

    seen["s"][1](Render())
    assert pages["graphs/macro.html"]["view"].as_of == JUNE
    assert pages["graph/index.html"]["as_of"] is None  # the store has no build of NAME
