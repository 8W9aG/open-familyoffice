"""The site's PII filter keeps every DOI that a paper cites (#2478).

The phone recogniser read ``2016.42.4.059`` in ``10.3905/jpm.2016.42.4.059`` as a phone
number. So the rendered references showed ``doi.org/10.3905/jpm.[removed]``.
"""

# Reads data: papers

from __future__ import annotations

import re
from pathlib import Path

import pytest

pytest.importorskip("presidio_analyzer")

from labinacan.site.pii import redact_text  # noqa: E402

PAPERS = Path(__file__).resolve().parent.parent / "papers"
# A DOI as a paper's README writes it: bare, after "doi:", or in a doi.org link.
DOI = re.compile(r"\b10\.\d{4,9}/[^\s)\]>\"'`]+")
JPM_DOIS = ("10.3905/jpm.2016.42.4.059", "10.3905/jpm.2014.40.5.094")


def _cited_dois() -> list[str]:
    """Each distinct DOI in a paper's README, without trailing punctuation."""
    found = {
        match.group().rstrip(".,;:")
        for readme in PAPERS.glob("*/README.md")
        for match in DOI.finditer(readme.read_text(encoding="utf-8"))
    }
    return sorted(found)


@pytest.mark.parametrize("doi", JPM_DOIS)
@pytest.mark.parametrize("form", ["doi:{}", "https://doi.org/{}", "[ref](https://doi.org/{})"])
def test_a_jpm_doi_is_kept(doi: str, form: str) -> None:
    text = form.format(doi)
    assert redact_text(text) == text


def test_every_cited_doi_is_kept() -> None:
    dois = _cited_dois()
    assert set(JPM_DOIS) <= set(dois)  # the papers still cite the DOIs that #2478 found
    redacted = [
        doi for doi in dois if redact_text(f"https://doi.org/{doi}") != f"https://doi.org/{doi}"
    ]
    assert redacted == []
