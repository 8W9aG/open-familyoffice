"""The page of the graph over every ticker, and each ticker's edges (#572)."""

# Reads data: registry/graphs, site, units

import hashlib
import json
import re
from datetime import UTC, datetime
from types import SimpleNamespace

from labinacan.site import build as site_build

from open_familyoffice.graph.graphs import NAME, Graph, Member
from open_familyoffice.site import site
from open_familyoffice.site_parts import graph as site_graph
from open_familyoffice.store.store import Store
from open_familyoffice.units import Source
from tests.test_site_graphs import edge
from tests.test_site_units import TEMPLATES
from tests.test_units import root  # noqa: F401  (a fixture)

JUNE = datetime(2026, 6, 30, tzinfo=UTC)
A, B, R = "prices/AAA", "prices/BBB", "rates/DGS10"
EVERY = Graph(NAME, (Member(Source("prices", "AAA"), "daily"),
                     Member(Source("prices", "BBB"), "daily"),
                     Member(Source("rates", "DGS10"), "monthly")))  # fmt: skip


def _ticker(id, dataset, symbol, tradable=True):
    return SimpleNamespace(id=id, sources=[Source(dataset, symbol)], tradable=tradable)


RATE = _ticker("RATE", "rates", "DGS10", tradable=False)
REGISTRY = SimpleNamespace(tickers={"AAA": _ticker("AAA", "prices", "AAA"), "RATE": RATE})


def test_each_member_is_named_by_the_ticker_whose_first_source_it_is():
    found = site_graph.nodes(REGISTRY, EVERY)
    assert list(found) == [A, B, R]
    assert found[A] == site_graph.Node(A, "AAA", True, "daily")
    assert found[B] == site_graph.Node(B, None, False, "daily")  # no ticker: not tradable
    assert found[R] == site_graph.Node(R, "RATE", False, "monthly")
    assert [n.label for n in found.values()] == ["AAA", "BBB", "RATE"]


def test_only_usable_edges_between_members_are_kept_with_the_lowest_q_first():
    found = site_graph.nodes(REGISTRY, EVERY)
    edges = [
        edge(A, B, q=0.05),
        edge(B, A, q=0.01),
        edge(A, R, q=0.02, stable=False),
        edge(A, "fred/X", q=0.001),
        edge(R, A, q=0.05, method="pcmci"),
        edge(R, A, q=0.05),
    ]
    kept = site_graph.usable(edges, found)
    assert [(e.source, e.target, e.method) for e in kept] == [
        (B, A, "granger"),
        (A, B, "granger"),
        (R, A, "granger"),
        (R, A, "pcmci"),
    ]


def test_the_data_file_names_each_edge_by_its_nodes_places():
    found = site_graph.nodes(REGISTRY, EVERY)
    e = edge(R, A, q=0.012345, sign=-1, lag=3)
    assert site_graph.data(JUNE, found, [e]) == {
        "as_of": "2026-06-30T00:00:00+00:00",
        "nodes": [
            {"key": A, "label": "AAA", "ticker": "AAA", "tradable": True, "frequency": "daily"},
            {"key": B, "label": "BBB", "ticker": None, "tradable": False, "frequency": "daily"},
            {"key": R, "label": "RATE", "ticker": "RATE", "tradable": False,
             "frequency": "monthly"},
        ],
        "edges": [[2, 0, "granger", 3, -1, 0.0123, "daily"]],
    }  # fmt: skip  # fmt: skip


def test_each_ticker_lists_its_edges_out_and_in_and_a_member_with_no_ticker_lists_none():
    found = site_graph.nodes(REGISTRY, EVERY)
    ab, ba, ra = edge(A, B), edge(B, A, q=0.02), edge(R, A, q=0.03)
    links = site_graph.by_ticker(found, [ab, ba, ra])
    assert links == {"AAA": {"out": [(found[B], ab)], "in": [(found[B], ba), (found[R], ra)]},
                     "RATE": {"out": [(found[A], ra)], "in": []}}  # fmt: skip


def _build(tmp_path, monkeypatch, root, edges):  # noqa: F811
    store = tmp_path / "store"
    Store(store).save_graph(NAME, JUNE, edges)
    (store / site.STORE_READ_AT).write_text("2026-07-01T00:00:00+00:00\n")
    monkeypatch.setattr(site, "graph", lambda _registry: EVERY)
    monkeypatch.setattr(site, "load", lambda path=root: LOAD(path))  # the graph section's too
    out = tmp_path / "dist"
    sections = (site.units_section(root, store=store), site.graphs_section(store=store))
    site_build.build(out, templates=TEMPLATES, sections=sections)
    return out


LOAD = site.load


def test_the_page_lists_the_usable_edges_and_draws_them_from_its_data(tmp_path, monkeypatch, root):  # noqa: F811
    edges = [edge(A, B, q=0.004), edge(B, A, q=0.5), edge(R, A, q=0.02, sign=-1)]
    out = _build(tmp_path, monkeypatch, root, edges)
    page = (out / "graph" / "index.html").read_text()
    assert ("Each method's latest build when the store was read on 2026-07-01: Granger of "
            "2026-06-30; PCMCI: no build yet.") in page  # fmt: skip
    assert "over 3 members. They tested 3 edges, and 2 are usable" in page
    rows = re.findall(
        r'<tr data-s="([^"]+)" data-t="([^"]+)" data-m="granger" data-g="(-?1)"', page
    )
    assert rows == [(A, B, "1"), (R, A, "-1")]
    assert 'href="../tickers/AAA.html">AAA</a>' in page
    assert (
        'href="../tickers/DGS10.html">DGS10</a> <span class="text-slate-500">(not tradable)</span>'
        in page
    )
    assert 'href="../research/dependency-graph/index.html"' in page
    assert '<script src="cytoscape.min.js"></script>' in page and 'fetch("edges.json")' in page
    assert 'id="graph-q" type="number" min="0.0001" max="0.1" step="0.0001" value="0.01"' in page
    assert f'id="graph-n" type="number" min="1" step="1" value="{site_graph.DRAWN}"' in page
    assert f"var HUBS = {site_graph.HUBS};" in page
    members = re.search(r'<datalist id="graph-members">(.*?)</datalist>', page).group(1)
    assert members == '<option value="AAA"><option value="BBB"><option value="DGS10">'
    assert f"only the arrows with the lowest q, {site_graph.DRAWN} at first." in page
    assert "<title>Dependency graph · " in page
    assert "<title>macro · Graphs · " in (out / "graphs" / "macro.html").read_text()
    text = (out / "graph" / "edges.json").read_text()
    assert ", " not in text and '": ' not in text  # compact
    stored = json.loads(text)
    assert stored["edges"] == [[0, 1, "granger", 1, 1, 0.004, "daily"],
                               [2, 0, "granger", 1, -1, 0.02, "daily"]]  # fmt: skip
    for name in site_graph.LIBRARY:
        assert (out / "graph" / name).read_bytes() == (site_graph.VENDOR / name).read_bytes()
    ticker = (out / "tickers" / "AAA.html").read_text()
    assert "It helps to predict:</p>" in ticker and "Helped to predict by:</p>" in ticker
    assert "granger, lag 1, sign −, q 0.02, daily" in ticker
    assert 'href="../graph/index.html#AAA">Its edges in the graph over every ticker.</a>' in ticker
    assert "It helps to predict:</p>" not in (out / "tickers" / "BBB.html").read_text()


def test_a_store_with_no_read_time_reads_the_graph_as_of_now(tmp_path, monkeypatch, root):  # noqa: F811
    store = tmp_path / "store"
    Store(store).save_graph(NAME, JUNE, [edge(A, B, q=0.004)])
    monkeypatch.setattr(site, "graph", lambda _registry: EVERY)
    for now, shown in ((datetime(2026, 6, 1, tzinfo=UTC), False), (JUNE, True)):
        out = tmp_path / f"dist-{shown}"
        sections = (site.units_section(root, store=store, now=now),)
        site_build.build(out, templates=TEMPLATES, sections=sections)
        ticker = (out / "tickers" / "AAA.html").read_text()
        assert ("It helps to predict:</p>" in ticker) is shown


def test_a_build_with_no_usable_edge_says_so(tmp_path, monkeypatch, root):  # noqa: F811
    out = _build(tmp_path, monkeypatch, root, [edge(A, B, q=0.5)])
    assert "No usable edges in this build." in (out / "graph" / "index.html").read_text()
    assert json.loads((out / "graph" / "edges.json").read_text())["edges"] == []
    lone = (out / "tickers" / "BBB.html").read_text()
    assert "No usable edge in the latest build." in lone
    assert 'href="../graph/index.html">The graph over every ticker.</a>' in lone  # no #BBB


def test_the_served_library_is_the_recorded_release():
    readme = (site_graph.VENDOR / "README.md").read_text()
    digest = hashlib.sha256((site_graph.VENDOR / "cytoscape.min.js").read_bytes()).hexdigest()
    assert f"`{digest}`" in readme
    assert (
        "Permission is hereby granted, free of charge"
        in (site_graph.VENDOR / "LICENSE").read_text()
    )


def test_with_no_copy_time_the_page_shows_the_build_as_of_the_time_given(tmp_path, monkeypatch):
    store = tmp_path / "store"
    Store(store).save_graph(NAME, datetime(2026, 8, 1, tzinfo=UTC), [edge(A, B)])
    monkeypatch.setattr(site, "graph", lambda _registry: EVERY)
    pages = {}

    class Render:
        output_dir = tmp_path / "dist"

        def __call__(self, path, template, **context):
            pages[path] = context

    site.graphs_section(store=store, now=JUNE)(Render())  # before the build
    assert pages["graph/index.html"]["as_of"] is None
    site.graphs_section(store=store, now=datetime(2026, 9, 1, tzinfo=UTC))(Render())
    assert pages["graph/index.html"]["as_of"] == datetime(2026, 8, 1, tzinfo=UTC)


def test_the_page_states_the_pcmci_screen_and_tested_count(tmp_path, monkeypatch, root):  # noqa: F811
    no_pcmci = _build(tmp_path / "one", monkeypatch, root, [edge(A, B, q=0.004)])
    page_one = (no_pcmci / "graph" / "index.html").read_text()
    rule = "PCMCI tests only the members with a Granger discovery (q ≤ 0.1) at the run's frequency."
    assert rule in page_one
    assert "The latest PCMCI build tested" not in page_one

    edges = [edge(A, B, q=0.004), edge(A, B, q=0.02, method="pcmci")]
    with_pcmci = _build(tmp_path / "two", monkeypatch, root, edges)
    page_two = (with_pcmci / "graph" / "index.html").read_text()
    assert f"{rule} The latest PCMCI build tested 2 of the 3 members." in page_two
    assert site_graph.pcmci_members({}) is None
    assert site_graph.pcmci_members({"pcmci": (JUNE, [edge(A, B, method="pcmci")])}) == 2


def test_site_graph_reads_last_build_from_repo_record_without_a_store(tmp_path):
    """Without a Volume copy, the page shows the date from registry/graphs/all.json (#1512)."""
    from open_familyoffice.graph import graph_versions

    record = tmp_path / "all.json"
    found = site_graph.nodes(REGISTRY, EVERY)

    def render_section(rec):
        out = tmp_path / f"dist-{rec.stem}"
        site_build.build(
            out,
            templates=TEMPLATES,
            sections=(lambda render: site_graph.write(render, found, {}, None, record=rec),),
        )
        return (out / "graph" / "index.html").read_text()

    without = render_section(tmp_path / "missing.json")
    assert "The last recorded build was on" not in without

    graph_versions.write_record(record, JUNE, [A, B, R], {})
    with_record = render_section(record)
    assert "The last recorded build was on 2026-06-30." in with_record


def test_the_drawing_puts_hubs_in_the_centre_and_zooms(tmp_path, monkeypatch, root):  # noqa: F811
    """The drawing lays the tickers out by their shown edges, not on a circle (#2759)."""
    out = _build(tmp_path, monkeypatch, root, [edge(A, B, q=0.004)])
    page = (out / "graph" / "index.html").read_text()
    assert 'name: "circle"' not in page and "on a circle" not in page
    assert 'layout: {name: "null"}' in page and 'cy.layout({name: "preset"' in page
    assert "SPACING * Math.sqrt(i + 0.5)" in page
    assert 'addEventListener("input", function () { place(true); apply(); })' in page
    for button, name in (("graph-zoom-in", "Zoom in"), ("graph-zoom-out", "Zoom out"),
                         ("graph-fit", "Fit")):  # fmt: skip
        assert f'<button type="button" id="{button}"' in page and f">{name}</button>" in page
        assert f'field("{button}").addEventListener("click"' in page
