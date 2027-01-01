"""The value of a right in a fund's prices before its ex-rights day (#5012)."""

from datetime import UTC, datetime

import pytest

from open_familyoffice.data.markets import actions
from open_familyoffice.grammar import fund_reads
from open_familyoffice.storage import false_bars
from open_familyoffice.store import filed_payouts, rights_values
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

FUND = Source("yahoo-finance", "SCD")
SEEN = datetime(2026, 12, 28, tzinfo=UTC)
BEFORE, EX = "2025-06-11T04:00:00+00:00", "2025-06-12T04:00:00+00:00"


def _line(time, **values):
    return {"time": time, "values": values, "seen_at": SEEN.isoformat()}


def test_the_prices_before_the_day_are_divided_and_the_payouts_are_not():
    fields = {"Open": 1.019, "High": 2.038, "Low": 1.019, "Close": 2.038, "Adj Close": 1.019}
    lines = [_line(BEFORE, **fields, Volume=100.0, Dividends=0.1), _line(EX, Close=3.0)]
    before, after = rights_values.scaled(FUND, lines)
    assert before["values"] == pytest.approx({
        "Open": 1.0, "High": 2.0, "Low": 1.0, "Close": 2.0, "Adj Close": 1.0,
        "Volume": 101.9, "Dividends": 0.1})  # fmt: skip
    assert (before["time"], before["seen_at"]) == (BEFORE, SEEN.isoformat())
    assert after is lines[1]
    assert lines[0]["values"]["Close"] == 2.038  # the store's own line is not changed


def test_another_series_is_left_as_it_is():
    lines = [_line(BEFORE, Close=1.0)]
    assert rights_values.scaled(Source("yahoo-finance", "GUT"), lines) is lines
    assert rights_values.scaled(Source("alpha-vantage-prices", "SCD"), lines) is lines


@pytest.mark.parametrize("split", [{}, {"Stock Splits": 1.019}])
def test_the_return_of_the_day_counts_the_right_with_or_without_a_listed_split(tmp_path, split):
    store = Store(tmp_path)
    store.record(FUND, [Bar(BEFORE, {"Close": 100.0}), Bar(EX, {"Close": 95.0, **split})], SEEN)
    ((_, change),) = actions.total_returns(store.records(FUND), datetime(2026, 12, 29, tzinfo=UTC))
    assert change == pytest.approx(0.95 * 1.019 - 1)
    assert store.raw_records(FUND)[0]["values"] == {"Close": 100.0}


def test_a_close_is_read_back_as_it_traded():
    stamps = [datetime.fromisoformat(t).timestamp() for t in (BEFORE, EX)]
    assert rights_values.as_traded("SCD", stamps, [2.0, 3.0]) == pytest.approx([2.038, 3.0])
    midnight = datetime(2025, 6, 12, tzinfo=UTC).timestamp()
    assert rights_values.as_traded("SCD", [midnight - 1, midnight], [1.0, 1.0]) == [1.019, 1.0]
    closes = [2.0, 3.0]
    assert rights_values.as_traded("RFI", stamps, closes) is closes


def test_yahoo_divided_rights_are_undone_for_nav_and_multiply_across_offers():
    nro_mid = datetime(2025, 1, 23, tzinfo=UTC).timestamp()
    assert rights_values.as_traded("NRO", [nro_mid - 1, nro_mid], [1.0, 1.0]) == pytest.approx(
        [1.048, 1.0]
    )
    gut_days = [
        datetime(2012, 11, 6, 4, tzinfo=UTC).timestamp(),
        datetime(2012, 11, 7, 4, tzinfo=UTC).timestamp(),
        datetime(2024, 9, 8, 4, tzinfo=UTC).timestamp(),
        datetime(2024, 9, 9, 4, tzinfo=UTC).timestamp(),
    ]
    assert rights_values.as_traded("GUT", gut_days, [1.0, 1.0, 1.0, 1.0]) == pytest.approx(
        [1.026 * 1.026, 1.026, 1.026, 1.0]
    )
    assert set(rights_values.RIGHTS).isdisjoint(rights_values.YAHOO_RIGHTS)


def test_times_and_closes_of_different_lengths_are_refused():
    with pytest.raises(ValueError, match="shorter"):
        rights_values.as_traded("SCD", [0.0, 1.0], [1.0])
    with pytest.raises(ValueError, match="shorter"):
        rights_values.as_traded("NRO", [0.0, 1.0], [1.0])


class _Reading:
    """The parts of a reading that ``fund_reads.on_bars`` uses."""

    def __init__(self, ticker, closes, navs):
        self.ticker, self.closes, self.navs = ticker, closes, navs
        self.cache, self.history = {}, {}

    def values(self, op, args):
        return [b.values["Close"] for b in self.navs] if op == "series" else self.closes

    def _series_bars(self, dataset, symbol):
        return self.navs

    def priced_stamps(self):
        return [datetime.fromisoformat(b.time).timestamp() for b in self.navs]


def test_the_gap_to_the_net_asset_value_has_no_step_on_the_day():
    navs = [Bar(BEFORE, {"Close": 10.0}), Bar(EX, {"Close": 10.0})]
    gaps = fund_reads.on_bars(_Reading("SCD", [10.0 / 1.019, 10.0], navs), "gap")
    assert gaps == pytest.approx([0.0, 0.0], abs=1e-12)
    gut_navs = [
        Bar("2012-11-06T04:00:00+00:00", {"Close": 10.0}),
        Bar("2012-11-07T04:00:00+00:00", {"Close": 10.0}),
        Bar("2024-09-09T04:00:00+00:00", {"Close": 10.0}),
    ]
    gut_closes = [10.0 / (1.026 * 1.026), 10.0 / 1.026, 10.0]
    assert fund_reads.on_bars(_Reading("GUT", gut_closes, gut_navs), "gap") == pytest.approx(
        [0.0, 0.0, 0.0], abs=1e-12
    )


def test_the_two_missing_payments_make_the_filed_totals():
    """The reports give 1.20 dollars for the year to October 2005, and 1.55 for 2007."""
    paid = {day: dollars * 1.019 for day, dollars in filed_payouts.PAYOUTS["SCD"].items()}
    assert paid == pytest.approx({"2005-02-11": 0.10, "2006-12-20": 0.25})
    assert 11 * 0.10 + paid["2005-02-11"] == pytest.approx(1.20)
    assert 6 * 0.10 + 5 * 0.14 + paid["2006-12-20"] == pytest.approx(1.55)


def test_the_two_false_net_asset_values_are_left_out():
    nav = Source("yahoo-finance", "XSCDX")
    days = ["2010-09-30", "2010-10-01", "2010-10-04", "2012-04-02", "2012-04-03"]
    lines = [_line(f"{day}T04:00:00+00:00", Close=12.0, High=12.0, Low=12.0) for day in days]
    kept = [line["time"][:10] for line in false_bars.without(nav, lines)]
    assert kept == ["2010-09-30", "2010-10-04", "2012-04-03"]
