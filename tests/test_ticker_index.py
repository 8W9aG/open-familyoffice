"""The tickers' index: a section for each market, and a page for each market (#1364)."""

from pathlib import Path
from types import SimpleNamespace

import pytest
from labinacan.site import build as site_build

from open_familyoffice import site, units
from open_familyoffice import ticker_index as ti
from tests.test_units import root  # noqa: F401  (a fixture)

TEMPLATES = Path(__file__).parents[1] / "templates"


def _ticker(id_, market="equities", added=None, tradable=True):
    unit = SimpleNamespace(id=id_, name=id_, market=market, tradable=tradable)
    return ti.TickerRow(unit, added)


def _ticker_pages(rows):
    return ti.pages([r.unit for r in rows], {r.unit.id: {"row": r} for r in rows})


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
    assert "economic.html" not in _ticker_pages([_ticker("ECON")])  # a prefix isn't a clash


def test_facts_date_each_ticker_from_the_tickers_folder(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(ti, "added", lambda _folder, kind: seen.append(kind) or {"A": "2026-12-01"})
    a, b = SimpleNamespace(id="A"), SimpleNamespace(id="B")
    found = ti.facts([a, b], tmp_path)
    assert seen == ["tickers"]
    assert found == {"A": {"row": ti.TickerRow(a, "2026-12-01")},
                     "B": {"row": ti.TickerRow(b, None)}}  # fmt: skip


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
    assert "Equities: every ticker, newest first" in equities and "12 tickers." in equities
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
