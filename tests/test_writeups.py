"""The summary "In brief" of each write-up, and how a unit's page shows it (#1354)."""

# Reads data: backtests, registry/portfolios, registry/strategies, site

import json
import re

import pytest

from open_familyoffice import backtests, units
from open_familyoffice.site import result_line, unit_papers, writeup
from tests.test_backtests_site import _build
from tests.test_units import root  # noqa: F401  (a fixture)

BRIEF = (
    "## In brief\n\n"
    "- **Claim:** Pairs revert.\n"
    "- **Rule:** Hold the cheap leg, `X`, long.\n"
    "- **Result:** Sharpe +0.5 against +0.8; rejected.\n"
)
WRITEUP = f"# Pair\n\nDrawn first.\n\n{BRIEF}\n## The claim\n\nThe long claim.\n"


def _writeups():
    """Every write-up in the registry, with its recorded backtest's file."""
    for kind, folder in (("strategies", backtests.BACKTESTS),
                         ("portfolios", backtests.PORTFOLIO_BACKTESTS)):  # fmt: skip
        for path in sorted((units.REGISTRY / kind).glob("*.md")):
            yield pytest.param(path, folder / f"{path.stem}.json", id=f"{kind}/{path.stem}")


def test_split_takes_out_the_three_lines_and_their_section():
    brief, rest = writeup.split(WRITEUP)
    assert brief == writeup.Brief(
        "Pairs revert.", "Hold the cheap leg, `X`, long.", "Sharpe +0.5 against +0.8; rejected."
    )
    assert rest == "# Pair\n\nDrawn first.\n\n## The claim\n\nThe long claim.\n"
    assert brief.words() == 13


def test_split_reads_a_summary_at_the_end_of_the_text():
    brief, rest = writeup.split("# Pair\n\n" + BRIEF)
    assert brief is not None and brief.claim == "Pairs revert."
    assert rest == "# Pair\n\n"


def test_split_leaves_a_writeup_with_no_summary_as_it_is():
    text = "# Pair\n\n## The claim\n\nIn brief, it works.\n"
    assert writeup.split(text) == (None, text)


@pytest.mark.parametrize(
    "body",
    [
        "- **Claim:** a.\n- **Rule:** b.\n",  # a line is missing
        "- **Rule:** b.\n- **Claim:** a.\n- **Result:** c.\n",  # out of order
        "- **Claim:** a.\n- **Rule:** b.\n- **Result:** c.\n- **Note:** d.\n",  # a fourth
        "- **Claim:** a.\nSome prose.\n- **Rule:** b.\n- **Result:** c.\n",  # not a line
        "- **Claim:**\n- **Rule:** b.\n- **Result:** c.\n",  # an empty line
    ],
)
def test_split_refuses_a_section_that_is_not_the_three_lines(body):
    lines = r"must hold exactly the lines - \*\*Claim:\*\* \.\.\., - \*\*Rule:\*\* \.\.\., "
    with pytest.raises(ValueError, match=lines):
        writeup.split(f"# Pair\n\n## In brief\n\n{body}\n## The claim\n")


@pytest.mark.parametrize(("path", "record"), list(_writeups()))
def test_every_writeup_has_a_short_summary_with_its_recorded_verdict(path, record):
    brief, _ = writeup.split(path.read_text(encoding="utf-8"))
    assert brief is not None, (
        f"{path.name} needs a '## {writeup.HEADING}' section: "
        "see choose-next-experiment, step 6 (#1354)"
    )
    assert brief.words() <= writeup.MAX_WORDS, (
        f"{path.name}'s summary has {brief.words()} words, over {writeup.MAX_WORDS}"
    )
    kept = json.loads(record.read_text(encoding="utf-8"))
    verdict = kept["verdict"]
    assert brief.result.endswith(f"; {verdict}."), (
        f"{path.name}'s Result line must end with its recorded verdict: '; {verdict}.'"
    )
    assert brief.result == result_line.refresh(brief.result, kept), (
        f"{path.name}'s Result line has a figure that its record doesn't: "
        f"run scripts/refresh_result_lines.py {path.stem} (#4252)"
    )
    assert result_line.unread_ratios(brief.result, kept) == [], (
        f"{path.name}'s Result line has a ratio that its record doesn't hold: move it to the "
        "body (#4252)"
    )


def test_a_page_with_a_summary_shows_it_and_folds_the_writeup(root, tmp_path):  # noqa: F811
    (root / "strategies" / "pair.md").write_text(WRITEUP, encoding="utf-8")
    page, _ = _build(root, tmp_path)
    description = units.load(root).strategies["pair"].description
    assert "In brief</h2>" in page and "<strong>Claim:</strong> Pairs revert." in page
    assert "<code>X</code>" in page  # each line is rendered as inline Markdown
    assert description not in page  # the summary takes the description's place
    start = page.index('<details id="write-up"')
    folded = page[start : page.index("</details>", start)]
    assert "Read the full write-up" in folded and "The long claim." in folded
    assert '<details id="write-up" class="group mt-6">' in page  # closed: no "open"
    assert "Pairs revert." not in folded  # the summary is not shown twice
    assert 'closest("details")' in page  # a contents link opens the folded write-up
    assert page.index("In brief</h2>") < page.index("Read the full write-up")


def test_a_page_without_a_summary_shows_description_and_whole_writeup(root, tmp_path):  # noqa: F811
    (root / "strategies" / "pair.md").write_text("# Pair\n\n## The claim\n\nLong.\n")
    page, _ = _build(root, tmp_path)
    description = units.load(root).strategies["pair"].description
    assert description in page and "In brief</h2>" not in page
    assert "Read the full write-up" not in page and '<details id="write-up"' not in page
    assert "Long.</p>" in page


def test_a_unit_with_no_writeup_has_neither_part(tmp_path):
    assert writeup.render(tmp_path, "strategies", "none") == {"writeup": None, "brief": None}


def test_a_built_page_links_to_the_sites_pages_and_not_to_a_readme(root, tmp_path):  # noqa: F811
    paper = "[the paper](../../papers/mix/README.md#data)"
    text = WRITEUP.replace("Pairs revert.", f"Pairs revert, as in {paper}.")
    text += "\n| A |\n| - |\n| [B](../../docs/analyses/perf.md) |\n\n[C](other.md)\n"
    (root / "strategies" / "pair.md").write_text(text, encoding="utf-8")
    page, _ = _build(root, tmp_path)
    assert '<a href="../research/mix/index.html#data">the paper</a>' in page
    assert '/blob/main/docs/analyses/perf.md">B</a>' in page
    assert '<a href="../strategies/other.html">C</a>' in page
    assert not re.search(r'href="(?!https?:)[^"]*\.md[#"]', page)


def test_the_parser_escapes_raw_html():
    html = writeup.parser("strategies").render("A <b>word</b>.\n\n<script>x</script>\n")
    assert "&lt;b&gt;word&lt;/b&gt;" in html and "&lt;script&gt;x" in html
    assert "<b>" not in html and "<script>" not in html


def _served(href):
    """Whether the site has the page that a write-up's relative link names."""
    folder, _, name = href.split("#")[0].removeprefix("../").partition("/")
    repo = units.REGISTRY.parent
    if folder == "research" and name.startswith("literature/"):
        name = name.removeprefix("literature/").replace("index.html", "README.html")
        return (repo / "docs" / "literature" / name).with_suffix(".md").is_file()
    if folder == "research":
        return unit_papers.published(name.removesuffix("/index.html"))
    return (units.REGISTRY / folder / f"{name.removesuffix('.html')}.yaml").is_file()


@pytest.mark.parametrize("kind", ["strategies", "portfolios"])
def test_every_writeups_links_lead_to_a_page_of_the_site(kind):
    """The renderer runs without the personal-data search, which takes minutes for them all."""
    md = writeup.parser(kind)
    links = {(path.name, href)
             for path in (units.REGISTRY / kind).glob("*.md")
             for href in re.findall(r'<a href="([^"]*)"', md.render(path.read_text("utf-8")))
             if not re.match(r"https?:|#", href)}  # fmt: skip
    assert links, "the write-ups have links to the site, so the test must find some"
    assert [link for link in sorted(links) if not _served(link[1])] == []
