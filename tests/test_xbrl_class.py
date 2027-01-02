"""Tests for class-dimensioned SEC XBRL facts and fallback concepts (#4565, #2723)."""

# Reads data: registry/corrections/equity-totals.json

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from open_familyoffice import fields as field_checks
from open_familyoffice import units
from open_familyoffice.data.filings import xbrl, xbrl_class
from open_familyoffice.data.markets import fetchers
from open_familyoffice.data.markets.fetchers import fred_known, sec_xbrl
from open_familyoffice.rules import greenwald, piotroski_reads
from open_familyoffice.store.records import KNOWN
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.strategies import Data
from open_familyoffice.strategies.own import XBRL, filed
from open_familyoffice.units import Registry, Source, Strategy, Ticker

INSTANCE_XML = b"""<?xml version="1.0" encoding="UTF-8"?>
<xbrli:xbrl
    xmlns:xbrli="http://www.xbrl.org/2003/instance"
    xmlns:xbrldi="http://xbrl.org/2006/xbrldi"
    xmlns:us-gaap="http://fasb.org/us-gaap/2025"
    xmlns:dei="http://xbrl.sec.gov/dei/2025"
    xmlns:brka="http://berkshirehathaway.com/2025">
  <xbrli:context id="c_a_yr">
    <xbrli:entity>
      <xbrli:identifier scheme="http://www.sec.gov/CIK">0001403161</xbrli:identifier>
      <xbrli:segment>
        <xbrldi:explicitMember dimension="us-gaap:StatementClassOfStockAxis"
            >us-gaap:CommonClassAMember</xbrldi:explicitMember>
      </xbrli:segment>
    </xbrli:entity>
    <xbrli:period>
      <xbrli:startDate>2025-10-01</xbrli:startDate>
      <xbrli:endDate>2026-09-30</xbrli:endDate>
    </xbrli:period>
  </xbrli:context>
  <xbrli:context id="c_a_q">
    <xbrli:entity>
      <xbrli:identifier scheme="http://www.sec.gov/CIK">0001403161</xbrli:identifier>
      <xbrli:segment>
        <xbrldi:explicitMember dimension="us-gaap:StatementClassOfStockAxis"
            >us-gaap:CommonClassAMember</xbrldi:explicitMember>
      </xbrli:segment>
    </xbrli:entity>
    <xbrli:period>
      <xbrli:startDate>2026-04-01</xbrli:startDate>
      <xbrli:endDate>2026-06-30</xbrli:endDate>
    </xbrli:period>
  </xbrli:context>
  <xbrli:context id="c_a_inst">
    <xbrli:entity>
      <xbrli:identifier scheme="http://www.sec.gov/CIK">0001403161</xbrli:identifier>
      <xbrli:segment>
        <xbrldi:explicitMember dimension="us-gaap:StatementClassOfStockAxis"
            >us-gaap:CommonClassAMember</xbrldi:explicitMember>
      </xbrli:segment>
    </xbrli:entity>
    <xbrli:period>
      <xbrli:instant>2026-10-29</xbrli:instant>
    </xbrli:period>
  </xbrli:context>
  <xbrli:context id="c_b_eq">
    <xbrli:entity>
      <xbrli:identifier scheme="http://www.sec.gov/CIK">0001067983</xbrli:identifier>
      <xbrli:segment>
        <xbrldi:explicitMember dimension="us-gaap:StatementClassOfStockAxis"
            >brka:EquivalentClassBMember</xbrldi:explicitMember>
      </xbrli:segment>
    </xbrli:entity>
    <xbrli:period>
      <xbrli:startDate>2025-01-01</xbrli:startDate>
      <xbrli:endDate>2025-12-31</xbrli:endDate>
    </xbrli:period>
  </xbrli:context>
  <xbrli:context id="c_undim">
    <xbrli:entity><xbrli:identifier scheme="x">1</xbrli:identifier></xbrli:entity>
    <xbrli:period>
      <xbrli:startDate>2025-10-01</xbrli:startDate>
      <xbrli:endDate>2026-09-30</xbrli:endDate>
    </xbrli:period>
  </xbrli:context>
  <xbrli:context id="c_two_dims">
    <xbrli:entity>
      <xbrli:identifier scheme="x">1</xbrli:identifier>
      <xbrli:segment>
        <xbrldi:explicitMember dimension="us-gaap:StatementClassOfStockAxis"
            >us-gaap:CommonClassAMember</xbrldi:explicitMember>
        <xbrldi:explicitMember dimension="us-gaap:OtherAxis"
            >us-gaap:OtherMember</xbrldi:explicitMember>
      </xbrli:segment>
    </xbrli:entity>
    <xbrli:period>
      <xbrli:startDate>2025-10-01</xbrli:startDate>
      <xbrli:endDate>2026-09-30</xbrli:endDate>
    </xbrli:period>
  </xbrli:context>
  <xbrli:context id="c_other_axis">
    <xbrli:entity>
      <xbrli:identifier scheme="x">1</xbrli:identifier>
      <xbrli:segment>
        <xbrldi:explicitMember dimension="us-gaap:StatementEquityComponentsAxis"
            >us-gaap:CommonClassAMember</xbrldi:explicitMember>
      </xbrli:segment>
    </xbrli:entity>
    <xbrli:period><xbrli:instant>2026-10-29</xbrli:instant></xbrli:period>
  </xbrli:context>
  <xbrli:context id="c_no_period">
    <xbrli:entity>
      <xbrli:identifier scheme="x">1</xbrli:identifier>
      <xbrli:segment>
        <xbrldi:explicitMember dimension="us-gaap:StatementClassOfStockAxis"
            >us-gaap:CommonClassAMember</xbrldi:explicitMember>
      </xbrli:segment>
    </xbrli:entity>
  </xbrli:context>
  <xbrli:context id="c_empty_period">
    <xbrli:entity>
      <xbrli:identifier scheme="x">1</xbrli:identifier>
      <xbrli:segment>
        <xbrldi:explicitMember dimension="us-gaap:StatementClassOfStockAxis"
            >us-gaap:CommonClassAMember</xbrldi:explicitMember>
      </xbrli:segment>
    </xbrli:entity>
    <xbrli:period/>
  </xbrli:context>
  <xbrli:context id="c_end_only">
    <xbrli:entity>
      <xbrli:identifier scheme="x">1</xbrli:identifier>
      <xbrli:segment>
        <xbrldi:explicitMember dimension="us-gaap:StatementClassOfStockAxis"
            >us-gaap:CommonClassAMember</xbrldi:explicitMember>
      </xbrli:segment>
    </xbrli:entity>
    <xbrli:period>
      <xbrli:endDate>2026-09-30</xbrli:endDate>
    </xbrli:period>
  </xbrli:context>
  <us-gaap:EarningsPerShareDiluted contextRef="c_a_yr">12.32</us-gaap:EarningsPerShareDiluted>
  <us-gaap:EarningsPerShareDiluted contextRef="c_end_only">7.77</us-gaap:EarningsPerShareDiluted>
  <us-gaap:EarningsPerShareDiluted contextRef="c_a_q">2.97</us-gaap:EarningsPerShareDiluted>
  <us-gaap:EarningsPerShareDiluted contextRef="c_undim">999.0</us-gaap:EarningsPerShareDiluted>
  <us-gaap:EarningsPerShareDiluted contextRef="c_two_dims">888.0</us-gaap:EarningsPerShareDiluted>
  <us-gaap:EarningsPerShareDiluted contextRef="c_a_yr">bad</us-gaap:EarningsPerShareDiluted>
  <us-gaap:EarningsPerShareDiluted contextRef="c_a_yr">NaN</us-gaap:EarningsPerShareDiluted>
  <us-gaap:WeightedAverageNumberOfDilutedSharesOutstanding contextRef="c_a_yr"
      >1907000000</us-gaap:WeightedAverageNumberOfDilutedSharesOutstanding>
  <dei:EntityCommonStockSharesOutstanding contextRef="c_a_inst"
      >1724473215</dei:EntityCommonStockSharesOutstanding>
  <dei:EntityCommonStockSharesOutstanding contextRef="c_other_axis"
      >9999999</dei:EntityCommonStockSharesOutstanding>
  <us-gaap:EarningsPerShareBasic contextRef="c_b_eq">31.04</us-gaap:EarningsPerShareBasic>
  <us-gaap:WeightedAverageNumberOfSharesOutstandingBasic contextRef="c_b_eq"
      >2157335139</us-gaap:WeightedAverageNumberOfSharesOutstandingBasic>
  <us-gaap:Revenues contextRef="c_a_yr">40000000000</us-gaap:Revenues>
</xbrli:xbrl>
"""


def _fact(end: str, filed_on: str, val: float, start: str | None = None) -> dict[str, object]:
    row: dict[str, object] = {"end": end, "filed": filed_on, "val": val, "form": "10-K"}
    return row | ({"start": start} if start else {})


# Fallback concepts in xbrl.FIELDS


def test_equity_falls_back_to_equity_including_noncontrolling_interest():
    doc = {
        "facts": {
            "us-gaap": {
                "StockholdersEquity": {"units": {"USD": [_fact("2011-09-30", "2011-11-18", 26.4)]}},
                "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest": {
                    "units": {
                        "USD": [
                            _fact("2011-09-30", "2011-11-18", 99.9),  # StockholdersEquity wins tie
                            _fact("2026-09-30", "2026-11-05", 36.1),
                        ]
                    }
                },
            }
        }
    }
    assert xbrl.facts(doc, "equity") == [
        ("2011-09-30", "2011-11-18", 26.4),
        ("2026-09-30", "2026-11-05", 36.1),
    ]


def test_eps_and_shares_diluted_fall_back_to_basic_when_diluted_absent():
    doc = {
        "facts": {
            "us-gaap": {
                "EarningsPerShareBasic": {
                    "units": {
                        "USD/shares": [_fact("2025-12-31", "2026-03-02", 31.04, "2025-01-01")]
                    }
                },
                "WeightedAverageNumberOfSharesOutstandingBasic": {
                    "units": {
                        "shares": [_fact("2025-12-31", "2026-03-02", 2157335139.0, "2025-01-01")]
                    }
                },
            }
        }
    }
    assert xbrl.facts(doc, "eps_diluted") == [("2025-12-31", "2026-03-02", 31.04)]
    assert xbrl.facts(doc, "shares_diluted") == [("2025-12-31", "2026-03-02", 2157335139.0)]


# Symbol formatting and parsing


def test_symbol_attaches_share_class_only_for_class_fields_and_before_window():
    assert xbrl.symbol("1403161", "eps_diluted", "A") == "1403161:A.eps_diluted"
    assert xbrl.symbol("1403161", "eps_diluted_q", "A") == "1403161:A.eps_diluted_q"
    assert xbrl.symbol("1403161", "shares_diluted", "A") == "1403161:A.shares_diluted"
    assert xbrl.symbol("1403161", "shares_outstanding", "A") == "1403161:A.shares_outstanding"
    assert xbrl.symbol("1403161", "equity", "A") == "1403161.equity"
    assert xbrl.symbol("1403161", "eps_diluted", None) == "1403161.eps_diluted"
    assert (
        xbrl.symbol("1652044@2015-07-01..", "eps_diluted", "A")
        == "1652044:A@2015-07-01...eps_diluted"
    )


def test_parse_symbol_accepts_plain_and_classed_and_rejects_bad():
    assert xbrl.parse_symbol("1403161.equity") == (1403161, None, "equity")
    assert xbrl.parse_symbol("1403161:A.eps_diluted") == (1403161, "A", "eps_diluted")
    with pytest.raises(ValueError, match=r"^'1403161\.bogus' is not <CIK>\.<field>"):
        xbrl.parse_symbol("1403161.bogus")
    with pytest.raises(ValueError, match=r"^'1403161:\.eps_diluted' has an empty share class$"):
        xbrl.parse_symbol("1403161:.eps_diluted")


# fields.share_class validation


def test_fields_share_class_accepts_uppercase_codes_and_rejects_invalid():
    path = Path("registry/tickers/V.yaml")
    assert field_checks.share_class(path, {}) is None
    assert field_checks.share_class(path, {"share_class": "A"}) == "A"
    assert field_checks.share_class(path, {"share_class": "B1"}) == "B1"
    for bad in ("a", "1A", "", 1, "A-1"):
        with pytest.raises(field_checks.RegistryError, match="share_class"):
            field_checks.share_class(path, {"share_class": bad})


# xbrl_class helpers and parser


def test_member_matches_accepts_common_and_equivalent_class_members():
    assert xbrl_class.member_matches("us-gaap:CommonClassAMember", "A")
    assert xbrl_class.member_matches("brka:EquivalentClassBMember", "B")
    assert not xbrl_class.member_matches("us-gaap:CommonClassBMember", "A")
    assert not xbrl_class.member_matches("v:CommonClassB1Member", "B")


def test_instance_name_prefers_htm_xml_and_skips_non_instances():
    assert (
        xbrl_class.instance_name(["v-20260930.xml", "v-20260930_htm.xml"]) == "v-20260930_htm.xml"
    )
    assert (
        xbrl_class.instance_name(
            [
                "FilingSummary.xml",
                "MetaLinks.xml",
                "R1.xml",
                "R12.xml",
                "v-20110930_cal.xml",
                "v-20110930.xml",
            ]
        )
        == "v-20110930.xml"
    )
    assert xbrl_class.instance_name(["FilingSummary.xml", "MetaLinks.xml", "R2.xml"]) is None


def test_class_concepts_maps_every_class_field_concept_and_unit():
    concepts = xbrl_class._class_concepts()
    assert concepts == {
        "EarningsPerShareDiluted": ("us-gaap", "EarningsPerShareDiluted", "USD/shares"),
        "EarningsPerShareBasic": ("us-gaap", "EarningsPerShareBasic", "USD/shares"),
        "WeightedAverageNumberOfDilutedSharesOutstanding": (
            "us-gaap",
            "WeightedAverageNumberOfDilutedSharesOutstanding",
            "shares",
        ),
        "WeightedAverageNumberOfSharesOutstandingBasic": (
            "us-gaap",
            "WeightedAverageNumberOfSharesOutstandingBasic",
            "shares",
        ),
        "EntityCommonStockSharesOutstanding": (
            "dei",
            "EntityCommonStockSharesOutstanding",
            "shares",
        ),
    }


def test_filings_filters_periodic_xbrl_and_since():
    pages = [
        {
            "form": ["10-K", "8-K", "10-Q", "10-K"],
            "filingDate": ["2025-11-06", "2026-01-10", "2026-07-29", "2024-11-01"],
            "isXBRL": [1, 1, 1, 0],
            "accessionNumber": [
                "0001-25-000001",
                "0001-26-000001",
                "0001-26-000002",
                "0001-24-000001",
            ],
        }
    ]
    assert xbrl_class.filings(pages, since="2025-11-06") == [
        ("2025-11-06", "10-K", "0001-25-000001"),
        ("2026-07-29", "10-Q", "0001-26-000002"),
    ]
    assert xbrl_class.filings(pages, since="2026-01-01") == [
        ("2026-07-29", "10-Q", "0001-26-000002"),
    ]


def test_parse_instance_extracts_only_requested_single_axis_class_facts():
    rows_a = xbrl_class.parse_instance(INSTANCE_XML, "A", "2026-11-05", "10-K")
    got_a = [
        (tax, concept, unit, fact["end"], fact["form"], fact["val"])
        for tax, concept, unit, fact in rows_a
    ]
    assert got_a == [
        ("us-gaap", "EarningsPerShareDiluted", "USD/shares", "2026-09-30", "10-K", 12.32),
        ("us-gaap", "EarningsPerShareDiluted", "USD/shares", "2026-06-30", "10-K", 2.97),
        (
            "us-gaap",
            "WeightedAverageNumberOfDilutedSharesOutstanding",
            "shares",
            "2026-09-30",
            "10-K",
            1907000000.0,
        ),
        (
            "dei",
            "EntityCommonStockSharesOutstanding",
            "shares",
            "2026-10-29",
            "10-K",
            1724473215.0,
        ),
    ]
    rows_b = xbrl_class.parse_instance(INSTANCE_XML, "B", "2026-03-02", "10-K")
    got_b = [(tax, concept, unit, fact["end"], fact["val"]) for tax, concept, unit, fact in rows_b]
    assert got_b == [
        ("us-gaap", "EarningsPerShareBasic", "USD/shares", "2025-12-31", 31.04),
        (
            "us-gaap",
            "WeightedAverageNumberOfSharesOutstandingBasic",
            "shares",
            "2025-12-31",
            2157335139.0,
        ),
    ]
    assert xbrl_class.parse_instance(INSTANCE_XML, "C", "2026-11-05", "10-K") == []


def test_document_reads_submissions_archive_and_skips_missing_instance():
    sub_main = {
        "filings": {
            "recent": {
                "form": ["10-K"],
                "filingDate": ["2026-11-05"],
                "isXBRL": [1],
                "accessionNumber": ["0001403161-26-000134"],
            },
            "files": [{"name": "CIK0001403161-submissions-001.json"}],
        }
    }
    sub_old = {
        "form": ["10-Q"],
        "filingDate": ["2025-07-29"],
        "isXBRL": [1],
        "accessionNumber": ["0001403161-25-000050"],
    }
    base = "https://www.sec.gov/Archives/edgar/data/1403161"
    responses = {
        "https://data.sec.gov/submissions/CIK0001403161.json": json.dumps(sub_main).encode(),
        "https://data.sec.gov/submissions/CIK0001403161-submissions-001.json": json.dumps(
            sub_old
        ).encode(),
        f"{base}/000140316125000050/index.json": json.dumps(
            {"directory": {"item": [{"name": "FilingSummary.xml"}]}}
        ).encode(),
        f"{base}/000140316126000134/index.json": json.dumps(
            {"directory": {"item": [{"name": "v-20260930_htm.xml"}]}}
        ).encode(),
        f"{base}/000140316126000134/v-20260930_htm.xml": INSTANCE_XML,
    }
    doc = xbrl_class.document(1403161, "A", lambda url: responses[url])
    assert (
        doc["facts"]["us-gaap"]["EarningsPerShareDiluted"]["units"]["USD/shares"][0]["form"]
        == "10-K"
    )
    assert xbrl.series(doc, "eps_diluted") == [("2026-09-30", "2026-11-05", 12.32)]
    assert xbrl.series(doc, "eps_diluted_q") == [("2026-06-30", "2026-11-05", 2.97)]
    assert xbrl.series(doc, "shares_diluted") == [("2026-09-30", "2026-11-05", 1907000000.0)]
    assert xbrl.series(doc, "shares_outstanding") == [("2026-10-29", "2026-11-05", 1724473215.0)]

    bad_main = {"filings": {"recent": {}, "files": [{"name": "../evil.json"}]}}
    with pytest.raises(ValueError, match="submissions"):
        xbrl_class._pages(1403161, lambda _url: json.dumps(bad_main).encode())

    no_files = {"filings": {"recent": {"form": []}}}
    assert xbrl_class._pages(1403161, lambda _url: json.dumps(no_files).encode()) == [{"form": []}]


def test_units_ticker_reads_share_class_and_a_share():
    base = {
        "name": "Visa Inc.",
        "market": "equities",
        "venue": "NYSE",
        "regulated": True,
        "currency": "USD",
        "sources": [{"dataset": "yahoo-finance", "symbol": "V"}],
        "share_class": "A",
    }
    parsed = units._ticker(Path("V.yaml"), base)
    assert parsed.share_class == "A"
    cn = {**base, "venue": "SSE", "currency": "CNY", "a_share": "main"}
    assert units._ticker(Path("600519.yaml"), cn).a_share == "main"


# Fetcher integration + caching + incremental last


def test_sec_xbrl_fetcher_uses_xbrl_class_caches_and_respects_last(monkeypatch):
    calls: list[tuple[int, str, str]] = []

    def fake_doc(cik: int, share_class: str, get: object, since: str = "") -> dict[str, object]:
        calls.append((cik, share_class, since))
        return {
            "facts": {
                "us-gaap": {
                    "EarningsPerShareDiluted": {
                        "units": {
                            "USD/shares": [_fact("2026-09-30", "2026-11-05", 12.32, "2025-10-01")]
                        }
                    },
                    "WeightedAverageNumberOfDilutedSharesOutstanding": {
                        "units": {
                            "shares": [
                                _fact("2026-09-30", "2026-11-05", 1907000000.0, "2025-10-01")
                            ]
                        }
                    },
                }
            }
        }

    fetchers.clear_xbrl()
    monkeypatch.setattr(xbrl_class, "document", fake_doc)
    bars1 = sec_xbrl("1403161:A.eps_diluted", "quarterly", None)
    bars2 = sec_xbrl("1403161:A.shares_diluted", "quarterly", None)
    assert calls == [(1403161, "A", "")]
    assert bars1 == [
        Bar("2026-09-30T00:00:00+00:00", {"value": 12.32, KNOWN: fred_known("2026-11-05")})
    ]
    assert bars2 == [
        Bar("2026-09-30T00:00:00+00:00", {"value": 1907000000.0, KNOWN: fred_known("2026-11-05")})
    ]

    sec_xbrl("1403161:A.eps_diluted", "quarterly", "2026-09-30T00:00:00+00:00", since="2020-01-01")
    assert calls[-1] == (1403161, "A", "2026-09-30")
    fetchers.clear_xbrl()


# Strategy / rule callers use xbrl.symbol with share_class


def test_own_filed_data_piotroski_and_greenwald_use_share_class_symbols(tmp_path, monkeypatch):
    ticker = Ticker(
        id="V",
        name="Visa Inc.",
        market="equities",
        venue="NYSE",
        regulated=True,
        currency="USD",
        sources=(
            Source("yahoo-finance", "V"),
            Source("sec-xbrl", "1403161"),
            Source("sec-edgar", "1403161"),
        ),
        share_class="A",
    )
    strategy = Strategy(
        id="test-s",
        name="Test",
        description="Test",
        horizon="monthly",
        status="prelive",
        tickers=("V",),
        datasets=(),
        rule={
            "inputs": [
                {"filed": {"field": "eps_diluted"}},
                {"filed": {"field": "equity"}},
                {"earnings": {"field": "sue"}},
            ]
        },
    )
    reg = Registry(
        datasets={}, tickers={"V": ticker}, strategies={"test-s": strategy}, portfolios={}
    )
    needed = filed(reg, strategy)
    assert Source(XBRL, "1403161:A.eps_diluted") in needed
    assert Source(XBRL, "1403161:A.eps_diluted_q") in needed
    assert Source(XBRL, "1403161.equity") in needed

    eps_bar = Bar("2026-09-30T00:00:00+00:00", {"value": 12.32})
    eq_bar = Bar("2026-09-30T00:00:00+00:00", {"value": 36.1e9})
    data = Data(
        registry=reg,
        series={
            Source(XBRL, "1403161:A.eps_diluted"): [eps_bar],
            Source(XBRL, "1403161.equity"): [eq_bar],
        },
    )
    assert data.filed("V", "eps_diluted") == [eps_bar]
    assert data.filed("V", "equity") == [eq_bar]

    # Store-backed screeners read the class-qualified share symbols.
    store = Store(tmp_path)
    now = datetime(2026, 12, 1, tzinfo=UTC)
    seen_p: list[Source] = []
    real_bars = piotroski_reads.bars_as_of

    def spy_bars(st: Store, source: Source, at: datetime, cache: object = None) -> list[Bar]:
        seen_p.append(source)
        return real_bars(st, source, at, cache)

    monkeypatch.setattr(piotroski_reads, "bars_as_of", spy_bars)
    assert piotroski_reads.screen(store, reg, ["V"], now)[0] == []
    assert Source(XBRL, "1403161:A.shares_outstanding") in seen_p
    assert Source(XBRL, "1403161:A.shares_diluted") in seen_p
    assert Source(XBRL, "1403161.equity") in seen_p

    seen_g: list[Source] = []
    real_as_of = store.as_of

    def spy_as_of(source: Source, at: datetime) -> list[Bar]:
        seen_g.append(source)
        return real_as_of(source, at)

    monkeypatch.setattr(store, "as_of", spy_as_of)
    assert greenwald.screen(store, reg, ["V"], now) == []
    assert Source(XBRL, "1403161:A.shares_outstanding") in seen_g
    assert Source(XBRL, "1403161:A.shares_diluted") in seen_g
    assert Source(XBRL, "1403161.equity") in seen_g


@pytest.mark.parametrize(
    ("end", "kept"),
    [
        ("2026-11-14", True),  # the day of the filing
        ("2026-11-15", False),
        ("2206-10-29", False),
        ("2026-13-01", False),
        ("20261029", False),
        ("", False),
        ("2026-10-29T00:00:00", True),
    ],
)
def test_a_fact_whose_period_ends_after_its_filing_is_left_out(end, kept):
    facts = b'<dei:EntityCommonStockSharesOutstanding contextRef="c_a_inst">5' + (
        b"</dei:EntityCommonStockSharesOutstanding></xbrli:xbrl>"
    )
    raw = INSTANCE_XML.replace(b"</xbrli:xbrl>", facts)
    raw = raw.replace(
        b"<xbrli:instant>2026-10-29</xbrli:instant>",
        f"<xbrli:instant>{end}</xbrli:instant>".encode(),
    )
    rows = xbrl_class.parse_instance(raw, "A", "2026-11-14", "10-K")
    ends = [f["end"] for _, name, _, f in rows if name == "EntityCommonStockSharesOutstanding"]
    assert (end in ends) is kept
    assert "2026-09-30" in [f["end"] for *_, f in rows]  # the other facts stay
