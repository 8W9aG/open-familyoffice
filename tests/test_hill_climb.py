"""The home page's hill climb of the best net Sharpe ratio so far (#4978)."""

# Reads data: site, tests/fixtures/hill_climb.svg

import re
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

from labinacan.site import build as site_build

from open_familyoffice.charts import hill_climb
from open_familyoffice.site import home
from open_familyoffice.site import unit_index as si
from tests.test_unit_index import TEMPLATES, _row

DRAWING = Path(__file__).parent / "fixtures" / "hill_climb.svg"


def _at(id_, verdict, sharpe, day, dsr=None, sizes=None):
    """A row added at midnight UTC on this day of December 2026."""
    row = replace(_row(id_, verdict, sharpe, f"2026-12-{day:02d}T00:00:00+00:00"), dsr=dsr)
    row.unit.pool = SimpleNamespace(sizes=sizes, risks=None, risk_days=None, gates=None)
    row.unit.holdings = []
    return row


def _rows():
    """Every group of dots, a new best of each counted verdict, and a dot past each end."""
    return {
        "strategies": [
            _at("first", "candidate", 0.5, 1, dsr=0.97),
            _at("lower", "candidate", 0.25, 6),
            _at("lucky", "rejected", 3.5, 8),
            _at("paper", "paper trade", 1.5, 11, dsr=0.99),
            _at("quiet", "paper trade", 1.0, 16),
            _at("crash", "rejected", -40.0, 16),
            _at("passive", "reference", -1.0, 21),
        ],
        "portfolios": [
            _at("mix", "candidate", 0.0, 3),
            _at("peek", "paper trade", 1.9, 9, sizes={"a": 1.0}),
        ],
    }


def test_the_group_is_the_verdict_unless_the_sizes_use_hindsight():
    groups = [hill_climb.group(_at("a", v, 1.0, 1)) for v in
              ("candidate", "paper trade", "rejected", "reference", None)]  # fmt: skip
    assert groups == ["candidate", "paper trade", "other", "other", "other"]
    assert hill_climb.group(_at("a", "paper trade", 1.0, 1, sizes={"s": 1.0})) == "sized"


def test_a_new_best_beats_the_last_one_and_a_tie_does_not():
    rows = [_at("c", "candidate", 0.7, 4), _at("a", "candidate", -0.5, 1),
            _at("tie", "paper trade", 0.7, 5), _at("b", "candidate", -0.2, 2),
            _at("low", "candidate", -0.3, 3)]  # fmt: skip
    assert [r.unit.id for r in hill_climb.bests(rows)] == ["a", "b", "c"]


def test_of_units_added_together_only_the_highest_is_a_new_best():
    rows = [_at("a", "candidate", 0.1, 1), _at("z", "candidate", 0.4, 1),
            _at("y", "candidate", 0.4, 1)]  # fmt: skip
    assert [r.unit.id for r in hill_climb.bests(rows)] == ["y"]  # ties go by id


def test_a_rejected_unit_and_hindsight_sizes_never_set_a_new_best():
    rows = [_at("a", "rejected", 3.0, 1), _at("b", "reference", 3.0, 2),
            _at("c", "paper trade", 3.0, 3, sizes={"s": 1.0})]  # fmt: skip
    assert hill_climb.bests(rows) == []


def test_the_chart_counts_what_the_line_leaves_out():
    found = hill_climb.chart(_rows())
    assert {k: [r.unit.id for r in v] for k, v in found.bests.items()} == {
        "strategies": ["first", "paper"], "portfolios": ["mix"]}  # fmt: skip
    assert found.drawn == {"strategies": 7, "portfolios": 2}
    assert found.above == {"strategies": 1, "portfolios": 1}  # lucky, and peek
    assert found.outside == 2  # lucky and crash: a ratio at the floor itself is on the axis


def test_the_drawing_is_the_one_on_record():
    """The whole SVG. When a change is meant, look at the new drawing and save it here."""
    assert str(hill_climb.chart(_rows()).svg) == DRAWING.read_text(encoding="utf-8")


def test_each_new_best_links_to_its_page_and_has_an_escaped_tooltip():
    rows = _rows()
    rows["strategies"][0].unit.name = 'A & "B"'
    svg = str(hill_climb.chart(rows).svg)
    assert re.findall(r'<a href="([^"]+)"', svg) == [
        "strategies/first.html", "strategies/paper.html", "portfolios/mix.html"]  # fmt: skip
    tip = "A &amp; &quot;B&quot;: Sharpe +0.50, DSR 0.97, candidate, added 1 Dec 2026"
    assert f'aria-label="{tip}"><title>{tip}</title>' in svg
    assert "<title>Mix: Sharpe +0.00, candidate, added 3 Dec 2026</title>" in svg  # no DSR
    assert 'role="group"' in svg and 'role="img"' not in svg  # its links are in reach


def test_a_ratio_at_either_end_is_on_the_axis():
    ends = [_at("a", "candidate", 1.0, 1), _at("b", "rejected", -1.0, 2)]
    assert hill_climb.chart({"strategies": ends, "portfolios": []}).outside == 0
    past = [*ends, _at("c", "rejected", 1.01, 3)]
    assert hill_climb.chart({"strategies": past, "portfolios": []}).outside == 1


def test_a_row_with_no_date_or_no_sharpe_ratio_is_left_out():
    rows = _rows()
    rows["portfolios"] += [_row("undated", "candidate", 5.0), _at("empty", None, None, 30)]
    assert hill_climb.chart(rows) == hill_climb.chart(_rows())


def test_the_chart_needs_two_dates():
    assert hill_climb.chart({"strategies": [], "portfolios": []}) is None
    one = [_at("a", "candidate", 1.0, 1), _at("b", "candidate", 2.0, 1)]
    assert hill_climb.chart({"strategies": one, "portfolios": []}) is None
    assert hill_climb.chart({"strategies": one[:1], "portfolios": [_at("p", None, 1.0, 2)]})


def test_a_kind_with_no_new_best_has_dots_and_no_line():
    rows = {"strategies": [_at("a", "rejected", 0.5, 1), _at("b", "rejected", 0.6, 2)],
            "portfolios": []}  # fmt: skip
    found = hill_climb.chart(rows)
    assert found.bests == {"strategies": [], "portfolios": []}
    assert found.above == {"strategies": 0, "portfolios": 0}
    assert 'class="curve"' not in found.svg and "<a " not in found.svg
    assert "by the date each unit was added.</title>" in found.svg


def _page(tmp_path, rows):
    """The home page's HTML, built with the chart of these rows."""
    trade = home.PaperTrade(None, None, None, None, False)

    def section(render):
        render("index.html", "index.html", home=True, trade=trade, parts={}, lead=4,
               described=home.DESCRIBED, shown=si.shown, papers={},
               climbed=hill_climb.chart(rows), mapped=None,
               newest={"strategies": [], "portfolios": []})  # fmt: skip

    site_build.build(tmp_path / "dist", templates=TEMPLATES, sections=(section,))
    return (tmp_path / "dist" / "index.html").read_text()


def test_the_home_page_shows_the_chart_its_limits_and_each_new_best(tmp_path):
    page = _page(tmp_path, _rows())
    assert page.index("The climb so far") < page.index("New strategies")
    assert "7 strategies and 2 portfolios" in page
    assert "1 of the strategies is above the end of the line and doesn't count." in page
    assert "rises by luck alone" in page and "not for all of these" in page
    assert "2 units are past an end of the axis, and sit on its edge." in page
    assert page.count('href="strategies/paper.html"') == 2  # the dot's, and the list's
    assert "Sharpe +1.50, DSR 0.99" in page and "Sharpe +0.00, DSR —" in page


def test_the_home_page_with_no_chart_leaves_the_part_out(tmp_path):
    assert "The climb so far" not in _page(tmp_path, {"strategies": [], "portfolios": []})
