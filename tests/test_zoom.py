"""The equity chart's data and groups for hover, zoom and pan (#2758)."""

# Reads data: open_familyoffice/charts, site

import json
import math
import re
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

from labinacan.figures.svg import Figure, Panel

from open_familyoffice.charts import zoom
from open_familyoffice.site.tearsheet import Part, equity, part
from open_familyoffice.site.tearsheet_members import MEMBER_CSS
from tests.test_tearsheet import _build, _record, _series
from tests.test_units import root  # noqa: F401  (root is a fixture)


def _panel(points):
    fig = Figure(["T"], ["S"], "alt")
    return Panel(fig, (60, 80, 660, 220), (0, points - 1), (-0.5, 0.5))


def _times(count, step=timedelta(days=1)):
    t0 = datetime(2020, 1, 1, tzinfo=UTC)
    return [(t0 + step * i).isoformat() for i in range(count)]


def test_picks_keeps_every_point_up_to_the_cap():
    assert zoom.picks(zoom.CAP) == list(range(zoom.CAP))


def test_picks_spreads_the_cap_over_more_points_with_first_and_last_in():
    kept = zoom.picks(100_001)
    assert len(kept) == zoom.CAP and kept[0] == 0 and kept[-1] == 100_000
    assert kept == sorted(set(kept))
    gaps = {b - a for a, b in zip(kept, kept[1:], strict=False)}
    assert gaps <= {50, 51}


def test_labels_show_the_time_only_for_intraday_periods():
    assert zoom.labels(_times(2)) == ["2020-01-01", "2020-01-02"]
    hourly = zoom.labels(_times(25, timedelta(hours=1)))
    assert hourly[0] == "2020-01-01 00:00" and hourly[-1] == "2020-01-02 00:00"


def test_data_has_each_point_s_date_and_both_lines():
    ours, theirs = [1.0, 1.1, 0.99, 1.2], [1.0, 1.0, 1.01, 1.02]
    d = zoom.data(_panel(4), _times(3), ours, theirs, {})
    assert d["box"] == [60, 80, 660, 220] and d["x"] == [0, 3] and d["y"] == [-0.5, 0.5]
    assert d["i"] == [0, 1, 2, 3]
    assert d["t"] == [zoom.START, "2020-01-01", "2020-01-02", "2020-01-03"]
    assert d["u"] == [round(math.log10(w), zoom.PLACES) for w in ours]
    assert d["b"] == [round(math.log10(w), zoom.PLACES) for w in theirs]


def test_data_with_no_times_labels_each_point_by_its_index():
    d = zoom.data(_panel(3), [], [1.0, 1.0, 1.0], [1.0, 1.0, 1.0], {})
    assert d["t"] == ["0", "1", "2"]


def test_lo_and_hi_span_every_line_from_the_kept_point_before_to_the_one_after():
    ours, theirs = [1.0, 2.0, 1.0, 1.0], [1.0, 1.0, 0.5, 1.0]
    member = {"m": [1.0, 1.0, 1.0, 4.0]}
    d = zoom.data(_panel(4), _times(3), ours, theirs, member)
    half, two, four = (round(math.log10(v), zoom.PLACES) for v in (0.5, 2.0, 4.0))
    assert d["lo"] == [0.0, half, half, half]
    assert d["hi"] == [two, two, four, four]


def test_lo_and_hi_cover_the_points_between_kept_points():
    count = zoom.CAP * 3
    ours = [1.0] * count
    ours[1] = 10.0  # between the first two kept points
    ours[2] = 0.1
    d = zoom.data(_panel(count), [], ours, [1.0] * count, {})
    assert d["i"][1] > 2
    assert d["hi"][0] == 1.0 and d["lo"][0] == -1.0 and d["hi"][1] == 1.0
    assert d["hi"][2] == 0.0  # past the kept point after the spike


def test_a_growth_of_zero_has_a_floor():
    d = zoom.data(_panel(3), [], [1.0, 0.0, 0.0], [1.0, 1.0, 1.0], {})
    assert d["u"][1] == -12.0


def test_groups_wrap_marks_in_a_class():
    fig = Figure(["T"], ["S"], "alt")
    with zoom.group(fig, zoom.PLOT):
        fig.dot(1, 2, 3, "fc1")
    assert fig.marks[-3] == '<g class="eq-plot">' and fig.marks[-1] == "</g>"


def test_the_chart_puts_its_lines_in_the_plot_group_and_its_axis_in_the_time_group():
    times = _times(800, timedelta(days=1))
    svg, data = equity("T", [0.001] * 800, [0.0] * 800, None, times, [(10, 20)])
    plot = svg.split('<g class="eq-plot">')[1].split("</g>")[0]
    assert plot.count('class="line ') == 2 and "<circle" in plot
    time = svg.split('<g class="eq-time">')[1].split("</g>")[0]
    assert ">2021<" in time and 'class="line' not in time
    ygrid = svg.split('<g class="eq-ygrid">')[1].split("</g>")[0]
    assert ygrid.count("<text") == 2
    assert zoom.CSS in svg
    assert data["i"] == list(range(801)) and data["t"][1] == "2020-01-01"


def test_a_part_has_its_chart_s_data():
    times = _times(4)
    p = part("T", [(t, 0.01, 0.0) for t in times])
    assert p.zoom is not None and p.zoom["t"][1:] == zoom.labels(times)
    assert Part.script == zoom.SERVED


def test_the_page_carries_the_data_and_the_script(root, tmp_path):  # noqa: F811
    from open_familyoffice.store.store import Store

    store = Store(tmp_path / "store")
    store.evaluate(_record(_series([0.01, -0.02, 0.03, 0.01])))
    page = _build(root, tmp_path / "store", tmp_path)
    found = re.search(r"data-equity='([^']*)'", page)
    assert found is not None
    data = json.loads(found.group(1).replace("&#34;", '"').replace("&#39;", "'"))
    assert data["t"][0] == zoom.START and len(data["u"]) == 5
    assert f'<script src="../{zoom.SERVED}" defer></script>' in page


def test_the_section_copies_the_script_to_the_site_and_makes_its_folders(tmp_path):
    site = tmp_path / "not" / "yet"
    zoom.section(SimpleNamespace(output_dir=site))
    assert (site / zoom.SERVED).read_text() == zoom.SCRIPT.read_text()


def test_a_portfolio_s_chart_keeps_the_zoom_css_beside_its_members_css():
    svg, _ = equity("T", [0.01, 0.0, 0.02], [0.0] * 3, {"m": [0.0, 0.01, 0.0]})
    assert zoom.CSS in svg and MEMBER_CSS in svg


def test_the_script_names_the_chart_s_groups():
    script = zoom.SCRIPT.read_text()
    for cls in (zoom.PLOT, zoom.TIME, zoom.YGRID):
        assert f'"g.{cls}"' in script
    assert "data-equity" in script
