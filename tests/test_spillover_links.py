"""The links between companies that their 10-Ks give (#3734)."""

# Reads data: units

import gzip
import json
import sys
import zlib
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import spillover_links as links  # noqa: E402
from spillover_names import NAMES, NOT_CUSTOMERS  # noqa: E402

from open_familyoffice import units  # noqa: E402

HEADER = """<SEC-HEADER>
FILER:
	COMPANY DATA:
		CENTRAL INDEX KEY:			0000000008
		STANDARD INDUSTRIAL CLASSIFICATION:	RETAIL [5331]
FILER:
	COMPANY DATA:
		CENTRAL INDEX KEY:			0000000007
		STANDARD INDUSTRIAL CLASSIFICATION:	SEMICONDUCTORS &AMP; DEVICES [3674]
</SEC-HEADER>
"""
REPORT = """<DOCUMENT>
<TYPE>10-K
<style>p {sales: 10%}</style><p>Sales to Wal-Mart Stores, Inc. were 15% of net sales.</p>
"""
REST = "<DOCUMENT>\n<TYPE>EX-31.1\nSales to Boeing were 99% of net sales.\n"
FILED = links.Report(7, "2020-02-03T21:30:00+00:00", "0000000007-20-000001")


def _page(*rows):
    names = ("form", "acceptanceDateTime", "accessionNumber")
    return {n: [r[k] for r in rows] for k, n in enumerate(names)}


PAGE = _page(
    ("10-K", "2020-02-03T21:30:00.000Z", FILED.accession),
    ("10-K/A", "2020-03-03T21:30:00.000Z", "a2"),
    ("10-KT", "2007-10-01T21:30:00.000Z", "a1"),
    ("10-K", "2007-09-30T21:30:00.000Z", "a0"),
)


def test_annual_reports_are_listed_since_the_start_without_amendments():
    found = list(links.annual([PAGE], 7))
    assert found == [FILED, links.Report(7, "2007-10-01T21:30:00+00:00", "a1")]


@pytest.mark.parametrize("packed", [True, False])
def test_a_filing_is_read_only_up_to_the_documents_after_its_report(packed):
    whole = (HEADER + REPORT + REST).encode()
    squeeze = zlib.compressobj(wbits=31)
    data = squeeze.compress(whole) + squeeze.flush() if packed else whole
    asked = []

    def chunks():
        for k in range(0, len(data), 16):
            asked.append(k)
            yield data[k : k + 16]
        while True:  # the pictures and the data, which must not be asked for
            asked.append(None)
            yield b""
            if len(asked) > 1000:
                raise AssertionError("read past the report")

    got = links.leading(chunks(), packed)
    assert whole.startswith(got)
    assert b"<TYPE>EX-31" in got
    kept = links.trimmed(got).decode()
    assert kept == HEADER + REPORT


def test_a_filing_with_no_end_is_cut_at_the_cap(monkeypatch):
    monkeypatch.setattr(links, "CAP", 10)
    assert links.leading([b"12345678", b"9012", b"3456"], packed=False) == b"1234567890"


def test_an_annual_report_in_exhibit_13_is_kept():
    parts = [f"<DOCUMENT>\n<TYPE>{t}\n{t}\n" for t in ("10-K", "EX-10.1", "EX-13", "EX-21")]
    assert links.trimmed("".join(["head\n", *parts]).encode()).decode() == (
        "head\n" + parts[0] + parts[2]
    )


def test_the_sic_code_is_the_filer_s_own_from_the_header():
    assert links.industry(HEADER, 7) == "3674"
    assert links.industry(HEADER, 8) == "5331"
    assert links.industry(HEADER, 9) is None
    assert links.industry("FILER: CENTRAL INDEX KEY: 7\n", 7) is None


def test_plain_text_ends_a_block_with_a_full_stop_and_keeps_inc_in_its_sentence():
    words = "<p>One &amp; two</p><td>Wal-Mart Stores, Inc. </td> were <script>x = 1</script>big"
    assert links.plain(words) == ". One & two. Wal-Mart Stores, Inc were big"


@pytest.mark.parametrize(("text", "expected"), [
    ("Sales to Walmart Inc. were 15% of net sales.", {"WMT"}),
    ("Sales to Wal-Mart were 15 percent of revenue.", {"WMT"}),
    ("Hewlett-Packard Company and Dell each accounted for 10% of revenue.", {"HPQ", "DELL"}),
    ("Hewlett Packard Enterprise accounted for 10% of revenue.", set()),
    ("Raytheon Technologies represented 9% of sales.", {"RTX"}),
    ("Raytheon Company represented 9% of sales.", {"RTN"}),
    ("Sales to Walmart were strong.", set()),  # no share
    ("Walmart accounted for 15% of our debt.", set()),  # no sales
    ("Walmart had sales growth of 15%.", set()),  # no word for a customer
])  # fmt: skip
def test_a_sentence_names_a_customer_with_a_share_of_sales(text, expected):
    assert set(links.named(links.plain(text))) == expected


def test_a_table_after_a_phrase_on_large_customers_names_them_within_reach():
    table = "Customers of 10% or more were as follows. <tr>Intel</tr><tr>12</tr>"
    assert set(links.named(links.plain(table))) == {"INTC"}
    other = "Net revenue of ten percent came from each of these customers. <tr>Intel</tr>"
    assert set(links.named(links.plain(other))) == {"INTC"}
    far = "Customers of 10% or more follow. " + "x " * links.REACH + "Intel"
    assert links.named(far) == {}


def test_the_shortest_passage_stands_for_a_name():
    short = "Sales to Boeing were 9% of sales."
    long = "In that year our net sales to Boeing represented 9% of our total sales."
    assert links.named(f"{long} {short}")["BA"] == short
    assert links.named(f"{short} {long}")["BA"] == short


def test_a_row_leaves_out_the_company_itself_and_the_pairs_a_reader_refused(tmp_path):
    words = ("Sales to Walmart were 15% of net sales. Sales by Boeing accounted for 3% of sales. "
             "We and The Coca-Cola Company represented 22% and 20% of sales.")  # fmt: skip
    links.kept(FILED, tmp_path).write_bytes(gzip.compress((HEADER + words).encode()))
    got = links.row(FILED, tmp_path, {7: ["PEP", "BA"]})
    assert (got["cik"], got["sic"], got["accepted"]) == (7, "3674", FILED.accepted)
    assert list(got["customers"]) == ["WMT"]
    assert got["customers"]["WMT"].endswith("Sales to Walmart were 15% of net sales.")
    assert got["others"] == ["KO"]


def test_the_names_and_the_refused_pairs_are_tickers():
    tickers = set(units.load().tickers)
    assert set(NAMES) <= tickers
    assert {t for pair in NOT_CUSTOMERS for t in pair} <= tickers
    assert {customer for _, customer in NOT_CUSTOMERS} <= set(NAMES)


def test_the_owners_of_a_cik_include_a_window_and_a_shared_one():
    own = links.owners(units.load())
    assert own[320193] == ["AAPL"]
    assert own[6769] == own[1841666] == ["APA"]
    assert set(own[1666700]) == {"DD", "DWDP"}


def test_the_pull_writes_a_row_a_report_and_reads_a_filing_once(tmp_path):
    asked = []

    def index(url):
        page = PAGE if "0000000007" in url else _page()
        return json.dumps({"filings": {"recent": page, "files": []}}).encode()

    def get(url):
        asked.append(url)
        return (HEADER + REPORT + REST).encode()

    said, own = [], {7: ["PEP"], 9: ["KO"]}
    assert links.pull(tmp_path, own, index, get, said.append) == 2
    assert len(asked) == 2
    assert asked[0].startswith("https://www.sec.gov/Archives/edgar/data/7/")
    folder = tmp_path / links.FOLDER
    rows = [json.loads(x) for x in (folder / "7.jsonl").read_text().splitlines()]
    assert [r["accepted"][:4] for r in rows] == ["2007", "2020"]
    assert [list(r["customers"]) for r in rows] == [["WMT"], ["WMT"]]
    assert (folder / "9.jsonl").read_text() == ""
    assert said == [f"2 reports of 2 companies under {folder}"]
    links.pull(tmp_path, own, index, get, said.append)
    assert len(asked) == 2  # both are on this machine already
    assert not list((tmp_path / "raw").glob("*.part"))


def test_a_pair_has_the_years_of_its_reports(tmp_path):
    registry = units.load()
    small = units.Registry(**{**vars(registry), "tickers": {"PEP": registry.tickers["PEP"]}})
    rows = [{"accepted": f"{y}-02-03T21:30:00+00:00", "customers": c}
            for y, c in ((2019, {"WMT": "a"}), (2021, {"WMT": "a"}), (2022, {}))]  # fmt: skip
    (tmp_path / "77476.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    assert list(links.pairs(small, tmp_path)) == [
        {"sample": "links", "type": "customer named", "supplier": "PEP", "customer": "WMT",
         "first": "2019", "last": "2021", "reports": 2}]  # fmt: skip


def test_the_start_of_a_filing_is_asked_for_with_a_contact(monkeypatch):
    whole = (HEADER + REPORT).encode()
    asked = []

    class Reply:
        headers = {"Content-Encoding": "gzip"}
        left = gzip.compress(whole)

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return None

        def read(self, size):
            got, self.left = self.left[:size], self.left[size:]
            return got

    def urlopen(request, timeout):
        asked.append((request.full_url, request.headers, timeout))
        return Reply()

    monkeypatch.setenv("SEC_USER_AGENT", "Example contact@example.com")
    monkeypatch.setattr(links.urllib.request, "urlopen", urlopen)
    assert links.sec_start("https://www.sec.gov/x.txt") == whole
    ((url, headers, timeout),) = asked
    assert (url, timeout) == ("https://www.sec.gov/x.txt", 60)
    assert "contact@example.com" in headers["User-agent"]
    assert headers["Accept-encoding"] == "gzip"


def test_the_command_pulls_every_member_into_its_folder(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(links, "pull", lambda root, own, *_: seen.append((root, own)))
    links.main(["--root", str(tmp_path)])
    ((root, own),) = seen
    assert root == tmp_path
    assert own[320193] == ["AAPL"]


def test_leading_bounds_each_decompressed_chunk_to_cap(monkeypatch):
    monkeypatch.setattr(links, "CAP", 100)
    big_gz = gzip.compress(b"A" * 10_000)
    assert len(links.leading([big_gz], packed=True)) == 100
    assert len(links.leading([b"B" * 250], packed=False)) == 100
