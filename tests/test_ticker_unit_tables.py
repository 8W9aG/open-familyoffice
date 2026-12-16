"""A ticker's page ranks its strategies and its portfolios by Sharpe ratio (#3121)."""

from pathlib import Path
from types import SimpleNamespace as NS

from labinacan.site import build as site_build

from open_familyoffice import site
from open_familyoffice import unit_index as si
from open_familyoffice.research import ticker_units as tu
from open_familyoffice.units import Source
from tests.test_units import STRATEGY, _write, root  # noqa: F401  (root is a fixture)

TEMPLATES = Path(__file__).parents[1] / "templates"
SOURCE = Source(dataset="prices", symbol="AAA")  # the ticker's one source


def _row(unit, sharpe=None, verdict=None):
    return si.Row(unit, verdict, "", None, None, None, sharpe, None, None, None, None, None)


def _strategy(id_, tickers=(), reads=(), datasets=()):
    return NS(id=id_, tickers=list(tickers), reads=list(reads), datasets=list(datasets))


def test_by_sharpe_ranks_highest_first_whatever_the_verdict_with_none_last_by_id():
    rows = [_row(NS(id="c")), _row(NS(id="a"), 0.5, "rejected"), _row(NS(id="b")),
            _row(NS(id="d"), 1.5, None), _row(NS(id="e"), 0.5, "paper trade"),
            _row(NS(id="f"), -0.2), _row(NS(id="g"), 0.0)]  # fmt: skip
    assert [r.unit.id for r in tu.by_sharpe(rows)] == ["d", "a", "e", "g", "f", "b", "c"]


def test_a_strategy_touches_a_ticker_it_trades_reads_or_reads_through_a_source():
    ticker = NS(id="AAA", sources=[SOURCE])
    assert tu.touches(_strategy("t", tickers=["AAA"]), ticker)
    assert tu.touches(_strategy("r", reads=["AAA"]), ticker)
    assert tu.touches(_strategy("s", datasets=[SOURCE]), ticker)
    other = Source(dataset="prices", symbol="BBB")
    assert not tu.touches(_strategy("n", tickers=["BBB"], reads=["CCC"], datasets=[other]), ticker)


def test_on_ticker_gives_each_strategy_its_role_and_the_portfolios_that_hold_it():
    ticker = NS(id="AAA", sources=[SOURCE], portfolios=["mix", "pool"])
    strategies = [_row(_strategy("held-low", tickers=["AAA"]), 0.1),
                  _row(_strategy("signal-high", reads=["AAA"]), 0.9),
                  _row(_strategy("source", datasets=[SOURCE])),
                  _row(_strategy("elsewhere", tickers=["BBB"]), 5.0)]  # fmt: skip
    portfolios = [_row(NS(id="mix"), 0.2), _row(NS(id="pool"), 0.7), _row(NS(id="other"), 3.0)]
    out = tu.on_ticker(ticker, {"strategies": strategies, "portfolios": portfolios})
    assert [(r.unit.id, r.role) for r in out["strategy_rows"]] == [
        ("signal-high", "signal"),
        ("held-low", "held"),
        ("source", "signal"),
    ]
    assert [r.unit.id for r in out["portfolio_rows"]] == ["pool", "mix"]
    assert out["shown"] is si.shown and out["metric_text"] is si.metric_text
    assert out["metric_label"]("time in market")
    assert all(r.role is None for r in strategies)  # the index rows keep no role


def test_on_ticker_gives_empty_tables_without_rows():
    out = tu.on_ticker(NS(id="AAA", sources=[], portfolios=["mix"]), {})
    assert out["strategy_rows"] == [] and out["portfolio_rows"] == []


def test_a_ticker_page_shows_both_tables_with_links_roles_and_dashes(root, tmp_path):  # noqa: F811
    _write(root, "strategies", "watch-a", STRATEGY.format(tickers="BBB") + "reads: [AAA]\n")
    reports = tmp_path / "reports"
    reports.mkdir()
    (reports / "AAA.md").write_text(
        "---\nticker: AAA\nwritten: 2025-11-01T10:00:00Z\nquarter: 2025Q4\n"
        "data_through: 2025-10-30\nsources: [https://www.example.com/a, A book]\n"
        "summary: The bottom line.\n---\n\n"
        "## 1. What it is\n\nA report.\n\n| A | B |\n| - | - |\n| 1 | 2 |\n\n"
        "- **Survivorship:** it lived.\n",
        encoding="utf-8",
    )
    out = tmp_path / "dist"
    site_build.build(
        out, templates=TEMPLATES, sections=(site.units_section(root, reports=reports),)
    )
    page = (out / "tickers" / "AAA.html").read_text()
    assert "The 3 strategies</summary>" in page  # the summary card still has its verdicts
    assert "Strategies that trade or read it</h2>" in page
    assert "Portfolios that hold it</h2>" in page
    for link in ('href="../strategies/hold-a.html"', 'href="../strategies/pair.html"',
                 'href="../strategies/watch-a.html"', 'href="../portfolios/mix.html"'):  # fmt: skip
        assert link in page, link
    assert 'href="../tickers/hold-a.html"' not in page  # the rows link to their own kind
    strategies = page.split('id="strategies"')[1].split('id="portfolios"')[0]
    assert ">held</td>" in strategies and ">signal</td>" in strategies
    assert "—" in strategies  # no record, so no Sharpe ratio
    # The header, the callouts, the contents and the sources (#3116).
    assert ">Report stale</span>" in page and ">Tradable on " in page
    assert ">Bottom line</p>" in page
    assert '<div class="report-table">\n<table>' in page
    assert '<li class="report-caveat"><strong>Survivorship:</strong>' in page
    assert page.count('aria-label="Contents of the report"') == 2  # folded, and sticky
    assert 'href="#1-what-it-is"' in page and "report-table {" in page
    sources = page.split('id="sources"')[1]
    assert '<span class="font-medium">www.example.com</span>' in sources
    assert ">A book</li>" in sources
    other = (out / "tickers" / "DGS10.html").read_text()
    assert "No portfolio holds it yet." in other
    assert ">No report</span>" in other and ">Not tradable</span>" in other
    assert "No research report yet." in other and "Contents of the report" not in other
