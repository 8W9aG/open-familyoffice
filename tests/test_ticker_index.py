"""The tickers' index: a section for each market, and a page for each market (#1364)."""

# Reads data: open_familyoffice, site

from pathlib import Path
from types import SimpleNamespace

import pytest
from labinacan.site import build as site_build

from open_familyoffice import units
from open_familyoffice.site import site
from open_familyoffice.site import ticker_index as ti
from open_familyoffice.site import unit_index as si
from open_familyoffice.units import Source
from tests.test_backtests_site import _kept
from tests.test_units import STRATEGY, _write, root  # noqa: F401  (root is a fixture)

TEMPLATES = Path(__file__).parents[1] / "templates"


def _ticker(id_, market="equities", added=None, tradable=True):
    unit = SimpleNamespace(id=id_, name=id_, market=market, tradable=tradable)
    return ti.TickerRow(unit, added)


def _ticker_pages(rows, strategies=()):
    return ti.pages([r.unit for r in rows], {r.unit.id: {"row": r} for r in rows}, list(strategies))


def _strategy(id_, sharpe=None, verdict=None, **uses):
    unit = SimpleNamespace(id=id_, **{"tickers": [], "reads": [], "datasets": [], **uses})
    return si.Row(unit, verdict, "", None, None, None, sharpe, None, None, None, None, None)


def test_the_market_pages_name_every_market_once_and_no_other():
    assert set(ti.MARKET_PAGES) == set(units.MARKETS)
    slugs = [slug for slug, _, _ in ti.MARKET_PAGES.values()]
    assert len(set(slugs)) == len(slugs) and ti.INDEX not in slugs
    assert list(ti.MARKET_PAGES)[-1] == units.ECONOMIC  # the series no one can trade come last


def test_ticker_pages_show_ten_newest_per_market_and_a_page_for_each_market():
    many = [_ticker(f"E{i:02}", added=f"2026-11-{i + 1:02}T00:00:00+00:00") for i in range(12)]
    few = [_ticker("EURUSD", "fx", "2026-10-01T00:00:00+00:00"), _ticker("GBPUSD", "fx")]
    found = _ticker_pages([*few, *many])
    # Equities first, FX next; no crypto ticker, so no crypto section and no crypto page.
    assert set(found) == {"index.html", "equities.html", "fx.html"}
    index = found["index.html"]
    assert index["view"] == ti.INDEX and [m.market for m in index["markets"]] == ["equities", "fx"]
    equities, fx = index["markets"]
    assert equities.more and [r.unit.id for r in equities.recent] == [
        f"E{i:02}" for i in range(11, 1, -1)
    ]
    assert len(equities.rows) == 12 and equities.rows[-1].unit.id == "E00"
    assert not fx.more and [r.unit.id for r in fx.recent] == ["EURUSD", "GBPUSD"]  # undated last
    assert (equities.slug, equities.heading, equities.noun) == ("equities", "Equities", "equities")
    assert equities.about == ti.MARKET_PAGES["equities"][2]
    assert (fx.slug, fx.noun) == ("fx", "FX")  # an acronym keeps its case
    page = found["fx.html"]
    assert page["view"] == "fx" and page["market"] == fx and page["markets"] == index["markets"]
    assert found["equities.html"]["market"].rows == equities.rows


def test_exactly_shown_tickers_need_no_link():
    rows = [_ticker(f"B{i}", "bonds") for i in range(ti.SHOWN)]
    (bonds,) = _ticker_pages(rows)["index.html"]["markets"]
    assert not bonds.more and len(bonds.recent) == ti.SHOWN


def test_a_ticker_called_as_a_page_clashes_whatever_its_case():
    for name in ("Equities", "index", "sports-betting"):
        with pytest.raises(ValueError, match=f"called {name}: that page"):
            _ticker_pages([_ticker(name), _ticker("ok")])
    with pytest.raises(ValueError, match="called FX, index: that page"):  # each one is named
        _ticker_pages([_ticker("index"), _ticker("FX")])
    assert "economic.html" not in _ticker_pages([_ticker("ECON")])  # a prefix isn't a clash


def test_facts_date_each_ticker_from_the_tickers_folder(tmp_path, monkeypatch):
    from datetime import UTC, datetime

    from open_familyoffice.research.reports import Report

    seen = []
    monkeypatch.setattr(ti, "added", lambda _folder, kind: seen.append(kind) or {"A": "2026-12-01"})
    a, b = SimpleNamespace(id="A"), SimpleNamespace(id="B")
    found = ti.facts([a, b], tmp_path)
    assert seen == ["tickers"]
    assert found == {"A": {"row": ti.TickerRow(a, "2026-12-01")},
                     "B": {"row": ti.TickerRow(b, None)}}  # fmt: skip
    # Explicit `now` in an earlier quarter distinguishes fresh from wall-clock stale
    rep = Report("A", datetime(2024, 5, 1, tzinfo=UTC), "2024Q2", "2024-04-30", None, ("s",), "b\n")
    as_of_2024 = ti.facts([a, b], tmp_path, {"A": rep}, datetime(2024, 6, 15, tzinfo=UTC))
    assert as_of_2024["A"]["row"].report_state == "fresh"
    assert as_of_2024["A"]["row"].report_quarter == "2024Q2"
    assert ti.facts([a], tmp_path, {"A": rep})["A"]["row"].report_state == "stale"


def test_the_tickers_index_and_a_market_page_are_built(root, tmp_path):  # noqa: F811
    for i in range(ti.SHOWN):
        (root / "tickers" / f"T{i}.yaml").write_text((root / "tickers" / "AAA.yaml").read_text())
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(root),))
    index = (out / "tickers" / "index.html").read_text()
    equities = (out / "tickers" / "equities.html").read_text()
    economic = (out / "tickers" / "economic.html").read_text()
    # 12 equities and 1 economic series: equities past SHOWN, economic not.
    assert '<a class="underline underline-offset-2" href="#equities">12 equities</a>' in index
    assert 'href="#economic">1 economic series</a>' in index and "13 tickers:" in index
    assert index.index('id="equities"') < index.index('id="economic"')
    assert 'href="../tickers/equities.html">View all 12 equities</a>' in index
    assert "View all 1 " not in index and not (out / "tickers" / "fx.html").exists()
    assert ">Market</th>" not in index and ">Added</th>" in index
    assert ">not tradable</span>" in index
    assert '<span class="font-mono">AAA</span>' in index
    assert 'href="../datasets/prices.html"' in index
    assert 'aria-current="page">Equities</span>' in equities
    assert 'href="../tickers/economic.html">Economic series</a>' in equities
    assert 'href="../tickers/index.html">Back to the overview</a>' in equities
    assert ">Equities</h1>" in equities and "12 tickers. Research reports:" in equities
    assert "Newest first, by the date each ticker was added" in equities
    assert 'aria-current="page">Economic series</span>' in economic and "1 ticker." in economic


def test_no_tickers_say_so(tmp_path):
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(tmp_path / "none"),))
    index = (out / "tickers" / "index.html").read_text()
    assert "No tickers yet." in index and "View all" not in index


def test_the_section_renders_each_page_by_its_exact_path_and_template(root):  # noqa: F811
    # A recording renderer, so a path in the wrong case fails on a file system that ignores case.
    seen = {}
    site.units_section(root)(lambda path, template, **_: seen.setdefault(path, template))
    assert seen["datasets/index.html"] == "_datasets.html"
    assert seen["datasets/wanted/index.html"] == "_wanted.html"
    assert seen["tickers/index.html"] == seen["tickers/equities.html"] == "_tickers.html"
    assert seen["strategies/top.html"] == "_strategies.html"


def test_tickers_index_and_ticker_pages_show_reports_badges_coverage_and_profile(root, tmp_path):  # noqa: F811
    from datetime import UTC, datetime

    from open_familyoffice.schedule import DAILY
    from open_familyoffice.store.store import Bar, Store
    from open_familyoffice.units import Source

    now = datetime(2025, 12, 7, 12, 0, tzinfo=UTC)
    reports = tmp_path / "reports"
    reports.mkdir()
    (reports / "AAA.md").write_text(
        "---\nticker: AAA\nwritten: 2025-11-01T10:00:00Z\nquarter: 2025Q4\n"
        "data_through: 2025-10-30\ndriver: agy/gemini-4\nsources: [https://example.com]\n---\n\n"
        "## 1. What it is\n\nFresh alpha report.\n",
        encoding="utf-8",
    )
    (reports / "BBB.md").write_text(
        "---\nticker: BBB\nwritten: 2025-08-15T10:00:00Z\nquarter: 2025Q3\n"
        "data_through: 2025-08-14\nsources: [https://example.com]\n---\n\n"
        "## 1. What it is\n\nStale beta report.\n",
        encoding="utf-8",
    )
    store = tmp_path / "store"
    s = Store(store)
    s.record(
        Source("prices", "AAA"),
        [
            Bar("2025-10-01T21:00:00+00:00", {"Close": 100.0}),
            Bar("2025-10-02T21:00:00+00:00", {"Close": 102.0}),
            Bar("2025-10-05T21:00:00+00:00", {"Close": 101.0}),
        ],
        now,
        DAILY,
    )
    out = tmp_path / "dist"
    site_build.build(
        out,
        templates=TEMPLATES,
        sections=(site.units_section(root, store=store, now=now, reports=reports),),
    )
    index = (out / "tickers" / "index.html").read_text()
    assert ">Report</th>" in index
    assert "Research reports: 1 fresh, 1 stale, 1 missing." in index
    assert (
        "2025Q4" in index
        and "2025Q3" in index
        and ">stale</span>" in index
        and ">none</span>" in index
    )
    equities = (out / "tickers" / "equities.html").read_text()
    assert "Research reports: 1 fresh, 1 stale, 0 missing." in equities

    aaa = (out / "tickers" / "AAA.html").read_text()
    assert "Research report" in aaa and "Fresh alpha report." in aaa
    assert "2025-11-01" in aaa and "2025Q4" in aaa and "2025-10-30" in aaa and "agy/gemini-4" in aaa
    assert ">stale</span>" not in aaa
    assert (
        "Quantitative profile" in aaa
        and "Profile numbers:" in aaa
        and "No data in this build." not in aaa
    )

    bbb = (out / "tickers" / "BBB.html").read_text()
    assert "Stale beta report." in bbb and ">stale</span>" in bbb and "(2025Q3)" in bbb
    assert "No data in this build." in bbb

    dgs = (out / "tickers" / "DGS10.html").read_text()
    assert "No research report yet." in dgs and "No data in this build." in dgs


def test_a_market_lists_the_strategies_that_hold_its_tickers_by_sharpe_ratio():
    tickers = [_ticker("E1"), _ticker("E2"), _ticker("EURUSD", "fx"), _ticker("BTC", "crypto")]
    strategies = [
        _strategy("none", tickers=["E1"]),
        _strategy("low", -0.5, "paper trade", tickers=["E1", "E2"]),
        _strategy("both", 0.4, "candidate", tickers=["E2", "EURUSD"]),
        _strategy("high", 2.0, "rejected", tickers=["E2"]),
        _strategy("reader", 9.0, tickers=["EURUSD"], reads=["E1"]),  # it only reads an equity
    ]
    found = _ticker_pages(tickers, strategies)
    on = {m.slug: [r.unit.id for r in m.strategies] for m in found["index.html"]["markets"]}
    assert on == {
        "equities": ["high", "both", "low", "none"],  # whatever the verdict, None last
        "fx": ["reader", "both"],  # "both" is on each of its markets' pages
        "crypto": [],
    }
    page = found["equities.html"]
    assert page["market"].tradable and page["best"] == si.SHOWN
    assert page["shown"] is si.shown and page["metric_text"] is si.metric_text
    assert page["metric_label"]("time in market") == si.labels.label("time in market")


def test_the_economic_series_list_the_strategies_that_read_one():
    source = Source(dataset="fred", symbol="DGS10")
    rate = _ticker("DGS10", units.ECONOMIC, tradable=False)
    rate.unit.sources = [source]
    other = _ticker("CPI", units.ECONOMIC, tradable=False)
    other.unit.sources = []
    strategies = [
        _strategy("by-source", 0.1, tickers=["E1"], datasets=[source]),
        _strategy("by-name", 0.7, tickers=["E1"], reads=["CPI"]),
        _strategy("neither", 3.0, tickers=["E1"]),
    ]
    page = _ticker_pages([_ticker("E1"), rate, other], strategies)["economic.html"]
    assert [r.unit.id for r in page["market"].strategies] == ["by-name", "by-source"]
    assert not page["market"].tradable


def test_a_launchpad_has_a_page_with_no_missing_report():
    pad = _ticker("PUMPFUN", units.MEMECOINS, tradable=False)
    pad.unit.sources = []
    page = _ticker_pages([_ticker("E1"), pad], [])["memecoins.html"]
    assert [r.unit.id for r in page["market"].rows] == ["PUMPFUN"]
    assert not page["market"].tradable and not page["market"].reported
    assert page["report_coverage"].missing == 1  # the equity's


def test_no_registered_ticker_has_the_name_of_a_market_page():
    names = {ti.INDEX} | {slug for slug, _, _ in ti.MARKET_PAGES.values()}
    tickers = {path.stem.lower() for path in (units.REGISTRY / "tickers").glob("*.yaml")}
    assert "art" in tickers and names.isdisjoint(tickers)


def test_property_funds_and_homes_share_a_page():
    homes = _ticker("UK-HOMES", units.REAL_ESTATE, tradable=False)
    homes.unit.sources = []
    page = _ticker_pages([_ticker("VNQ", units.REAL_ESTATE), homes], [])["real-estate.html"]
    assert [r.unit.id for r in page["market"].rows] == ["UK-HOMES", "VNQ"]
    assert page["market"].heading == "Real estate" and page["market"].tradable


def test_paintings_have_a_page_with_no_missing_reports():
    painting = _ticker("MW-001", units.ART, tradable=False)
    painting.unit.sources = []
    reader = _strategy("reader", 0.7, tickers=["E1"], reads=["MW-001"])
    found = _ticker_pages([_ticker("E1"), painting], [reader])
    page = found["artworks.html"]
    assert [r.unit.id for r in page["market"].rows] == ["MW-001"]
    assert [r.unit.id for r in page["market"].strategies] == ["reader"]
    assert not page["market"].tradable and not page["market"].reported
    assert found["equities.html"]["market"].reported
    assert page["report_coverage"].missing == 1  # the equity's: no one draws a painting


def test_nft_collections_have_a_page_with_no_missing_reports():
    collection = _ticker("NFT-X", units.NFT, tradable=False)
    collection.unit.sources = []
    found = _ticker_pages([_ticker("E1"), collection], [])
    market = found["nft.html"]["market"]
    assert [r.unit.id for r in market.rows] == ["NFT-X"]
    assert not market.tradable and not market.reported
    assert market.noun == "NFT collections"
    assert found["equities.html"]["market"].noun == "equities"
    assert found["nft.html"]["report_coverage"].missing == 1  # the equity's


def _site(root, out, backtests=None):  # noqa: F811
    section = site.units_section(root, None, backtests)
    site_build.build(out, templates=TEMPLATES, sections=(section,))
    return {p.name: p.read_text() for p in (out / "tickers").iterdir()}


def test_a_market_page_shows_its_strategies_above_its_tickers(root, tmp_path):  # noqa: F811
    _write(root, "strategies", "rate-reader", STRATEGY.format(tickers="AAA") + "reads: [DGS10]\n")
    (root / "tickers" / "BOND.yaml").write_text(
        (root / "tickers" / "AAA.yaml").read_text().replace("market: equities", "market: bonds")
    )
    built = _site(root, tmp_path / "dist", tmp_path / "none")
    equities, economic, index = (built[f"{p}.html"] for p in ("equities", "economic", "index"))
    assert 'href="#strategies">3 strategies</a>' in equities
    assert 'href="#tickers">2 tickers</a>' in equities
    assert equities.index('<h2 id="strategies"') < equities.index('<h2 id="tickers"')
    assert 'href="../strategies/pair.html"' in equities and "<details" not in equities
    assert "The order is a guide." in equities and "net of costs" in equities
    assert ">Strategies that read these series</h2>" in economic
    assert 'href="../strategies/rate-reader.html"' in economic
    assert "No strategy holds one of these tickers yet." in built["bonds.html"]
    assert 'href="#strategies">0 strategies</a>' in built["bonds.html"]
    # The overview links to each market's strategies, and has no table of them.
    assert 'equities.html#strategies">3 strategies that hold them, by Sharpe ratio</a>' in index
    assert 'economic.html#strategies">' in index and 'bonds.html#strategies"' not in index
    assert "../strategies/pair.html" not in index


def test_more_than_ten_strategies_fold_the_others_away(root, tmp_path):  # noqa: F811
    for i in range(si.SHOWN - 2):  # with the fixture's two, exactly SHOWN
        _write(root, "strategies", f"s{i}", STRATEGY.format(tickers="AAA"))
    assert "<details" not in _site(root, tmp_path / "ten", tmp_path / "none")["equities.html"]
    _write(root, "strategies", "z-last", STRATEGY.format(tickers="AAA"))
    page = _site(root, tmp_path / "more", tmp_path / "none")["equities.html"]
    first, folded = page.split("<details", 1)
    folded = folded.split("</details>")[0]
    assert ">Show the other 1</summary>" in folded
    assert first.count('href="../strategies/') - first.count("strategies/index.html") == si.SHOWN
    assert "../strategies/z-last.html" in folded and "../strategies/z-last.html" not in first


def test_a_new_backtest_changes_its_market_s_page_in_a_cached_build(root, tmp_path):  # noqa: F811
    # The build's memo keeps parts by their inputs (#3353), so no page can go stale.
    from open_familyoffice.site_cache import memo

    (tmp_path / "backtests").mkdir()
    with memo.active(tmp_path / "cache"):
        before = _site(root, tmp_path / "before", tmp_path / "backtests")["equities.html"]
        _kept(root, tmp_path / "backtests")  # a rejected "pair", with a Sharpe ratio of 0.50
        after = _site(root, tmp_path / "after", tmp_path / "backtests")["equities.html"]
    assert "Rejected</span>" not in before and before.index("hold-a") < before.index("pair.html")
    assert "Rejected</span>" in after and ">+0.50</td>" in after
    assert after.index("strategies/pair.html") < after.index("strategies/hold-a.html")
