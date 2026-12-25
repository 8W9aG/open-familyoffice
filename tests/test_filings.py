"""The text of 10-K, 10-Q and S-1 filings by section, and its year-on-year measures (#568)."""

import inspect
import json
from datetime import UTC, datetime

import pytest
from click.testing import CliRunner

from open_familyoffice import cli
from open_familyoffice.data.filings import filings, spinoffs
from open_familyoffice.data.markets import fetchers
from open_familyoffice.storage.symbol_windows import windowed
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source


def _words(word: str, n: int = 250) -> str:
    return " ".join([word] * n)


def _ten_k(risk: str, mdna: str) -> bytes:
    """A 10-K with a table of contents, a heading set in a table, and a table of numbers."""
    return (
        "<html><p>Table of Contents Item 1A. Risk Factors 12 Item 1B. Unresolved 20 "
        "Item 7. Management's Discussion 30 Item 7A. Quantitative 40</p>"
        f"<table><tr><td>Item 1A. Risk Factors</td></tr></table><p>{risk}</p>"
        "<p>Item 1B. Unresolved Staff Comments None.</p>"
        f"<p>Item 7. Management&#8217;s Discussion and Analysis</p><p>{mdna}</p>"
        "<table><tr><td>2025</td><td>1,234</td><td>5,678</td></tr></table>"
        "<p>Item 7A. Quantitative and Qualitative Disclosures</p></html>"
    ).encode()


def test_clean_drops_markup_and_tables_of_numbers_but_keeps_tables_of_words():
    words = filings.clean(_ten_k("risky", "sales grew"))
    assert "<" not in words and "1,234" not in words and "Management’s" in words
    assert "Table of Contents" in words and words.count("Item 1A. Risk Factors") == 2


def test_split_takes_the_longest_span_so_the_contents_entry_is_skipped():
    parts = filings.split(filings.clean(_ten_k(_words("risk"), _words("sales"))), "10-K/A")
    assert set(parts) == {"full", "risk", "mdna"}
    assert parts["risk"].startswith("Item 1A. Risk Factors risk risk")
    assert "Unresolved" not in parts["risk"] and "Quantitative" not in parts["mdna"]
    assert parts["mdna"].count("sales") == 250


def test_a_short_section_or_one_with_no_end_counts_as_found_only_when_long():
    short = filings.split(filings.clean(_ten_k("No change.", _words("sales"))), "10-K")
    assert "risk" not in short and "mdna" in short
    four = "Item 1A. Risk Factors "  # four words of the 200
    assert filings.section(four + _words("x", 195), "item 1a", "item 2") is None
    assert filings.section(four + _words("x", 196), "item 1a", "item 2")
    assert filings.section(four + _words("x", 5), "item 1a", "item 2", min_words=10) is None
    assert filings.section(four + _words("x", 6), "item 1a", "item 2", min_words=10)
    s1 = filings.split(f"Risk Factors {_words('risk')} Use of Proceeds we will", "S-1")
    assert s1["risk"].endswith("risk") and "Proceeds" not in s1["risk"]


def test_the_section_is_the_first_of_the_longest_spans_between_two_headings():
    found = filings.section("in a1 b out in c2 d out in e out", r"\bin\b", r"\bout\b", min_words=3)
    assert found == "in a1 b"
    # A later span wins by its own length, wherever the longest one so far starts.
    later = filings.section("w w w w w in a out in b c d out", r"\bin\b", r"\bout\b", min_words=1)
    assert later == "in b c d"
    assert filings.section("i a b", "i", "z", min_words=1) == "i a b"  # a heading of one letter
    # Two headings before one end: the first one's span is the longer.
    assert filings.section("x in a in b c out", r"\bin\b", r"\bout\b", min_words=1) == "in a in b c"
    # An end heading right after the start heading ends it.
    assert filings.section("in" + "out in b", "in", "out", min_words=1) == "in b"
    # After the last end heading, the section runs to the end of the text.
    assert filings.section("in a out in b c d", r"\bin\b", r"\bout\b", min_words=1) == "in b c d"


def test_many_headings_with_no_end_are_searched_once():
    # One search of the rest for each heading would take minutes, over the test's time limit.
    words = "Description of Indebtedness " * 100_000
    assert filings.section(words, "description of", "security ownership") == words.strip()


def test_similarity_by_counts_and_by_sets():
    assert filings.similarity("a b b", "a b b") == pytest.approx((1.0, 1.0))
    cosine, jaccard = filings.similarity("apple pear", "apple plum")
    assert cosine == pytest.approx(0.5) and jaccard == pytest.approx(1 / 3)
    assert filings.similarity("", "") == (0.0, 0.0)
    assert filings.similarity("Don’t", "don't") == pytest.approx((1.0, 1.0))


def test_measures_cover_the_parts_that_both_filings_have():
    now = {"full": "a b", "risk": "a"}
    before = {"full": "a b", "mdna": "c"}
    assert filings.measures(now, before) == {
        "risk_found": 1.0, "mdna_found": 0.0, "cosine_full": pytest.approx(1.0),
        "jaccard_full": 1.0}  # fmt: skip


PAGE = {  # a submissions page: newest first, as EDGAR gives it
    "form": ["10-Q", "10-K/A", "10-K", "8-K", "10-K"],
    "acceptanceDateTime": ["2026-05-01T20:00:00.000Z", "2026-03-01T20:00:00.000Z",
                           "2026-02-01T20:00:00.000Z", "2026-01-15T20:00:00.000Z",
                           "2025-02-03T20:00:00.000Z"],
    "accessionNumber": ["0000000001-26-000003", "0000000001-26-000002", "0000000001-26-000001",
                        "0000000001-26-000000", "0000000001-25-000001"],
    "primaryDocument": ["q.htm", "ka.htm", "k26.htm", "8k.htm", "k25.htm"],
}  # fmt: skip
OLDER = {"form": ["S-1"], "acceptanceDateTime": ["2019-06-01T12:00:00.000Z"],
         "accessionNumber": ["0000000001-19-000001"], "primaryDocument": ["s1.htm"]}  # fmt: skip


def test_listed_keeps_the_forms_in_time_order():
    got = filings.listed([PAGE, OLDER])
    assert [f.form for f in got] == ["S-1", "10-K", "10-K", "10-K/A", "10-Q"]
    assert got[0] == filings.Filing("2019-06-01T12:00:00+00:00", "S-1", "0000000001-19-000001",
                                    "s1.htm")  # fmt: skip


def test_a_filing_with_no_primary_document_is_left_out():
    bare = {"form": ["10-K", "10-Q"], "acceptanceDateTime": ["1999-03-01T12:00:00.000Z"] * 2,
            "accessionNumber": ["0000000001-99-000001", "0000000001-99-000002"],
            "primaryDocument": ["", "q99.htm"]}  # fmt: skip
    got = filings.listed([bare])
    assert [(f.form, f.document) for f in got] == [("10-Q", "q99.htm")]


def test_the_year_before_is_the_same_form_300_to_430_days_earlier():
    got = filings.listed([PAGE, OLDER])
    k25, k26, amended, q = got[1], got[2], got[3], got[4]
    assert filings.year_before(got, k26) == k25
    assert filings.year_before(got, amended) is None  # no 10-K/A a year before
    assert filings.year_before(got, q) is None and filings.year_before(got, k25) is None
    late = k26._replace(accepted="2026-04-10T00:00:00+00:00")  # 431 days after
    assert filings.year_before(got, late) is None
    early = k26._replace(accepted="2025-11-30T20:00:00+00:00")  # exactly 300 days after
    assert filings.year_before(got, early) == k25
    last = k26._replace(accepted="2026-04-09T20:00:00+00:00")  # exactly 430 days after
    assert filings.year_before(got, last) == k25


def _edgar():
    docs = {"k25.htm": _ten_k(_words("risk"), _words("sales")),
            "k26.htm": _ten_k(_words("risk"), _words("costs")),
            "ka.htm": b"<p>Amendment</p>", "q.htm": b"<p>A quarter</p>",
            "s1.htm": f"Risk Factors {_words('new')} Use of Proceeds".encode()}  # fmt: skip
    asked = []

    def get(url):
        asked.append(url)
        if url.endswith("CIK0000000001.json"):
            main = {"filings": {"recent": PAGE, "files": [{"name": "older.json"}]}}
            return json.dumps(main).encode()
        if url.endswith("older.json"):
            return json.dumps(OLDER).encode()
        return docs[url.rsplit("/", 1)[1]]

    return get, asked


def test_a_pull_keeps_each_filing_s_text_and_records_the_measures(tmp_path):
    get, asked = _edgar()
    store = Store(tmp_path)
    assert filings.pull(store, 1, get, datetime(2026, 6, 1, tzinfo=UTC)) == (1, 0)
    (bar,) = store.bars(Source("sec-text", "1"))
    assert bar.time == "2026-02-01T20:00:00+00:00"
    assert bar.values["cosine_risk"] == pytest.approx(1.0) and bar.values["risk_found"] == 1.0
    assert bar.values["jaccard_mdna"] == pytest.approx(5 / 7)  # the heading's 5 words shared
    kept = json.loads(filings.path(tmp_path, 1, "0000000001-26-000002").read_text())
    assert kept == {"accepted": "2026-03-01T20:00:00+00:00", "form": "10-K/A",
                    "parts": {"full": "Amendment"}}  # fmt: skip
    assert "risk" in json.loads(filings.path(tmp_path, 1, "0000000001-19-000001").read_text())[
        "parts"]  # fmt: skip
    assert asked[2] == spinoffs.FILING_URL.format(cik=1, folder="000000000119000001", name="s1.htm")
    asked.clear()
    assert filings.pull(store, 1, get, datetime(2026, 6, 2, tzinfo=UTC)) == (0, 0)
    assert len(asked) == 2  # the submissions pages only: the text is read from the Volume


def test_a_filing_whose_document_is_gone_is_left_out(tmp_path):
    import urllib.error

    get, _ = _edgar()

    def gone(url):
        if url.endswith("q.htm") or url.endswith("ka.htm"):
            raise urllib.error.HTTPError(url, 404, "Not Found", None, None)  # type: ignore[arg-type]
        return get(url)

    store = Store(tmp_path)
    assert filings.pull(store, 1, gone, datetime(2026, 6, 1, tzinfo=UTC)) == (1, 0)
    assert not filings.path(tmp_path, 1, "0000000001-26-000003").exists()  # the 10-Q's

    def down(url):
        if url.endswith("q.htm"):
            raise urllib.error.HTTPError(url, 503, "Unavailable", None, None)  # type: ignore[arg-type]
        return get(url)

    with pytest.raises(urllib.error.HTTPError, match="Unavailable"):
        filings.pull(Store(tmp_path / "other"), 1, down, datetime(2026, 6, 1, tzinfo=UTC))


def test_the_command_line_pulls_each_company(monkeypatch, tmp_path):
    get, _ = _edgar()
    monkeypatch.setattr(fetchers, "_sec", get)
    monkeypatch.setattr(spinoffs.time, "sleep", lambda s: None)
    result = CliRunner().invoke(cli.main, ["sec-text", "1", "--store", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert result.output == "1: 1 new and 0 revised measures\n"


def test_a_table_at_the_numeric_share_is_kept_and_a_bad_byte_is_replaced():
    at = b"<table><tr><td>abcdefghijklmnopq 123</td></tr></table>"  # 3 digits of 20: 15%
    assert filings.clean(at) == "abcdefghijklmnopq 123"
    above = b"<table><tr><td>abcdefghijklmnop 123</td></tr></table>"  # 3 of 19
    assert filings.clean(above) == ""
    assert filings.clean(b"caf\xff") == "caf\ufffd"


def test_the_longest_span_wins_even_when_a_shorter_one_sorts_later():
    words = f"Item 1A zz Item 2 then Item 1A {_words('aa')} Item 2"
    assert filings.section(words, "item 1a", "item 2").endswith("aa")


def test_a_filing_s_text_is_kept_by_company_and_accession(tmp_path):
    assert filings.path(tmp_path, 320193, "0000320193-25-000079") == (
        tmp_path / "filings" / "320193" / "0000320193-25-000079.json")  # fmt: skip


def test_a_company_with_one_page_of_submissions(tmp_path):
    get, _ = _edgar()

    def one_page(url):
        if url.endswith("CIK0000000001.json"):
            return json.dumps({"filings": {"recent": PAGE}}).encode()
        return get(url)

    assert filings.pull(Store(tmp_path), 1, one_page, datetime(2026, 6, 1, tzinfo=UTC)) == (1, 0)
    assert not filings.path(tmp_path, 1, "0000000001-19-000001").exists()  # no older page


def test_path_read_and_pull_refuse_malformed_provider_names(tmp_path):
    for bad in ("../state", "/abs", "0000320193-25-00007", "0000320193-25-000079x"):
        with pytest.raises(ValueError, match="is not an SEC accession number"):
            filings.path(tmp_path, 1, bad)
    for doc in ("../a.htm", "/a.htm", "dir/../a.htm", ""):
        bad_filing = filings.Filing(
            "2026-01-01T00:00:00+00:00", "10-K", "0000000001-26-000001", doc
        )
        with pytest.raises(ValueError, match="is not a filing document"):
            filings.read(tmp_path, 1, bad_filing, lambda _u: b"")
    ok_filing = filings.Filing(
        "2026-01-01T00:00:00+00:00", "10-K", "0000000001-26-000001", "sub/a.htm"
    )
    assert filings.read(tmp_path, 1, ok_filing, lambda _u: b"<p>ok</p>") == {"full": "ok"}
    for name in ("../older.json", "older.txt", "/older.json", "a/b.json"):
        payload = json.dumps({"filings": {"recent": PAGE, "files": [{"name": name}]}}).encode()
        with pytest.raises(ValueError, match="is not a submissions file"):
            filings.pull(
                Store(tmp_path), 2, lambda _u, p=payload: p, datetime(2026, 6, 1, tzinfo=UTC)
            )
    two_s1 = {
        "form": ["S-1", "S-1"],
        "acceptanceDateTime": ["2026-06-01T12:00:00.000Z", "2025-06-01T12:00:00.000Z"],
        "accessionNumber": ["0000000003-26-000001", "0000000003-25-000001"],
        "primaryDocument": ["a.htm", "b.htm"],
    }

    def s1_get(url):
        if url.endswith("CIK0000000003.json"):
            return json.dumps({"filings": {"recent": two_s1}}).encode()
        return b"<p>words</p>"

    assert filings.pull(Store(tmp_path), 3, s1_get, datetime(2026, 6, 2, tzinfo=UTC)) == (0, 0)


def test_a_server_error_or_time_out_is_asked_again_and_a_client_error_is_not():
    import urllib.error

    def failing(errors):
        calls, waits = [], []

        def get(url):
            calls.append(url)
            if errors:
                raise errors.pop(0)
            return b"ok"

        return spinoffs.retried(get, tries=3, wait=2.0, sleep=waits.append), calls, waits

    gateway = urllib.error.HTTPError("u", 504, "Gateway Time-out", None, None)  # type: ignore[arg-type]
    get, calls, waits = failing([gateway, TimeoutError("slow")])
    assert get("u") == b"ok" and len(calls) == 3 and waits == [2.0, 4.0]
    gone = urllib.error.HTTPError("u", 404, "Not Found", None, None)  # type: ignore[arg-type]
    get, calls, waits = failing([gone])
    with pytest.raises(urllib.error.HTTPError, match="Not Found"):
        get("u")
    assert len(calls) == 1 and waits == []
    get, calls, waits = failing([gateway, gateway, gateway])
    with pytest.raises(urllib.error.HTTPError, match="Gateway"):
        get("u")
    assert calls == ["u", "u", "u"] and waits == [2.0, 4.0]  # each try reads the same URL
    edge = urllib.error.HTTPError("u", 500, "Server Error", None, None)  # type: ignore[arg-type]
    get, calls, _ = failing([edge])
    assert get("u") == b"ok" and len(calls) == 2  # 500 is a server error


def test_the_tick_s_fetcher_gives_the_bars_that_pull_records(tmp_path):
    get, asked = _edgar()
    bars = filings.fetch("1", "daily", None, get=get, root=tmp_path)
    assert [b.time for b in bars] == ["2026-02-01T20:00:00+00:00"]
    other = Store(tmp_path / "other")
    filings.pull(other, 1, _edgar()[0], datetime(2026, 6, 1, tzinfo=UTC))
    assert other.bars(Source("sec-text", "1")) == bars
    asked.clear()
    # With ``last`` set and no newer measurable filing, fetch returns nothing and reads only index.
    assert filings.fetch("1", "daily", bars[-1].time, get=get, root=tmp_path) == []
    assert len(asked) == 2
    # Even on a fresh store with no kept filings/ text (as after volume_seed), zero docs are read.
    asked.clear()
    fresh = tmp_path / "seeded_only"
    assert filings.fetch("1", "daily", bars[-1].time, get=get, root=fresh) == []
    assert len(asked) == 2 and not (fresh / "filings").exists()


def test_a_windowed_cik_keeps_the_filings_accepted_in_its_window(tmp_path):
    fetch = windowed(filings.fetch)  # as fetchers.FETCHERS reads it (#2531)
    assert fetch("1@..2026-01-31", "daily", None, get=_edgar()[0], root=tmp_path) == []
    bars = fetch("1@2026-02-01..", "daily", None, get=_edgar()[0], root=tmp_path)
    assert [b.time for b in bars] == ["2026-02-01T20:00:00+00:00"]


def test_a_windowed_cik_compares_no_filing_with_one_from_before_its_window(tmp_path):
    # The 10-K of 2025-02-03 is another company's when the window starts a day later (#4329).
    fetch = windowed(filings.fetch, since=True)
    get, asked = _edgar()
    assert fetch("1@2025-02-04..", "daily", None, get=get, root=tmp_path) == []
    assert not [url for url in asked if url.endswith(("k25.htm", "s1.htm"))]  # not read either
    (bar,) = fetch("1@2025-02-03..", "daily", None, get=get, root=tmp_path)
    assert bar.time == "2026-02-01T20:00:00+00:00" and "cosine_risk" in bar.values
    read = inspect.getclosurevars(fetchers.FETCHERS["sec-text"]).nonlocals
    assert read["since"] is True  # the tick's fetcher does the same


def test_incremental_fetch_reads_only_new_measured_filings_and_their_priors(tmp_path):
    # Add a new 2027 10-K (paired with 2026 10-K) and a post-cutoff 10-K/A (ignored).
    page_2027 = {
        "form": ["10-K/A", "10-K", *PAGE["form"]],
        "acceptanceDateTime": [
            "2027-03-01T20:00:00.000Z",
            "2027-02-01T20:00:00.000Z",
            *PAGE["acceptanceDateTime"],
        ],
        "accessionNumber": [
            "0000000001-27-000002",
            "0000000001-27-000001",
            *PAGE["accessionNumber"],
        ],
        "primaryDocument": ["ka27.htm", "k27.htm", *PAGE["primaryDocument"]],
    }
    docs = {
        "k25.htm": _ten_k(_words("risk"), _words("sales")),
        "k26.htm": _ten_k(_words("risk"), _words("costs")),
        "k27.htm": _ten_k(_words("debt"), _words("costs")),
        "ka.htm": b"<p>Amendment</p>",
        "ka27.htm": b"<p>Amendment 2027</p>",
        "q.htm": b"<p>A quarter</p>",
        "s1.htm": f"Risk Factors {_words('new')} Use of Proceeds".encode(),
    }
    asked: list[str] = []

    def get(url):
        asked.append(url)
        if url.endswith("CIK0000000001.json"):
            return json.dumps(
                {"filings": {"recent": page_2027, "files": [{"name": "older.json"}]}}
            ).encode()
        if url.endswith("older.json"):
            return json.dumps(OLDER).encode()
        return docs[url.rsplit("/", 1)[1]]

    # Full pull baseline on one store.
    full_store = Store(tmp_path / "full")
    filings.pull(full_store, 1, get, datetime(2027, 6, 1, tzinfo=UTC))
    expected = full_store.bars(Source("sec-text", "1"))
    assert [b.time for b in expected] == ["2026-02-01T20:00:00+00:00", "2027-02-01T20:00:00+00:00"]

    # Incremental fetch on a brand-new root with NO filings/ directory reads only k26 + k27.
    asked.clear()
    seeded_root = tmp_path / "seeded"
    got = filings.fetch("1", "daily", "2026-02-01T20:00:00+00:00", get=get, root=seeded_root)
    assert got == [expected[1]]
    fetched_docs = [u.rsplit("/", 1)[1] for u in asked if u.endswith(".htm")]
    assert fetched_docs == ["k26.htm", "k27.htm"]


def test_incremental_fetch_with_tone_reads_unpaired_new_filing_and_skips_prior_bar(
    tmp_path, monkeypatch
):
    from open_familyoffice.data.filings import tone

    words = tone.Dictionary("test", {"negative": frozenset({"risk", "debt"})})
    tone.save_dictionary(tmp_path, words)
    # No new measured filing after 2026-05-01: skips corpus_documents and reads zero docs.
    get, asked = _edgar()
    monkeypatch.setattr(
        tone, "corpus_documents", lambda _r: (_ for _ in ()).throw(AssertionError("should skip"))
    )
    assert filings.bars(tmp_path, 1, get, since="2026-05-01T20:00:00+00:00") == []
    assert len(asked) == 2

    # With dictionary cached, the unpaired 2026-05-01 10-Q after 2026-02-01 is read and scored.
    monkeypatch.undo()
    asked.clear()
    got = filings.bars(tmp_path, 1, get, since="2026-02-01T20:00:00+00:00")
    assert [b.time for b in got] == ["2026-05-01T20:00:00+00:00"]
    assert [u.rsplit("/", 1)[1] for u in asked if u.endswith(".htm")] == ["q.htm"]
    assert "tone_negative_share_full" in got[0].values

    # A new 10-K pulling in its prior at == cutoff with a dictionary must not emit the prior.
    page_2027 = {
        "form": ["10-K", "10-K"],
        "acceptanceDateTime": ["2027-02-01T20:00:00.000Z", "2026-02-01T20:00:00.000Z"],
        "accessionNumber": ["0000000001-27-000001", "0000000001-26-000001"],
        "primaryDocument": ["k27.htm", "k26.htm"],
    }
    docs = {
        "k26.htm": _ten_k(_words("risk"), _words("costs")),
        "k27.htm": _ten_k(_words("debt"), _words("costs")),
    }

    def get_2027(url):
        if url.endswith("CIK0000000001.json"):
            return json.dumps({"filings": {"recent": page_2027}}).encode()
        return docs[url.rsplit("/", 1)[1]]

    tone_root = tmp_path / "tone_pair"
    tone.save_dictionary(tone_root, words)
    paired = filings.bars(tone_root, 1, get_2027, since="2026-02-01T20:00:00+00:00")
    assert [b.time for b in paired] == ["2027-02-01T20:00:00+00:00"]
    assert "cosine_risk" in paired[0].values and "tone_negative_share_full" in paired[0].values


def test_incremental_submissions_skip_archive_pages_older_than_cutoff_minus_year(tmp_path):
    # cutoff = 2026-02-01T20:00:00+00:00 -> earliest = 2026-02-01 - 431d = 2024-11-27.
    files = [
        {"name": "too_old.json", "filingTo": "2024-11-26"},  # skipped when since is set
        {"name": "at_edge.json", "filingTo": "2024-11-27"},  # kept at the exact boundary
        {"name": "no_date.json"},  # kept when filingTo is absent
    ]
    empty = {"form": [], "acceptanceDateTime": [], "accessionNumber": [], "primaryDocument": []}
    asked: list[str] = []

    def get(url):
        asked.append(url.rsplit("/", 1)[1])
        if url.endswith("CIK0000000001.json"):
            return json.dumps({"filings": {"recent": empty, "files": files}}).encode()
        return json.dumps(empty).encode()

    assert filings.bars(tmp_path, 1, get, since="2026-02-01T20:00:00+00:00") == []
    assert asked == ["CIK0000000001.json", "at_edge.json", "no_date.json"]

    # Without since, every archive page is read regardless of filingTo.
    asked.clear()
    assert filings.bars(tmp_path, 1, get) == []
    assert asked == ["CIK0000000001.json", "too_old.json", "at_edge.json", "no_date.json"]

    # A malformed archive name is still refused even when its filingTo is old.
    bad_files = [{"name": "../bad.json", "filingTo": "1999-01-01"}]
    bad_payload = json.dumps({"filings": {"recent": empty, "files": bad_files}}).encode()
    with pytest.raises(ValueError, match="is not a submissions file"):
        filings.bars(tmp_path, 1, lambda _u: bad_payload, since="2026-02-01T20:00:00+00:00")


def test_volume_seeded_backtest_does_not_reread_seeded_filings_from_edgar(tmp_path):
    import functools

    from open_familyoffice.store import pullcache, volume_seed

    # Machine 1 ("Volume"): full pull records observations/sec-text/1.jsonl and filings/1/.
    volume_store = Store(tmp_path / "volume")
    get_v1, _ = _edgar()
    filings.pull(volume_store, 1, get_v1, datetime(2026, 6, 1, tzinfo=UTC))
    expected = volume_store.bars(Source("sec-text", "1"))

    class FakeVolume:
        def read_file(self, path):
            return [(volume_store.root / path).read_bytes()]

    # Machine 2: volume_seed copies only observations/sec-text/1.jsonl (not filings/1/).
    shared = Store(tmp_path / "shared")
    run_store = Store(tmp_path / "run")
    source = Source("sec-text", "1")
    assert volume_seed.seed(FakeVolume(), shared, [(source, "daily")]) == {"sec-text/1": "seeded"}
    assert not (shared.root / "filings").exists()

    # pull_through runs tick.pull -> filings.fetch with last = seeded bar's time: zero docs read.
    get_m2, asked = _edgar()
    fetchers_map = {"sec-text": functools.partial(filings.fetch, get=get_m2)}
    statuses = pullcache.pull_through(
        run_store,
        shared,
        fetchers_map,
        {(source, "daily"): "daily"},
        datetime(2026, 6, 2, tzinfo=UTC),
    )
    assert statuses == {"sec-text/1": "ok"}
    assert run_store.bars(source) == expected
    assert [u for u in asked if u.endswith(".htm")] == []
    assert not (shared.root / "filings").exists()


def test_the_fetcher_needs_the_store_s_root():
    get, asked = _edgar()
    with pytest.raises(ValueError, match="^no store root: sec-text keeps"):
        filings.fetch("1", "daily", None, get=get)
    assert asked == []


def test_sec_text_is_in_the_tick_with_its_root(tmp_path):
    from open_familyoffice import tick
    from open_familyoffice.schedule import DAILY

    assert "sec-text" in fetchers.FETCHERS and "sec-text" in fetchers.ROOTED
    seen = {}

    def fake(symbol, horizon, last, root=None):
        seen.update(symbol=symbol, root=root)
        return []

    store = Store(tmp_path)
    tick._pull_one(store, {"sec-text": fake}, Source("sec-text", "1"), DAILY, datetime.now(UTC))
    assert seen == {"symbol": "1", "root": tmp_path}
    tick._pull_one(store, {"fred": fake}, Source("fred", "X"), DAILY, datetime.now(UTC))
    assert seen == {"symbol": "X", "root": None}  # only a rooted dataset gets the root


def test_a_pull_with_word_lists_records_tone(tmp_path):
    from open_familyoffice.data.filings.tone import Dictionary

    words = Dictionary("test", {"negative": frozenset({"risk"})})
    store = Store(tmp_path)
    filings.pull(store, 1, _edgar()[0], datetime(2026, 6, 1, tzinfo=UTC), dictionary=words)
    bars = store.bars(Source("sec-text", "1"))  # with tone, the first 10-K has a bar too
    assert bars and all(any(k.startswith("tone_negative") for k in b.values) for b in bars)


def test_a_filing_s_measures_are_known_at_its_acceptance_time_not_when_pulled(tmp_path):
    from open_familyoffice.data.markets.actions import known_at

    accepted = datetime(2015, 10, 28, 20, 31, tzinfo=UTC)
    store, source = Store(tmp_path), Source(filings.DATASET, "320193")
    store.record(source, [Bar(accepted.isoformat(), {"jaccard_full": 0.6})],
                 datetime(2026, 12, 2, tzinfo=UTC))  # fmt: skip
    delay = fetchers.BACKFILL[filings.DATASET]
    assert delay == fetchers.timedelta(0)
    seen = known_at(store.records(source), accepted, delay)
    assert [b.values["jaccard_full"] for b in seen] == [0.6]
    assert known_at(store.records(source), accepted - fetchers.timedelta(seconds=1), delay) == []
