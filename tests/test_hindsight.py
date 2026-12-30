"""The past-only figure by which a portfolio with fixed pool sizes ranks (#4439)."""

# Reads data: site, units

import re
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

from labinacan.site import build as site_build

from open_familyoffice import units
from open_familyoffice.pooling.pool_spec import PoolSpec
from open_familyoffice.site import hindsight, home
from open_familyoffice.site import unit_index as si

TEMPLATES = Path(__file__).parents[1] / "templates"
SIZES = PoolSpec(sizes={"a": 0.5, "b": 0.2})
RISKS = PoolSpec(risks={"a": 0.02, "b": 0.02}, warm_up=365)


def _unit(id_, pool=None, held=("a", "b")):
    return SimpleNamespace(id=id_, name=id_.title(), description="A pool.", status="prelive",
                           pool=pool, weighting="shared_pool", window=None,
                           holdings=[SimpleNamespace(strategy=s) for s in held])  # fmt: skip


def _row(id_, sharpe, pool=None, held=("a", "b"), verdict="paper trade"):
    return si.Row(_unit(id_, pool, held), verdict, "", None, None, None, sharpe, None, None,
                  None, None, None)  # fmt: skip


def _ids(rows):
    return [r.unit.id for r in si.best(rows)]


def test_only_a_pool_with_fixed_sizes_is_sized_with_hindsight():
    assert hindsight.sized(_unit("p", SIZES))
    assert not hindsight.sized(_unit("p", RISKS)) and not hindsight.sized(_unit("p"))
    assert not hindsight.sized(SimpleNamespace(id="a-strategy"))


def test_the_revision_has_the_same_strategies_and_gates_and_no_fixed_size():
    mine = _row("mine", 1.6, SIZES)
    past = _row("past", 1.4, RISKS, held=("b", "a"))  # the order of the strategies is free
    others = [
        _row("fewer", 1.1, RISKS, held=("a",)),
        _row("gated", 1.1, PoolSpec(risks=RISKS.risks, gates={"a": "calm"})),
        _row("mixed", 1.1, PoolSpec(sizes={"a": 0.5}, risks={"b": 0.02})),
        _row("bare", 1.1, PoolSpec()),
        _row("equal", 1.1),
        _row("no-record", None, RISKS),
    ]
    assert hindsight.past_only([mine, *others])["mine"] is None
    found = hindsight.past_only([mine, *others, past])
    assert found["mine"] is past
    assert set(found) == {"mine", "mixed"}  # a pool with one fixed size uses hindsight too


def test_a_pool_with_another_measure_of_risk_is_no_revision():
    longer = PoolSpec(risks=RISKS.risks, warm_up=365, risk_days=30)
    mine, past, other = _row("mine", 1.6, SIZES), _row("past", 1.4, RISKS), _row("m", 1.2, longer)
    assert hindsight.past_only([mine, other])["mine"] is None
    assert hindsight.past_only([mine, other, past])["mine"] is past  # not the lowest figure


def test_with_two_revisions_the_lowest_figure_counts():
    rows = [_row("mine", 1.6, SIZES), _row("p2", 1.4, RISKS), _row("p1", 1.2, RISKS),
            _row("p0", 1.2, RISKS)]  # fmt: skip
    assert hindsight.past_only(rows)["mine"].unit.id == "p0"


def test_a_portfolio_with_fixed_sizes_ranks_by_its_revision():
    mine, past = _row("z-mine", 1.6, SIZES), _row("a-past", 1.4, RISKS)
    between, below = _row("between", 1.5), _row("below", 1.3)
    # on the tie with its revision, the portfolio with fixed sizes is first, whatever the ids
    assert _ids([below, past, mine, between]) == ["between", "z-mine", "a-past", "below"]
    assert mine.sharpe == 1.6  # its own figure stays


def test_a_portfolio_with_no_revision_ranks_last_in_its_tier():
    rows = [_row("mine", 1.6, SIZES), _row("low", -0.2), _row("c", 0.9, verdict="candidate")]
    assert _ids(rows) == ["low", "mine", "c"]


def test_the_lead_counts_the_revision_from_the_time_that_it_exists(monkeypatch):
    sharpes = {"mine": 1.6, "past": 1.4, "rival": 1.0}
    monkeypatch.setattr(
        si, "standing", lambda u, record, kept: si.Standing(u, "paper trade", sharpes[u.id])
    )
    all_units = [_unit("mine", SIZES), _unit("past", RISKS), _unit("rival", held=("c",))]
    added = {"mine": "2026-12-01T00:00:00+00:00", "rival": "2026-12-02T00:00:00+00:00",
             "past": "2026-12-03T00:00:00+00:00"}  # fmt: skip
    assert home.led_since(all_units, added, {}, {}, "mine") == "2026-12-03T00:00:00+00:00"
    assert home.led_since(all_units, added, {}, {}, "rival") is None


def test_the_live_portfolio_s_revision_is_the_one_with_past_risk():
    registry = units.load()
    rows = [SimpleNamespace(unit=p, sharpe=1.0) for p in registry.portfolios.values()]
    found = hindsight.past_only(rows)
    assert found["eight-sources-equal-risk"].unit.id == "eight-sources-past-risk"


def test_a_unit_with_no_pool_field_is_no_revision():
    mine = _row("mine", 1.6, SIZES)
    bare = SimpleNamespace(unit=SimpleNamespace(id="bare"), sharpe=1.0)
    assert hindsight.past_only([mine, bare]) == {"mine": None}


def test_the_home_page_s_context_has_the_revisions(monkeypatch, tmp_path):
    nothing = home.PaperTrade(None, None, None, None, False)
    monkeypatch.setattr(home, "judge", lambda *args: nothing)
    rows = {"strategies": [], "portfolios": [_row("mine", 1.6, SIZES), _row("past", 1.4, RISKS)]}
    now = datetime(2026, 12, 27, tzinfo=UTC)
    found = home.page(SimpleNamespace(), rows, tmp_path, None, tmp_path, now, lambda *args: {})
    assert found["past_only"]["mine"].unit.id == "past"


def test_each_index_page_s_context_has_the_revisions():
    rows = [_row("mine", 1.6, SIZES), _row("past", 1.4, RISKS)]
    pages = si.pages([r.unit for r in rows], {r.unit.id: {"row": r} for r in rows})
    assert [p["past_only"] for p in pages.values()] == [{"mine": rows[1]}] * 3


def _text(page):
    return " ".join(re.sub(r"<[^>]+>", " ", page).split())


def test_the_index_and_the_home_page_label_the_figure(tmp_path):
    rows = [_row("mine", 1.6, SIZES), _row("past", 1.4, RISKS),
            _row("alone", 1.5, PoolSpec(sizes={"c": 1.0}), held=("c",))]  # fmt: skip
    pages = si.pages([r.unit for r in rows], {r.unit.id: {"row": r} for r in rows})
    trade = home.PaperTrade(rows[0], None, rows[0], None, False)
    parts = {"mine": {"tiles": [], "backtest": None, "paper": None}}

    def section(render):
        render("portfolios/top.html", "_portfolios.html", kind="portfolios", title="Portfolios",
               units=[r.unit for r in rows], **pages["top.html"])  # fmt: skip
        render("index.html", "index.html", home=True, trade=trade, parts=parts, lead=4,
               described=home.DESCRIBED, shown=si.shown, papers={},
               past_only=hindsight.past_only(rows), climbed=None, mapped=None,
               newest={"strategies": [], "portfolios": []})  # fmt: skip

    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(section,))
    index, front = (out / "portfolios/top.html").read_text(), (out / "index.html").read_text()
    label = "Sizes use hindsight. Ranks at +1.40 , with past-only sizes."
    assert label in _text(index) and label in _text(front) and "+1.60" in index
    assert 'href="../portfolios/past.html"' in index and 'href="portfolios/past.html"' in front
    assert "No run with past-only sizes, so it ranks last with its verdict." in _text(index)
    assert index.count("Sizes use hindsight.") == 2  # past itself has no label
