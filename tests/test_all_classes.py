"""Tests for a share count over every class of common stock (#2723)."""

from __future__ import annotations

import json
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from open_familyoffice import fields as field_checks
from open_familyoffice.data.filings import xbrl, xbrl_class
from open_familyoffice.rules import greenwald, piotroski_reads
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.strategies import Data
from open_familyoffice.strategies.own import XBRL, _xbrl_sources
from open_familyoffice.units import Registry, Source, Ticker, _ticker

COUNT = "EntityCommonStockSharesOutstanding"
CLASS = "us-gaap:StatementClassOfStockAxis"
ENTITY = "dei:LegalEntityAxis"
LATER = ("us-gaap:SubsequentEventTypeAxis", "us-gaap:SubsequentEventMember")
A, B = (CLASS, "us-gaap:CommonClassAMember"), (CLASS, "us-gaap:CommonClassBMember")
TOTAL = "1091667:ALL.shares_outstanding"


def _instance(*facts, concept=COUNT):
    """An instance document with one context for each ``(dimensions, date, text)``."""
    out = ['<x:xbrl xmlns:x="http://www.xbrl.org/2003/instance" xmlns:dei="urn:dei"',
           ' xmlns:d="http://xbrl.org/2006/xbrldi">']  # fmt: skip
    for n, (dimensions, day, text) in enumerate(facts):
        members = "".join(f'<d:explicitMember dimension="{axis}"> {member} </d:explicitMember>'
                          for axis, member in dimensions)  # fmt: skip
        out.append(f'<x:context id="c{n}"><x:entity><x:segment>{members}</x:segment></x:entity>'
                   f"<x:period><x:instant> {day} </x:instant></x:period></x:context>")  # fmt: skip
        out.append(f'<dei:{concept} contextRef="c{n}">{text}</dei:{concept}>')
    return "".join([*out, "</x:xbrl>"]).encode()


def _counts(*facts, code="ALL", **kwargs):
    """The dates and counts that the reader finds in a filing of 2026-11-06."""
    rows = xbrl_class.cover_counts(_instance(*facts, **kwargs), code, "2026-11-06", "10-Q")
    return [(row["end"], row["val"]) for *_, row in rows]


def test_the_classes_of_one_date_add_up():
    raw = _instance(([A], "2026-09-30", " 114454220 "), ([B], "2026-09-30", "1"))
    fact = {"end": "2026-09-30", "filed": "2026-11-06", "form": "10-Q", "val": 114454221.0}
    assert xbrl_class.cover_counts(raw, "ALL", "2026-11-06", "10-Q") == [
        ("dei", COUNT, "shares", fact)
    ]


@pytest.mark.parametrize(
    ("facts", "found"),
    [
        # A total beside the classes, as Nike gave until 2015, isn't added to them.
        ([([], "2026-09-30", "30"), ([A], "2026-09-30", "10"), ([B], "2026-09-30", "20")],
         [("2026-09-30", 30.0)]),
        ([([], "2026-09-30", "3010"), ([A], "2026-09-30", "1000"), ([B], "2026-09-30", "2000")],
         [("2026-09-30", 3000.0)]),  # a total that was rounded
        # Comcast's class A of 2009 has no class, and its other classes do.
        ([([], "2026-09-30", "99"), ([A], "2026-09-30", "10"), ([B], "2026-09-30", "20")],
         [("2026-09-30", 129.0)]),
        ([([], "2026-09-30", "10"), ([A], "2026-09-30", "10"), ([B], "2026-09-30", "20")],
         [("2026-09-30", 30.0)]),  # one class, given twice
        ([([A, LATER], "2026-09-30", "10"), ([B, LATER], "2026-09-30", "20")],  # Ford's 10-K
         [("2026-09-30", 30.0)]),
        ([([LATER], "2026-09-30", "30")], [("2026-09-30", 30.0)]),
        ([([], "2026-09-30", "30")], [("2026-09-30", 30.0)]),  # a filing with no classes
        ([([A], "2026-09-30", "10"), ([A], "2026-09-30", "10")], [("2026-09-30", 10.0)]),
        ([([A], "2026-09-30", "10"), ([B], "2026-10-15", "20")],  # each date by itself
         [("2026-09-30", 10.0), ("2026-10-15", 20.0)]),
        # A breakdown by another axis, alone or with the class, is not a class.
        ([([(ENTITY, "x:Partnership")], "2026-09-30", "7"), ([A], "2026-09-30", "10")],
         [("2026-09-30", 10.0)]),
        ([([A, (ENTITY, "x:Partnership")], "2026-09-30", "7")], []),
        ([([A], "2026-09-30", ""), ([B], "2026-09-30", "20")], []),
        ([([A], "2026-09-30", "bad")], []),
        ([([A], "2026-09-30", "inf"), ([B], "2026-09-30", "20")], []),
        ([([A], "2026-11-07", "10"), ([B], "2026-11-06", "20")], [("2026-11-06", 20.0)]),
    ],
)  # fmt: skip
def test_what_counts_as_a_class(facts, found):
    assert _counts(*facts) == found


UNITS = (CLASS, "blk:ExchangeableUnitsMember")
DILUTED = (CLASS, "blk:FullyDilutedSharesMember")
COMMON = (CLASS, "us-gaap:CommonStockMember")


@pytest.mark.parametrize(
    ("facts", "found"),
    [
        ([([COMMON], "2026-09-30", "10"), ([UNITS], "2026-09-30", "2"),
          ([DILUTED], "2026-09-30", "12")], [("2026-09-30", 10.0)]),
        ([([COMMON], "2026-09-30", "10"), ([], "2026-09-30", "12")], [("2026-09-30", 10.0)]),
        ([([], "2026-09-30", "10")], [("2026-09-30", 10.0)]),  # a cover with no classes
        ([([UNITS], "2026-09-30", "2")], []),
    ],
)  # fmt: skip
def test_common_leaves_out_the_units_and_their_total(facts, found):
    assert _counts(*facts, code="COMMON") == found


def test_a_class_with_no_name_is_a_count_with_no_class():
    raw = _instance(([(CLASS, "NAME")], "2026-09-30", "10")).replace(b"> NAME <", b"><")
    rows = xbrl_class.cover_counts(raw, "COMMON", "2026-11-06", "10-Q")
    assert [row["val"] for *_, row in rows] == [10.0]


def test_only_the_cover_count_is_read():
    assert _counts(([A], "2026-09-30", "10"), concept="EntityPublicFloat") == []


def test_a_count_with_no_date_or_no_context_is_left_out():
    raw = _instance(([A], "2026-09-30", "10"), ([B], "2026-09-30", "20"))
    lost = raw.replace(b'contextRef="c0"', b'contextRef="gone"')
    dateless = raw.replace(b"<x:instant> 2026-09-30 </x:instant>", b"", 1)
    bare = raw.replace(b' contextRef="c0"', b"")
    for changed in (lost, dateless, bare):
        rows = xbrl_class.cover_counts(changed, "ALL", "2026-11-06", "10-Q")
        assert [row["val"] for *_, row in rows] == [20.0]


def test_a_document_adds_the_classes_only_for_all():
    raw = _instance(([A], "2026-09-30", "114454220"), ([B], "2026-09-30", "1"))
    recent = {"form": ["10-Q"], "filingDate": ["2026-11-06"], "isXBRL": [1],
              "accessionNumber": ["0001091667-26-000134"]}  # fmt: skip
    folder = "https://www.sec.gov/Archives/edgar/data/1091667/000109166726000134"
    listing = {"directory": {"item": [{"name": "chtr_htm.xml"}]}}
    replies = {
        "https://data.sec.gov/submissions/CIK0001091667.json": json.dumps(
            {"filings": {"recent": recent}}).encode(),
        f"{folder}/index.json": json.dumps(listing).encode(),
        f"{folder}/chtr_htm.xml": raw,
    }  # fmt: skip
    everything = xbrl_class.document(1091667, "ALL", replies.__getitem__)
    one = xbrl_class.document(1091667, "A", replies.__getitem__)
    found = [xbrl.series(d, "shares_outstanding") for d in (everything, one)]
    facts = everything["facts"]["dei"][COUNT]["units"]["shares"]
    assert [fact["form"] for fact in facts] == ["10-Q"]
    assert found == [[("2026-09-30", "2026-11-06", 114454221.0)],
                     [("2026-09-30", "2026-11-06", 114454220.0)]]  # fmt: skip


@pytest.mark.parametrize(
    ("field", "share_class", "share_count", "name"),
    [
        ("shares_outstanding", None, "ALL", "9:ALL@2015-07-01...shares_outstanding"),
        ("shares_outstanding", "B", "ALL", "9:ALL@2015-07-01...shares_outstanding"),
        ("shares_outstanding", "B", None, "9:B@2015-07-01...shares_outstanding"),
        ("shares_outstanding", None, None, "9@2015-07-01...shares_outstanding"),
        ("shares_diluted", None, "ALL", "9@2015-07-01...shares_diluted"),
        ("shares_diluted", "B", "ALL", "9:B@2015-07-01...shares_diluted"),
        ("eps_diluted", None, "ALL", "9@2015-07-01...eps_diluted"),
        ("equity", "B", "ALL", "9@2015-07-01...equity"),
    ],
)
def test_share_count_changes_only_the_cover_counts_symbol(field, share_class, share_count, name):
    assert xbrl.symbol("9@2015-07-01..", field, share_class, share_count) == name


def test_the_field_is_checked_by_its_own_name():
    path = Path("registry/tickers/CHTR.yaml")
    assert field_checks.share_class(path, {"share_class": "A"}, "share_count") is None
    assert field_checks.share_class(path, {"share_count": "ALL"}, "share_count") == "ALL"
    with pytest.raises(field_checks.RegistryError, match="CHTR.yaml: share_count 'all' must be"):
        field_checks.share_class(path, {"share_count": "all"}, "share_count")


def _charter(**fields):
    """Charter's ticker, read from its fields."""
    base = {"name": "Charter", "market": "equities", "venue": "NASDAQ", "regulated": True,
            "currency": "USD",
            "sources": [{"dataset": "yahoo-finance", "symbol": "CHTR"},
                        {"dataset": "sec-xbrl", "symbol": "1091667"}]}  # fmt: skip
    return _ticker(Path("registry/tickers/CHTR.yaml"), base | fields)


def test_a_ticker_names_the_classes_it_counts():
    ticker = _charter(share_count="ALL")
    assert (ticker.share_count, ticker.share_class) == ("ALL", None)
    assert _charter().share_count is None


def test_the_fields_beside_it_are_still_read():
    fee = {"percent": 1.5, "source": "https://example.com/fees", "checked": date(2026, 12, 27)}
    assert _charter(borrow=fee).borrow.rate == pytest.approx(0.015)
    assert _charter().borrow is None
    london = _charter(market="real estate", currency="GBX", uk_reit=True)
    assert (london.uk_reit, _charter().uk_reit) == (True, False)


def _registry(ticker: Ticker) -> Registry:
    """A registry with one ticker."""
    return Registry(datasets={}, tickers={ticker.id: ticker}, strategies={}, portfolios={})


def test_every_reader_asks_for_the_total(tmp_path, monkeypatch):
    registry = _registry(_charter(share_count="ALL"))
    sources = _xbrl_sources(registry, ["CHTR"], ["equity", "shares_outstanding"])
    assert sources == [Source(XBRL, "1091667.equity"), Source(XBRL, TOTAL)]
    bar = Bar("2026-09-30T00:00:00+00:00", {"value": 114454222.0})
    data = Data(registry=registry, series={Source(XBRL, TOTAL): [bar]})
    assert data.filed("CHTR", "shares_outstanding") == [bar]

    seen: list[str] = []

    def spy(_store, source, *_):
        seen.append(source.symbol)
        return []

    monkeypatch.setattr(piotroski_reads, "bars_as_of", spy)
    monkeypatch.setattr(Store, "as_of", spy)
    now = datetime(2026, 12, 1, tzinfo=UTC)
    for screen in (piotroski_reads.screen, greenwald.screen):
        seen.clear()
        screen(Store(tmp_path), registry, ["CHTR"], now)
        assert TOTAL in seen
        assert "1091667.shares_outstanding" not in seen
        assert "1091667.shares_diluted" in seen


def test_unreadable_class_loses_only_the_total_for_its_date():
    facts = [([COMMON], "2026-09-30", "1e9"), ([B], "2026-09-30", "bad"),
             ([A], "2026-10-01", "10")]  # fmt: skip
    assert _counts(*facts) == [("2026-10-01", 10)]
    assert _counts(*facts, code="COMMON") == [("2026-09-30", 1e9)]
