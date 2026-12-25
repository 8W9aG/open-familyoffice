"""The baskets' pages: the index, each basket's members and stays, and its strategies (#3591)."""

# Reads data: site

from datetime import UTC, datetime
from pathlib import Path

from labinacan.site import build as site_build

from open_familyoffice.baskets import pages as basket_pages
from open_familyoffice.baskets.pages import Span, spans
from open_familyoffice.site import site
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source, load
from tests.test_baskets import ON_BASKET, PAIR
from tests.test_units import TICKER, _write, root  # noqa: F401  (root is a fixture)

TEMPLATES = Path(__file__).parents[1] / "templates"
NOW = datetime(2026, 12, 19, tzinfo=UTC)
INDEXED = "  - dataset: index-history\n    symbol: {symbol}\n"
BIG = PAIR.replace("kind: set", "kind: index\nindex: sp100")


def _bar(day: str, member: float) -> Bar:
    return Bar(f"{day}T00:00:00+00:00", {"member": member})


def test_spans_follow_each_join_and_leave():
    bars = [_bar("2008-12-02", 0), _bar("2010-01-04", 1), _bar("2010-06-01", 1),
            _bar("2015-03-02", 0), _bar("2020-07-01", 1)]  # fmt: skip
    assert spans(bars) == [Span("2010-01-04", "2015-03-02"), Span("2020-07-01", None)]


def test_spans_of_no_bars_or_of_a_ticker_never_in_are_none():
    assert spans([]) == spans([_bar("2008-12-02", 0)]) == []


def test_a_last_leave_closes_the_stay_and_opens_none():
    assert spans([_bar("2009-01-02", 1), _bar("2011-01-03", 0)]) == [
        Span("2009-01-02", "2011-01-03")
    ]


def test_a_bar_with_no_member_field_is_not_a_stay():
    assert spans([Bar("2009-01-02T00:00:00+00:00", {})]) == []


def _indexed(root: Path) -> None:  # noqa: F811
    _write(root, "datasets", "index-history", (root / "datasets" / "prices.yaml").read_text())
    _write(root, "tickers", "AAA", TICKER.format(symbol="AAA") + INDEXED.format(symbol="AAA"))
    _write(
        root,
        "tickers",
        "BBB",
        TICKER.format(symbol="BBB") + INDEXED.format(symbol="BBB@..2015-01-01"),
    )
    _write(root, "baskets", "big", BIG)
    _write(root, "baskets", "two", PAIR)
    _write(root, "strategies", "on-big", ON_BASKET.format(basket="big"))


def test_only_an_index_basket_s_members_have_membership_series(root):  # noqa: F811
    _indexed(root)
    reg = load(root)
    assert basket_pages.inputs(reg) == [Source("index-history", "sp100.BBB@..2015-01-01"),
                                        Source("index-history", "sp100.AAA")]  # fmt: skip
    assert basket_pages.source(reg, reg.baskets["two"], "AAA") is None
    _write(root, "tickers", "AAA", TICKER.format(symbol="AAA"))  # no index-history symbol
    reg = load(root)
    assert basket_pages.source(reg, reg.baskets["big"], "AAA") is None


def test_a_member_is_known_only_when_the_store_has_its_bars(root, tmp_path):  # noqa: F811
    _indexed(root)
    reg = load(root)
    store = tmp_path / "store"
    Store(store).record(Source("index-history", "sp100.AAA"), [_bar("2009-01-02", 1)], NOW)
    found = basket_pages.members(reg, reg.baskets["big"], store)
    assert found == [
        {"id": "BBB", "name": "A fund", "known": False, "spans": []},
        {"id": "AAA", "name": "A fund", "known": True, "spans": [Span("2009-01-02", None)]},
    ]
    assert [m["known"] for m in basket_pages.members(reg, reg.baskets["big"], None)] == [False] * 2
    assert [m["known"] for m in basket_pages.members(reg, reg.baskets["two"], store)] == [False] * 2


def test_the_site_has_an_index_of_baskets_and_a_page_for_each(root, tmp_path):  # noqa: F811
    _indexed(root)
    store = tmp_path / "store"
    Store(store).record(Source("index-history", "sp100.AAA"),
                        [_bar("2009-01-02", 1), _bar("2012-05-01", 0)], NOW)  # fmt: skip
    Store(store).record(Source("index-history", "sp100.BBB@..2015-01-01"),
                        [_bar("2008-12-02", 0)], NOW)  # fmt: skip
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(root, store),))
    index = (out / "baskets" / "index.html").read_text()
    assert 'href="../baskets/big.html"' in index and 'href="../baskets/two.html"' in index
    assert 'index of <span class="font-mono">sp100</span>' in index
    big = (out / "baskets" / "big.html").read_text()
    assert 'href="../strategies/on-big.html"' in big and "Not evaluated" not in big
    assert "2009-01-02 to 2012-05-01" in big and "not a member in the record" in big
    two = (out / "baskets" / "two.html").read_text()
    assert "No strategy names this basket yet." in two and "In the index" not in two
    strategy = (out / "strategies" / "on-big.html").read_text()
    assert "2, from <a" in strategy and 'href="../baskets/big.html">big</a>' in strategy
    pair = (out / "strategies" / "pair.html").read_text()
    assert 'href="../baskets/' not in pair and 'href="../tickers/BBB.html"' in pair
    assert 'href="../baskets/index.html"' in (out / "tickers" / "index.html").read_text()


def test_a_member_with_no_store_reads_unknown(root, tmp_path):  # noqa: F811
    _indexed(root)
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(root),))
    assert "unknown" in (out / "baskets" / "big.html").read_text()
