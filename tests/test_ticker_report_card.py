"""Tests for a ticker report's summary card and links on the site (#2433)."""

import json
from datetime import UTC, datetime
from types import SimpleNamespace as NS

from open_familyoffice.research import profile_format as pf
from open_familyoffice.research.reports import Report
from open_familyoffice.units import Source

NOW = datetime(2026, 12, 10, tzinfo=UTC)
FRED = Source("fred", "AAA")


def _strategy(tickers=(), reads=(), datasets=()):
    return NS(tickers=tuple(tickers), reads=tuple(reads), datasets=tuple(datasets))


def _registry():
    return NS(
        strategies={"s-trade": _strategy(["AAA"]), "s-read": _strategy(reads=["AAA"]),
                    "s-data": _strategy(datasets=[FRED]), "s-none": _strategy(["BBB"],
                    datasets=[Source("fred", "BBB")]), "a-new": _strategy(["AAA"])},
        portfolios={"p1": None, "AAA": None}, tickers={"AAA": None, "BBB": None},
        datasets={"fred": None},
    )  # fmt: skip


def test_unit_page_links_every_kind_and_a_strategy_wins_a_shared_id():
    reg = _registry()
    assert pf.unit_page(reg, "s-trade", "") == "../strategies/s-trade.html"
    assert pf.unit_page(reg, "p1", "") == "../portfolios/p1.html"
    assert pf.unit_page(reg, "BBB", "") == "../tickers/BBB.html"
    assert pf.unit_page(reg, "fred", "") == "../datasets/fred.html"
    assert pf.unit_page(reg, "AAA", "") == "../portfolios/AAA.html"
    assert pf.unit_page(reg, "nothing", "") is None
    assert pf.unit_page(reg, "BBB", here="BBB") is None
    assert pf.unit_page(reg, "BBB", here="AAA") == "../tickers/BBB.html"


def test_ticker_verdicts_by_ticker_read_or_source(tmp_path):
    for sid, verdict in (
        ("s-trade", "rejected"),
        ("s-read", "candidate"),
        ("s-data", "paper trade"),
    ):
        (tmp_path / f"{sid}.json").write_text(json.dumps({"verdict": verdict}), encoding="utf-8")
    ticker = NS(id="AAA", sources=(FRED,))
    assert pf.ticker_verdicts(_registry(), ticker, tmp_path) == [
        ("a-new", None),
        ("s-data", "paper trade"),
        ("s-read", "candidate"),
        ("s-trade", "rejected"),
    ]
    assert pf.ticker_verdicts(_registry(), NS(id="CCC", sources=()), tmp_path) == []


def test_a_verdict_is_read_once_and_again_when_its_record_changes(tmp_path, monkeypatch):
    # #3353: each ticker's page asks for the same records' verdicts.
    reads = []
    real = pf.json.loads
    monkeypatch.setattr(pf.json, "loads", lambda b: reads.append(b) or real(b))
    ticker = NS(id="AAA", sources=())
    path = tmp_path / "s-trade.json"
    assert dict(pf.ticker_verdicts(_registry(), ticker, tmp_path))["s-trade"] is None
    path.write_text(json.dumps({"verdict": "rejected"}), encoding="utf-8")
    for _ in range(3):
        assert dict(pf.ticker_verdicts(_registry(), ticker, tmp_path))["s-trade"] == "rejected"
    assert len(reads) == 1
    path.write_text(json.dumps({"verdict": "candidate"}), encoding="utf-8")  # a new size
    assert dict(pf.ticker_verdicts(_registry(), ticker, tmp_path))["s-trade"] == "candidate"
    assert len(reads) == 2
    assert pf._stamp(tmp_path / "none.json") == (-1, -1)


def test_verdict_counts_order_best_first_then_others_then_none():
    pairs = [
        ("a", None),
        ("b", "odd"),
        ("c", "rejected"),
        ("d", "paper trade"),
        ("e", "rejected"),
        ("f", "candidate"),
        ("g", "another"),
    ]
    assert pf.verdict_counts(pairs) == [
        ("paper trade", 1),
        ("candidate", 1),
        ("rejected", 2),
        ("another", 1),
        ("odd", 1),
        (None, 1),
    ]
    assert pf.verdict_counts([]) == []


def test_ticker_extras_pass_links_and_verdicts_for_tickers_only(tmp_path):
    (tmp_path / "s-read.json").write_text('{"verdict": "rejected"}', encoding="utf-8")
    rep = Report("AAA", NOW, "2026Q4", "2026-12-09", None, ("s",), "See `s-read`, `AAA`.\n", "Sum.")
    unit = NS(id="AAA", sources=())
    reg = _registry()
    reg.strategies = {"s-read": reg.strategies["s-read"]}
    out = pf.ticker_extras("tickers", unit, {"AAA": rep}, None, NOW, (reg, tmp_path))
    assert 'href="../strategies/s-read.html"' in out["report"].html
    assert "AAA.html" not in out["report"].html
    assert out["report"].summary == "<p>Sum.</p>\n"
    assert out["profile_html"] is None and out["span"] is None
    assert out["verdicts"] == [("s-read", "rejected")]
    assert out["verdict_counts"] == [("rejected", 1)]
    plain = pf.ticker_extras("tickers", unit, {"AAA": rep}, None, NOW)
    assert "href" not in plain["report"].html and plain["verdicts"] == []
    bare = pf.ticker_extras("tickers", NS(id="BBB"), {"AAA": rep}, None, NOW)
    assert bare["report"] is None and bare["verdicts"] == [] and bare["verdict_counts"] == []
    assert pf.ticker_extras("strategies", unit, {"AAA": rep}, None, NOW) == {}
