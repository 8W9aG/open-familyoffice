"""Every fetcher names the project's repository in its User-Agent (#3691)."""

# Reads data: open_familyoffice

import ast
from pathlib import Path

import open_familyoffice
from open_familyoffice.data.markets import web

PACKAGE = Path(open_familyoffice.__file__).parent


def bare(source: str) -> list[int]:
    """The lines that set an agent to fixed text which names the project but no address."""
    lines = []
    for node in ast.walk(ast.parse(source)):
        values = []
        if isinstance(node, ast.Dict):
            values = [v for k, v in zip(node.keys, node.values, strict=True)
                      if isinstance(k, ast.Constant) and k.value == "User-Agent"]  # fmt: skip
        elif isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "AGENT" for t in node.targets
        ):
            values = [node.value]
        lines += [v.lineno for v in values if isinstance(v, ast.Constant)
                  and str(v.value).startswith("open-familyoffice")
                  and web.REPOSITORY not in v.value]  # fmt: skip
    return lines


def test_the_agent_names_the_project_and_its_repository():
    assert web.AGENT == "open-familyoffice (https://github.com/8W9aG/open-familyoffice)"


def test_the_check_finds_a_bare_name_in_a_constant_and_in_a_header():
    assert bare('AGENT = "open-familyoffice"\nh = {"User-Agent": "open-familyoffice x"}') == [1, 2]
    assert bare('AGENT = web.AGENT\nh = {"User-Agent": AGENT, "x": "open-familyoffice"}') == []


def test_no_fetcher_sends_the_bare_name():
    found = {str(path.relative_to(PACKAGE)): lines for path in sorted(PACKAGE.rglob("*.py"))
             if (lines := bare(path.read_text(encoding="utf-8")))}  # fmt: skip
    assert found == {}, "send web.AGENT instead: EIA's site refuses the bare name (#3691)"
