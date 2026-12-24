"""The bad-print rule, and the harness's skip of a bad print in a stored series (#2414)."""

from datetime import UTC, datetime, timedelta

from open_familyoffice.costs.costs import CHECKED, CostModel
from open_familyoffice.evaluation.harness import Settings, evaluate
from open_familyoffice.storage import bad_prints as prints
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

T0 = datetime(2017, 2, 28, 20, tzinfo=UTC)
AT = datetime(2017, 3, 10, tzinfo=UTC)
FREE = CostModel("free", lambda _p, _q, _m: 0.0, "https://example.org/", "2026-01-01", CHECKED)
A = Source("prices", "A")


def _lines(closes):
    """Hourly lines of one ticker, each seen an hour after its bar."""
    out = []
    for i, c in enumerate(closes):
        t = T0 + timedelta(hours=i)
        out.append({"time": t.isoformat(), "seen_at": (t + timedelta(hours=1)).isoformat(),
                    "values": {"Close": c, "High": c * 1.01, "Low": c * 0.99}})  # fmt: skip
    return out


def test_the_rule_flags_a_close_far_from_two_neighbours_that_agree():
    assert prints.flagged([15.86, 15.86, 50.18, 15.86, 16.12]) == [2]
    assert prints.flagged([10.0, 4.9, 10.9]) == [1]  # under half of both
    assert prints.flagged([10.0, 22.0, 11.0]) == []  # the limits are kept
    assert prints.flagged([11.0, 5.0, 10.0]) == []
    assert prints.flagged([10.0, 30.0, 11.01]) == []  # the neighbours disagree
    assert prints.flagged([50.0, 10.0, 10.0, 50.0]) == []  # two in a row stay
    assert prints.flagged([50.0, 10.0]) == prints.flagged([]) == []


def test_without_drops_every_line_of_a_bad_time_by_its_newest_close():
    lines = _lines([10.0, 10.0, 31.0, 10.5])
    revised = {**lines[1], "values": {"Close": 10.0}}  # a second line of hour 1
    late = {**lines[2], "seen_at": "2017-03-02T00:00:00+00:00"}  # hour 2 again, still bad
    kept, times = prints.without([lines[2], lines[3], lines[0], lines[1], revised, late])
    assert kept == [lines[3], lines[0], lines[1], revised]
    assert times == [T0 + timedelta(hours=2)]


def test_without_reads_the_newest_line_and_skips_a_close_that_isnt_positive():
    lines = _lines([10.0, 31.0, 10.5, 10.4])
    fixed = {**lines[1], "values": {"Close": 10.2}}  # a later line revises the bad print
    assert prints.without([*lines, fixed]) == ([*lines, fixed], [])
    gone = {**lines[1], "values": {"Close": 0.0}}  # a later line with no price
    assert prints.without([*lines, gone]) == ([*lines, gone], [])
    no_values = {"time": lines[1]["time"], "seen_at": lines[1]["seen_at"]}
    assert prints.without([*lines, no_values])[1] == []


def test_cleaned_cleans_only_the_price_series_and_names_the_ticker():
    other = Source("prices", "B")
    spiked, plain = _lines([10.0, 31.0, 10.5]), _lines([10.0, 31.0, 10.5])
    out, dropped = prints.cleaned({A: spiked, other: plain}, {"A": A})
    assert out == {A: [spiked[0], spiked[2]], other: plain}
    assert dropped == {"A": [T0 + timedelta(hours=1)]}
    assert prints.cleaned({A: plain}, {"A": A}) == (
        {A: [plain[0], plain[2]]},
        {"A": [T0 + timedelta(hours=1)]},
    )
    clean = _lines([10.0, 10.1])
    assert prints.cleaned({A: clean}, {"A": A}) == ({A: clean}, {})


def test_each_skipped_bar_is_a_warning_that_names_it():
    (check,) = prints.checks({"ETH-USD": [T0]})
    assert check.name == "bad print" and not check.passed
    assert check.reason == (f"{prints.WARNING}: ETH-USD bar 2017-02-28T20:00:00+00:00 skipped "
                            "as a bad print, over 2x or under 1/2 of both neighbours")  # fmt: skip
    assert prints.checks({}) == ()


def _evaluate(lines):
    data = Dataset("prices", "P", "D", "p", "https://example.org/", "free", ("hourly",),
                   "free", "derived")  # fmt: skip
    ticker = Ticker("A", "A", "crypto", "X", True, "USD", (A,))
    s = Strategy("s", "S", "D", "hourly", "prelive", ("A",), ())
    reg = Registry({"prices": data}, {"A": ticker}, {"s": s}, {})

    def calm(data, _now):  # holds only after a close under 200, so it reads the feed
        bars = data.ticker("A")
        return {"A": 1.0 if bars and bars[-1].values["Close"] < 200 else 0.0}

    return evaluate(reg, {A: lines}, s, calm, AT, Settings(FREE))


def test_a_planted_one_hour_spike_that_reverses_gives_the_clean_run():
    clean = [100.0 + (i % 5) for i in range(80)]
    spiked = [*clean[:40], 400.0, *clean[41:]]
    e, base = _evaluate(_lines(spiked)), _evaluate(_lines(clean))
    found = [c.reason for c in e.checks if c.name == "bad print"]
    assert found == [prints.checks({"A": [T0 + timedelta(hours=40)]})[0].reason]
    assert not [c for c in base.checks if c.name == "bad print"]
    assert max(r for _, r, _ in e.series) < 0.05  # no +300% hour
    # The run is the run of the series with the hour left out: the feed never sees 400 either.
    bar = T0 + timedelta(hours=40)
    alone = _evaluate([line for line in _lines(clean) if line["time"] != bar.isoformat()])
    lines = {t: r for t, r, _ in alone.series}
    assert bar not in {t for t, _, _ in e.series}
    assert {t: r for t, r, _ in e.series if t in lines} == lines


def test_a_move_that_stays_is_not_skipped():
    e = _evaluate(_lines([100.0] * 40 + [400.0] * 40))
    assert not [c for c in e.checks if c.name == "bad print"]
    assert max(r for _, r, _ in e.series) > 2.9
