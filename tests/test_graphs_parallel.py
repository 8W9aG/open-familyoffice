"""The Granger pairs, tested in a process pool, give what one process gives (#1509)."""

import itertools
import logging
import os
import random
from datetime import date, timedelta

import pytest

from open_familyoffice.graph import granger_pool, graphs, pcmci_parallel
from open_familyoffice.graph.graphs import Graph, Member
from open_familyoffice.units import Source

DAYS = [date(2020, 1, 1) + timedelta(days=i) for i in range(400)]


def _panel(n=7):
    """``n`` daily members with gaps, one with no spread and one with too few dates.

    So 36 pairs, and 15 of them skipped: 8 with the flat member, 7 with the short one.
    """
    r = random.Random(5)
    members, moved = [], {}
    for i in range(n):
        m = Member(Source("x", f"S{i}"), "daily")
        moved[m.key, "daily"] = [r.gauss(0, 1) if (j + i) % 9 else None for j in range(len(DAYS))]
        members.append(m)
    flat = Member(Source("x", "FLAT"), "daily")
    moved[flat.key, "daily"] = [0.0] * len(DAYS)
    short = Member(Source("x", "SHORT"), "daily")
    moved[short.key, "daily"] = [r.gauss(0, 1) if j < 20 else None for j in range(len(DAYS))]
    return Graph("g", (*members, flat, short)), {"daily": DAYS}, moved


@pytest.mark.filterwarnings("ignore")  # statsmodels warns of the flat member's fit
def test_the_pool_gives_the_same_edges_and_skips_in_the_same_order(monkeypatch):
    graph, dates, moved = _panel()
    monkeypatch.setattr(granger_pool, "CHUNK", 5)  # 8 chunks, the last of 1 pair
    one = graphs._granger(graph, dates, moved, jobs=1)
    many = graphs._granger(graph, dates, moved, jobs=3)
    assert many == one
    edges, skipped = one
    assert len(edges) == 21 * 2 * 5  # 21 pairs tested, both ways, five lags
    assert len(skipped) == 15
    assert skipped[0].startswith("x/S0 -> x/FLAT: ")


@pytest.mark.filterwarnings("ignore")  # statsmodels warns of the flat member's fit
def test_a_chunk_tests_its_pairs_on_the_data_that_share_kept(monkeypatch):
    graph, dates, moved = _panel(3)
    monkeypatch.setattr(granger_pool, "_shared", {})
    granger_pool._share(dates, moved)
    pairs = [(a.key, b.key, "daily") for a, b in itertools.combinations(graph.members, 2)]
    assert granger_pool._chunk(pairs) == [granger_pool.granger_pair(p, dates, moved) for p in pairs]


def test_jobs_none_uses_every_core_for_a_large_graph(monkeypatch):
    graph, dates, moved = _panel()
    seen = []
    make = pcmci_parallel.make_pool

    def spy(count, *args):
        seen.append(count)
        return make(count, *args)

    monkeypatch.setattr(pcmci_parallel, "make_pool", spy)
    graphs._granger(graph, dates, moved)
    assert seen == [min(os.cpu_count() or 1, 36)]


def test_the_pool_logs_progress_from_the_parent_as_chunks_finish(monkeypatch, caplog):
    graph, dates, moved = _panel()
    monkeypatch.setattr(granger_pool, "CHUNK", 4)  # nine chunks of 4: done goes 4, 8, ..., 36
    monkeypatch.setattr(graphs, "EVERY", 10)
    monkeypatch.setattr(graphs, "_clock", itertools.count(0, 10).__next__)
    caplog.set_level(logging.INFO, logger=graphs.log.name)
    graphs._granger(graph, dates, moved, jobs=2)
    lines = [r.getMessage() for r in caplog.records if r.name == graphs.log.name]
    assert lines == [
        "granger: 12 of 36 pairs in 30s, about 60s left",
        "granger: 20 of 36 pairs in 50s, about 40s left",
        "granger: 32 of 36 pairs in 80s, about 10s left",
    ]


def test_a_graph_with_no_pairs_tests_nothing_and_makes_no_pool(monkeypatch):
    def refuse(*_args):
        raise AssertionError("no pool for no pairs")

    monkeypatch.setattr(pcmci_parallel, "make_pool", refuse)
    assert graphs._granger(Graph("g", ()), {"daily": DAYS}, {}, jobs=2) == ([], [])


@pytest.mark.filterwarnings("ignore")  # statsmodels warns of the flat member's fit
def test_one_process_logs_each_multiple_of_every_once(monkeypatch, caplog):
    graph, dates, moved = _panel(4)  # 15 pairs
    monkeypatch.setattr(graphs, "EVERY", 4)
    monkeypatch.setattr(graphs, "_clock", itertools.count(0, 10).__next__)
    caplog.set_level(logging.INFO, logger=graphs.log.name)
    graphs._granger(graph, dates, moved, jobs=1)
    lines = [r.getMessage() for r in caplog.records if r.name == graphs.log.name]
    assert lines == [
        "granger: 4 of 15 pairs in 40s, about 110s left",
        "granger: 8 of 15 pairs in 80s, about 70s left",
        "granger: 12 of 15 pairs in 120s, about 30s left",
    ]
