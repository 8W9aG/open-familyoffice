"""The pure parts of the comps study (scripts/comps_model.py, #1976)."""

# Reads data: docs/analyses/financial-comps.jsonl

import importlib.util
import json
import math
import random
import sys
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
_SPEC = importlib.util.spec_from_file_location("comps_model", ROOT / "scripts" / "comps_model.py")
script = importlib.util.module_from_spec(_SPEC)
sys.modules["comps_model"] = script  # dataclasses read the module
_SPEC.loader.exec_module(script)

AT = datetime(2020, 12, 31, 23, 59, tzinfo=UTC)


def filing(end, known, value):
    return script.Filing(date.fromisoformat(end), datetime.fromisoformat(known + "T00:00:00+00:00"),
                         value)  # fmt: skip


def test_latest_takes_the_newest_period_in_its_newest_vintage_known_by_then():
    filings = [filing("2019-12-31", "2020-02-01", 10.0), filing("2019-12-31", "2020-06-01", 11.0),
               filing("2020-12-31", "2021-02-01", 12.0)]  # fmt: skip
    assert script.latest(filings, AT).value == 11.0  # the 2020 10-K is filed after AT
    assert script.latest(filings, datetime(2020, 3, 1, tzinfo=UTC)).value == 10.0
    assert script.latest(filings, datetime(2020, 1, 1, tzinfo=UTC)) is None


def test_latest_leaves_out_a_stale_period():
    filings = [filing("2018-12-31", "2019-02-01", 10.0)]
    assert script.latest(filings, AT) is None
    assert script.latest(filings, AT, stale=800).value == 10.0


def test_growth_needs_the_year_before():
    filings = [filing("2018-12-31", "2019-02-01", 80.0), filing("2019-12-31", "2020-02-01", 100.0)]
    assert script.growth(filings, AT) == pytest.approx(0.25)
    assert script.growth(filings[1:], AT) is None
    assert script.growth([], AT) is None
    zero = [filing("2018-12-31", "2019-02-01", 0.0), filings[1]]
    assert script.growth(zero, AT) is None


def test_split_factor_counts_only_later_splits():
    splits = [(datetime(2014, 6, 9, tzinfo=UTC), 7.0), (datetime(2020, 8, 31, tzinfo=UTC), 4.0)]
    assert script.split_factor(splits, datetime(2014, 1, 1, tzinfo=UTC)) == 28.0
    assert script.split_factor(splits, datetime(2020, 8, 31, tzinfo=UTC)) == 1.0
    assert script.split_factor(splits, datetime(2015, 1, 1, tzinfo=UTC)) == 4.0


def test_close_at_looks_back_a_week_at_most():
    closes = {date(2020, 12, 24): 10.0}
    assert script.close_at(closes, date(2020, 12, 31)) == 10.0
    assert script.close_at(closes, date(2021, 1, 1)) is None
    assert script.close_at(closes, date(2020, 12, 24), days=0) == 10.0


def test_is_member_reads_the_newest_bar_by_then():
    bars = [(datetime(2010, 1, 1, tzinfo=UTC), 1.0), (datetime(2020, 6, 1, tzinfo=UTC), 0.0)]
    assert script.is_member(bars, datetime(2015, 1, 1, tzinfo=UTC))
    assert not script.is_member(bars, AT)
    assert not script.is_member(bars, datetime(2009, 1, 1, tzinfo=UTC))


def test_standardised_clips_and_puts_a_missing_value_at_zero():
    rows = [[1.0, None], [2.0, 5.0], [3.0, 5.0]]
    z = script.standardised(rows)
    assert z[1][0] == 0.0 and z[0][0] == pytest.approx(-z[2][0])
    assert z[0][0] == pytest.approx(-math.sqrt(1.5))
    assert [r[1] for r in z] == [0.0, 0.0, 0.0]  # no spread
    far = script.standardised([[0.0]] * 99 + [[1.0]], clip=3.0)
    assert far[-1][0] == 3.0
    assert script.standardised([]) == []
    assert script.standardised([[1.0], [None], [3.0]]) == [[-1.0], [0.0], [1.0]]


def test_nearest_leaves_out_the_target_and_breaks_ties_by_row():
    z = [[0.0], [1.0], [-1.0], [5.0]]
    assert script.nearest(z, 0, range(4), k=2) == [1, 2]
    assert script.nearest(z, 3, range(4), k=1) == [1]
    assert script.nearest(z, 0, [0, 3], k=5) == [3]


def test_division_and_industry_fall_back_from_the_two_digit_group():
    assert script.division(2911) == 3 and script.division(7372) == 8
    assert script.division(9999) == 9 and script.division(105) == 0
    assert script.division(0) is None
    sics = [3571, 3674, 3571, 7372, 5812]
    assert script.industry(sics, 0, range(5)) == [2]  # the same two-digit group
    assert script.industry(sics, 1, range(5)) == [0, 2]  # manufacturing, 20 to 39
    assert script.industry(sics, 4, range(5)) == [0, 1, 2, 3]  # alone in its division


def test_r2_is_the_papers_eq_2():
    y = [1.0, 2.0, 3.0]
    assert script.r2(y, y) == 1.0
    assert script.r2(y, [2.0, 2.0, 2.0]) == 0.0
    assert script.r2(y, [3.0, 2.0, 1.0]) == -3.0


def test_estimates_are_the_mean_of_the_comps():
    assert script.estimates([1.0, 2.0, 6.0], lambda i: [j for j in range(3) if j != i]) == [
        4.0, 3.5, 1.5]  # fmt: skip


def test_share_count_skips_a_count_filed_in_millions():
    small, big = filing("2024-12-31", "2025-02-01", 721.9), filing("2025-01-31", "2025-02-01", 7e8)
    assert script.share_count({"shares_diluted": small, "shares_outstanding": big}) is big
    assert script.share_count({"shares_diluted": big, "shares_outstanding": None}) is big
    assert script.share_count({"shares_diluted": small, "shares_outstanding": small}) is None
    assert script.share_count({"shares_diluted": None}) is None


def firm(sic=3571, member=1.0, fields=None, closes=None, splits=()):
    base = {f: [] for f in script.FIELDS}
    base.update(fields or {})
    return script.Firm("T", "1", sic, [(datetime(2010, 1, 1, tzinfo=UTC), member)],
                       closes if closes is not None else {date(2020, 12, 31): 10.0},
                       list(splits), base)  # fmt: skip


def full(revenue=50.0, equity=20.0, assets=100.0, shares=10.0):
    one = lambda v: [filing("2019-12-31", "2020-02-01", v)]  # noqa: E731
    return {"revenue": [filing("2018-12-31", "2019-02-01", revenue / 2), *one(revenue)],
            "assets": one(assets), "equity": one(equity), "shares_diluted": one(shares * 1e6),
            "net_income": one(5.0)}  # fmt: skip


def test_row_builds_the_ratios_and_the_log_multiples():
    got = script.row(firm(fields=full(), splits=[(datetime(2020, 8, 31, tzinfo=UTC), 2.0)]), AT)
    cap = 10e6 * 2 * 10.0  # the split after the filing doubles the count, on today's basis
    assert got.logs["ps"] == pytest.approx(math.log(cap / 50.0))
    assert got.logs["pb"] == pytest.approx(math.log(cap / 20.0))
    ratios = dict(zip(script.RATIOS, got.ratios, strict=True))
    assert ratios["revenue"] == 0.5 and ratios["net_income"] == 0.05
    assert ratios["long_term_debt"] is None and ratios["revenue_growth"] == pytest.approx(1.0)


@pytest.mark.parametrize(
    "kwargs",
    [{"member": 0.0}, {"sic": 6022}, {"closes": {}}, {"fields": {}}],
    ids=["not a member", "financial", "no close", "no filings"],
)
def test_row_leaves_out_a_firm(kwargs):
    kwargs.setdefault("fields", full())
    assert script.row(firm(**kwargs), AT) is None


def test_row_has_no_pb_without_positive_equity():
    got = script.row(firm(fields=full(equity=-5.0)), AT)
    assert "pb" not in got.logs and "ps" in got.logs
    assert script.row(firm(fields=full(assets=0.0)), AT) is None


def test_quarter_ends_are_calendar_quarter_ends():
    got = script.quarter_ends(date(2010, 3, 31), date(2011, 3, 31))
    assert got == [date(2010, 3, 31), date(2010, 6, 30), date(2010, 9, 30), date(2010, 12, 31),
                   date(2011, 3, 31)]  # fmt: skip


def rows_of(ys, sics):
    out = []
    for n, (y, sic) in enumerate(zip(ys, sics, strict=True)):
        f = script.Firm(str(n), str(n), sic, [], {}, [], {})
        out.append(script.Row(f, [y, None, None, None, None, None, None], {"ps": y}))
    return out


def test_quarter_scores_each_method():
    ys = [float(i) for i in range(12)]
    got = script.quarter(rows_of(ys, [3571] * 6 + [7372] * 6), "ps", random.Random(0))
    assert got["firms"] == 12
    # The ratio is the multiple itself, so the nearest comps fit well.
    assert got["financial"] > 0.8 > got["industry"]
    assert got["same_industry"] == pytest.approx(51 / 60)  # 9 of 60 comps cross the groups
    assert got["same_industry_random"] == pytest.approx(5 / 11)
    assert got["all"] < 0 and got["random"] < got["financial"]


def test_quarter_needs_enough_firms():
    assert script.quarter(rows_of([1.0] * 6, [3571] * 6), "ps", random.Random(0)) is None
    assert script.quarter(rows_of([1.0] * 7, [3571] * 7), "pb", random.Random(0)) is None


def test_missing_and_summary():
    rows = rows_of([1.0, 2.0], [1, 1])
    assert script.missing(rows)["revenue"] == 0.0
    assert script.missing(rows)["equity"] == 1.0
    base = {"multiple": "ps", "firms": 10, "industry": 0.0, "random": -0.2, "all": 0.0,
            "same_industry": 0.2, "same_industry_random": 0.1}  # fmt: skip
    fits = (("2010-03-31", 0.1), ("2010-06-30", -0.1), ("2010-09-30", 0.6))
    lines = [{**base, "at": a, "financial": f} for a, f in fits]
    got = script.summary([*lines, {**lines[0], "multiple": "pb"}], "ps")
    assert (got["quarters"], got["first"], got["last"]) == (3, "2010-03-31", "2010-09-30")
    assert got["financial"] == pytest.approx(0.2) and got["financial_median"] == 0.1
    assert got["financial_beats_industry"] == pytest.approx(2 / 3)


def test_the_recorded_results_favour_financial_comps():
    lines = [json.loads(x) for x in (ROOT / "docs/analyses/financial-comps.jsonl").open()]
    for line in (x for x in lines if x["kind"] == "summary"):
        assert line["financial"] > line["industry"]
        assert line["quarters"] == len(script.quarter_ends())
