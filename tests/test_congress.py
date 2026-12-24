"""Trades that members of Congress disclose, from the House's and the Senate's sites (#814)."""

import io
import json
import urllib.error
import zipfile
from datetime import UTC, date, datetime
from pathlib import Path

import pytest
from click.testing import CliRunner

from open_familyoffice.data.filings import congress as c
from open_familyoffice.data.markets import web
from open_familyoffice.store.store import KNOWN, Store
from open_familyoffice.units import Source

NOW = datetime(2025, 12, 1, tzinfo=UTC)
HOUSE_ROWS = ("Washington, DC 20515 Name: Hon. A Member ID Owner Asset Transaction Type Date "
              "SP Alphabet Inc. - Class A (GOOGL) [OP] P 01/14/2025 01/14/2025 $250,001 - "
              "$500,000 F S : New D : Purchased 50 calls. Apple Inc. (AAPL) [ST] S (partial) "
              "12/31/2024 01/02/2025 $1,001 - $15,000 JT US Treasury Bill [GS] P 11/13/2025 "
              "11/14/2025 $50,001 - $100,000 DC Big Co (BIG.B) [ST] E 02/01/2025 02/03/2025 "
              "Over $50,000,000")  # fmt: skip
REPORT = c.Report("house", "A Member (CA11)", "20026590", "2025-02-14")


def _pdf(text: str) -> bytes:
    """A one-page PDF that shows ``text``, or no text when it is empty."""
    words = text.replace("(", r"\(").replace(")", r"\)")
    stream = f"BT /F1 10 Tf 20 700 Td ({words}) Tj ET".encode() if text else b""
    parts = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
             b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
             b"/Resources << /Font << /F1 5 0 R >> >> >>",
             b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
             b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]  # fmt: skip
    out, offsets = b"%PDF-1.4\n", []
    for n, part in enumerate(parts, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % n + part + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(parts) + 1)
    out += b"".join(b"%010d 00000 n \n" % o for o in offsets)
    return out + b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF" % (
        len(parts) + 1, xref)  # fmt: skip


def _index(*entries: tuple[str, str, str], first: str = "A") -> bytes:
    """A House index zip with the given (filing type, DocID, filing date) entries."""
    name = f"<First>{first}</First>" if first else "<First/>"
    members = "".join(
        f"<Member><Prefix>Hon.</Prefix><Last>Member</Last>{name}<Suffix/>"
        f"<FilingType>{kind}</FilingType><StateDst>CA11</StateDst><Year>2025</Year>"
        f"<FilingDate>{filed}</FilingDate><DocID>{doc}</DocID></Member>"
        for kind, doc, filed in entries)  # fmt: skip
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("2025FD.txt", "ignored")
        archive.writestr("2025FD.xml", f"<FinancialDisclosure>{members}</FinancialDisclosure>")
    return buffer.getvalue()


# Amounts, dates and the House


def test_amounts_and_dates():
    assert c.amount("$1,001 - $15,000") == (1001.0, 15000.0)
    assert c.amount("$15,001 \xad $50,000") == (15001.0, 50000.0)
    assert c.amount("$669.27") == (669.27, 669.27)
    assert c.amount("Over $50,000,000") == (50_000_000.0, 50_000_000.0)
    assert c.amount("Spouse/DC Over $1,000,000") == (1_000_000.0, 1_000_000.0)
    assert c._day("9/10/2025") == "2025-09-10" and c._day(" 09/10/2025 ") == "2025-09-10"


def test_the_house_index_gives_its_transaction_reports():
    raw = _index(("P", "20026590", "2/14/2025"), ("C", "1", "1/1/2025"),
                 ("P", "8220001", "3/1/2025"))  # fmt: skip
    found = c.house_reports(raw)
    assert found == [REPORT, c.Report("house", "A Member (CA11)", "8220001", "2025-03-01")]
    assert c.house_reports(_index(("P", "1", "1/1/2025"), first=""))[0].member == "Member (CA11)"


def test_an_oversized_house_index_is_refused(monkeypatch):
    monkeypatch.setattr(c, "MAX_INDEX", 10)
    with pytest.raises(ValueError, match="the House's index 2025FD.xml.*over 10 bytes"):
        c.house_reports(_index(("P", "1", "1/1/2025")))


def test_a_pdf_s_text_and_a_scan_s_none():
    assert "Apple Inc." in c.pdf_text(_pdf("Apple Inc. (AAPL) [ST]"))
    assert c.pdf_text(_pdf("")).strip() == ""


def test_house_rows_with_a_ticker_become_trades_with_their_owner():
    found = c.house_trades(HOUSE_ROWS, REPORT)
    assert [(t.owner, t.ticker, t.kind, t.side, t.traded, t.low, t.high) for t in found] == [
        ("spouse", "GOOGL", "option", "buy", "2025-01-14", 250_001.0, 500_000.0),
        ("self", "AAPL", "stock", "sell", "2024-12-31", 1001.0, 15000.0),
        ("child", "BIG.B", "stock", "exchange", "2025-02-01", 50_000_000.0, 50_000_000.0),
    ]  # fmt: skip
    assert all(t.report is REPORT for t in found)
    other = c.house_trades("Fund (FND) [MF] P 01/02/2025 01/03/2025 $1,001 - $15,000", REPORT)
    assert other[0].kind == "other" and other[0].owner == "self"
    first = c.house_trades("SP Fund (FND) [ST] P 01/02/2025 01/03/2025 $1,001 - $15,000", REPORT)
    assert first[0].owner == "spouse"  # an owner code at the very start of the text


def test_pre_2018_and_mangled_case_house_rows_parse_cleanly():
    pre_2018 = (
        "Washington, DC 20515 Name: Hon. A Member "
        "sP Hill International, Inc. (HIl) s 12/26/2013 12/30/2013 $15,001 - $50,000 "
        "JT Dunkin' Brands (DNKN)s 05/2/2014 5/2/2014 $1,001 - $15,000 "
        "DC Berkshire Hathaway (BRK.B)P 02/27/2015 02/27/2015 Spouse/DC Over $1,000,000 "
        "SP Medtronic plc (M DT)S 09/2/2015 09/2/2015 $15,001 \xad $50,000 "
        "Chubb Limited (Cb) [sT] s (partial) 04/11/2018 04/11/2018 $669.27 "
        "SP BTC (Bitcoin) [CT] P 12/23/2024 12/23/2024 $1,001 - $15,000 "
        "Apple Inc. (AAPl) [oP] p 03/22/2019 03/22/2019 $50,001 - $100,000"
    )
    found = c.house_trades(pre_2018, REPORT)
    assert [(t.owner, t.ticker, t.kind, t.side, t.traded, t.low, t.high) for t in found] == [
        ("spouse", "HIL", "stock", "sell", "2013-12-26", 15_001.0, 50_000.0),
        ("joint", "DNKN", "stock", "sell", "2014-05-02", 1_001.0, 15_000.0),
        ("child", "BRK.B", "stock", "buy", "2015-02-27", 1_000_000.0, 1_000_000.0),
        ("spouse", "MDT", "stock", "sell", "2015-09-02", 15_001.0, 50_000.0),
        ("self", "CB", "stock", "sell", "2018-04-11", 669.27, 669.27),
        # BTC (Bitcoin) is skipped, and its SP owner does not leak to AAPL.
        ("self", "AAPL", "option", "buy", "2019-03-22", 50_001.0, 100_000.0),
    ]
    # A 3-lowercase-letter mangled ticker still parses; 4 consecutive lowercase letters do not.
    row = "Co ({}) P 01/02/2015 01/02/2015 $1,001 - $15,000"
    assert c.house_trades(row.format("Abls"), REPORT)[0].ticker == "ABLS"
    assert c.house_trades(row.format("Abcd"), REPORT)[0].ticker == "ABCD"
    assert c.house_trades(row.format("Class"), REPORT) == []


# The Senate


class FakeOpener:
    """Answers each request from a table of paths, and records the requests."""

    def __init__(self, pages):
        self.pages, self.requests, self.timeouts = pages, [], []

    def open(self, request, timeout):
        self.requests.append(request)
        self.timeouts.append(timeout)
        path = request.full_url.removeprefix(c.SENATE)
        page = self.pages[path]
        return io.BytesIO(page if isinstance(page, bytes) else page.encode())


HOME = '<form><input name="csrfmiddlewaretoken" value="tok123"></form>'


def test_a_session_accepts_the_notice_and_sends_its_token():
    opener = FakeOpener({"/search/home/": HOME})
    session = c.Session(opener, gap=0)
    session.accept()
    assert session.token == "tok123" and opener.timeouts == [60, 60]
    get, post = opener.requests
    assert get.data is None and get.get_header("User-agent") == web.AGENT
    assert post.data == b"prohibition_agreement=1&csrfmiddlewaretoken=tok123"
    assert post.get_header("X-csrftoken") == "tok123"
    assert post.get_header("Referer") == c.SENATE + "/search/"
    assert c.Session(FakeOpener({"/search/home/": "no form"}), gap=0).token == ""
    bare = c.Session(FakeOpener({"/search/home/": "no form"}), gap=0)
    bare.accept()
    assert bare.token == ""
    assert c.Session().opener is not None  # one that keeps cookies
    odd = c.Session(FakeOpener({"/x/": b"caf\xe9"}), gap=0)
    assert odd.send("/x/") == "caf\ufffd"  # a byte that isn't UTF-8 is replaced


def _row(first, path, filed, words="Periodic Transaction Report"):
    return [first, "Member", f"{first} Member (Senator)",
            f'<a href="{path}" target="_blank">{words}</a>', filed]  # fmt: skip


class FakeSession:
    """The Senate's search in two pages, and each report's page."""

    token = "tok"

    def __init__(self, reports=None):
        self.forms, self.accepted, self.reports = [], False, reports or {}

    def accept(self):
        self.accepted = True

    def send(self, path, form=None):
        if path != "/search/report/data/":
            return self.reports[path]
        self.forms.append(form)
        rows = [_row("A", "/search/view/ptr/aa-1/", "02/14/2025"),
                _row("B", "/search/view/paper/bb-2/", "02/15/2025"),
                _row("C", "/search/view/ptr/cc-3/", "02/16/2025",
                     "Periodic Transaction Report (Amendment)"),
                ["D", "Member", "D", "<span>no link</span>", "02/17/2025"]]  # fmt: skip
        start = int(form["start"])
        return json.dumps({"recordsTotal": 4, "data": rows[start : start + 2]})


def test_the_senate_search_is_read_page_by_page():
    session = FakeSession()
    found = c.senate_reports(session, date(2025, 1, 1))
    assert [(r.member, r.report, r.filed, r.amendment, r.paper) for r in found] == [
        ("A Member", "/search/view/ptr/aa-1/", "2025-02-14", False, False),
        ("B Member", "/search/view/paper/bb-2/", "2025-02-15", False, True),
        ("C Member", "/search/view/ptr/cc-3/", "2025-02-16", True, False)]  # fmt: skip
    assert [f["start"] for f in session.forms] == ["0", "2"]
    assert session.forms[0] == {
        "start": "0", "length": str(c.PAGE), "report_types": "[11]", "filer_types": "[]",
        "submitted_start_date": "01/01/2025 00:00:00", "submitted_end_date": "",
        "candidate_state": "", "senator_state": "", "office_id": "", "first_name": "",
        "last_name": "", "csrfmiddlewaretoken": "tok"}  # fmt: skip


def test_the_senate_search_stops_after_its_most_pages(monkeypatch):
    monkeypatch.setattr(c, "MAX_PAGES", 1)
    session = FakeSession()
    assert len(c.senate_reports(session, date(2025, 1, 1))) == 2  # one page of two rows
    assert len(session.forms) == 1


def test_the_senate_search_stops_on_an_empty_page():
    class Empty(FakeSession):
        def send(self, path, form=None):
            return json.dumps({"recordsTotal": 9, "data": []})

    assert c.senate_reports(Empty(), date(2025, 1, 1)) == []


SENATE_TABLE = """<table><tr><th>#</th><th>Transaction Date</th><th>Owner</th><th>Ticker</th>
<th>Asset Name</th><th>Asset Type</th><th>Type</th><th>Amount</th><th>Comment</th></tr>
<tr><td>1</td><td>11/05/2026</td><td>Spouse</td><td><a href="x">NVDA</a></td><td>NVIDIA</td>
<td>Stock</td><td>Purchase</td><td>$1,001 - $15,000</td><td>--</td></tr>
<tr><td>2</td><td>11/06/2026</td><td>Self</td><td>--</td><td>A bond</td><td>Corporate Bond</td>
<td>Sale (Full)</td><td>$15,001 - $50,000</td><td>--</td></tr>
<tr><td>3</td><td>11/07/2026</td><td>Joint</td><td>MSFT</td><td>Microsoft</td>
<td>Stock Option</td><td>Sale (Partial)</td><td>$15,001 - $50,000</td><td>--</td></tr>
<tr><td>4</td><td>11/08/2026</td><td>Child</td><td>BRK.B</td><td>Berkshire</td>
<td>Other Securities</td><td>Exchange</td><td>Over $50,000,000</td><td>--</td></tr>
<tr><td>5</td><td>11/09/2026</td><td>Dependent Child</td><td>AAPL</td><td>Apple</td>
<td>Stock</td><td>Purchase</td><td>$1,001 - $15,000</td></tr>
<tr><td>6</td><td>11/10/2026</td><td>Self</td><td></td><td>A note</td>
<td>Other Securities</td><td>Purchase</td><td>$1,001 - $15,000</td><td>--</td></tr>
<tr><td>short</td></tr></table>"""


def test_senate_rows_with_a_ticker_become_trades():
    report = c.Report("senate", "A Member", "/search/view/ptr/aa-1/", "2026-11-25")
    found = c.senate_trades(SENATE_TABLE, report)
    assert [(t.owner, t.ticker, t.kind, t.side, t.traded, t.low) for t in found] == [
        ("spouse", "NVDA", "stock", "buy", "2026-11-05", 1001.0),
        ("joint", "MSFT", "option", "sell", "2026-11-07", 15001.0),
        ("child", "BRK.B", "other", "exchange", "2026-11-08", 50_000_000.0),
        ("dependent child", "AAPL", "stock", "buy", "2026-11-09", 1001.0)]  # fmt: skip


# The bars and the Volume


def _trade(ticker="NVDA", side="buy", chamber="house", filed="2025-02-14", amendment=False):
    report = c.Report(chamber, "A", "r1", filed, amendment)
    return c.Trade(report, "2025-02-01", "self", ticker, "stock", side, 1001.0, 15000.0)


def test_bars_count_each_filing_day_from_the_next_day():
    trades = [_trade(), _trade(side="sell", chamber="senate"), _trade(side="exchange"),
              _trade(amendment=True), _trade("AAPL", filed="2025-02-15")]  # fmt: skip
    found = c.bars(trades)
    assert set(found) == {"NVDA", "AAPL"}
    (bar,) = found["NVDA"]
    assert bar.time == "2025-02-14T00:00:00+00:00"
    assert bar.values[KNOWN] == datetime(2025, 2, 15, tzinfo=UTC).timestamp()
    assert {k: bar.values[k] for k in c.FIELDS} == {
        "purchases": 1, "sales": 1, "purchase_low": 1001.0, "purchase_high": 15000.0,
        "sale_low": 1001.0, "sale_high": 15000.0, "house": 2, "senate": 1,
        "amendments": 1}  # fmt: skip


def test_trades_are_kept_on_the_volume_one_file_per_report(tmp_path):
    report = c.Report("senate", "A", "/search/view/ptr/aa-1/", "2026-11-25")
    trades = c.senate_trades(SENATE_TABLE, report)
    c.keep(tmp_path, report, trades)
    assert c._kept(tmp_path, report) == tmp_path / "congress/senate/search-view-ptr-aa-1.json"
    xs = c.Report("house", "A", "X1X/", "2025-01-01")
    assert c._kept(tmp_path, xs).name == "X1X.json"
    assert c.kept(tmp_path) == trades
    c.keep(tmp_path, c.Report("house", "B", "8220001", "2025-03-01", paper=True), [])
    assert c.kept(tmp_path) == trades  # a scan keeps its report with no trades


# Pulling


def test_fetch_reads_a_url_with_the_project_s_agent(monkeypatch):
    asked = []

    def urlopen(request, timeout):
        asked.append((request.full_url, request.get_header("User-agent"), timeout))
        return io.BytesIO(b"body")

    monkeypatch.setattr(c.urllib.request, "urlopen", urlopen)
    assert c.fetch("https://example.test/x", gap=0) == b"body"
    assert asked == [("https://example.test/x", web.AGENT, 60)]


def _house_get(missing=(), broken=()):
    files = {c.HOUSE_INDEX.format(year=2025): _index(("P", "20026590", "2/14/2025"),
                                                     ("P", "8220001", "3/1/2025"),
                                                     ("P", "404", "3/2/2025"),
                                                     ("P", "500", "3/3/2025"))}  # fmt: skip
    files[c.HOUSE_REPORT.format(year=2025, doc="20026590")] = _pdf(
        "SP Big Co (BIG) [ST] P 01/14/2025 01/14/2025 $1,001 - $15,000"
    )
    files[c.HOUSE_REPORT.format(year=2025, doc="8220001")] = _pdf("")
    files[c.HOUSE_REPORT.format(year=2025, doc="500")] = _pdf(
        "Fund (NVDA) [ST] S 01/02/2025 01/03/2025 $1,001 - $15,000"
    )

    def get(url):
        if url.endswith(tuple(f"/{d}.pdf" for d in missing)):
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        if url.endswith(tuple(f"/{d}.pdf" for d in broken)):
            raise urllib.error.HTTPError(url, 500, "Server Error", {}, None)
        if url.endswith("FD.zip") and url not in files:
            return _index()  # a later year, with no reports yet
        return files[url]

    return get


def _senate():
    return FakeSession({"/search/view/ptr/aa-1/": SENATE_TABLE,
                        "/search/view/ptr/cc-3/": SENATE_TABLE})  # fmt: skip


def test_the_pull_keeps_both_chambers_and_records_each_ticker(tmp_path):
    store, session = Store(tmp_path), _senate()
    found = c.pull(store, 2025, _house_get(missing=("404",)), session, NOW)
    assert session.accepted
    assert found == {"read": 4, "scanned": 2, "missing": 1, "trades": 2 + 4 * 2}
    big = store.bars(Source(c.DATASET, "BIG"))
    assert [b.values["purchases"] for b in big] == [1]
    assert [b.values["amendments"] for b in store.bars(Source(c.DATASET, "NVDA"))] == [0, 1, 0]
    again = c.pull(store, 2025, _house_get(missing=("404",)), _senate(), NOW)
    assert again["kept before"] == 3 + 3 and again["read"] == 0
    assert again["missing"] == 1  # the one the site lacks is asked for again


def test_a_house_error_other_than_404_stops_the_pull(tmp_path):
    with pytest.raises(urllib.error.HTTPError):
        c.pull(Store(tmp_path), 2025, _house_get(missing=("404",), broken=("500",)), _senate(),
               NOW)  # fmt: skip


def test_the_command_and_the_modal_function(tmp_path, monkeypatch):
    from open_familyoffice import cli
    from tests.test_modal_app import _app

    monkeypatch.setattr(c, "fetch", _house_get(missing=("404", "500")))
    monkeypatch.setattr(c, "Session", _senate)
    result = CliRunner().invoke(cli.main, ["congress-trades", "--store", str(tmp_path),
                                           "--since", "2025"])  # fmt: skip
    assert result.exit_code == 0, result.output
    assert result.output.splitlines() == ["missing: 2", "read: 3", "scanned: 2", "trades: 9"]
    modal_app, calls = _app(), []
    monkeypatch.setattr(cli.congress_trades, "callback", lambda *a: calls.append(("run", a)))
    monkeypatch.setattr(modal_app.volume, "commit", lambda: calls.append(("commit",)))
    modal_app.tick.local("pull-congress", "2025")
    assert calls == [("run", (Path("/data"), 2025)), ("commit",)]


def test_the_command_passes_a_custom_gap_to_both_chambers(tmp_path, monkeypatch):
    from open_familyoffice import cli

    house_gaps, senate_gaps = [], []
    base_get = _house_get(missing=("404", "500"))

    def fetch_with_gap(url, gap=c.GAP):
        house_gaps.append(gap)
        return base_get(url)

    def session_with_gap(gap=c.GAP):
        senate_gaps.append(gap)
        return _senate()

    monkeypatch.setattr(c, "fetch", fetch_with_gap)
    monkeypatch.setattr(c, "Session", session_with_gap)
    result = CliRunner().invoke(
        cli.main,
        ["congress-trades", "--store", str(tmp_path), "--since", "2025", "--gap", "2.0"],
    )
    assert result.exit_code == 0, result.output
    assert house_gaps and all(g == 2.0 for g in house_gaps)
    assert senate_gaps == [2.0]


def test_provider_ids_paths_redirects_and_reply_sizes_are_checked(monkeypatch):
    from open_familyoffice.data.markets import web

    assert any(isinstance(h, web.SameHostRedirects) for h in c.Session().opener.handlers)
    for bad in ("../1", "", "1/2"):
        with pytest.raises(ValueError, match="is not a House report id"):
            c.house_reports(_index(("P", bad, "1/1/2025")))
    session = c.Session(FakeOpener({}), gap=0)
    for bad_path in (".other.test/x", "//other.test/x", "relative"):
        with pytest.raises(ValueError, match="is not a path on the Senate's site"):
            session.send(bad_path)
    monkeypatch.setattr(web, "MAX_BYTES", 4)
    big = c.Session(FakeOpener({"/x/": b"12345"}), gap=0)
    with pytest.raises(ValueError, match=f"{c.SENATE}/x/.*over 4 bytes"):
        big.send("/x/")
    monkeypatch.setattr(c.urllib.request, "urlopen", lambda _req, timeout: io.BytesIO(b"12345"))
    with pytest.raises(ValueError, match="https://example.test/x.*over 4 bytes"):
        c.fetch("https://example.test/x", gap=0)
