"""The home page's map of the strategies by the correlation of their returns (#4987)."""

# Reads data: site, tests/fixtures/strategy_map.svg

import html
import re
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from labinacan.site import build as site_build

from open_familyoffice.charts import embedding, strategy_map
from open_familyoffice.site import home
from open_familyoffice.site import unit_index as si
from tests.test_unit_index import TEMPLATES, _row

DRAWING = Path(__file__).parent / "fixtures" / "strategy_map.svg"
TICKERS = {"SPY": SimpleNamespace(market="equities"), "EUR": SimpleNamespace(market="fx"),
           "HOME": SimpleNamespace(market="real estate"),
           "TLT": SimpleNamespace(market="bonds"), "BTC": SimpleNamespace(market="crypto"),
           "GLD": SimpleNamespace(market="commodities"),
           "ES": SimpleNamespace(market="futures")}  # fmt: skip


def _strategy(id_, verdict="rejected", sharpe=0.5, tickers=("SPY",), status="prelive"):
    """A strategy's row."""
    row = _row(id_, verdict, sharpe)
    row.unit.tickers, row.unit.status = tickers, status
    return row


def _many(n=strategy_map.FEWEST):
    """Rows of ``n`` strategies, with one of each group, and their weekly returns."""
    rows = [_strategy(f"s{i:02d}") for i in range(n)]
    rows[0] = _strategy("paper", "paper trade", 1.25, ("SPY", "EUR"))
    rows[1] = _strategy("live", "rejected", None, status="live")
    rows[2] = _strategy("cand", "candidate", -0.5, ("HOME",))
    rows[3] = _strategy("none", None, None)
    returns = np.random.default_rng(1).normal(size=(n, 80))
    returns[5] = returns[4] * 2  # two strategies that move as one
    return rows, returns


@pytest.fixture
def placed(monkeypatch):
    """Put the strategies on a grid, so that a test of the drawing doesn't run UMAP."""
    monkeypatch.setattr(embedding, "project", lambda d: np.array(
        [[i % 6, i // 6] for i in range(len(d))], dtype=float))  # fmt: skip


def _chart(rows, returns):
    return strategy_map.chart(rows, TICKERS, [r.unit.id for r in rows], returns)


def test_correlations_use_only_the_common_periods():
    a = np.array([1.0, 2.0, 4.0, 3.0, 9.0, np.nan])
    b = np.array([np.nan, 1.0, 3.0, 5.0, 2.0, 7.0])
    found = embedding.correlations(np.array([a, b]), 4)
    assert found[0, 1] == pytest.approx(np.corrcoef(a[1:5], b[1:5])[0, 1])
    assert found[0, 1] == found[1, 0] and list(np.diag(found)) == [1.0, 1.0]
    assert np.isnan(embedding.correlations(np.array([a, b]), 5)[0, 1])  # one period too few


def test_correlations_do_not_depend_on_the_scale_of_the_returns():
    rng = np.random.default_rng(3)
    rows = rng.normal(size=(2, 60))
    small = embedding.correlations(rows * [[1e-7], [1e3]], 52)[0, 1]
    assert small == pytest.approx(np.corrcoef(rows)[0, 1])


def test_a_flat_or_an_empty_series_has_no_correlation():
    rows = np.array([[1.0, 2.0, 3.0], [0.1, 0.1, 0.1], [np.nan] * 3, [3.0, 2.0, 1.0]])
    found = embedding.correlations(rows, 2)
    assert found[0, 3] == pytest.approx(-1.0)
    off = ~np.eye(4, dtype=bool)
    assert np.isnan(found[1][off[1]]).all() and np.isnan(found[2][off[2]]).all()


def test_a_small_but_real_spread_on_the_common_periods_counts():
    rng = np.random.default_rng(4)
    calm = np.concatenate([rng.normal(size=60) * 1e-3, [50.0, -50.0]])  # wild when alone
    other = np.concatenate([rng.normal(size=60), [np.nan, np.nan]])
    found = embedding.correlations(np.array([calm, other]), 52)
    want = np.corrcoef(calm[:60], other[:60])[0, 1]
    assert found[0, 1] == pytest.approx(want) and found[1, 0] == pytest.approx(want)


def test_the_distance_runs_from_0_to_1_and_an_unknown_pair_is_uncorrelated():
    found = embedding.distances(np.array([1.0, 0.0, -1.0, 0.5, np.nan]))
    assert found == pytest.approx([0.0, np.sqrt(0.5), 1.0, 0.5, np.sqrt(0.5)])


def test_umap_puts_series_that_move_together_side_by_side_and_repeats_itself():
    rng = np.random.default_rng(0)
    shared = np.repeat(rng.normal(size=(2, 200)), 20, axis=0)  # two groups of 20
    distance = embedding.distances(
        embedding.correlations(shared + 0.3 * rng.normal(size=(40, 200)), 52)
    )
    places = embedding.project(distance)
    assert places.shape == (40, 2) and places.dtype == float
    assert np.array_equal(places, embedding.project(distance))
    assert embedding.kept(distance, places, 19) == 1.0  # each one's group is its nearest


def test_kept_is_the_share_of_near_neighbours_that_stay_near():
    line = np.arange(4.0)
    distance = np.abs(line[:, None] - line[None])
    places = np.column_stack([line, np.zeros(4)])
    assert embedding.kept(distance, places, 1) == 1.0
    # 0 and 3 swap: only 1 and 2 are still beside each other, and a tie goes to the first
    assert embedding.kept(distance, places[[3, 1, 2, 0]], 1) == 0.0
    assert embedding.kept(distance, places[[3, 1, 2, 0]], 2) == 0.75


def test_the_group_is_the_verdict_and_a_live_strategy_is_with_the_paper_trades():
    rows, _ = _many()
    assert [strategy_map.group(r) for r in rows[:5]] == [
        "paper trade", "paper trade", "candidate", "other", "other"]  # fmt: skip
    assert strategy_map.group(_strategy("x", "reference")) == "other"


def test_every_dot_links_to_its_page_and_only_the_paper_trades_are_tab_stops(placed):
    rows, returns = _many()
    rows[0].unit.name = 'A & "B"'
    svg = str(_chart(rows, returns).svg)
    links = re.findall(r'<a href="strategies/([^"]+)\.html"', svg)
    assert sorted(links) == sorted(r.unit.id for r in rows)
    assert links[-3:] == ["cand", "paper", "live"]  # the later groups are on top
    tip = "A &amp; &quot;B&quot;: equities, fx, paper trade, Sharpe +1.25"
    assert f'<a href="strategies/paper.html" aria-label="{tip}"><title>{tip}</title>' in svg
    assert 'live.html" aria-label="Live: equities, rejected">' in svg  # no Sharpe ratio
    assert ('cand.html" tabindex="-1" aria-hidden="true">'
            "<title>Cand: real estate, candidate, Sharpe -0.50</title>") in svg  # fmt: skip
    assert "<title>None: equities, no verdict</title>" in svg
    assert svg.count('tabindex="-1"') == len(rows) - 2
    assert 'role="group"' in svg and 'role="img"' not in svg  # its links are in reach


def test_the_large_map_fills_its_box_at_one_scale(placed):
    rows, returns = _many()  # a grid of 6 by 5
    svg = str(_chart(rows, returns).svg)
    dots = re.findall(r'</title><circle class="[^"]+" cx="([\d.]+)" cy="([\d.]+)"', svg)
    xs, ys = (sorted({float(d[k]) for d in dots}) for k in (0, 1))
    assert ys == [24.0, 132.0, 240.0, 348.0, 456.0]  # the height sets the scale
    assert xs == [110.0, 218.0, 326.0, 434.0, 542.0, 650.0]  # the same step, in the middle


def test_the_drawing_is_the_one_on_record(placed):
    """The whole SVG. When a change is meant, look at the new drawing and save it here."""
    rows, returns = _many()
    # Six markets, so the small maps have two rows.
    for row, ticker in zip(rows[4:], ("TLT", "BTC", "GLD", "ES"), strict=False):
        row.unit.tickers = (ticker,)
    assert str(_chart(rows, returns).svg) == DRAWING.read_text(encoding="utf-8")


def test_a_wide_map_is_as_wide_as_the_figure_and_only_as_high_as_it_needs(placed, monkeypatch):
    rows, returns = _many()
    monkeypatch.setattr(embedding, "project", lambda d: np.array(
        [[i % 15, i // 15] for i in range(len(d))], dtype=float))  # fmt: skip
    svg = str(_chart(rows, returns).svg)
    dots = re.findall(r'</title><circle class="[^"]+" cx="([\d.]+)" cy="([\d.]+)"', svg)
    xs, ys = (sorted({float(d[k]) for d in dots}) for k in (0, 1))
    assert (xs[0], xs[-1]) == (24.0, 736.0) and ys == [24.0, 74.9]  # 712 / 14 apart


def test_a_map_fits_its_box_whatever_the_scale_of_the_places(placed, monkeypatch):
    rows, returns = _many()
    want, project = _chart(rows, returns).svg, embedding.project
    monkeypatch.setattr(embedding, "project", lambda d: project(d) / 1000 + [5, -3])
    assert _chart(rows, returns).svg == want


def test_each_market_has_a_small_map_with_its_own_strategies(placed):
    rows, returns = _many()
    svg = str(_chart(rows, returns).svg)
    assert re.findall(r'class="small">([^<]+)<', svg) == [
        "Equities: 29", "FX: 1", "Real estate: 1"]  # fmt: skip
    assert svg.count('<path id="sm-all"') == 1 and svg.count('href="#sm-all"') == 3
    here = re.findall(r'class="sm-here" d="([^"]+)"', svg)
    assert [d.count("M") for d in here] == [29, 1, 1]
    assert here[1] == "M110.0 24.0h.01"  # the strategy that trades two markets, at its place


def test_the_numbers_beside_the_map(placed):
    rows, returns = _many()
    found = _chart(rows, returns)
    pairs = np.corrcoef(returns)[np.triu_indices(30, 1)]
    assert (found.drawn, found.left_out) == (30, 0)
    assert found.alike == pytest.approx(1 / 435)  # the one pair that moves as one
    assert found.median == pytest.approx(np.median(pairs))
    distance = embedding.distances(np.corrcoef(returns))
    assert found.kept == embedding.kept(distance, embedding.project(distance), 10)


def test_a_strategy_with_no_known_correlation_is_left_out(placed):
    rows, returns = _many(31)
    returns[30, 51:] = np.nan  # 51 weeks: one too few
    found = _chart(rows, returns)
    assert (found.drawn, found.left_out) == (30, 1)
    assert "s30.html" not in found.svg and "s29.html" in found.svg


def test_too_few_strategies_have_no_map(placed):
    rows, returns = _many()
    assert _chart(rows, returns) is not None
    assert _chart(rows[1:], returns[1:]) is None
    returns[29, 51:] = np.nan  # enough strategies, but one has no known correlation
    assert _chart(rows, returns) is None
    assert strategy_map.chart([], TICKERS, [], np.empty((0, 0))) is None


def _page(tmp_path, mapped):
    """The home page's HTML, built with this map."""
    trade = home.PaperTrade(None, None, None, None, False)

    def section(render):
        render("index.html", "index.html", home=True, trade=trade, parts={}, lead=4,
               described=home.DESCRIBED, shown=si.shown, papers={}, climbed=None, mapped=mapped,
               newest={"strategies": [], "portfolios": []})  # fmt: skip

    site_build.build(tmp_path / "dist", templates=TEMPLATES, sections=(section,))
    return html.unescape((tmp_path / "dist" / "index.html").read_text())


def test_the_home_page_shows_the_map_and_its_limits(tmp_path, placed):
    found = replace(_chart(*_many()), alike=0.0123, median=0.043, kept=0.43, left_out=1)
    page = _page(tmp_path, found)
    assert page.index("Which strategies earn alike") < page.index("New strategies")
    assert "one of 30 strategies" in page and 'href="strategies/s09.html"' in page
    assert "A loose cloud holds strategies that have little to do with any other." in page
    assert "1.2% of the pairs have a correlation of 0.7 or more" in page
    assert "median pair's is +0.04." in page
    assert "43% are among its 10 nearest dots" in page and "less than 52 weeks" in page
    assert "1 strategy has no correlation to measure, and isn't here." in page
    several = _page(tmp_path, replace(found, left_out=2))
    assert "2 strategies have no correlation to measure, and aren't here." in several


def test_the_home_page_with_no_map_leaves_the_part_out(tmp_path, placed):
    assert "to measure" not in _page(tmp_path, _chart(*_many()))  # none is left out
    assert "Which strategies earn alike" not in _page(tmp_path, None)
