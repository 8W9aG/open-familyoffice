"""A paper for each strategy and portfolio with the verdict "paper trade" (#1846).

A unit with the verdict :data:`evaluation.PROMOTED` gets a paper in ``papers/<unit-id>/``,
written with the ``write-paper`` skill. Until the paper is written, a file
``papers/awaiting_paper/<unit-id>.txt`` names the issue that holds it, as one line
``<kind>/<unit-id> #<issue>``. One file for each unit means that two PRs never edit one list.

The verdict comes from the unit's recorded backtest in the repo (``backtests/<id>.json`` or
``backtests/portfolios/<id>.json``). CI and ``next_issue.py --preflight`` can read the repo,
but not the Volume.

:func:`problems` is the check that ``tests/test_unit_papers.py`` runs on the repo.
:func:`missing` is the list that ``next_issue.py --preflight`` prints.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from open_familyoffice.backtests import BACKTESTS, PORTFOLIO_BACKTESTS
from open_familyoffice.evaluation.evaluation import PROMOTED

PAPERS = BACKTESTS.parent / "papers"  # one folder for each paper: papers/<slug>/
AWAITING = PAPERS / "awaiting_paper"  # one file for each unit whose paper isn't written yet
PAPER = "README.md"  # the paper's text in its folder
META = "paper.yml"  # the paper's metadata: the site's Research section publishes it
# The folder of each kind's recorded backtests, by the kind.
FOLDERS = {"strategies": BACKTESTS, "portfolios": PORTFOLIO_BACKTESTS}
AREA = "area: papers"  # the label of an issue that writes a paper
LINE = re.compile(r"^(strategies|portfolios)/([a-z0-9-]+) #(\d+)$")  # an awaiting file's line


def promoted(folders: dict[str, Path] = FOLDERS) -> list[tuple[str, str]]:
    """Each strategy and portfolio whose recorded backtest has the verdict :data:`PROMOTED`.

    Args:
        folders: The folder of each kind's recorded backtests, by the kind.

    Returns:
        Each unit's kind and id, sorted.
    """
    found = []
    for kind, folder in folders.items():
        for path in folder.glob("*.json"):
            if json.loads(path.read_text(encoding="utf-8")).get("verdict") == PROMOTED:
                found.append((kind, path.stem))
    return sorted(found)


def paper(unit: str, papers: Path = PAPERS) -> bool:
    """Whether the unit has its paper: ``papers/<unit>/README.md``.

    Args:
        unit: The unit's id.
        papers: The papers' folder.

    Returns:
        True when the folder holds the paper's text.
    """
    return (papers / unit / PAPER).is_file()


def published(unit: str, papers: Path = PAPERS) -> bool:
    """Whether the unit's paper is on the site: it has its metadata file too.

    Args:
        unit: The unit's id.
        papers: The papers' folder.

    Returns:
        True when the folder holds the paper's text and its ``paper.yml``.
    """
    return paper(unit, papers) and (papers / unit / META).is_file()


def awaiting(folder: Path = AWAITING) -> dict[str, tuple[str, str]]:
    """Each awaiting file's unit, by the file's name.

    Args:
        folder: The folder of the awaiting files.

    Returns:
        The kind and the id in each file, by the file's name. A file whose line is
        malformed gives ``("", "")``.
    """
    out = {}
    for path in sorted(folder.glob("*.txt")):
        match = LINE.match(path.read_text(encoding="utf-8").strip())
        out[path.name] = (match[1], match[2]) if match else ("", "")
    return out


def page(kind: str, unit: str) -> str:
    """The unit's page on the site, as a paper links to it: ``<kind>/<unit>.html``.

    Args:
        kind: The unit's kind: "strategies" or "portfolios".
        unit: The unit's id.

    Returns:
        The page's path from the site's root.
    """
    return f"{kind}/{unit}.html"


def missing(
    folders: dict[str, Path] = FOLDERS, papers: Path = PAPERS, folder: Path = AWAITING
) -> list[tuple[str, str]]:
    """Each promoted unit with no paper and no awaiting file: it needs a paper's issue.

    Args:
        folders: The folder of each kind's recorded backtests, by the kind.
        papers: The papers' folder.
        folder: The folder of the awaiting files.

    Returns:
        Each such unit's kind and id, sorted.
    """
    waiting = set(awaiting(folder).values())
    return [(k, u) for k, u in promoted(folders) if not paper(u, papers) and (k, u) not in waiting]


def problems(
    folders: dict[str, Path] = FOLDERS, papers: Path = PAPERS, folder: Path = AWAITING
) -> list[str]:
    """What breaks the rule: each line names a unit or a file, and what to do.

    Args:
        folders: The folder of each kind's recorded backtests, by the kind.
        papers: The papers' folder.
        folder: The folder of the awaiting files.

    Returns:
        One line for each problem. Empty when the rule holds.
    """
    units = promoted(folders)
    # A promoted unit needs its paper, or an awaiting file that names the paper's issue.
    out = [
        f"{k}/{u}: its verdict is {PROMOTED!r} and it has no papers/{u}/{PAPER}; open an issue "
        f"for its paper and add {folder.name}/{u}.txt with the line '{k}/{u} #<issue>'"
        for k, u in missing(folders, papers, folder)
    ]
    # An awaiting file must name one unit that is promoted and has no paper yet.
    for name, (kind, unit) in awaiting(folder).items():
        if not unit:
            out.append(f"{folder.name}/{name}: write one line '<kind>/<unit-id> #<issue>'")
        elif name != f"{unit}.txt":
            out.append(f"{folder.name}/{name}: name the file {unit}.txt")
        elif paper(unit, papers):
            out.append(f"{folder.name}/{name}: {unit} has its paper now; delete the file")
        elif (kind, unit) not in units:
            out.append(f"{folder.name}/{name}: {kind}/{unit} is not {PROMOTED!r}; delete it")
    # A written paper links to its unit's page, so a reader of the paper finds the unit.
    for kind, unit in units:
        text = (papers / unit / PAPER).read_bytes() if paper(unit, papers) else b""
        if text and page(kind, unit).encode() not in text:
            out.append(f"papers/{unit}/{PAPER}: link to the unit's page, {page(kind, unit)}")
    return out


def links(units: list[str], papers: Path = PAPERS) -> dict[str, str]:
    """Each unit's paper on the site, by the unit's id, for the units whose paper is published.

    Args:
        units: The units' ids.
        papers: The papers' folder.

    Returns:
        The path of each published paper's page from the site's root: ``research/<id>/index.html``.
    """
    return {u: f"research/{u}/index.html" for u in units if published(u, papers)}


def unissued(issues: list[dict[str, Any]]) -> list[str]:
    """Each :func:`missing` unit that no open paper issue names, for ``--preflight``.

    An open issue counts when it has the label :data:`AREA` and its title names the unit's
    id. Anyone can write a title, but only the maintainer and the agents set labels.

    Args:
        issues: The open issues, each with its ``title`` and its ``labels``.

    Returns:
        One line ``paper missing: <kind>/<id>`` for each such unit.
    """
    titles = [i["title"] for i in issues if AREA in (lab["name"] for lab in i["labels"])]
    return [
        f"paper missing: {kind}/{unit}"
        for kind, unit in missing()
        if not any(re.search(rf"(?<![\w-]){re.escape(unit)}(?![\w-])", t) for t in titles)
    ]
