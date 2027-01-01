"""Point-in-time fundamentals from SEC EDGAR's XBRL company facts (#473)."""

# Reads data: units

import io
import json
from datetime import UTC, date, datetime

import pytest

from open_familyoffice import units
from open_familyoffice.data.filings import stale_facts, xbrl, xbrl_fields
from open_familyoffice.data.markets import fetchers
from open_familyoffice.data.markets.fetchers import FetchSkipped, fred_known, sec_xbrl
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.strategies import Data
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


def test_only_dollar_and_share_units_are_read_and_a_missing_field_is_empty():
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


EMPTY_SUBMISSIONS = {
    "filings": {"recent": {"form": [], "filingDate": [], "accessionNumber": [], "isXBRL": []}}
}


@pytest.fixture
def sec(monkeypatch):
    """A fake data.sec.gov that records each request and returns :data:`FACTS`."""
    requests = []

    def urlopen(request, timeout):
        requests.append((request, timeout))
        body = EMPTY_SUBMISSIONS if "/submissions/" in request.full_url else FACTS
        return io.BytesIO(json.dumps(body).encode())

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


def test_a_windowed_cik_reads_its_company_s_file_and_keeps_the_period_ends_in_its_window(sec):
    fetch = fetchers.FETCHERS["sec-xbrl"]
    early = fetch("320193@..2017-09-30.revenue", "quarterly", None)
    late = fetch("320193@2017-10-01...revenue", "quarterly", None)
    assert sec[0][0].full_url == "https://data.sec.gov/api/xbrl/companyfacts/CIK0000320193.json"
    assert [b.time[:10] for b in early] == ["2016-09-24", "2017-09-30"]
    assert [b.time[:10] for b in late] == ["2018-09-29", "2018-09-29"]  # with its restatement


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


# Quarterly fields (#565)


def _flow(start, end, filed, val):
    return {"start": start, "end": end, "filed": filed, "val": val, "accn": "x", "form": "10-Q"}


# One fiscal year, 2023: a direct Q1, Q2 only as six months, a direct Q3 beside nine months,
# and the 10-K's year. Q1 is restated a year on. 2022 has a year but no nine months.
YEAR_2023 = [
    _flow("2023-01-01", "2023-03-31", "2023-05-01", 10.0),
    _flow("2023-01-01", "2023-06-30", "2023-08-01", 25.0),  # six months: Q2 is 15.
    _flow("2023-07-01", "2023-09-30", "2023-11-01", 12.0),
    _flow("2023-01-01", "2023-09-30", "2023-11-01", 37.0),  # nine months, beside a direct Q3.
    _flow("2023-01-01", "2023-12-31", "2024-02-15", 50.0),  # the year: Q4 is 13.
    _flow("2023-01-01", "2023-03-31", "2024-05-01", 11.0),  # Q1 restated, after Q2's filing.
    _flow("2023-07-01", "2023-09-30", "2024-11-01", 12.0),  # Q3 repeated, unchanged.
    _flow("2022-01-01", "2022-12-31", "2023-02-15", 40.0),  # a year with no nine months.
]
QUARTERS = {"facts": {"us-gaap": {
    "Revenues": {"units": {"USD": YEAR_2023}},
    "CommonStockDividendsPerShareDeclared": {"units": {"USD/shares": YEAR_2023}},
    "EarningsPerShareDiluted": {"units": {"USD/shares": YEAR_2023}},
}}}  # fmt: skip
EXPECTED = [
    ("2023-03-31", "2023-05-01", 10.0),
    ("2023-03-31", "2024-05-01", 11.0),  # the restatement is a new vintage.
    ("2023-06-30", "2023-08-01", 15.0),  # six months less Q1 as filed by then, not 11.
    ("2023-09-30", "2023-11-01", 12.0),  # the direct Q3, not nine months less six.
    ("2023-12-31", "2024-02-15", 13.0),  # the year less nine months.
]  # 2022 has no Q4: its nine months are missing, so it isn't guessed


@pytest.mark.parametrize("field", ["revenue_q", "dividends_per_share_q"])
def test_quarters_come_direct_from_year_to_date_and_q4_from_the_10k(field):
    assert xbrl.quarters(QUARTERS, field) == EXPECTED
    assert xbrl.series(QUARTERS, field) == EXPECTED


def test_a_first_filing_date_leaves_out_the_values_of_the_earlier_filings():
    # Another company filed the nine months under the CIK, so the 10-K gives no Q4 (#4329).
    assert xbrl.series(QUARTERS, "revenue_q", "2023-11-02") == [
        ("2023-03-31", "2024-05-01", 11.0), ("2023-09-30", "2024-11-01", 12.0)]  # fmt: skip
    # A filing on the first date itself is read.
    assert xbrl.series(QUARTERS, "revenue_q", "2023-11-01") == [
        ("2023-03-31", "2024-05-01", 11.0), ("2023-09-30", "2023-11-01", 12.0),
        ("2023-12-31", "2024-02-15", 13.0)]  # fmt: skip
    year = [("2023-12-31", "2024-02-15", 50.0)]
    assert xbrl.series(QUARTERS, "revenue", "2023-02-16") == year
    assert xbrl.series(QUARTERS, "revenue", "2024-02-15") == year
    assert xbrl.series(QUARTERS, "revenue", "2024-02-16") == []


def test_a_windowed_cik_reads_no_filing_from_before_its_window(monkeypatch):
    def urlopen(request, timeout):
        body = EMPTY_SUBMISSIONS if "/submissions/" in request.full_url else QUARTERS
        return io.BytesIO(json.dumps(body).encode())

    monkeypatch.setattr(fetchers.urllib.request, "urlopen", urlopen)
    monkeypatch.setenv("SEC_USER_AGENT", "A client contact@example.org")
    fetch = fetchers.FETCHERS["sec-xbrl"]
    late = fetch("1@2023-11-02...revenue_q", "quarterly", None)
    assert late == []  # Q4 needs the nine months filed the day before
    late = fetch("1@2023-11-01...revenue_q", "quarterly", None)
    assert [(b.time[:10], b.values["value"]) for b in late] == [("2023-12-31", 13.0)]


def test_mrk_reads_its_eps_of_2007_that_merck_filed_after_the_merger(monkeypatch):
    # Merck filed it under Schering-Plough's CIK, and Old Merck's own file has none (#4333).
    def fact(end, filed, value):
        return {"start": f"{end[:4]}-01-01", "end": end, "filed": filed, "val": value}

    merck = [fact("2007-12-31", "2010-03-01", 1.49), fact("2008-12-31", "2010-03-01", 3.63)]
    schering = [fact("2007-12-31", "2009-10-29", -1.04), fact("2008-12-31", "2009-10-29", 1.07)]
    documents = {
        "0000310158": {"EarningsPerShareDiluted": {"units": {"USD/shares": schering + merck}}},
        "0000064978": {},
    }

    def urlopen(request, timeout):
        cik = request.full_url.rpartition("CIK")[2].removesuffix(".json")
        return io.BytesIO(json.dumps({"facts": {"us-gaap": documents[cik]}}).encode())

    monkeypatch.setattr(fetchers.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(fetchers, "_xbrl_cache", {})
    monkeypatch.setenv("SEC_USER_AGENT", "A client contact@example.org")
    registry = units.load()
    series = {
        source: fetchers.FETCHERS["sec-xbrl"](source.symbol, "quarterly", None)
        for s in registry.tickers["MRK"].sources if s.dataset == "sec-xbrl"
        for source in [Source("sec-xbrl", f"{s.symbol}.eps_diluted")]
    }  # fmt: skip
    known = datetime(2010, 3, 2, tzinfo=UTC).timestamp()
    bars = Data(registry, series).filed("MRK", "eps_diluted")
    assert [(b.time[:10], b.values) for b in bars] == [
        ("2007-12-31", {"value": 1.49, KNOWN: known}),
        ("2008-12-31", {"value": 3.63, KNOWN: known})]  # fmt: skip


def test_diluted_eps_has_direct_quarters_only():
    assert xbrl.quarters(QUARTERS, "eps_diluted_q") == [
        ("2023-03-31", "2023-05-01", 10.0), ("2023-03-31", "2024-05-01", 11.0),
        ("2023-09-30", "2023-11-01", 12.0)]  # fmt: skip


def test_a_shorter_period_filed_after_the_longer_is_not_used():
    late = [
        _flow("2023-01-01", "2023-06-30", "2023-08-01", 25.0),
        _flow("2023-01-01", "2023-03-31", "2023-09-01", 10.0),  # Q1 filed after six months
        {"end": "2023-06-30", "filed": "2023-08-01", "val": 9.0},  # no period: not a flow
    ]
    doc = {"facts": {"us-gaap": {"Revenues": {"units": {"USD": late}}}}}
    assert xbrl.quarters(doc, "revenue_q") == [("2023-03-31", "2023-09-01", 10.0)]


def test_the_annual_series_ignores_quarters_and_the_names_list_every_field():
    assert xbrl.series(QUARTERS, "revenue") == [("2022-12-31", "2023-02-15", 40.0),
                                                ("2023-12-31", "2024-02-15", 50.0)]  # fmt: skip
    quarterly = ("revenue_q", "eps_diluted_q", "dividends_per_share_q")
    assert (*xbrl.FIELDS, *quarterly, *xbrl.DERIVED) == xbrl.NAMES
    assert xbrl.ADDITIVE == ("revenue_q", "dividends_per_share_q")


def test_the_fetcher_reads_a_quarterly_field(monkeypatch):
    def urlopen(request, timeout):
        body = EMPTY_SUBMISSIONS if "/submissions/" in request.full_url else QUARTERS
        return io.BytesIO(json.dumps(body).encode())

    monkeypatch.setattr(fetchers.urllib.request, "urlopen", urlopen)
    monkeypatch.setenv("SEC_USER_AGENT", "A client contact@example.org")
    bars = sec_xbrl("320193.revenue_q", "quarterly", None)
    assert [b.values["value"] for b in bars] == [10.0, 11.0, 15.0, 12.0, 13.0]
    assert bars[-1].values[KNOWN] == fred_known("2024-02-15")


def test_a_quarter_is_80_to_100_days_and_a_file_with_no_us_gaap_has_none():
    edges = [
        _flow("2023-01-01", "2023-04-11", "2023-05-01", 1.0),  # 100 days: a quarter
        _flow("2023-01-01", "2023-04-12", "2023-05-02", 2.0),  # 101 days: not
        _flow("2023-01-01", "2023-03-22", "2023-05-03", 3.0),  # 80 days: a quarter
        _flow("2023-01-01", "2023-03-21", "2023-05-04", 4.0),
    ]  # 79 days: not
    doc = {"facts": {"us-gaap": {"Revenues": {"units": {"USD": edges}}}}}
    assert [v for _, _, v in xbrl.quarters(doc, "revenue_q")] == [3.0, 1.0]
    assert xbrl.quarters({"facts": {}}, "revenue_q") == []
    assert xbrl.quarters({}, "eps_diluted_q") == []


def test_a_shorter_period_filed_the_same_day_is_used():
    same = [
        _flow("2023-01-01", "2023-06-30", "2023-08-01", 25.0),
        _flow("2023-01-01", "2023-03-31", "2023-08-01", 10.0),
    ]  # Q1 in the same 10-Q
    doc = {"facts": {"us-gaap": {"Revenues": {"units": {"USD": same}}}}}
    assert xbrl.quarters(doc, "revenue_q") == [("2023-03-31", "2023-08-01", 10.0),
                                               ("2023-06-30", "2023-08-01", 15.0)]  # fmt: skip


def test_a_fractional_quarter_keeps_its_cents():
    cents = [
        _flow("2023-01-01", "2023-03-31", "2023-05-01", 0.24),
        _flow("2023-01-01", "2023-06-30", "2023-08-01", 0.49),
    ]  # dividends: Q2 is 0.25.
    doc = {
        "facts": {
            "us-gaap": {"CommonStockDividendsPerShareDeclared": {"units": {"USD/shares": cents}}}
        }
    }
    assert xbrl.quarters(doc, "dividends_per_share_q")[-1] == ("2023-06-30", "2023-08-01", 0.25)


def test_dividends_paid_fill_in_where_a_filing_tags_none_declared():
    declared = [_fact("2022-12-31", "2023-02-15", 1.00, "2022-01-01")]
    paid = [
        _fact("2022-12-31", "2023-02-15", 0.95, "2022-01-01"),  # declared wins the same filing
        _fact("2023-12-31", "2024-02-15", 1.10, "2023-01-01"),  # the only value for 2023
    ]
    concepts = {
        "CommonStockDividendsPerShareCashPaid": {"units": {"USD/shares": paid}},
        "CommonStockDividendsPerShareDeclared": {"units": {"USD/shares": declared}},
    }
    assert xbrl.facts({"facts": {"us-gaap": concepts}}, "dividends_per_share") == [
        ("2022-12-31", "2023-02-15", 1.00),
        ("2023-12-31", "2024-02-15", 1.10),
    ]


# The quality score's fields (#589)

QUALITY = {
    "facts": {
        "dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": [
            _fact("2024-10-18", "2024-11-01", 15_115_823_000)]}}},
        "us-gaap": {
            "EntityCommonStockSharesOutstanding": {"units": {"shares": [
                _fact("2024-10-18", "2024-11-01", 1.0)]}},  # not dei's: not read
            "WeightedAverageNumberOfDilutedSharesOutstanding": {"units": {
                "shares": [_fact("2024-09-28", "2024-11-01", 15_408_095_000, "2023-10-01")],
                "pure": [_fact("2024-09-28", "2024-11-01", 2.0, "2023-10-01")]}},
            "PaymentsToAcquireProductiveAssets": {"units": {"USD": [
                _fact("2024-09-28", "2024-11-01", 9.4, "2023-10-01")]}},
            "Depreciation": {"units": {"USD": [
                _fact("2024-09-28", "2024-11-01", 8.0, "2023-10-01")]}},
            "DepreciationAndAmortization": {"units": {"USD": [
                _fact("2024-09-28", "2024-11-01", 11.4, "2023-10-01")]}},
            "Assets": {"units": {"USD": [_fact("2024-09-28", "2024-11-01", 365.0)]}},
        },
    }
}  # fmt: skip


def test_a_concept_may_name_its_taxonomy_and_shares_are_read():
    assert xbrl.facts(QUALITY, "shares_outstanding") == [
        ("2024-10-18", "2024-11-01", 15_115_823_000.0)]  # fmt: skip
    assert xbrl.facts(QUALITY, "shares_diluted") == [
        ("2024-09-28", "2024-11-01", 15_408_095_000.0)]  # fmt: skip
    assert xbrl.facts({"facts": {"us-gaap": {}}}, "shares_outstanding") == []


def test_a_new_field_falls_back_in_order_of_preference():
    assert xbrl.facts(QUALITY, "capex") == [("2024-09-28", "2024-11-01", 9.4)]
    assert xbrl.facts(QUALITY, "depreciation") == [("2024-09-28", "2024-11-01", 11.4)]
    assert xbrl.facts(QUALITY, "assets") == [("2024-09-28", "2024-11-01", 365.0)]
    assert xbrl.facts(QUALITY, "net_income") == []


SHARES_PAY = {
    "facts": {
        "us-gaap": {
            "AllocatedShareBasedCompensationExpense": {"units": {"USD": [
                _fact("2023-12-31", "2024-02-02", 20.0, "2023-01-01"),
                _fact("2024-12-31", "2025-02-07", 23.0, "2024-01-01")]}},
            "ShareBasedCompensation": {"units": {"USD": [
                _fact("2024-12-31", "2025-02-07", 22.0, "2024-01-01"),
                _fact("2024-09-30", "2024-11-01", 16.0, "2024-01-01")]}},
        },
    }
}  # fmt: skip


def test_pay_in_shares_prefers_the_cash_flow_add_back_and_reads_years_only():
    # The add-back wins for 2024. The expense fills 2023, which has no add-back. The nine
    # months to September are not a year, so they are left out.
    assert xbrl.facts(SHARES_PAY, "share_based_compensation") == [
        ("2023-12-31", "2024-02-02", 20.0), ("2024-12-31", "2025-02-07", 22.0)]  # fmt: skip
    assert "share_based_compensation" in xbrl.NAMES


def test_the_quality_score_s_fields_are_named_and_the_fetcher_reads_them():
    assert {"assets", "cogs", "net_income", "depreciation", "capex", "short_term_investments",
            "cash", "short_term_debt", "taxes_payable", "liabilities", "retained_earnings",
            "operating_income", "pretax_income", "preferred_stock", "minority_interest",
            "shares_outstanding", "shares_diluted", "net_fixed_assets",
            "operating_cash_flow"} <= set(xbrl.NAMES)  # fmt: skip
    assert all(concepts for concepts, _ in xbrl.FIELDS.values())


def test_sec_xbrl_reuses_the_last_company_facts_file_and_clears_on_new_cik(sec):
    first = sec_xbrl("320193.revenue", "quarterly", None)
    second = sec_xbrl("0000320193.net_income", "quarterly", None)
    assert len(sec) == 2 and first and second == []
    sec_xbrl("789019.revenue", "quarterly", None)
    assert len(sec) == 4 and list(fetchers._xbrl_cache) == [789019]
    sec_xbrl("320193.revenue", "quarterly", None)
    assert len(sec) == 6 and list(fetchers._xbrl_cache) == [320193]


def test_tick_pull_clears_the_xbrl_cache_at_the_start_of_each_tick(sec, tmp_path):
    from open_familyoffice import tick

    store = Store(tmp_path)
    source = Source("sec-xbrl", "320193.revenue")
    needed = {(source, "daily"): "daily"}
    tick.pull(store, {"sec-xbrl": sec_xbrl}, needed, datetime(2026, 1, 1, tzinfo=UTC))
    assert len(sec) == 2 and 320193 in fetchers._xbrl_cache
    tick.pull(store, {"sec-xbrl": sec_xbrl}, needed, datetime(2026, 1, 2, tzinfo=UTC))
    assert len(sec) == 4


def test_a_failed_xbrl_pull_leaves_the_cache_unchanged(sec, monkeypatch):
    sec_xbrl("320193.revenue", "quarterly", None)
    monkeypatch.delenv("SEC_USER_AGENT", raising=False)
    with pytest.raises(FetchSkipped):
        sec_xbrl("789019.revenue", "quarterly", None)
    assert list(fetchers._xbrl_cache) == [320193]


# A proxy statement's pay-versus-performance table (#2695): Schwab's DEF 14A of 2026 tagged
# net income in thousands. A 10-K/A and an 8-K that recasts a year are kept.
def _form(fact, form):
    return {**fact, "form": form}


PROXY = {"facts": {"us-gaap": {"NetIncomeLoss": {"units": {"USD": [
    _fact("2024-12-31", "2025-02-27", 5_942e6, "2024-01-01"),
    _form(_fact("2024-12-31", "2026-04-06", 5_942e3, "2024-01-01"), "DEF 14A"),
    _form(_fact("2025-12-31", "2026-04-06", 8_852e3, "2025-01-01"), "DEFA14A"),
    _form(_fact("2025-12-31", "2026-04-07", 8_852e3, "2025-01-01"), "DEF 14C"),
    _form(_fact("2025-12-31", "2026-02-26", 8_852e6, "2025-01-01"), "10-K/A"),
    _form(_fact("2025-12-31", "2026-05-01", 8_800e6, "2025-01-01"), "8-K"),
    {"start": "2025-01-01", "end": "2025-12-31", "filed": "2026-06-01", "val": 8_700e6},
]}}}}}  # fmt: skip


def test_a_proxy_statement_s_fact_is_left_out_and_other_forms_are_kept():
    assert xbrl.facts(PROXY, "net_income") == [
        ("2024-12-31", "2025-02-27", 5_942e6),
        ("2025-12-31", "2026-02-26", 8_852e6),  # the 10-K/A
        ("2025-12-31", "2026-05-01", 8_800e6),  # an 8-K's recast
        ("2025-12-31", "2026-06-01", 8_700e6),  # a fact with no form
    ]


def test_a_proxy_statement_s_quarter_and_balance_are_left_out():
    rows = [_flow("2023-01-01", "2023-03-31", "2023-05-01", 10.0),
            _form(_flow("2023-01-01", "2023-03-31", "2024-04-01", 0.01), "PRE 14A"),
            _form(_flow("2023-01-01", "2023-06-30", "2024-04-01", 25.0), "DEF 14A")]  # fmt: skip
    doc = {"facts": {"us-gaap": {
        "Revenues": {"units": {"USD": rows}},
        "Assets": {"units": {"USD": [_fact("2023-12-31", "2024-02-01", 9.0),
                                     _form(_fact("2023-12-31", "2024-04-01", 0.009), "DEF 14A")]}},
    }}}  # fmt: skip
    assert xbrl.quarters(doc, "revenue_q") == [("2023-03-31", "2023-05-01", 10.0)]
    assert xbrl.facts(doc, "assets") == [("2023-12-31", "2024-02-01", 9.0)]


@pytest.mark.parametrize("end, filed, good", [
    ("2025-12-31", "2026-02-01", True), ("2026-02-01", "2026-02-01", True),
    ("2026-02-02", "2026-02-01", False), ("2027-07-17", "2026-07-23", False),
    ("20251231", "2026-02-01", False), ("soon", "2026-02-01", False)])  # fmt: skip
def test_a_period_is_reported_only_once_it_has_ended(end, filed, good):  # #4805
    assert xbrl.reported(end, filed) is good


def test_a_fact_of_a_period_that_had_not_ended_is_left_out():
    counts = [_fact("2027-07-17", "2026-07-23", 7e8), _fact("2026-04-17", "2026-04-23", 6e8)]
    sales = [_fact("2026-12-31", "2026-02-01", 9.0, "2026-01-01"),
             _fact("2025-12-31", "2026-02-01", 5.0, "2025-01-01"),
             _fact("2026-03-31", "2026-02-01", 2.0, "2026-01-01")]  # fmt: skip
    document = {"facts": {
        "dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": counts}}},
        "us-gaap": {"Revenues": {"units": {"USD": sales}}}}}  # fmt: skip
    assert xbrl.facts(document, "shares_outstanding") == [("2026-04-17", "2026-04-23", 6e8)]
    assert xbrl.facts(document, "revenue") == [("2025-12-31", "2026-02-01", 5.0)]
    assert xbrl.flows_of(document, ["Revenues"], "") == [
        ("2025-01-01", "2025-12-31", "2026-02-01", 5.0)]  # fmt: skip
    assert xbrl.quarters(document, "revenue_q") == []


# Cash, whose later concepts only stand in for the first (#2782)

CASH, OTHER_CASH, RESTRICTED, WITH_DISPOSALS, PLAIN = xbrl.FIELDS["cash"][0]


def _balance(field, concepts, since=""):
    """A balance's field of a file with these balances: (period end, filing date, value)."""
    facts = {name: {"units": {"USD": [_fact(*row) for row in rows]}}
             for name, rows in concepts.items()}  # fmt: skip
    return xbrl.facts({"facts": {"us-gaap": facts}}, field, since)


def _cash(concepts, since=""):
    return _balance("cash", concepts, since)


def test_cash_goes_on_under_the_restricted_total_when_a_company_changes_its_tag():
    # Emerson's cash, in millions. Its filings tag only the restricted total from 2022.
    assert _cash({
        CASH: [("2021-12-31", "2022-02-02", 4726)],
        RESTRICTED: [("2022-03-31", "2022-05-04", 6929), ("2026-09-30", "2026-11-09", 1806)],
    }) == [
        ("2021-12-31", "2022-02-02", 4726.0),
        ("2022-03-31", "2022-05-04", 6929.0),
        ("2026-09-30", "2026-11-09", 1806.0),
    ]  # fmt: skip


def test_the_restricted_total_of_older_year_ends_never_restates_cash():
    cash = [("2017-12-31", "2018-02-20", 90), ("2018-12-31", "2019-02-20", 100),
            ("2018-12-31", "2020-02-20", 100), ("2019-12-31", "2020-02-20", 110)]  # fmt: skip
    # The 10-K for 2019 gives the total for three more year-ends, and no cash for 2016 or 2017.
    total = [("2016-12-31", "2020-02-20", 85), ("2017-12-31", "2020-02-20", 95),
             ("2018-12-31", "2020-02-20", 105), ("2019-12-31", "2020-02-20", 115)]  # fmt: skip
    alone = [("2017-12-31", "2018-02-20", 90.0), ("2018-12-31", "2019-02-20", 100.0),
             ("2019-12-31", "2020-02-20", 110.0)]  # fmt: skip
    assert _cash({CASH: cash}) == _cash({CASH: cash, RESTRICTED: total}) == alone


def test_the_first_filing_with_only_the_total_leaves_the_years_that_have_cash():
    assert _cash({
        CASH: [("2018-12-31", "2019-02-20", 100)],
        RESTRICTED: [("2018-12-31", "2020-02-20", 105), ("2019-12-31", "2020-02-20", 115)],
    }) == [("2018-12-31", "2019-02-20", 100.0), ("2019-12-31", "2020-02-20", 115.0)]  # fmt: skip


def test_cash_that_comes_after_a_stand_in_restates_it_from_its_own_filing():
    # Gilead's 10-Qs of 2022 tag only the total, and its 10-Ks tag cash too.
    assert _cash({
        CASH: [("2022-09-30", "2023-02-22", 50), ("2022-12-31", "2023-02-22", 54)],
        RESTRICTED: [("2022-09-30", "2022-11-01", 49), ("2022-09-30", "2023-05-03", 48)],
    }) == [
        ("2022-09-30", "2022-11-01", 49.0),
        ("2022-09-30", "2023-02-22", 50.0),  # and the total of May 2023 comes too late
        ("2022-12-31", "2023-02-22", 54.0),
    ]  # fmt: skip


def test_the_stand_ins_of_cash_have_an_order_and_the_first_filing_of_each_counts():
    names = (CASH, OTHER_CASH, RESTRICTED, WITH_DISPOSALS, PLAIN)
    for n in range(len(names)):
        row = ("2020-03-31", "2020-05-01")
        assert _cash({name: [(*row, k)] for k, name in enumerate(names) if k >= n}) == [
            (*row, float(n))]  # fmt: skip


def test_the_order_of_the_facts_does_not_change_which_stand_ins_count():
    # The earliest filing of a period that gives cash decides, not the last one in the file.
    twice = [("2020-03-31", "2020-05-01", 7), ("2020-03-31", "2021-05-01", 7)]
    # The newest period with cash in a filing decides. So the total for 2018 doesn't count.
    years = [("2017-12-31", "2020-02-20", 1), ("2019-12-31", "2020-02-20", 3)]
    for step in (1, -1):
        assert _cash({CASH: twice[::step], RESTRICTED: [("2020-03-31", "2020-09-01", 9)]}) == [
            ("2020-03-31", "2020-05-01", 7.0)]  # fmt: skip
        assert _cash({CASH: years[::step], RESTRICTED: [("2018-12-31", "2020-02-20", 2)]}) == [
            ("2017-12-31", "2020-02-20", 1.0), ("2019-12-31", "2020-02-20", 3.0)]  # fmt: skip


def test_a_stand_in_counts_for_a_newer_period_than_the_cash_of_the_same_filing():
    assert _cash({
        CASH: [("2018-12-31", "2020-02-20", 100)],
        RESTRICTED: [("2019-12-31", "2020-02-20", 115)],
    }) == [("2018-12-31", "2020-02-20", 100.0), ("2019-12-31", "2020-02-20", 115.0)]  # fmt: skip


def test_a_share_count_of_a_million_is_read_and_one_share_less_is_not():  # #2532
    rows = [_fact("2023-12-31", "2024-02-01", xbrl.MIN_SHARES - 1),
            _fact("2024-12-31", "2025-02-01", xbrl.MIN_SHARES)]  # fmt: skip
    doc = {"facts": {"dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": rows}}}}}
    assert xbrl.facts(doc, "shares_outstanding") == [("2024-12-31", "2025-02-01", xbrl.MIN_SHARES)]


def test_cash_reads_no_stand_in_from_before_the_first_filing_date():
    rows = {RESTRICTED: [("2019-12-31", "2020-02-20", 1), ("2020-12-31", "2021-02-20", 2)]}
    assert _cash(rows, "2020-06-01") == [("2020-12-31", "2021-02-20", 2.0)]


def test_a_field_with_no_stand_ins_still_fills_an_older_period_from_a_later_concept():
    facts = {"LongTermDebtNoncurrent": [("2019-12-31", "2020-02-20", 5)],
             "LongTermDebt": [("2018-12-31", "2020-02-20", 4)]}  # fmt: skip
    doc = {"facts": {"us-gaap": {name: {"units": {"USD": [_fact(*row) for row in rows]}}
                                 for name, rows in facts.items()}}}  # fmt: skip
    assert xbrl.facts(doc, "long_term_debt") == [
        ("2018-12-31", "2020-02-20", 4.0), ("2019-12-31", "2020-02-20", 5.0)]  # fmt: skip


# The other fields with stand-ins, sums of concepts, and stale values (#5132)

NOW, LATER = ("2024-12-31", "2025-02-10"), ("2025-12-31", "2026-02-10")
LEASES = "LongTermDebtAndCapitalLeaseObligations"


def test_long_term_debt_goes_on_under_the_tag_with_leases():
    # Norfolk Southern's debt, in millions, before and after its change of tag (#2986).
    assert _balance("long_term_debt", {
        "LongTermDebtNoncurrent": [("2018-03-31", "2018-04-25", 10241)],
        LEASES: [("2018-06-30", "2018-07-25", 10250), ("2017-12-31", "2018-07-25", 9136)],
        LEASES + "IncludingCurrentMaturities": [("2018-06-30", "2018-07-25", 10850)],
    }) == [("2017-12-31", "2018-07-25", 9136.0), ("2018-03-31", "2018-04-25", 10241.0),
           ("2018-06-30", "2018-07-25", 10250.0)]  # fmt: skip


@pytest.mark.parametrize("field", sorted(xbrl_fields.STAND_INS))
def test_only_the_plain_concepts_of_a_field_fill_an_older_period_of_the_same_filing(field):
    concepts, flow = xbrl.FIELDS[field]
    assert 1 <= xbrl_fields.STAND_INS[field] < len(concepts)
    for k, concept in enumerate(concepts[1:], start=1):
        names = {concepts[0]: ("2025-12-31", 9)} | {
            name: ("2024-12-31", 4) for name in concept.split(xbrl_fields.SUM)
        }
        facts = {name: {"units": {"USD": [
            _fact(end, "2026-02-10", value) | ({"start": f"{end[:4]}-01-01"} if flow else {})]}}
            for name, (end, value) in names.items()}  # fmt: skip
        ends = [row[0] for row in xbrl.facts({"facts": {"us-gaap": facts}}, field)]
        plain = k < xbrl_fields.STAND_INS[field]
        assert ends == (["2024-12-31", "2025-12-31"] if plain else ["2025-12-31"]), concept


def test_short_term_debt_adds_commercial_paper_to_the_debt_due_within_a_year():
    paper, due = "CommercialPaper", "LongTermDebtCurrent"
    assert _balance("short_term_debt", {paper: [(*LATER, 5)], due: [(*LATER, 3)]}) == [
        (*LATER, 8.0)]  # fmt: skip
    assert _balance("short_term_debt", {due: [(*LATER, 3)]}) == [(*LATER, 3.0)]
    assert _balance("short_term_debt", {paper: [(*LATER, 5)]}) == []  # a part, not the total
    # The parts of two filings don't make a sum.
    late = ("2025-12-31", "2026-05-10")
    assert _balance("short_term_debt", {paper: [(*late, 5)], due: [(*LATER, 3)]}) == [(*LATER, 3.0)]
    whole = {"DebtCurrent": [(*LATER, 7)], paper: [(*LATER, 5)], due: [(*LATER, 3)]}
    assert _balance("short_term_debt", whole) == [(*LATER, 7.0)]


def test_pretax_income_is_the_us_part_plus_the_foreign_part_when_a_filing_has_no_total():
    stem = "IncomeLossFromContinuingOperationsBeforeIncomeTaxes"
    year = {"start": "2025-01-01"}
    parts = {stem + "Domestic": -2, stem + "Foreign": 11}
    facts = {name: {"units": {"USD": [_fact(*LATER, value) | year]}}
             for name, value in parts.items()}  # fmt: skip
    assert xbrl.facts({"facts": {"us-gaap": facts}}, "pretax_income") == [(*LATER, 9.0)]
    facts.pop(stem + "Foreign")
    assert xbrl.facts({"facts": {"us-gaap": facts}}, "pretax_income") == []


def _bars(*ends):
    return [Bar(f"{end}T00:00:00+00:00", {"value": 1.0}) for end in ends]


def test_a_value_is_stale_once_it_is_more_than_456_days_older_than_the_newest():
    new, edge, old = "2026-04-01", "2024-12-31", "2024-12-30"
    assert (date.fromisoformat(new) - date.fromisoformat(edge)).days == stale_facts.STALE_DAYS
    by_field = {"cash": _bars(old, new), "revenue": _bars(edge), "capex": _bars(old),
                "long_term_debt": _bars(old), "equity": []}  # fmt: skip
    assert stale_facts.fresh(by_field) == by_field | {"capex": ()}  # an old debt still counts
    assert stale_facts.fresh({"capex": _bars(old)}) == {"capex": _bars(old)}
    assert stale_facts.fresh({"capex": []}) == {"capex": []}
    assert stale_facts.fresh({}) == {}


def test_a_bar_with_no_value_makes_no_field_fresh_or_stale():
    other = Bar("2026-06-01T00:00:00+00:00", {"other": 1.0})
    by_field = {"capex": [*_bars("2020-12-31"), other], "revenue": _bars("2021-12-31")}
    assert stale_facts.fresh(by_field) == by_field
    by_field["cash"] = _bars("2025-12-31")
    assert stale_facts.fresh(by_field) == {"capex": (), "revenue": (), "cash": by_field["cash"]}


def test_a_rule_reads_no_bar_of_a_field_that_its_company_gave_up():
    clock = _bars("2025-12-31", "2026-04-01")
    edge, old = _bars("2020-12-31", "2024-12-31"), _bars("2020-12-31", "2024-12-30")
    assert stale_facts.current(edge, clock) is edge  # 456 days: the reader's cache needs the list
    assert stale_facts.current(old, clock) == ()
    assert stale_facts.current(old, []) is old  # no assets, so nothing dates the value
    assert stale_facts.current([], clock) == []
    back = [*old, *_bars("2026-04-01")]
    assert stale_facts.current(back, clock) is back  # it came back, with its history


def test_a_bar_with_no_value_dates_neither_the_field_nor_the_assets():
    empty = Bar("2026-04-01T00:00:00+00:00", {"other": 1.0})
    old, clock = _bars("2024-12-30"), _bars("2026-04-01")
    assert stale_facts.current([*old, empty], clock) == ()
    assert stale_facts.current(old, [*_bars("2024-12-30"), empty]) == [*old]
