"""An official page's markup is read in time that grows linearly with the page (#4522)."""

import re
import time

import pytest

from open_familyoffice.data import markup
from open_familyoffice.data.macro import (
    bank_pages,
    central_bank_pages,
    eia,
    refunding_pages,
)
from open_familyoffice.data.macro.fed import pages as fed_pages

ROW, ROW_END = re.compile(r"<tr[^>]*>"), re.compile(r"</tr>")


def test_each_tag_becomes_a_space_and_an_open_one_stays():
    assert markup.untagged("a<b>c</b>d <e") == "a c d <e"
    assert markup.untagged("no tag < here") == "no tag < here"
    assert markup.untagged("<a>") == " "
    assert markup.untagged("") == ""


def test_the_tags_come_in_order_without_an_open_one():
    assert [(m[0], m.start()) for m in markup.tags("x<a b>y</a>z<c")] == [("<a b>", 1), ("</a>", 7)]


def test_a_block_runs_to_the_first_closing_tag_after_it():
    page = "</tr><tr class=x>one</tr><tr><tr>two</tr>three</tr><tr>four</tr><tr>open"
    got = [(head[0], body) for head, body in markup.blocks(page, ROW, ROW_END)]
    assert got == [("<tr class=x>", "one"), ("<tr>", "<tr>two"), ("<tr>", "four")]
    assert list(markup.blocks("<tr", ROW, ROW_END)) == []


def test_the_fed_s_text_has_one_space_between_its_words():
    assert fed_pages._text("<b>a</b> &amp;\n<i>c</i>") == "a & c"


def test_an_item_runs_to_the_next_one_of_its_name():
    opening = re.compile(r"<item\b")
    got = markup.items("x<item a>1</item><items><item>2", opening)
    assert got == [" a>1</item><items>", ">2"]
    assert markup.items("none", opening) == []


def _index(page):
    with pytest.raises(ValueError, match="has no document"):
        refunding_pages.index(page)


@pytest.mark.parametrize(("read", "part"), [
    (bank_pages.plain, "<"), (fed_pages._text, "<"), (bank_pages.cells, "<tr"),
    (bank_pages.cells, "<tr>"), (bank_pages.cells, "<td"), (bank_pages.cells, "<tr><td"),
    (lambda page: list(bank_pages.captioned(page)), "<caption"),
    (lambda page: list(bank_pages.captioned(page)), "<caption>2026</caption>"),
    (central_bank_pages.boc_items, "<item>"),
    (central_bank_pages.boc_items, "<item><title>a</title><link>b</link>"),
    (central_bank_pages.ecb_items, '<dt isoDate="2026-01-01"'),
    (central_bank_pages.ecb_items, '<dt isoDate="2026-01-01">'),
    (eia.history, "<td class='B6'>2026-Jan</td>"), (_index, "colspan=4"), (_index, "<a "),
])  # fmt: skip
def test_a_page_of_open_tags_takes_no_quadratic_time(read, part):
    # A quadratic reader takes seconds for this page, and a linear one about 0.01 s of the
    # processor's time. The limit is on that time, so a busy machine can't fail the test.
    page = part * (100_000 // len(part))
    started = time.process_time()
    read(page)
    assert time.process_time() - started < 0.5
