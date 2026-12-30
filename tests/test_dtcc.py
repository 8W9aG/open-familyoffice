"""The CDX spreads from DTCC's public swap trades, with no network (#1716)."""

# Reads data: units

import csv
import io
import math
import urllib.error
import zipfile
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice.data.markets import fetchers, web
from open_familyoffice.data.markets.credit import cds, dtcc
from open_familyoffice.store.store import KNOWN
from open_familyoffice.units import load

IG, HY = "CDX.NA.IG", "CDX.NA.HY"
DAY = date(2026, 12, 22)
NEW, OLD = "2031-12-20", "2031-06-20"
BASE = {"Dissemination Identifier": "", "Original Dissemination Identifier": "",
        "Action type": "NEWT", "Event type": "TRAD", "Execution Timestamp": "",
        "Expiration Date": NEW, "Notional amount-Leg 1": "10,000,000",
        "Notional currency-Leg 1": "USD", "Spread-Leg 1": "0.0058", "Spread notation-Leg 1": "3",
        "Post-priced swap indicator": "false", "Index factor": "1", "Package indicator": "FALSE",
        "UPI FISN": dtcc.INDEX, "UPI Underlier Name": IG}  # fmt: skip


def _row(n, day=DAY, **change):
    """The n-th trade of a day, one minute after the one before."""
    row = BASE | {"Dissemination Identifier": f"{day}-{n}",
                  "Execution Timestamp": f"{day}T14:{n:02d}:00Z"}  # fmt: skip
    names = {"spread": "Spread-Leg 1", "unit": "Spread notation-Leg 1",
             "index": "UPI Underlier Name", "maturity": "Expiration Date", "factor": "Index factor",
             "size": "Notional amount-Leg 1",
             "action": "Action type", "of": "Original Dissemination Identifier"}  # fmt: skip
    return row | {names.get(k, k): v for k, v in change.items()}


def _zip(rows, names=("a.csv",)):
    text = io.StringIO()
    writer = csv.DictWriter(text, list(BASE), quoting=csv.QUOTE_ALL)
    writer.writeheader()
    writer.writerows(rows)
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        for name in names:
            archive.writestr(name, text.getvalue())
    return out.getvalue()


def _only(row, index=IG):
    found = dtcc.prints([row], DAY)
    return found[index]


# The formula.


def test_a_price_at_par_is_the_coupon_and_a_higher_price_is_a_lower_spread():
    assert cds.spread_of(100, 5) == pytest.approx(0.05, abs=1e-12)
    assert cds.spread_of(107, 5) == pytest.approx(0.03294, abs=5e-6)
    assert cds.spread_of(95, 5) == pytest.approx(0.06347, abs=5e-6)
    assert cds.spread_of(99, 5, coupon=0.01, recovery=0.4) == pytest.approx(0.012287, abs=1e-6)
    assert cds.spread_of(107, 5, rate=0.03) > cds.spread_of(107, 5, rate=0.05)


def test_the_formula_gives_the_payment_that_dtcc_prints_beside_a_spread():
    # An investment grade trade of 2026-12-22: 57.7 basis points on 200 million dollars. The payment
    # of 3,733,037.51 includes the 2 days of the 1% coupon since 20 December.
    years = (date(2031, 12, 20) - DAY).days / cds.YEAR
    payment = (0.01 - 0.00577) * cds.annuity(0.00577, years, 0.40, rate=0.0479)
    assert 200e6 * (payment + 0.01 * 2 / 360) == pytest.approx(3_733_037.51, rel=1e-4)


def test_an_annuity_with_no_default_and_a_rate_is_the_discounted_term():
    want = (1 - math.exp(-0.04 * 5)) / 0.04 * 365 / 360
    assert cds.annuity(0.0, 5, 0.4) == pytest.approx(want, rel=1e-12)
    decay = 0.04 + 0.02 * (365 / 360) / 0.6
    want = (1 - math.exp(-decay * 5)) / decay * 365 / 360
    assert cds.annuity(0.02, 5, 0.4) == pytest.approx(want, rel=1e-12)


# The newest series.


@pytest.mark.parametrize(("index", "day", "new", "old"), [
    (IG, date(2026, 3, 19), date(2030, 12, 20), date(2030, 6, 20)),
    (IG, date(2026, 3, 20), date(2031, 6, 20), date(2030, 12, 20)),
    (IG, date(2026, 9, 19), date(2031, 6, 20), date(2030, 12, 20)),
    (IG, date(2026, 9, 20), date(2031, 12, 20), date(2031, 6, 20)),
    (HY, date(2026, 3, 26), date(2030, 12, 20), date(2030, 6, 20)),
    (HY, date(2026, 3, 27), date(2031, 6, 20), date(2030, 12, 20)),
    (HY, date(2026, 9, 26), date(2031, 6, 20), date(2030, 12, 20)),
    (HY, date(2026, 9, 27), date(2031, 12, 20), date(2031, 6, 20)),
])  # fmt: skip
def test_the_series_on_the_run_changes_on_the_day_of_the_roll(index, day, new, old):
    assert dtcc.on_the_run(day, index) == (new, old)


# The trades.


def test_a_trade_has_its_time_maturity_quote_size_and_factor():
    [got] = _only(_row(3, size="250,000,000+", factor="0.99"))
    assert got == dtcc.Print("2026-12-22T14:03:00Z", NEW, pytest.approx(58.0), 250e6, 0.99)


@pytest.mark.parametrize(("index", "spread", "unit", "quote"), [
    (IG, "0.0058", "3", 58.0), (IG, "58", "4", 58.0), (IG, "58", "1", None), (IG, "", "", None),
    (HY, "0.010555", "3", 105.55), (HY, "105.55", "1", 105.55), (HY, "105.55", "4", None),
    (IG, "0.001", "3", 10.0), (IG, "0.1", "3", 1000.0), (IG, "0.0009", "3", None),
    (IG, "0.11", "3", None), (HY, "50", "1", 50.0), (HY, "130", "1", 130.0),
    (HY, "49.9", "1", None), (HY, "130.1", "1", None), (HY, "n/a", "1", None),
])  # fmt: skip
def test_a_quote_is_read_in_its_unit_and_a_wrong_unit_is_left_out(index, spread, unit, quote):
    got = [p.quote for p in _only(_row(1, index=index, spread=spread, unit=unit), index)]
    assert got == ([] if quote is None else [pytest.approx(quote)])


@pytest.mark.parametrize("change", [
    {"UPI FISN": "NA/CDS Corp Idx Tra"}, {"index": "ITRAXX EUROPE"}, {"Event type": "NOVA"},
    {"Package indicator": "true"}, {"Package indicator": "TRUE"}, {"action": "TERM"},
    {"Post-priced swap indicator": "TRUE"}, {"Notional currency-Leg 1": "EUR"},
    {"Execution Timestamp": "2026-12-21T14:00:00Z"}, {"action": "EROR"},
])  # fmt: skip
def test_a_trade_that_is_not_a_plain_one_of_the_day_is_left_out(change):
    assert dtcc.prints([_row(1, **change)], DAY) == {IG: [], HY: []}


def test_a_later_row_replaces_or_cancels_the_trade_that_it_names():
    first = [_row(n) for n in range(4)]
    later = [_row(4, action="CORR", of=f"{DAY}-0", spread="0.0060"),
             _row(5, action="MODI", of=f"{DAY}-1", spread="0.0061"),
             _row(6, action="EROR", of=f"{DAY}-2"),
             _row(7, action="TERM", of=f"{DAY}-3")]  # fmt: skip
    got = dtcc.prints([*later, *first], DAY)[IG]
    assert [round(p.quote) for p in got] == [58, 60, 61]  # in the order of the trades
    assert got[0].at == "2026-12-22T14:03:00Z"  # one that ends early was a trade


# The bar.


def _trades(quotes, maturity=NEW, factor=1.0, size=1e6):
    return [dtcc.Print(f"{DAY}T14:{n:02d}:00Z", maturity, q, size, factor)
            for n, q in enumerate(quotes)]  # fmt: skip


def test_a_bar_has_the_last_trades_median_and_the_days():
    got = dtcc.summary(_trades([50.0] * 11 + [60.0] * 10), DAY, IG)
    assert got == {"spread": 60.0, "day_spread": 50.0, "prints": 21.0, "notional": 21e6,
                   "maturity": 20311220.0, "factor": 1.0}  # fmt: skip


def test_a_high_yield_bar_has_the_price_and_its_spread():
    got = dtcc.summary(_trades([105.0] * 6 + [105.55556] * 10), DAY, HY)
    years = (date(2031, 12, 20) - DAY).days / 365.25
    assert got["price"] == 105.5556  # noqa: RUF069 (rounded)
    assert got["spread"] == round(cds.spread_of(105.55556, years) * 10_000, 2)
    assert got["day_spread"] == round(cds.spread_of(105.55556, years) * 10_000, 2)
    assert 360 < got["spread"] < 365


def test_the_price_is_the_median_of_the_last_ten_trades():
    got = dtcc.summary(_trades([105.0] * 6 + [104.0] * 5 + [106.0] * 5), DAY, HY)
    assert got["price"] == 105


def test_a_bar_needs_five_trades_of_the_newest_series():
    assert dtcc.summary(_trades([50.0] * 4), DAY, IG) is None
    assert dtcc.summary(_trades([50.0] * 5), DAY, IG)["prints"] == 5
    other = _trades([90.0] * 9, "2036-12-20")
    assert dtcc.summary(other, DAY, IG) is None
    assert dtcc.summary(other + _trades([50.0] * 5), DAY, IG)["spread"] == 50


def test_a_bar_has_the_old_series_when_it_trades_enough():
    new = _trades([50.0] * 5)
    assert "old_spread" not in dtcc.summary(new + _trades([44.0] * 4, OLD), DAY, IG)
    got = dtcc.summary(new + _trades([40.0] * 5 + [44.0] * 10, OLD, 0.98), DAY, IG)
    assert (got["old_spread"], got["old_factor"], got["factor"]) == (44.0, 0.98, 1.0)


def test_the_old_high_yield_series_has_its_own_term():
    trades = _trades([105.0] * 5) + _trades([105.0] * 5, OLD)  # five trades are enough
    got = dtcc.summary(trades, DAY, HY)
    years = (date(2031, 6, 20) - DAY).days / 365.25
    assert got["old_spread"] == round(cds.spread_of(105.0, years) * 10_000, 2)
    assert got["old_spread"] < got["spread"]


def test_a_size_that_cannot_be_read_does_not_count():
    trades = _trades([50.0] * 5) + _trades([50.0], size=math.nan)
    assert dtcc.summary(trades, DAY, IG)["notional"] == 5e6


def test_a_change_compares_a_series_only_with_itself():
    before = {"spread": 50.0, "factor": 1.0, "maturity": 1.0}
    same = {"spread": 51.234, "factor": 1.0, "maturity": 1.0}
    assert dtcc.change(before, same) == 1.23
    assert dtcc.change(before, same | {"factor": 0.99}) is None  # a new version after a default
    rolled = {"spread": 57.0, "factor": 1.0, "maturity": 2.0}
    assert dtcc.change(before, rolled) is None
    assert dtcc.change(before, rolled | {"old_spread": 49.0, "old_factor": 1.0}) == -1
    assert dtcc.change(before, rolled | {"old_spread": 49.0, "old_factor": 0.99}) is None


# The pull.


class Site:
    """DTCC's files by day, each published 15 minutes after its day ends."""

    def __init__(self, files, late=None):
        self.files, self.late, self.asked = files, late or {}, []

    def __call__(self, url):
        day = datetime.strptime(url[-14:-4], "%Y_%m_%d").date()
        self.asked.append(day)
        found = self.files.get(day, 403)
        if isinstance(found, int):
            raise urllib.error.HTTPError(url, found, "no", None, None)
        end = datetime(day.year, day.month, day.day, tzinfo=UTC) + timedelta(days=1)
        return _zip(found), (end + self.late.get(day, timedelta(minutes=15))).timestamp()


def _day(day, spread, **change):
    return [_row(n, day, spread=str(spread / 10_000), **change) for n in range(5)]


def test_a_pull_gives_each_days_bar_with_its_change_and_when_it_was_known():
    monday, tuesday = date(2026, 12, 21), DAY
    site = Site({monday: _day(monday, 58), tuesday: _day(tuesday, 57), date(2026, 12, 23): []})
    got = dtcc.fetch(IG, "daily", "2026-12-21T00:00:00+00:00", get=site, today=date(2026, 12, 25))
    assert [b.time for b in got] == ["2026-12-21T00:00:00+00:00", "2026-12-22T00:00:00+00:00"]
    assert "change" not in got[0].values and got[1].values["change"] == -1
    assert got[1].values[KNOWN] == datetime(2026, 12, 23, 0, 15, tzinfo=UTC).timestamp()
    assert (site.asked[0], site.asked[-1]) == (date(2026, 12, 7), date(2026, 12, 24))


def test_a_pull_gives_no_change_on_the_day_of_a_new_version():
    monday = date(2026, 12, 21)
    site = Site({monday: _day(monday, 58), DAY: _day(DAY, 57, factor="0.99")})
    got = dtcc.fetch(IG, "daily", "2026-12-22T00:00:00+00:00", get=site, today=date(2026, 12, 23))
    assert [b.values["factor"] for b in got] == [1.0, 0.99]
    assert not any("change" in b.values for b in got)


def test_a_later_pull_gives_the_same_bars_as_the_first():
    days = [date(2026, 12, 1) + timedelta(days=n) for n in range(20)]
    site = Site({d: _day(d, 50 + d.day) for d in days})
    first = dtcc.fetch(IG, "daily", None, get=site, today=date(2026, 12, 21))
    assert site.asked[0] == dtcc.FIRST
    later = dtcc.fetch(IG, "daily", first[-1].time, get=site, today=date(2026, 12, 21))
    assert later == first[-8:]  # from a week before the last bar
    early = dtcc.fetch(IG, "daily", "2024-09-05T00:00:00+00:00", get=Site({dtcc.FIRST: []}),
                       today=date(2024, 9, 6))  # fmt: skip
    assert early == []


def test_a_bar_is_never_known_before_its_day_ends_or_before_the_bar_that_its_change_reads():
    monday = date(2026, 12, 21)
    site = Site({monday: _day(monday, 58), DAY: _day(DAY, 57)},
                {monday: timedelta(days=3), DAY: timedelta(hours=-5)})  # fmt: skip
    got = dtcc.fetch(IG, "daily", "2026-12-22T00:00:00+00:00", get=site, today=date(2026, 12, 23))
    late = datetime(2026, 12, 25, tzinfo=UTC).timestamp()
    assert [b.values[KNOWN] for b in got] == [late, late]
    alone = Site({DAY: _day(DAY, 57)}, {DAY: timedelta(hours=-5)})
    [bar] = dtcc.fetch(
        IG, "daily", "2026-12-22T00:00:00+00:00", get=alone, today=date(2026, 12, 23)
    )
    assert bar.values[KNOWN] == datetime(2026, 12, 23, tzinfo=UTC).timestamp()


def test_a_pull_that_finds_no_file_fails_and_so_does_another_error():
    last = "2026-12-22T00:00:00+00:00"
    with pytest.raises(ValueError, match="no DTCC file from 2026-12-08 to 2026-12-22 could be"):
        dtcc.fetch(IG, "daily", last, get=Site({}), today=date(2026, 12, 23))
    assert dtcc.fetch(IG, "daily", last, get=Site({DAY: []}), today=date(2026, 12, 23)) == []
    missing = Site({date(2026, 12, 8): 404, DAY: _day(DAY, 57)})
    assert len(dtcc.fetch(IG, "daily", last, get=missing, today=date(2026, 12, 23))) == 1
    with pytest.raises(urllib.error.HTTPError):
        dtcc.fetch(IG, "daily", last, get=Site({DAY: 500}), today=date(2026, 12, 23))
    assert dtcc.fetch(IG, "daily", None, get=Site({}), today=dtcc.FIRST) == []


def test_an_index_that_is_not_known_is_refused():
    with pytest.raises(ValueError, match=r"'CDX.EM' is not one of CDX.NA.IG, CDX.NA.HY"):
        dtcc.fetch("CDX.EM", "daily", None, get=Site({}))


def test_a_pull_reports_its_progress_and_names_a_bad_file(monkeypatch):
    seen = []

    class Bar:
        def __init__(self, label, total):
            seen.append((label, total))

        def step(self):
            seen.append("step")

    monkeypatch.setattr(dtcc, "Progress", Bar)
    last = "2026-12-22T00:00:00+00:00"
    dtcc.fetch(IG, "daily", last, get=Site({DAY: []}), today=date(2026, 12, 23))
    assert seen == [("DTCC credit files for CDX.NA.IG", 15), *["step"] * 15]
    empty = _zip([], ())
    with pytest.raises(ValueError, match=r"^https://.*2026_12_08.zip: the zip file has 0 files"):
        dtcc.fetch(IG, "daily", last, get=lambda url: (empty, 0.0), today=date(2026, 12, 23))


def test_the_day_of_a_pull_is_the_utc_day(monkeypatch):
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 12, 23, 1, tzinfo=UTC) if tz is UTC else datetime(2026, 12, 22)

    monkeypatch.setattr(dtcc, "datetime", Clock)
    site = Site({DAY: []})
    dtcc.fetch(IG, "daily", "2026-12-22T00:00:00+00:00", get=site)
    assert site.asked[-1] == DAY


def test_a_pull_without_a_day_ends_yesterday():
    today = datetime.now(UTC).date()
    site = Site({today - timedelta(days=1): []})
    assert dtcc.fetch(IG, "daily", f"{today}T00:00:00+00:00", get=site) == []
    assert site.asked[-1] in {today - timedelta(days=1), today}


def test_a_zip_file_must_hold_one_csv():
    assert next(dtcc.rows(_zip([_row(1)]), "x"))["Expiration Date"] == NEW
    with pytest.raises(ValueError, match="^x: the zip file has 2 files, not 1$"):
        list(dtcc.rows(_zip([], ("a.csv", "b.csv")), "x"))


def test_a_file_over_the_limit_is_refused(monkeypatch):
    monkeypatch.setattr(dtcc, "MAX", 100)
    with pytest.raises(ValueError, match="^x is over 100 bytes"):
        list(dtcc.rows(_zip([_row(1)]), "x"))


def test_a_read_gives_the_bytes_and_the_time_and_keeps_them(monkeypatch):
    asked = []

    class Reply(io.BytesIO):
        headers = {"Last-Modified": "Wed, 23 Dec 2026 00:15:13 GMT"}  # noqa: RUF012

    def urlopen(request, timeout):
        asked.append((request.full_url, request.get_header("User-agent"), timeout))
        return Reply(b"data")

    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    dtcc.read.cache_clear()
    want = (b"data", datetime(2026, 12, 23, 0, 15, 13, tzinfo=UTC).timestamp())
    assert dtcc.read("https://example.com/a") == want
    assert dtcc.read("https://example.com/a") == want
    assert asked == [("https://example.com/a", web.AGENT, 60)]
    monkeypatch.setattr(dtcc, "ZIPPED", 3)
    with pytest.raises(ValueError, match="https://example.com/b: the reply is over 3 bytes"):
        dtcc.read("https://example.com/b")
    dtcc.read.cache_clear()


def test_the_kept_files_take_at_most_64_megabytes():  # #4805
    assert dtcc.read.cache_info().maxsize == dtcc.KEPT
    assert dtcc.KEPT * dtcc.ZIPPED == 64 * 1024 * 1024


# The registry.


def test_the_registry_has_the_two_indices_as_signals():
    registry = load()
    assert fetchers.FETCHERS[dtcc.DATASET] is dtcc.fetch
    assert fetchers.BACKFILL[dtcc.DATASET] == timedelta(0)
    assert registry.datasets[dtcc.DATASET].publish == "derived"
    for ticker, index in (("CDX-IG-5Y", IG), ("CDX-HY-5Y", HY)):
        unit = registry.tickers[ticker]
        assert (unit.market, unit.tradable, unit.value_field) == ("bonds", False, "spread")
        assert unit.sources[0].symbol == index


# One wrong trade or file (#4800).


@pytest.mark.parametrize("maturity", ["", "2031-12", "20311220", "x"])
def test_a_maturity_that_is_not_a_date_does_not_count(maturity):
    trades = _trades([58.0] * 5)
    want = dtcc.summary(trades, DAY, IG)
    assert dtcc.summary([*trades, *_trades([90.0], maturity)], DAY, IG) == want


def test_a_factor_that_cannot_be_read_does_not_count():
    trades = _trades([58.0] * 4, factor=math.nan) + _trades([58.0, 58.0], factor=0.99)
    assert dtcc.summary(trades, DAY, IG)["factor"] == 0.99
    values = dtcc.summary(_trades([58.0] * 5, factor=math.nan), DAY, IG)
    assert "factor" not in values and values["spread"] == 58.0
    assert dtcc.change(values, values) is None  # nothing says that the version is the same


def test_a_file_that_is_too_wide_is_refused(monkeypatch):
    data = _zip([_row(1)])
    monkeypatch.setattr(dtcc, "COLUMNS", len(BASE))
    assert len(list(dtcc.rows(data, "x.zip"))) == 1
    monkeypatch.setattr(dtcc, "COLUMNS", len(BASE) - 1)
    with pytest.raises(ValueError, match=f"^x.zip: the file has more than {len(BASE) - 1} col"):
        list(dtcc.rows(data, "x.zip"))


def test_an_empty_file_has_no_rows():
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        archive.writestr("a.csv", "")
    assert list(dtcc.rows(out.getvalue(), "x.zip")) == []


def test_a_zip_file_with_another_compression_is_refused():
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_BZIP2) as archive:
        archive.writestr("a.csv", "a,b")
    with pytest.raises(ValueError, match="^x.zip: unsupported zip compression 12"):
        list(dtcc.rows(out.getvalue(), "x.zip"))
