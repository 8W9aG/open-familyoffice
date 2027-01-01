"""Tests for supplementing stale SEC companyfacts from newer 10-K/10-Q XMLs (#5089)."""

from __future__ import annotations

import io
import json

import pytest

from open_familyoffice.data.filings import xbrl, xbrl_recent
from open_familyoffice.data.markets import fetchers
from open_familyoffice.data.markets.fetchers import fred_known, sec_xbrl
from open_familyoffice.store.records import KNOWN

XML_HEADER = (
    '<x:xbrl xmlns:x="http://www.xbrl.org/2003/instance"'
    ' xmlns:us-gaap="http://fasb.org/us-gaap/2025"'
    ' xmlns:dei="http://xbrl.sec.gov/dei/2025"'
    ' xmlns:ext="http://example.com/20260930"'
    ' xmlns:d="http://xbrl.org/2006/xbrldi">'
)

SAMPLE_XML = (
    XML_HEADER
    + '<x:context id="c_exp"><x:entity><x:segment>'
    + '<d:explicitMember dimension="us-gaap:StatementClassOfStockAxis">'
    + "us-gaap:CommonClassAMember</d:explicitMember></x:segment></x:entity>"
    + "<x:period><x:instant>2026-09-30</x:instant></x:period></x:context>"
    + '<x:context id="c_typ"><x:entity><x:segment>'
    + '<d:typedMember dimension="ext:Axis"><ext:v>1</ext:v></d:typedMember>'
    + "</x:segment></x:entity>"
    + "<x:period><x:instant>2026-09-30</x:instant></x:period></x:context>"
    + '<x:context id="c_noperiod"></x:context>'
    + '<x:context id="c_halfperiod"><x:period><x:startDate>2026-07-01</x:startDate></x:period>'
    + "</x:context>"
    + '<x:context id="c_endonly"><x:period><x:endDate>2026-09-30</x:endDate></x:period>'
    + "</x:context>"
    + '<x:context id="c_inst"><x:period><x:instant> 2026-09-30 </x:instant></x:period></x:context>'
    + '<x:context id="c_dur"><x:period>'
    + "<x:startDate>2026-07-01</x:startDate><x:endDate>2026-09-30</x:endDate>"
    + "</x:period></x:context>"
    + '<x:context id="c_future"><x:period><x:instant>2026-11-10</x:instant></x:period></x:context>'
    + '<x:unit id="usd"><x:measure>iso4217:USD</x:measure></x:unit>'
    + '<x:unit id="sh"><x:measure>xbrli:shares</x:measure></x:unit>'
    + '<x:unit id="eps"><x:divide>'
    + "<x:unitNumerator><x:measure>iso4217:USD</x:measure></x:unitNumerator>"
    + "<x:unitDenominator><x:measure>xbrli:shares</x:measure></x:unitDenominator>"
    + "</x:divide></x:unit>"
    + '<x:unit id="eur"><x:measure>iso4217:EUR</x:measure></x:unit>'
    + '<x:unit id="empty"><x:measure></x:measure></x:unit>'
    # Filtered facts before valid facts so continue->break mutations fail
    + '<ext:Assets contextRef="c_inst" unitRef="usd">999</ext:Assets>'
    + '<us-gaap:UnknownConcept contextRef="c_inst" unitRef="usd">123</us-gaap:UnknownConcept>'
    + '<us-gaap:Assets contextRef="c_exp" unitRef="usd">111</us-gaap:Assets>'
    + '<us-gaap:Assets contextRef="c_typ" unitRef="usd">222</us-gaap:Assets>'
    + '<us-gaap:Assets contextRef="c_future" unitRef="usd">333</us-gaap:Assets>'
    + '<us-gaap:Assets contextRef="c_inst" unitRef="eur">444</us-gaap:Assets>'
    + '<us-gaap:Assets contextRef="c_inst" unitRef="empty">555</us-gaap:Assets>'
    + '<us-gaap:Assets contextRef="c_missing" unitRef="usd">666</us-gaap:Assets>'
    + '<us-gaap:Assets contextRef="c_inst" unitRef="usd">bad</us-gaap:Assets>'
    + '<us-gaap:Assets contextRef="c_inst" unitRef="usd">inf</us-gaap:Assets>'
    # Valid facts
    + '<dei:EntityCommonStockSharesOutstanding contextRef="c_inst" unitRef="sh">'
    + " 1655204519 </dei:EntityCommonStockSharesOutstanding>"
    + '<us-gaap:Assets contextRef="c_inst" unitRef="usd">2941271000000</us-gaap:Assets>'
    + '<us-gaap:EarningsPerShareDiluted contextRef="c_dur" unitRef="eps">2.85'
    + "</us-gaap:EarningsPerShareDiluted>"
    + '<us-gaap:GrossProfit contextRef="c_dur" unitRef="usd">12000000000</us-gaap:GrossProfit>'
    + "</x:xbrl>"
).encode()


def test_newest_periodic_reads_us_gaap_and_dei_and_ignores_ffd_and_non_periodic():
    assert xbrl_recent.newest_periodic({}) == ""
    assert xbrl_recent.newest_periodic({"facts": {}}) == ""
    doc = {
        "facts": {
            "ffd": {"Fee": {"units": {"USD": [{"filed": "2026-12-31", "form": "10-Q"}]}}},
            "us-gaap": {
                "Assets": {
                    "units": {
                        "USD": [
                            {"filed": "2026-04-30", "form": "10-Q"},
                            {"filed": "2026-02-20", "form": "10-K"},
                            {"filed": "2026-11-15", "form": "8-K"},
                            {"form": "10-Q"},
                        ]
                    }
                }
            },
            "dei": {
                "EntityCommonStockSharesOutstanding": {
                    "units": {"shares": [{"filed": "2026-05-01", "form": "10-Q"}]}
                }
            },
        }
    }
    assert xbrl_recent.newest_periodic(doc) == "2026-05-01"


def test_plain_contexts_rejects_partial_periods():
    import xml.etree.ElementTree as ET

    contexts = xbrl_recent._plain_contexts(ET.fromstring(SAMPLE_XML))
    assert contexts == {
        "c_inst": ("", "2026-09-30"),
        "c_dur": ("2026-07-01", "2026-09-30"),
        "c_future": ("", "2026-11-10"),
    }


def test_parse_instance_extracts_only_valid_undimensioned_facts():
    rows = xbrl_recent.parse_instance(SAMPLE_XML, "2026-11-05", "10-Q")
    assert rows == [
        (
            "dei",
            "EntityCommonStockSharesOutstanding",
            "shares",
            {"end": "2026-09-30", "filed": "2026-11-05", "form": "10-Q", "val": 1655204519.0},
        ),
        (
            "us-gaap",
            "Assets",
            "USD",
            {"end": "2026-09-30", "filed": "2026-11-05", "form": "10-Q", "val": 2941271000000.0},
        ),
        (
            "us-gaap",
            "EarningsPerShareDiluted",
            "USD/shares",
            {
                "start": "2026-07-01",
                "end": "2026-09-30",
                "filed": "2026-11-05",
                "form": "10-Q",
                "val": 2.85,
            },
        ),
        (
            "us-gaap",
            "GrossProfit",
            "USD",
            {
                "start": "2026-07-01",
                "end": "2026-09-30",
                "filed": "2026-11-05",
                "form": "10-Q",
                "val": 12000000000.0,
            },
        ),
    ]


def test_parse_instance_extracts_each_part_of_a_sum_of_concepts():
    def fact(name: str, value: int) -> str:
        return f'<us-gaap:{name} contextRef="c" unitRef="usd">{value}</us-gaap:{name}>'

    period = "<x:period><x:instant>2026-09-30</x:instant></x:period>"
    xml = (
        f'{XML_HEADER}<x:context id="c">{period}</x:context>'
        '<x:unit id="usd"><x:measure>iso4217:USD</x:measure></x:unit>'
        + fact("CommercialPaper", 40)
        + fact("LongTermDebtCurrent", 2)
        + "</x:xbrl>"
    ).encode()
    got = xbrl_recent.parse_instance(xml, "2026-11-05", "10-Q")
    assert {(taxonomy, concept) for taxonomy, concept, *_ in got} == {
        ("us-gaap", "CommercialPaper"),
        ("us-gaap", "LongTermDebtCurrent"),
    }


def test_parse_instance_returns_empty_when_no_plain_contexts():
    raw = (
        XML_HEADER
        + '<x:context id="c_exp"><x:entity><x:segment>'
        + '<d:explicitMember dimension="us-gaap:StatementClassOfStockAxis">'
        + "us-gaap:CommonClassAMember</d:explicitMember></x:segment></x:entity>"
        + "<x:period><x:instant>2026-09-30</x:instant></x:period></x:context>"
        + "</x:xbrl>"
    ).encode()
    assert xbrl_recent.parse_instance(raw, "2026-11-05", "10-Q") == []


def test_supplement_skips_when_document_has_no_periodic_facts():
    calls: list[str] = []
    doc: dict[str, object] = {"facts": {}}
    assert xbrl_recent.supplement(831001, doc, lambda url: calls.append(url) or b"") == 0
    assert calls == []


def test_supplement_skips_xml_fetches_when_companyfacts_is_up_to_date():
    doc = {
        "facts": {
            "us-gaap": {"Assets": {"units": {"USD": [{"filed": "2026-11-05", "form": "10-Q"}]}}}
        }
    }
    submissions = {
        "filings": {
            "recent": {
                "form": ["10-Q", "10-K"],
                "filingDate": ["2026-11-05", "2026-02-20"],
                "accessionNumber": ["0000831001-26-000056", "0000831001-26-000011"],
                "isXBRL": [1, 1],
            }
        }
    }
    calls: list[str] = []

    def get(url: str) -> bytes:
        calls.append(url)
        return json.dumps(submissions).encode()

    assert xbrl_recent.supplement(831001, doc, get) == 0
    assert calls == ["https://data.sec.gov/submissions/CIK0000831001.json"]


def test_supplement_appends_missing_filings_and_skips_missing_instance(monkeypatch):
    progress_calls: list[tuple[str, int]] = []
    steps: list[int] = []

    class FakeProgress:
        def __init__(self, label: str, total: int) -> None:
            progress_calls.append((label, total))

        def step(self) -> None:
            steps.append(1)

    monkeypatch.setattr(xbrl_recent, "Progress", FakeProgress)
    doc = {
        "facts": {
            "us-gaap": {
                "Assets": {
                    "units": {
                        "USD": [
                            {
                                "end": "2025-12-31",
                                "filed": "2026-02-20",
                                "form": "10-K",
                                "val": 2657202000000.0,
                            }
                        ]
                    }
                }
            }
        }
    }
    submissions = {
        "filings": {
            "recent": {
                "form": ["10-Q", "10-Q", "10-K"],
                "filingDate": ["2026-11-05", "2026-08-06", "2026-02-20"],
                "accessionNumber": [
                    "0000831001-26-000056",
                    "0000831001-26-000045",
                    "0000831001-26-000011",
                ],
                "isXBRL": [1, 1, 1],
            }
        }
    }
    responses = {
        "https://data.sec.gov/submissions/CIK0000831001.json": json.dumps(submissions).encode(),
        "https://www.sec.gov/Archives/edgar/data/831001/000083100126000045/index.json": json.dumps(
            {"directory": {"item": [{"name": "FilingSummary.xml"}]}}
        ).encode(),
        "https://www.sec.gov/Archives/edgar/data/831001/000083100126000056/index.json": json.dumps(
            {"directory": {"item": [{"name": "c-20260930_htm.xml"}]}}
        ).encode(),
        "https://www.sec.gov/Archives/edgar/data/831001/000083100126000056/c-20260930_htm.xml": (
            SAMPLE_XML
        ),
    }
    calls: list[str] = []

    def get(url: str) -> bytes:
        calls.append(url)
        return responses[url]

    assert xbrl_recent.supplement(831001, doc, get) == 2
    assert calls == list(responses)
    assert progress_calls == [("sec-xbrl 831001", 2)] and len(steps) == 2
    assert xbrl_recent.newest_periodic(doc) == "2026-11-05"
    assert xbrl.series(doc, "shares_outstanding") == [("2026-09-30", "2026-11-05", 1655204519.0)]
    assert xbrl.series(doc, "assets") == [
        ("2025-12-31", "2026-02-20", 2657202000000.0),
        ("2026-09-30", "2026-11-05", 2941271000000.0),
    ]
    assert xbrl.series(doc, "eps_diluted_q") == [("2026-09-30", "2026-11-05", 2.85)]


def test_sec_xbrl_supplements_stale_companyfacts_once_and_caches(monkeypatch):
    stale_cf = {
        "facts": {
            "dei": {
                "EntityCommonStockSharesOutstanding": {
                    "units": {
                        "shares": [
                            {
                                "end": "2026-01-31",
                                "filed": "2026-02-20",
                                "form": "10-K",
                                "val": 1750000000.0,
                            }
                        ]
                    }
                }
            }
        }
    }
    submissions = {
        "filings": {
            "recent": {
                "form": ["10-Q"],
                "filingDate": ["2026-11-05"],
                "accessionNumber": ["0000831001-26-000056"],
                "isXBRL": [1],
            }
        }
    }
    responses = {
        "https://data.sec.gov/api/xbrl/companyfacts/CIK0000831001.json": json.dumps(
            stale_cf
        ).encode(),
        "https://data.sec.gov/submissions/CIK0000831001.json": json.dumps(submissions).encode(),
        "https://www.sec.gov/Archives/edgar/data/831001/000083100126000056/index.json": json.dumps(
            {"directory": {"item": [{"name": "c-20260930_htm.xml"}]}}
        ).encode(),
        "https://www.sec.gov/Archives/edgar/data/831001/000083100126000056/c-20260930_htm.xml": (
            SAMPLE_XML
        ),
    }
    seen: list[str] = []

    def urlopen(request, timeout):
        seen.append(request.full_url)
        return io.BytesIO(responses[request.full_url])

    monkeypatch.setattr(fetchers.urllib.request, "urlopen", urlopen)
    monkeypatch.setenv("SEC_USER_AGENT", "A client contact@example.org")

    shares = sec_xbrl("831001.shares_outstanding", "quarterly", None)
    assets = sec_xbrl("831001.assets", "quarterly", None)
    assert seen == list(responses)
    assert shares[-1].values == {"value": 1655204519.0, KNOWN: fred_known("2026-11-05")}
    assert assets[-1].values == {"value": 2941271000000.0, KNOWN: fred_known("2026-11-05")}


def test_supplement_rejects_bad_accession_and_document_names():
    doc = {
        "facts": {
            "us-gaap": {"Assets": {"units": {"USD": [{"filed": "2026-02-20", "form": "10-K"}]}}}
        }
    }
    bad_acc = {
        "filings": {
            "recent": {
                "form": ["10-Q"],
                "filingDate": ["2026-11-05"],
                "accessionNumber": ["../bad"],
                "isXBRL": [1],
            }
        }
    }
    with pytest.raises(ValueError, match=r"\baccession\b"):
        xbrl_recent.supplement(831001, doc, lambda _url: json.dumps(bad_acc).encode())

    ok_acc = {
        "filings": {
            "recent": {
                "form": ["10-Q"],
                "filingDate": ["2026-11-05"],
                "accessionNumber": ["0000831001-26-000056"],
                "isXBRL": [1],
            }
        }
    }
    responses = {
        "https://data.sec.gov/submissions/CIK0000831001.json": json.dumps(ok_acc).encode(),
        "https://www.sec.gov/Archives/edgar/data/831001/000083100126000056/index.json": json.dumps(
            {"directory": {"item": [{"name": "../bad_htm.xml"}]}}
        ).encode(),
    }
    with pytest.raises(ValueError, match=r"\bdocument\b"):
        xbrl_recent.supplement(831001, doc, lambda url: responses[url])


def test_sec_xbrl_passes_all_arguments_to_xbrl_class(monkeypatch):
    seen: list[tuple[object, ...]] = []

    def fake_cached(cik, share_class, get, last, since):
        seen.append((cik, share_class, get, last, since))
        return {"facts": {}}

    monkeypatch.setattr(fetchers.xbrl_class, "cached_document", fake_cached)
    assert (
        sec_xbrl("1403161:A.eps_diluted", "quarterly", "2026-09-30T00:00:00+00:00", "2020-01-01")
        == []
    )
    assert seen == [(1403161, "A", fetchers._sec, "2026-09-30T00:00:00+00:00", "2020-01-01")]
