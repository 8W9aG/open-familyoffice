"""The bound on the size of a chart's lines and trade bands (#5002)."""

# Reads data: open_familyoffice/charts, site

import math
import random
import re
from datetime import UTC, datetime, timedelta

import pytest
from labinacan.figures.svg import Figure, Panel

from open_familyoffice.charts import thin
from open_familyoffice.charts import trades as trade_marks
from open_familyoffice.site.tearsheet import equity, underwater_chart

LEFT, TOP, WIDTH, HEIGHT = 60, 80, 10, 100
LINE_BYTES = 9_000  # the most a line takes at one column a pixel of the 660
NUMBER = re.compile(r"-?(?:\d+\.?\d*|\.\d+)")


def _panel(points, width=WIDTH):
    return Panel(Figure(["T"], ["S"], "alt"), (LEFT, TOP, width, HEIGHT), (0, points - 1), (0, 1))


def _points(mark):
    """The points that a path's M, L, l, h and v steps visit."""
    x = y = 0.0
    found = []
    for step, text in re.findall(r"([MLlhv])([^MLlhv\"]*)", mark.split(' d="')[1]):
        values = [float(v) for v in NUMBER.findall(text)]
        if step in "ML":
            x, y = values
        elif step == "l":
            x, y = x + values[0], y + values[1]
        elif step == "h":
            x += values[0]
        else:
            y += values[0]
        found.append((round(x, 3), round(y, 3)))
    return found


def _drawn(ys, per_pixel=1):
    panel = _panel(len(ys))
    thin.curve(panel, ys, "line", per_pixel)
    return panel.figure.marks[-1]


def _walk(count, seed=0):
    rng = random.Random(seed)
    return [rng.gauss(0.0, 0.002) for _ in range(count)]


def test_a_line_with_no_more_points_than_columns_is_drawn_as_before():
    ys = [i % 2 for i in range(WIDTH)]
    plain = _panel(WIDTH)
    plain.curve(range(WIDTH), ys, "line")
    assert _drawn(ys) == plain.figure.marks[-1]


def test_a_longer_line_has_each_column_s_low_and_high_in_the_order_they_came():
    # Eleven points in ten columns: the last column has the last two.
    assert _drawn([0.5, *[0.5] * 8, 0.25, 0.75]) == (
        '<path class="line" d="M60.5 130.0' + "h1" * 8 + 'l1 25v-50L70 105.0"/>'
    )


def test_every_column_of_a_long_line_reaches_its_low_and_high():
    rng = random.Random(3)
    ys = [rng.random() for _ in range(997)]
    for per_pixel in (1, 2, 4):
        columns = WIDTH * per_pixel
        points = _points(_drawn(ys, per_pixel))
        assert points[0] == (LEFT + round(0.5 / per_pixel, 3), round(TOP + 100 * (1 - ys[0]), 1))
        assert points[-1] == (LEFT + WIDTH, round(TOP + 100 * (1 - ys[-1]), 1))
        for c in range(columns):
            held = [y for i, y in enumerate(ys) if thin.column(i, 996, columns) == c]
            at = round(LEFT + (c + 0.5) / per_pixel, 3)
            seen = [y for x, y in points[:-1] if x == at]
            assert max(seen) == pytest.approx(TOP + 100 * (1 - min(held)), abs=0.051)
            assert min(seen) == pytest.approx(TOP + 100 * (1 - max(held)), abs=0.051)


def test_a_line_s_steps_are_written_short():
    mark = _drawn([0.5, 0.5, 0.503, 0.503, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5])
    assert mark == '<path class="line" d="M60.5 130.0h1l1-.3h1l1 .3' + "h1" * 5 + 'L70 130.0"/>'


def test_a_column_under_a_pixel_wide_has_a_short_step():
    assert _drawn([0.5] * 40 + [0.75], 4).startswith(
        '<path class="line" d="M60.125 130.0' + "h.25" * 39 + "v-25L"
    )


def test_a_chart_has_finer_columns_when_it_has_fewer_lines():
    assert [thin.density(n) for n in (2, 4, 5, 8, 9, 17)] == [4, 4, 2, 2, 1, 1]


@pytest.mark.parametrize(("members", "step"), [(2, ".25"), (3, ".5"), (6, ".5"), (7, "1")])
def test_every_line_of_a_growth_chart_has_the_density_of_the_chart_s_lines(members, step):
    flat = [0.0] * 6_000
    svg, _ = equity("T", flat, flat, {f"m{k}": flat for k in range(members)})
    lines = re.findall(r'<path class="line [^>]*>', svg)
    assert len(lines) == members + 2
    assert all(set(re.findall(r"h([\d.]+)", line)) == {step} for line in lines)


def test_a_drawdown_of_one_period_never_disappears():
    returns = [0.0] * 75_000
    returns[40_000], returns[40_001] = -0.5, 1.0  # halves, and is back a period later
    for svg in (equity("T", returns, [0.0] * 75_000)[0], underwater_chart(returns)):
        line = re.search(r'<path class="line (?:sc1|sc2)"[^>]*>', svg).group(0)
        depths = {y for _, y in _points(line)}
        assert len(depths) == 2 and max(depths) - min(depths) > 80


@pytest.mark.parametrize("members", [0, 2, 6, 15])
def test_the_growth_chart_s_size_has_a_bound_whatever_the_number_of_periods(members):
    for periods in (3_000, 30_000):
        t0 = datetime(2010, 1, 1, tzinfo=UTC)
        times = [(t0 + timedelta(hours=i)).isoformat() for i in range(periods)]
        lines = {f"m{k}": _walk(periods, k) for k in range(members)}
        svg, _ = equity("T", _walk(periods, 98), _walk(periods, 99), lines, times)
        budget = max(thin.FULL, members + 2) * LINE_BYTES
        assert len(svg) < budget + 5_000  # the axes, the legend and the style


def test_the_drawdown_chart_s_size_has_a_bound():
    assert len(underwater_chart(_walk(60_000))) < thin.FINEST * LINE_BYTES + 5_000


def test_trades_join_only_when_there_are_more_than_columns():
    two = [(0, 0, True), (1, 1, True)]
    assert thin.bands(two, 10, 2) == two
    assert thin.bands([*two, (2, 2, False), (4, 7, True), (9, 9, False)], 10, 2) == [
        (0, 5, True), (2, 2, False), (9, 9, False)]  # fmt: skip


def test_joined_trades_shade_the_time_in_a_position_and_not_the_time_between():
    trades = [(i, i + 1, i % 20 == 0) for i in range(0, 10_000, 10)]
    joined = thin.bands(trades, 10_000, 50)
    assert len(joined) == 100
    for gained in (True, False):
        held = sum(last - first + 1 for first, last, g in joined if g is gained)
        assert held == 1_000


def test_many_trades_draw_at_most_two_bands_a_pixel():
    periods = 20_000
    ours = [1.0]
    for r in _walk(periods):
        ours.append(ours[-1] * (1 + r))
    panel = Panel(Figure(["T"], ["S"], "alt"), (60, 80, 660, 220), (0, periods), (-1, 1))
    trade_marks.draw(panel, [(i, i) for i in range(0, periods, 2)], ours)
    marks = [m for m in panel.figure.marks if m.startswith("<path")]
    assert 660 < len(marks) <= 2 * 660
    assert {re.search(r'class="(\w+)"', m).group(1) for m in marks} == {"fc2", "fc3"}


def test_the_trades_of_one_pixel_share_its_band():
    panel = Panel(Figure(["T"], ["S"], "alt"), (60, 80, 660, 220), (0, 1320), (-1, 1))
    trade_marks.draw(panel, [(i, i) for i in range(1320)], [1.0] * 1321)
    marks = [m for m in panel.figure.marks if m.startswith("<path")]
    starts = [float(re.search(r'd="M([\d.]+)', m).group(1)) for m in marks]
    assert starts == [60 + k for k in range(660)]


def test_the_marks_keep_the_unit_s_own_scale():
    """The lines of a long chart end where the plain curve ends."""
    returns = _walk(5_000)
    svg, data = equity("T", returns, [0.0] * 5_000)
    line = re.search(r'<path class="line sc1"[^>]*>', svg).group(0)
    left, top, width, height = data["box"]
    low, high = data["y"]
    end = math.log10(math.prod(1 + r for r in returns))
    x, y = _points(line)[-1]
    assert x == left + width
    assert y == pytest.approx(top + height - (end - low) / (high - low) * height, abs=0.06)
