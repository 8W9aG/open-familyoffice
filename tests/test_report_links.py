"""Tests for the links and anchors in a ticker report's page (#2433)."""

import pytest
from markdown_it import MarkdownIt

from open_familyoffice.research import report_links as rl


def _html(text, units=None):
    md = MarkdownIt("commonmark").enable("table")
    tokens = md.parse(text)
    found = rl.anchor(tokens)
    rl.link(tokens, (units or {}).get)
    return md.renderer.render(tokens, md.options, {}), found


def test_anchor_only_marks_second_level_headings():
    html, found = _html("# Top\n\n## 1. What it is\n\ntext\n\n### Sub\n\n## The data\n")
    assert found == [("1. What it is", "1-what-it-is"), ("The data", "the-data")]
    assert "<h1>Top</h1>" in html and "<h3>Sub</h3>" in html
    assert '<h2 id="the-data">' in html


def test_issue_numbers_link_but_entities_and_words_do_not():
    html, _ = _html("#1 then a#2, x/#3 and &#35;4 and (#56). End #7")
    issue = rl.ISSUES
    assert f'<a href="{issue}1">#1</a>' in html and f'(<a href="{issue}56">#56</a>)' in html
    assert f'<a href="{issue}7">#7</a>' in html
    assert "a#2" in html and "x/#3" in html and issue + "2" not in html and issue + "3" not in html


def test_links_inside_tables_and_emphasis_and_nested_links_left_alone():
    text = "| A |\n| - |\n| `u1` **#9** |\n\n[see `u1` #8](https://x.org/#8)\n"
    html, _ = _html(text, {"u1": "../tickers/u1.html"})
    assert '<a href="../tickers/u1.html"><code>u1</code></a>' in html
    assert f'<strong><a href="{rl.ISSUES}9">#9</a></strong>' in html
    assert '<a href="https://x.org/#8">see <code>u1</code> #8</a>' in html
    assert html.count("<a ") == 3


def test_text_after_a_link_is_linked_again():
    html, _ = _html("[a](b.md) then #4")
    assert html == f'<p><a href="../tickers/b.html">a</a> then <a href="{rl.ISSUES}4">#4</a></p>\n'


def test_added_links_are_whole_link_tokens_and_text_keeps_its_token():
    md = MarkdownIt("commonmark")
    tokens = md.parse("`u1` and #3 end")
    rl.link(tokens, {"u1": "p.html"}.get)
    kinds = [(t.type, t.tag, t.content) for t in tokens[1].children]
    assert kinds == [("link_open", "a", ""), ("code_inline", "code", "u1"), ("link_close", "a", ""),
                     ("text", "", " and "), ("link_open", "a", ""), ("text", "", "#3"),
                     ("link_close", "a", ""), ("text", "", " end")]  # fmt: skip


def test_slug_drops_dashes_at_the_ends():
    assert rl.slug(" The data! ") == "the-data"
    assert rl.slug("7. Ideas?") == "7-ideas"


GITHUB = "https://github.com/8W9aG/open-familyoffice/blob/main/"


@pytest.mark.parametrize(
    ("href", "page"),
    [
        ("../../papers/p-1/README.md", "../research/p-1/index.html"),
        ("../../papers/p-1/README.md#addenda", "../research/p-1/index.html#addenda"),
        ("../../papers/p-1/data.csv", GITHUB + "papers/p-1/data.csv"),
        ("../../papers/README.md", GITHUB + "papers/README.md"),
        ("../../docs/literature/carry.md#summary", "../research/literature/carry.html#summary"),
        ("../../docs/literature/README.md", "../research/literature/index.html"),
        ("../../docs/tickers/XTZ-USD.md", "../tickers/XTZ-USD.html"),
        ("../../docs/analyses/perf.md#runs", GITHUB + "docs/analyses/perf.md#runs"),
        ("es-vol-target.md", "../strategies/es-vol-target.html"),
        ("equity-premium.yaml", "../strategies/equity-premium.html"),
        ("../portfolios/mix.md", "../portfolios/mix.html"),
        ("../tickers/SPY.yaml", "../tickers/SPY.html"),
        ("../datasets/fred.yaml", "../datasets/fred.html"),
        ("../README.md", GITHUB + "registry/README.md"),
        ("../../../elsewhere/a.md", "../../../elsewhere/a.md"),
        ("../../..", "../../.."),
        ("#costs", "#costs"),
        ("/about.html", "/about.html"),
        ("//example.com/a.md", "//example.com/a.md"),
        ("mailto:a@example.com", "mailto:a@example.com"),
        ("https://example.com/a.md#b", "https://example.com/a.md#b"),
        ("http://[", "http://["),  # urlsplit refuses it
    ],
)
def test_a_writeups_link_goes_to_its_page_or_to_github(href, page):
    assert rl.site_page(href, "registry/strategies") == page
