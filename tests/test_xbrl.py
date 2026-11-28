"""Point-in-time fundamentals from SEC EDGAR's XBRL company facts (#473)."""

import io
import json
from datetime import UTC, datetime

import pytest

from open_familyoffice import fetchers, xbrl
from open_familyoffice.fetchers import FetchSkipped, fred_known, sec_xbrl
from open_familyoffice.store import KNOWN, Store
from open_familyoffice.units import Source


def _fact(end, filed, val, start=None):
    fact = {"end": end, "filed": filed, "val": val, "accn": "x", "form": "10-K"}
    return fact | ({"start": start} if start else {})


# A company that moved from SalesRevenueNet to the ASC 606 concept in 2018. It has quarters and
# year-to-date values beside the years. It also has a restatement, and balances.
FACTS = {
    "cik": 320193,
    "facts": {
        "us-gaap": {
            "SalesRevenueNet": {
                "units": {
                    "USD": [
                        _fact(
                            "2017-07-01", "2017-08-02", 45.4, "2017-04-02"
                        ),  # a quarter, first, so a skip must go on
                        _fact("2016-09-24", "2016-10-26", 215.6, "2015-09-27"),
                        _fact("2017-09-30", "2017-11-03", 229.2, "2016-09-25"),
                        _fact("2017-07-01", "2017-08-02", 177.2, "2016-09-25"),  # nine months
                    ]
                }
            },
            "RevenueFromContractWithCustomerExcludingAssessedTax": {
                "units": {
                    "USD": [
                        _fact("2018-09-29", "2018-11-05", 265.6, "2017-10-01"),
                        _fact(
                            "2017-09-30", "2018-11-05", 229.2, "2016-09-25"
                        ),  # repeated, unchanged
                        _fact(
                            "2018-09-29", "2019-10-31", 265.8, "2017-10-01"
                        ),  # restated a year on
                    ]
                }
            },
            "Revenues": {
                "units": {
                    "USD": [
                        _fact(
                            "2018-09-29", "2018-11-05", 999.0, "2017-10-01"
                        ),  # first concept wins
                    ]
                }
            },
            "AssetsCurrent": {
                "units": {
                    "USD": [
                        _fact(
                            "2018-03-31", "2018-05-02", 130.0, "2017-10-01"
                        ),  # not a balance, first
                        _fact("2018-09-29", "2018-11-05", 131.3),
                        _fact("2018-09-29", "2019-10-31", 131.3),  # the next 10-K repeats it
                    ]
                }
            },
            "EarningsPerShareDiluted": {
                "units": {
                    "USD/shares": [
                        _fact("2018-09-29", "2018-11-05", 11.91, "2017-10-01"),
                    ],
                    "EUR/shares": [_fact("2018-09-29", "2018-11-05", 10.0, "2017-10-01")],
                }
            },
        }
    },
}


# The facts of one field


def test_revenue_keeps_one_series_across_concepts_annual_only():
    assert xbrl.facts(FACTS, "revenue") == [
        ("2016-09-24", "2016-10-26", 215.6),
        ("2017-09-30", "2017-11-03", 229.2),  # its unchanged repeat in 2018 is left out
        ("2018-09-29", "2018-11-05", 999.0),  # Revenues comes first in FIELDS
        ("2018-09-29", "2019-10-31", 265.8),  # a restatement is a second vintage
    ]


def test_a_balance_is_a_value_at_one_date_and_a_repeat_is_left_out():
    assert xbrl.facts(FACTS, "current_assets") == [("2018-09-29", "2018-11-05", 131.3)]


def test_only_dollar_units_are_read_and_a_missing_field_is_empty():
    assert xbrl.facts(FACTS, "eps_diluted") == [("2018-09-29", "2018-11-05", 11.91)]
    assert xbrl.facts(FACTS, "equity") == []
    assert xbrl.facts({}, "revenue") == []


def test_a_period_of_350_or_380_days_is_a_year_and_349_or_381_isnt():
    def doc(start):
        return {"facts": {"us-gaap": {"Revenues": {"units": {"USD": [
            _fact("2020-12-31", "2021-02-01", 1.0, start)]}}}}}  # fmt: skip

    assert xbrl.facts(doc("2020-01-16"), "revenue")  # 350 days
    assert xbrl.facts(doc("2019-12-17"), "revenue")  # 380 days
    assert not xbrl.facts(doc("2020-01-17"), "revenue")  # 349 days
    assert not xbrl.facts(doc("2019-12-16"), "revenue")  # 381 days


def test_an_unknown_field_is_refused():
    with pytest.raises(ValueError, match="unknown field 'ebitda': one of revenue, "):
        xbrl.facts(FACTS, "ebitda")


# The fetcher


@pytest.fixture
def sec(monkeypatch):
    """A fake data.sec.gov that records each request and returns :data:`FACTS`."""
    requests = []

    def urlopen(request, timeout):
        requests.append((request, timeout))
        return io.BytesIO(json.dumps(FACTS).encode())

    monkeypatch.setattr(fetchers.urllib.request, "urlopen", urlopen)
    monkeypatch.setenv("SEC_USER_AGENT", "A client contact@example.org")
    return requests


def test_the_fetcher_asks_for_the_padded_cik_and_makes_each_value_public_after_its_filing(sec):
    bars = sec_xbrl("320193.revenue", "quarterly", "2018-09-29T00:00:00+00:00")
    request, timeout = sec[0]
    assert request.full_url == "https://data.sec.gov/api/xbrl/companyfacts/CIK0000320193.json"
    assert request.get_header("User-agent") == "A client contact@example.org" and timeout == 60
    assert [b.time for b in bars][:2] == ["2016-09-24T00:00:00+00:00", "2017-09-30T00:00:00+00:00"]
    assert bars[-1].values == {"value": 265.8, KNOWN: fred_known("2019-10-31")}
    assert len(bars) == 4  # every vintage, whatever the last pull


def test_a_restatement_is_read_point_in_time(sec, tmp_path):
    store, source = Store(tmp_path), Source("sec-xbrl", "320193.revenue")
    store.record(
        source, sec_xbrl(source.symbol, "quarterly", None), datetime(2026, 1, 1, tzinfo=UTC)
    )
    before = store.as_of(source, datetime(2019, 6, 1, tzinfo=UTC))
    after = store.as_of(source, datetime(2020, 1, 1, tzinfo=UTC))
    assert before[-1].values["value"] == 999.0 and after[-1].values["value"] == 265.8
    assert [b.time[:10] for b in store.as_of(source, datetime(2017, 11, 3, tzinfo=UTC))] == [
        "2016-09-24"]  # 2017's figure is public only from the day after its filing  # fmt: skip


@pytest.mark.parametrize("symbol", ["320193", "320193.ebitda", "320193.", "320193.x.revenue"])
def test_a_symbol_without_a_known_field_is_refused_before_any_request(sec, symbol):
    with pytest.raises(ValueError, match=r"is not <CIK>\.<field> with a field of revenue, "):
        sec_xbrl(symbol, "quarterly", None)
    assert sec == []


def _no_request(request, timeout):
    raise AssertionError("a pull with no contact made a request")


def test_the_fetcher_is_skipped_with_no_contact(monkeypatch):
    monkeypatch.delenv("SEC_USER_AGENT", raising=False)
    monkeypatch.setattr(fetchers.urllib.request, "urlopen", _no_request)
    with pytest.raises(FetchSkipped, match="^no contact: set SEC_USER_AGENT$"):
        sec_xbrl("320193.revenue", "quarterly", None)
