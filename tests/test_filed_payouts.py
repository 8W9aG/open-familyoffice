"""The distributions that Yahoo doesn't list, added to a fund's bars (#4813)."""

from datetime import UTC, datetime

from open_familyoffice.store import filed_payouts
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

FUND = Source("yahoo-finance", "SHRIX")


def _line(day, **values):
    return {"time": f"{day}T05:00:00+00:00", "values": {"Close": 10.0, **values}, "seen_at": "x"}


def test_a_day_with_a_filed_payment_gets_it_and_the_others_stay():
    lines = [_line("2016-11-30"), _line("2016-12-01"), _line("2016-12-02")]
    before, paid, after = filed_payouts.added(FUND, lines)
    assert before is lines[0] and after is lines[2]
    assert paid == _line("2016-12-01", Dividends=0.569)
    assert lines[1]["values"] == {"Close": 10.0}  # the store's own line is not changed


def test_a_payment_that_yahoo_lists_is_kept():
    lines = [_line("2016-12-01", Dividends=0.5), _line("2018-12-07", Dividends=0.0)]
    assert [x["values"]["Dividends"] for x in filed_payouts.added(FUND, lines)] == [0.5, 0.26]


def test_another_series_is_left_as_it_is():
    lines = [_line("2016-12-01")]
    assert filed_payouts.added(Source("yahoo-finance", "CBYYX"), lines) is lines
    assert filed_payouts.added(Source("alpha-vantage-prices", "SHRIX"), lines) is lines


def test_the_store_reads_a_daily_series_with_the_payments_and_keeps_its_file(tmp_path):
    store = Store(tmp_path)
    bar = Bar(datetime(2016, 12, 1, 5, tzinfo=UTC).isoformat(), {"Close": 10.0})
    store.record(FUND, [bar], datetime(2026, 12, 29, tzinfo=UTC))
    assert store.records(FUND)[0]["values"] == {"Close": 10.0, "Dividends": 0.569}
    assert store.raw_records(FUND)[0]["values"] == {"Close": 10.0}


def test_the_payments_of_each_fiscal_year_sum_to_the_filed_total():
    paid = filed_payouts.PAYOUTS["SHRIX"]
    years = {}
    for day, dollars in paid.items():
        year, month = int(day[:4]), int(day[5:7])
        years[year + (month > 10)] = years.get(year + (month > 10), 0.0) + dollars
    assert {y: round(v, 2) for y, v in years.items() if y < 2017} == {
        2013: 0.14, 2014: 0.61, 2015: 0.88, 2016: 0.55}  # fmt: skip


def test_rcs_and_pcm_payments_match_the_filed_totals():
    rcs = filed_payouts.PAYOUTS["RCS"]
    fy95 = sum(v for d, v in rcs.items() if d < "1995-02-01")
    fy96 = sum(v for d, v in rcs.items() if "1995-02-01" <= d < "1996-02-01")
    assert round(fy95 + 6 * 0.074, 4) == 0.7460
    assert round(fy96 + 5 * 0.074, 4) == 0.8880
    assert rcs["2022-12-09"] == 0.051
    assert filed_payouts.PAYOUTS["PCM"] == {"2022-12-09": 0.08}
