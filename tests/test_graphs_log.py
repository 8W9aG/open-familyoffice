"""The graph build's progress log, so a long build says where it is (#572)."""

# Reads data: units

import itertools
import logging
import re
from datetime import UTC, date, datetime, timedelta

from open_familyoffice.graph import graphs
from open_familyoffice.graph.graphs import Graph, Member, build
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source
from tests.test_graphs import AS_OF, _walks


def _lines(caplog):
    return [r.getMessage() for r in caplog.records if r.name == graphs.log.name]


def test_a_granger_build_logs_its_reading_its_progress_and_its_end(tmp_path, monkeypatch, caplog):
    store = Store(tmp_path)
    s = _walks(store)
    monkeypatch.setattr(graphs, "_clock", itertools.count(0, 10).__next__)  # 10s a reading
    monkeypatch.setattr(graphs, "EVERY", 1)
    caplog.set_level(logging.INFO, logger=graphs.log.name)
    build(store, Graph("g", tuple(Member(s[k], "daily") for k in "ABC")), AS_OF)
    assert _lines(caplog) == [
        f"granger: reading 3 members as of {AS_OF.isoformat()}",
        "granger: read the members in 10s",
        "granger: 1 of 3 pairs in 10s, about 20s left",
        "granger: 2 of 3 pairs in 20s, about 10s left",
        "granger: 30 edges and 0 skipped pairs in 60s",
    ]


def test_progress_is_logged_once_every_thousand_pairs(caplog):
    caplog.set_level(logging.INFO, logger=graphs.log.name)
    for before, done in ((0, 1), (998, 999), (1000, 1001), (1001, 1999), (3999, 4000)):
        graphs._progress(before, done, 4000, 50.0)  # no multiple passed, or the last pair
    assert _lines(caplog) == []
    graphs._progress(1999, 2000, 5000, 100.0)
    graphs._progress(2990, 3010, 5000, 301.0)  # a chunk that passes 3000 without landing on it
    assert _lines(caplog) == [
        "granger: 2000 of 5000 pairs in 100s, about 150s left",
        "granger: 3010 of 5000 pairs in 301s, about 199s left",
    ]


def test_a_pcmci_build_logs_each_run_and_each_member_it_leaves_out(tmp_path, monkeypatch, caplog):
    store = Store(tmp_path)
    s = _walks(store)
    flat = Source("yahoo-finance", "F")
    days = [date(2020, 1, 6) + timedelta(days=i) for i in range(3000)]
    bars = [Bar(f"{d.isoformat()}T04:00:00+00:00", {"Close": 5.0}) for d in days if d.weekday() < 5]
    store.record(flat, bars, datetime(2025, 12, 1, tzinfo=UTC))
    monkeypatch.setattr(graphs, "_clock", itertools.count(0, 10).__next__)
    monkeypatch.setattr(graphs, "MIN_YEARS", 1)
    caplog.set_level(logging.INFO, logger=graphs.log.name)
    members = (Member(s["A"], "daily"), Member(flat, "daily"), Member(s["B"], "daily"))
    build(store, Graph("g", members), AS_OF, "pcmci")
    lines = _lines(caplog)
    runs = [line for line in lines if line.startswith("pcmci daily: ")]
    assert runs == [
        "pcmci daily: 3 members on 782 dates",
        "pcmci daily: yahoo-finance/F has no spread; running again without it",
        "pcmci daily: 2 members on 782 dates",
        "pcmci daily: done in 10s",  # the second run's start and end: 30s and 40s
    ]
    assert lines[-1] == "pcmci: 10 edges and 2 skipped pairs in 50s"


def test_the_log_format_puts_the_time_before_the_message():
    record = logging.LogRecord("x", logging.INFO, "f", 1, "a line", None, None)
    line = logging.Formatter(graphs.LOG_FORMAT).format(record)
    assert re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d,\d{3} a line", line)


def test_the_graph_command_logs_at_info(tmp_path, monkeypatch):
    from click.testing import CliRunner

    from open_familyoffice.cli import main

    seen = []
    monkeypatch.setattr(logging, "basicConfig", lambda **kw: seen.append(kw))
    monkeypatch.setattr(graphs, "save", lambda *_a: graphs.Built([], []))
    monkeypatch.setattr(graphs, "graph", lambda _registry: Graph("g", ()))
    CliRunner().invoke(main, ["graph", "--store", str(tmp_path), "--as-of", AS_OF.isoformat()])
    assert seen == [{"level": logging.INFO, "format": graphs.LOG_FORMAT}]


def test_a_pcmci_run_with_too_few_dates_says_why_it_did_not_run(tmp_path, monkeypatch, caplog):
    from tests.test_graphs import _monthly

    monkeypatch.setattr(graphs, "MIN_YEARS", 1)
    store = Store(tmp_path)
    s = _walks(store, n=1300)
    monthly = _monthly(store, 2023)
    caplog.set_level(logging.INFO, logger=graphs.log.name)
    build(store, Graph("g", (Member(s["A"], "daily"), Member(monthly, "monthly"))), AS_OF, "pcmci")
    runs = [line for line in _lines(caplog) if line.startswith("pcmci monthly: no run: ")]
    assert len(runs) == 1 and "each period has " in runs[0]


def test_a_pcmci_build_logs_how_many_members_have_too_little_history(tmp_path, caplog):
    store = Store(tmp_path)
    s = _walks(store)  # under three years each, so short of MIN_YEARS
    caplog.set_level(logging.INFO, logger=graphs.log.name)
    build(store, Graph("g", tuple(Member(s[k], "daily") for k in "ABC")), AS_OF, "pcmci")
    assert "pcmci daily: 3 members with under 10 years left out" in _lines(caplog)
