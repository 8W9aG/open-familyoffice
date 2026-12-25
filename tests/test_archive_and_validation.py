"""Regression tests for archive bounds, SEC identifier checks, and finite/time validation."""

from __future__ import annotations

import gzip
import io
import json
import math
import time
import urllib.error
import zipfile
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice.data.filings import filings, holdings, insiders, spincos, spinoffs
from open_familyoffice.data.macro import gdelt, wikipedia
from open_familyoffice.data.markets import fetchers, french_library, web
from open_familyoffice.storage import edgar_pages
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Registry, Source


def _make_zip(
    entries: dict[str, bytes],
    compression: int = zipfile.ZIP_DEFLATED,
) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=compression) as archive:
        for name, body in entries.items():
            archive.writestr(name, body)
    return buf.getvalue()


def test_web_bounded_reads_and_lines(monkeypatch):
    monkeypatch.setattr(web, "CHUNK", 4)
    assert web.read_bounded(io.BytesIO(b"abcdefgh"), "test", 8) == b"abcdefgh"
    sizes: list[int] = []

    class _Tracked(io.BytesIO):
        def read(self, size: int | None = -1) -> bytes:
            sizes.append(size if size is not None else -1)
            return super().read(size)

    with pytest.raises(ValueError, match="test is over 5 bytes"):
        web.read_bounded(_Tracked(b"0123456789"), "test", 5)
    assert sizes == [4, 2]

    assert list(web.read_lines(io.BytesIO(b"a\nb\nc"), "lines", 5)) == [b"a\n", b"b\n", b"c"]
    assert list(web.read_lines(io.BytesIO(b"a\nb\n"), "lines", 4)) == [b"a\n", b"b\n"]
    with pytest.raises(ValueError, match="lines exceeds 5 bytes"):
        list(web.read_lines(io.BytesIO(b"abcdef"), "lines", 5))


def test_web_unzip_and_gunzip_enforce_codec_and_caps():
    raw_zip = _make_zip({"a.txt": b"x" * 20}, zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(io.BytesIO(raw_zip)) as archive:
        assert web.unzip(archive, "a.txt", "item", 20) == b"x" * 20
        with pytest.raises(ValueError, match="item is over 19 bytes"):
            web.unzip(archive, "a.txt", "item", 19)

    stored_zip = _make_zip({"a.txt": b"ok"}, zipfile.ZIP_STORED)
    with zipfile.ZipFile(io.BytesIO(stored_zip)) as archive:
        assert web.unzip(archive, "a.txt", "stored", 2) == b"ok"

    bz2_zip = _make_zip({"a.txt": b"ok"}, zipfile.ZIP_BZIP2)
    with (
        zipfile.ZipFile(io.BytesIO(bz2_zip)) as archive,
        pytest.raises(ValueError, match="unsupported zip compression"),
    ):
        web.unzip(archive, "a.txt", "bz2", 100)

    gz = gzip.compress(b"y" * 50)
    assert web.gunzip(gz, "gz", 50) == b"y" * 50
    with pytest.raises(ValueError, match="gz is over 49 bytes"):
        web.gunzip(gz, "gz", 49)


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf")])
def test_store_rejects_non_finite_values(tmp_path, bad):
    store = Store(tmp_path)
    src = Source("yahoo-finance", "SPY")
    now = datetime(2026, 12, 1, tzinfo=UTC)
    with pytest.raises(ValueError, match="non-finite"):
        store.record(src, [Bar("2026-12-01T00:00:00+00:00", {"close": bad})], now)
    assert store.bars(src) == []
    with pytest.raises(ValueError):
        store._append(tmp_path / "x.jsonl", {"v": bad})
    store._append(tmp_path / "sorted.jsonl", {"z": 1, "a": 2})
    assert (tmp_path / "sorted.jsonl").read_text(encoding="utf-8") == '{"a": 2, "z": 1}\n'

    # Recording an earlier KNOWN vintage on an hourly horizon deduplicates against hourly records.
    t0 = "2026-12-01T10:00:00+00:00"
    v1 = Bar(t0, {"v": 1.0, "known": 100.0})
    v2 = Bar(t0, {"v": 2.0, "known": 200.0})
    assert store.record(src, [v1], now, "hourly") == (1, 0)
    assert store.record(src, [v2], now, "hourly") == (0, 1)
    assert store.record(src, [v1], now, "hourly") == (0, 0)


def test_gdelt_validation_and_bounds(tmp_path, monkeypatch):
    assert gdelt.gcam("wc:10,c6.4:nan,c6.5:inf,c6.6:-inf,c5.32:2") == {"wc": 10.0, "c5.32": 2.0}

    raw_zip = _make_zip({"batch.csv": b"a\tb\n\nc\td\n"})
    assert gdelt.rows(raw_zip) == [["a", "b"], ["c", "d"]]

    monkeypatch.setattr(gdelt, "MAX_CSV", 5)
    with pytest.raises(ValueError, match="gdelt is over 5 bytes"):
        gdelt.rows(raw_zip)

    bz2_zip = _make_zip({"batch.csv": b"a\tb\n"}, zipfile.ZIP_BZIP2)
    with pytest.raises(ValueError, match="unsupported zip compression"):
        gdelt.rows(bz2_zip)

    class _Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *_a):
            return False

    monkeypatch.setattr(gdelt.time, "sleep", lambda _s: None)
    monkeypatch.setattr(gdelt.urllib.request, "urlopen", lambda _r, timeout=120: _Resp(b"012345"))
    monkeypatch.setattr(gdelt, "MAX_ZIP", 5)
    with pytest.raises(ValueError, match="over 5 bytes"):
        gdelt.fetch("http://data.gdeltproject.org/gdeltv2/test.zip")

    now = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)
    future = now + gdelt.FUTURE_GRACE + timedelta(minutes=15)
    stamp = future.strftime("%Y%m%d%H%M%S")
    listing = f"123 abc http://data.gdeltproject.org/gdeltv2/{stamp}.gkg.csv.zip\n".encode()
    with pytest.raises(ValueError, match="in the future"):
        gdelt.pull(Store(tmp_path), Registry({}, {}, {}, {}), lambda _u: listing, now)
    edge = (now + gdelt.FUTURE_GRACE).strftime("%Y%m%d%H%M%S")  # just within the grace

    def edge_get(url):
        if url == gdelt.LATEST:
            return f"1 a http://data.gdeltproject.org/gdeltv2/{edge}.gkg.csv.zip\n".encode()
        raise urllib.error.HTTPError(url, 404, "x", {}, None)

    found = gdelt.pull(Store(tmp_path / "edge"), Registry({}, {}, {}, {}), edge_get, now)
    assert found["missing"] == 1


def test_spinoffs_and_spincos_sec_checks_and_caps(monkeypatch):
    assert spinoffs.check_name("0000320193-25-000079", spinoffs.ACCESSION, "accession")
    with pytest.raises(ValueError, match="unexpected SEC accession"):
        spinoffs.check_name("../evil", spinoffs.ACCESSION, "accession")
    with pytest.raises(ValueError, match="unexpected SEC document"):
        spinoffs.check_name("../x?a=1", spinoffs.DOCUMENT, "document")
    with pytest.raises(ValueError, match="unexpected SEC submissions"):
        spinoffs.check_name("../CIK1.json", spinoffs.SUBMISSION, "submissions")

    monkeypatch.setattr(web, "MAX_PAGES", 2)
    page = json.dumps({"hits": {"total": {"value": 999}, "hits": [{"_source": {"ciks": ["1"]}}]}})
    with pytest.raises(ValueError, match=r"^sec-efts: no short page"):
        spinoffs._efts_window(lambda _u: page.encode(), "q", date(2025, 1, 1), date(2025, 1, 1))

    gz = gzip.compress(b"10-12B  Name  123  2025-01-01  edgar/data/123/x.txt\n" * 10)
    monkeypatch.setattr(web, "MAX_BYTES", 20)
    with pytest.raises(ValueError, match="form.gz is over 20 bytes"):
        spinoffs.index_filers(lambda _u: gz, date(2025, 1, 1), date(2025, 1, 1))

    # Bad exhibit name in directory listing is rejected.
    bad_listing = json.dumps({"directory": {"item": [{"name": "../ex-99.1?x=1"}]}}).encode()
    with pytest.raises(ValueError, match="unexpected SEC document"):
        spinoffs.document(123, "0000320193-25-000079", lambda _u: bad_listing)

    bad_sub = json.dumps(
        {
            "filings": {
                "recent": {
                    "form": [],
                    "filingDate": [],
                    "acceptanceDateTime": [],
                    "accessionNumber": [],
                    "primaryDocument": [],
                },
                "files": [{"name": "../bad.json"}],
            }
        }
    ).encode()
    with pytest.raises(ValueError, match="unexpected SEC submissions"):
        spinoffs.spinco(123, lambda _u: bad_sub)
    with pytest.raises(ValueError, match="unexpected SEC submissions"):
        spincos.symbol(123, lambda _u: bad_sub)


def test_insiders_validation_and_codec_cap():
    assert insiders._number("nan") == 0.0
    assert insiders._number("inf") == 0.0
    assert insiders._number("-inf") == 0.0
    assert insiders._number("12.5") == 12.5

    bz2_zip = _make_zip({"SUBMISSION.tsv": b"a\n"}, zipfile.ZIP_BZIP2)
    with pytest.raises(ValueError, match="unsupported zip compression"):
        insiders.filings(bz2_zip)

    bad_extra = json.dumps(
        {
            "filings": {
                "recent": {},
                "files": [{"filingTo": "2026-12-31", "name": "../other.json"}],
            }
        }
    ).encode()
    with pytest.raises(ValueError, match="unexpected SEC submissions"):
        edgar_pages.pages(320193, "2026-01-01", lambda _u: bad_extra)

    bad_acc = json.dumps(
        {
            "filings": {
                "recent": {
                    "form": ["4"],
                    "filingDate": ["2026-06-01"],
                    "acceptanceDateTime": ["2026-06-01T20:00:00Z"],
                    "accessionNumber": ["../bad"],
                    "primaryDocument": ["doc.xml"],
                },
                "files": [],
            }
        }
    ).encode()
    with pytest.raises(ValueError, match="unexpected SEC accession"):
        insiders.from_filings(320193, {(2026, 2)}, lambda _u: bad_acc, "2026-04-01")

    mismatched = json.dumps(
        {
            "filings": {
                "recent": {
                    "form": ["4"],
                    "filingDate": [],
                    "acceptanceDateTime": [],
                    "accessionNumber": [],
                    "primaryDocument": [],
                },
                "files": [],
            }
        }
    ).encode()
    with pytest.raises(ValueError):
        insiders.from_filings(320193, {(2026, 2)}, lambda _u: mismatched, "2026-04-01")


def test_holdings_linear_catalog_newline_free_cap_and_finite_numbers(monkeypatch):
    assert holdings._number("nan") == 0.0
    assert holdings._number("inf") == 0.0
    assert holdings._number("42") == 42.0

    holdings.clear()
    # Pathological repeated form13f token without .zip must stay linear-time, and '..' is skipped.
    evil = (
        '<a href="/files/' + ("form13f" * 4000) + '">x</a>'
        '<a href="/files/../2024q1_form13f.zip">bad</a>'
        '<a href="/files/other.zip">other</a>'
        '<a href="/files/d/2024q1_form13f.zip">ok</a>'
    ).encode()
    t0 = time.thread_time()
    found = holdings.catalog(lambda _u: evil)
    assert time.thread_time() - t0 < 0.5
    assert found == [("2024-03-31", f"{holdings.SEC_ROOT}/files/d/2024q1_form13f.zip")]
    holdings.clear()

    # Newline-free INFOTABLE.tsv cannot bypass MAX_TABLE.
    header = "\t".join(holdings.INFO_COLS)
    z_raw = _make_zip({"INFOTABLE.tsv": (header + "A" * 500).encode()})
    monkeypatch.setattr(holdings, "MAX_TABLE", 100)
    with (
        zipfile.ZipFile(io.BytesIO(z_raw)) as archive,
        pytest.raises(ValueError, match="INFOTABLE.tsv exceeds 100 bytes"),
    ):
        holdings._scan_infotable(archive, "037833100", {})


def test_filings_clean_linear_time_on_unclosed_tables():
    doc = (
        b"<table><tr><td>2025</td><td>100</td></tr></table>"
        b"<table><tr><td>Risk Factors Heading</td></tr></table>"
        b"</table>" + (b"<table " * 4000) + b"tail words"
    )
    t0 = time.thread_time()
    cleaned = filings.clean(doc)
    assert time.thread_time() - t0 < 0.5
    assert "Risk Factors Heading" in cleaned
    assert "tail words" in cleaned
    assert "2025" not in cleaned


def test_french_fetchers_and_wikipedia_validation(monkeypatch):
    text = ",Mkt-RF\n20250102, 1.0\n20250103, NaN\n20250106, Inf\n"
    bars = french_library.french_bars(text, "Mkt-RF")
    assert len(bars) == 1 and math.isclose(bars[0].values["value"], 0.01)

    bz2_zip = _make_zip({"f.csv": text.encode()}, zipfile.ZIP_BZIP2)
    monkeypatch.setattr(
        french_library.urllib.request, "urlopen", lambda _u, timeout=60: io.BytesIO(bz2_zip)
    )
    with pytest.raises(ValueError, match="unsupported zip compression"):
        french_library.french("ff3.Mkt-RF", "daily", None)

    assert not fetchers._kept("Close", float("inf"))
    assert not fetchers._kept("Close", float("-inf"))
    assert fetchers._kept("Close", 10.0)

    monkeypatch.setenv("FRED_API_KEY", "k")
    monkeypatch.setattr(fetchers.api, "vintages", lambda _s, _k: ["2025-01-01"])
    monkeypatch.setattr(fetchers.api, "windows", lambda _v: [("2025-01-01", "2025-01-31")])
    monkeypatch.setattr(
        fetchers.api,
        "pages",
        lambda _s, _k, _a, _b: [
            {"date": "2025-01-02", "value": "NaN", "realtime_start": "2025-01-02"},
            {"date": "2025-01-03", "value": "1.5", "realtime_start": "2025-01-03"},
        ],
    )
    monkeypatch.setattr(fetchers.api, "merge", lambda rows: rows)
    fred_bars = fetchers.fred("DGS10", "daily", None)
    assert len(fred_bars) == 1 and fred_bars[0].values["value"] == 1.5

    monkeypatch.setenv("ALPHA_VANTAGE_API_KEY", "k")
    monkeypatch.setattr(web, "MAX_BYTES", 5)
    monkeypatch.setattr(
        fetchers.urllib.request, "urlopen", lambda _u, timeout=60: io.BytesIO(b'{"data":[]}')
    )
    with pytest.raises(ValueError, match="alpha-vantage: the reply is over 5 bytes"):
        fetchers.alpha_vantage("SPY", "daily", None)

    div_rows = [
        {"ex_dividend_date": "2025-01-02", "amount": "NaN"},
        {"ex_dividend_date": "2025-01-03", "amount": "1.25"},
    ]
    assert len(fetchers.dividend_bars(div_rows, None)) == 1

    # Wikipedia rejects NaN, Inf, negative views, and future dates.
    ok_item = [{"timestamp": "2026113000", "views": 0}]
    assert len(wikipedia.bars(ok_item, cutoff=date(2026, 11, 30))) == 1
    with pytest.raises(ValueError, match="exceeds"):
        wikipedia.bars([{"timestamp": "2026120200", "views": 10}], cutoff=date(2026, 12, 1))
    with pytest.raises(ValueError, match="invalid"):
        wikipedia.bars([{"timestamp": "2026113000", "views": -1}])
    with pytest.raises(ValueError, match="invalid"):
        wikipedia.bars([{"timestamp": "2026113000", "views": "NaN"}])
