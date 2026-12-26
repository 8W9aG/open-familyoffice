"""Tests for quarterly ticker research report parsing, staleness and rendering (#1706)."""

# Reads data: docs/tickers

from datetime import UTC, datetime, timedelta, timezone

import pytest

from open_familyoffice.research import report_dress as rd
from open_familyoffice.research import reports as tr

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=UTC)


def _write(folder, name, text):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    path.write_text(text, encoding="utf-8")
    return path


def test_quarter_of_uses_utc_and_covers_all_four_quarters():
    assert tr.quarter_of(datetime(2026, 1, 1, tzinfo=UTC)) == "2026Q1"
    assert tr.quarter_of(datetime(2026, 3, 31, 23, 59, tzinfo=UTC)) == "2026Q1"
    # 2026-03-31 23:00 UTC-5 is 2026-04-01 04:00 UTC -> Q2
    est = timezone(timedelta(hours=-5))
    assert tr.quarter_of(datetime(2026, 3, 31, 23, 0, tzinfo=est)) == "2026Q2"
    assert tr.quarter_of(datetime(2026, 7, 15, tzinfo=UTC)) == "2026Q3"
    assert tr.quarter_of(datetime(2026, 12, 31, 23, 59, tzinfo=UTC)) == "2026Q4"


def test_quarter_key_parses_valid_and_rejects_malformed():
    assert tr.quarter_key("2025Q4") < tr.quarter_key("2026Q1") < tr.quarter_key("2026Q4")
    for bad in ("2026Q0", "2026Q5", "26Q1", "2026-Q1", "bad"):
        with pytest.raises(ValueError, match="a quarter is <year>Q<1 to 4>"):
            tr.quarter_key(bad)


def test_stale_state_and_coverage():
    q3 = tr.Report(
        "OLD", datetime(2026, 9, 30, tzinfo=UTC), "2026Q3", "2026-09-29", None, ("s",), "b\n"
    )
    q4 = tr.Report(
        "NEW", datetime(2026, 10, 1, tzinfo=UTC), "2026Q4", "2026-10-01", None, ("s",), "b\n"
    )
    next_yr = tr.Report(
        "FUT", datetime(2027, 1, 2, tzinfo=UTC), "2027Q1", "2027-01-01", None, ("s",), "b\n"
    )
    found = {"OLD": q3, "NEW": q4, "FUT": next_yr}
    assert tr.stale(q3, NOW) is True
    assert tr.stale(q4, NOW) is False
    assert tr.stale(next_yr, NOW) is False
    assert tr.state("OLD", found, NOW) == tr.STALE
    assert tr.state("NEW", found, NOW) == tr.FRESH
    assert tr.state("MISS", found, NOW) == tr.MISSING
    assert tr.coverage(["OLD", "NEW", "MISS", "MISS2"], found, NOW) == tr.Coverage(1, 1, 2)


def test_ideas_extracts_bullets_from_section_eight():
    body = (
        "## 1. What it is\n\n- Not an idea.\n\n"
        "## 8. Ideas\n\n"
        "- Momentum after earnings (data_through 2026-12-01).\n"
        "* Volatility scaling (data_through 2026-12-01).\n"
        "\nPlain text line.\n"
        "## Appendix\n\n- Ignored.\n"
    )
    rep = tr.Report("SPY", NOW, "2026Q4", "2026-12-01", None, ("s",), body)
    assert tr.ideas(rep) == (
        "Momentum after earnings (data_through 2026-12-01).",
        "Volatility scaling (data_through 2026-12-01).",
    )
    short = tr.Report("SPY", NOW, "2026Q4", "2026-12-01", None, ("s",), "## Ideas\n- One.\n")
    assert tr.ideas(short) == ("One.",)
    old = tr.Report("SPY", NOW, "2026Q4", "2026-12-01", None, ("s",), "## 7. Ideas\n- Two.\n")
    assert tr.ideas(old) == ("Two.",)
    none = tr.Report("SPY", NOW, "2026Q4", "2026-12-01", None, ("s",), "## 1. What it is\nHi.\n")
    assert tr.ideas(none) == ()


def test_parse_valid_variants_and_load_skips_readme(tmp_path):
    _write(tmp_path, "README.md", "# Format\n")
    _write(
        tmp_path,
        "SPY.md",
        "---\n"
        "ticker: SPY\n"
        "written: 2026-11-02T10:30:00Z\n"
        "quarter: 2026Q4\n"
        "data_through: 2026-10-30\n"
        "driver: agy/gemini-4\n"
        "sources:\n  - https://example.com/spy\n"
        "---\n\n## 1. What it is\n\nETF.\n",
    )
    _write(
        tmp_path,
        "GLD.md",
        "---\n"
        "ticker: GLD\n"
        "written: '2026-08-10T05:00:00+02:00'\n"
        "quarter: 2026Q3\n"
        "data_through: 2026-08-09T12:00:00Z\n"
        "driver: ''\n"
        "sources: ['fact sheet']\n"
        "---\nBody.\n",
    )
    _write(
        tmp_path,
        "AGG.md",
        "---\n"
        "ticker: AGG\n"
        "written: 2026-10-02T00:00:00Z\n"
        "quarter: 2026Q4\n"
        "data_through: '2026-10-01'\n"
        "sources: ['a']\n"
        "---\nBonds.\n",
    )
    loaded = tr.load(tmp_path)
    assert list(loaded) == ["AGG", "GLD", "SPY"]
    spy = loaded["SPY"]
    assert spy.ticker == "SPY" and spy.quarter == "2026Q4" and spy.data_through == "2026-10-30"
    assert spy.driver == "agy/gemini-4" and spy.sources == ("https://example.com/spy",)
    assert spy.written == datetime(2026, 11, 2, 10, 30, tzinfo=UTC)
    assert loaded["GLD"].driver is None and loaded["GLD"].data_through == "2026-08-09"
    assert loaded["GLD"].written == datetime(2026, 8, 10, 3, 0, tzinfo=UTC)
    assert loaded["AGG"].data_through == "2026-10-01"
    assert tr.load(tmp_path / "missing") == {}


@pytest.mark.parametrize(
    ("text", "match"),
    [
        ("no front matter\n", "front matter between --- lines"),
        ("---\nnot closed\n", "front matter between --- lines"),
        ("---\n- a list\n---\nbody\n", "front matter is not a mapping"),
        ("---\nticker: AAA\n---\nbody\n", "has no written, quarter, data_through, sources"),
        (
            "---\nticker: BBB\nwritten: 2026-10-01T00:00:00Z\nquarter: 2026Q4\n"
            "data_through: 2026-10-01\nsources: [a]\n---\nb\n",
            "ticker BBB is not the file's name",
        ),
        (
            "---\nticker: AAA\nwritten: '2026-10-01T00:00:00'\nquarter: 2026Q4\n"
            "data_through: 2026-10-01\nsources: [a]\n---\nb\n",
            "written needs a time zone",
        ),
        (
            "---\nticker: AAA\nwritten: 2026-10-01T00:00:00Z\nquarter: 2026Q9\n"
            "data_through: 2026-10-01\nsources: [a]\n---\nb\n",
            "a quarter is <year>Q<1 to 4>",
        ),
        (
            "---\nticker: AAA\nwritten: 2026-10-01T00:00:00Z\nquarter: 2026Q3\n"
            "data_through: 2026-10-01\nsources: [a]\n---\nb\n",
            "quarter 2026Q3 is not 2026-10-01's, 2026Q4",
        ),
        (
            "---\nticker: AAA\nwritten: 2026-10-01T00:00:00Z\nquarter: 2026Q4\n"
            "data_through: 2026-10-01\nsources: []\n---\nb\n",
            "sources is a list of at least one source",
        ),
        (
            "---\nticker: AAA\nwritten: 2026-10-01T00:00:00Z\nquarter: 2026Q4\n"
            "data_through: 2026-10-01\nsources: single\n---\nb\n",
            "sources is a list of at least one source",
        ),
    ],
)
def test_parse_rejects_malformed_reports(tmp_path, text, match):
    path = _write(tmp_path, "AAA.md", text)
    with pytest.raises(ValueError, match=match):
        tr.parse(path)


def test_render_escapes_html_keeps_tables_and_marks_staleness(monkeypatch):
    seen = []
    monkeypatch.setattr(tr, "redact_text", lambda s: seen.append(s) or s.replace("Secret", "Clean"))
    rep = tr.Report(
        "SPY",
        datetime(2026, 9, 15, 10, 0, tzinfo=UTC),
        "2026Q3",
        "2026-09-14",
        None,
        ("s",),
        "Secret <script>x</script>\n\n| A | B |\n| - | - |\n| 1 | 2 |\n",
    )
    view = tr.render(rep, NOW)
    assert view.stale is True and view.written_date == "2026-09-15"
    assert len(seen) == 1
    assert "Clean" in view.html and "&lt;script&gt;" in view.html and "<table>" in view.html


EVERY = "".join(f"## {n}. {t}\n\nText.\n\n" for n, t in enumerate(tr.SECTIONS, 1))


def _report(body, summary="", sources=("s",)):
    return tr.Report("SPY", datetime(2026, 12, 1, tzinfo=UTC), "2026Q4", "2026-11-30", None,
                     tuple(sources), body, summary)  # fmt: skip


def _summed(body):
    return _report(body, "Sum.")


def test_parse_reads_an_optional_summary_on_one_line(tmp_path):
    head = "---\nticker: AAA\nwritten: 2026-12-01T00:00:00Z\nquarter: 2026Q4\n"
    head += "data_through: 2026-11-30\nsources: [s]\n"
    plain = _write(tmp_path, "AAA.md", head + "---\nBody\n")
    assert tr.parse(plain).summary == ""
    folded = _write(tmp_path, "AAA.md", head + "summary: >-\n  One  line,\n  two.\n---\nBody\n")
    assert tr.parse(folded).summary == "One line, two."


def test_problems_wants_the_eight_sections_in_order_and_no_dated_note():
    assert tr.problems(_summed(EVERY)) == []
    swapped = EVERY.replace("## 1. What it is", "## 1. What is it")
    wanted = [f"{n}. {t}" for n, t in enumerate(tr.SECTIONS, 1)]
    got = ["1. What is it", *wanted[1:]]
    assert tr.problems(_summed(swapped)) == [f"SPY: the ## headings are {got}, not {wanted}"]
    assert len(tr.problems(_summed(EVERY + "## Extra\n"))) == 1
    noted = EVERY + "**Note, 2026-12-09 (#2297):** it did.\n\n**Update 2026-12-10:** again.\n"
    assert tr.problems(_summed(noted)) == [
        "SPY: fold the dated note **Note, 2026-12-09 (#2297):** into the text",
        "SPY: fold the dated note **Update 2026-12-10:** into the text",
    ]
    assert tr.problems(_summed(EVERY + "**Note:** undated, and a date 2026-12-09 outside.\n")) == []


def test_every_report_in_the_repo_has_the_format():
    found = tr.load()
    assert found
    assert [p for r in found.values() for p in tr.problems(r)] == []


def test_render_gives_anchors_sources_summary_and_links():
    body = (
        EVERY + "See `crypto-credit-calm`, `other`, #2297 and [`fred` #12](../literature/x.md).\n"
    )
    units = {
        "crypto-credit-calm": "../strategies/crypto-credit-calm.html",
        "fred": "../datasets/fred.html",
    }.get
    view = tr.render(_report(body, "Sum #5.", ("https://a.org/x", "A book (2001)")), NOW, units)
    assert view.sections[0] == ("1. What it is", "1-what-it-is")
    assert len(view.sections) == 8 and '<h2 id="8-ideas">' in view.html
    assert view.sources == (
        ("https://a.org/x", "https://a.org/x", "a.org"),
        ("A book (2001)", None, None),
    )
    assert view.summary == f'<p>Sum <a href="{tr.report_links.ISSUES}5">#5</a>.</p>\n'
    assert (
        '<a href="../strategies/crypto-credit-calm.html"><code>crypto-credit-calm</code></a>'
        in view.html
    )
    assert "<code>other</code>" in view.html and "other.html" not in view.html
    assert f'<a href="{tr.report_links.ISSUES}2297">#2297</a> and ' in view.html
    # An author's link keeps its text, and its target moves to the site's page.
    assert '<a href="../research/literature/x.html"><code>fred</code> #12</a>' in view.html
    assert tr.render(_report(body), NOW).summary == ""
    assert "<a" not in tr.render_markdown("`crypto-credit-calm` and #1")
    linked = tr.render_markdown("`crypto-credit-calm`", units)
    code = "<code>crypto-credit-calm</code>"
    assert linked == f'<p><a href="../strategies/crypto-credit-calm.html">{code}</a></p>\n'
    # The renderer reads its options: a hard break is XHTML.
    assert tr.render_markdown("a  \nb") == "<p>a<br />\nb</p>\n"


def test_a_source_that_is_no_valid_address_is_shown_as_text():  # #4372
    view = tr.render(_report(EVERY, "S", ("http://[", "https://a.org/x")), NOW)
    assert view.sources == (
        ("http://[", None, None),
        ("https://a.org/x", "https://a.org/x", "a.org"),
    )


def test_parse_names_the_file_when_written_has_no_time_zone(tmp_path):
    head = "---\nticker: AAA\nwritten: 2026-12-01T00:00:00\nquarter: 2026Q4\n"
    path = _write(tmp_path, "AAA.md", head + "data_through: 2026-11-30\nsources: [s]\n---\nB\n")
    with pytest.raises(ValueError, match=f"^{path}: written needs a time zone"):
        tr.parse(path)


def test_parse_splits_at_the_first_fence_and_wants_a_mapping_before_it(tmp_path):
    head = "---\nticker: AAA\nwritten: 2026-12-01T00:00:00Z\nquarter: 2026Q4\n"
    head += "data_through: 2026-11-30\nsources: [s]\n---\n"
    ruled = _write(tmp_path, "AAA.md", head + "Above.\n\n---\n\nBelow.\n")
    assert tr.parse(ruled).body == "Above.\n\n---\n\nBelow.\n"
    empty = _write(tmp_path, "AAA.md", "---\n---\nBody\n")
    with pytest.raises(ValueError, match="starts with front matter between --- lines"):
        tr.parse(empty)


def test_dress_frames_tables_and_marks_caveats_and_quotes():
    body = (
        "| A | B |\n| - | -: |\n| 1 | 2 |\n\n"
        "- **Survivorship:** gone.\n- **Shape:** wide.\n\n"
        "**Hindsight.** Known now.\n\n**Shape.** Not a caveat.\n\n"
        "Text with **Warning:** inside.\n\n> Quoted.\n"
    )
    html = tr.render_markdown(body)
    frame = f'<div class="{rd.TABLE_CLASS}">\n<table>'
    assert frame in html and "</table>\n</div>\n" in html
    assert '<th style="text-align:right">B</th>' in html  # Markdown keeps the alignment
    callout = f'class="{rd.CAVEAT_CLASS}"'
    assert f"<li {callout}><strong>Survivorship:</strong> gone.</li>" in html
    assert "<li><strong>Shape:</strong> wide.</li>" in html
    assert f"<p {callout}><strong>Hindsight.</strong> Known now.</p>" in html
    assert "<p><strong>Shape.</strong> Not a caveat.</p>" in html
    assert "<p>Text with <strong>Warning:</strong> inside.</p>" in html
    assert f"<blockquote {callout}>" in html
    assert html.count(callout) == 3
    # A loose list item, and a caveat as the second paragraph of an item.
    loose = tr.render_markdown("- **Caveat:** a.\n\n  **Caution:** b.\n\n- c\n")
    assert f"<li {callout}>\n<p><strong>Caveat:</strong> a.</p>" in loose
    assert f"<p {callout}><strong>Caution:</strong> b.</p>" in loose
    # A line that is only the opening of bold text is no caveat, and every label counts.
    alone = rd.Token("inline", "", 0)
    alone.children = [rd.Token("text", "", 0), rd.Token("strong_open", "strong", 1)]
    assert rd.caveat(alone) is False and rd.caveat(rd.Token("inline", "", 0)) is False
    strong = rd.Token("strong_open", "strong", 1)
    strong.children = [strong, rd.Token("text", "", 0, content="Warning:")]
    assert rd.caveat(strong) is False  # only a line of text is a caveat
    # A caveat label in a heading or a table cell is no callout.
    cells = tr.render_markdown(
        "## **Warning:** h\n\n| **Caution:** a |\n| - |\n| **Caveat:** b |\n"
    )
    assert rd.CAVEAT_CLASS not in cells
    for label in rd.CAVEATS:
        assert callout in tr.render_markdown(f"**{label} risk:** x.")
