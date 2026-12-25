"""Changelog fragments (scripts/changelog.py): the lint check and the release step."""

import importlib.util
import subprocess
from pathlib import Path

import pytest

_SPEC = importlib.util.spec_from_file_location(
    "changelog", Path(__file__).parents[1] / "scripts" / "changelog.py"
)
changelog = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(changelog)

HEAD = "# Changelog\n\nIntro.\n\n## [Unreleased]\n\n"
OLD = "## [0.0.1] - 2026-01-01\n\n### Added\n\n- **First.**\n"


def _setup(tmp_path, unreleased="", **fragments):
    log = tmp_path / "CHANGELOG.md"
    log.write_text(HEAD + unreleased + OLD)
    folder = tmp_path / "changelog.d"
    folder.mkdir()
    (folder / "README.md").write_text("How to add a fragment.\n")
    for name, text in fragments.items():
        (folder / name.replace("__", ".")).write_text(text)
    return log, folder


def test_valid_fragments_pass(tmp_path):
    log, folder = _setup(tmp_path, **{"3490__changed__md": "- **A change** (#3490).\n"})
    assert changelog.problems(log, folder) == []


def test_bad_names_empty_fragments_and_unreleased_entries_fail(tmp_path):
    log, folder = _setup(
        tmp_path,
        unreleased="### Added\n\n- **Edited by hand.**\n\n",
        **{"3490__tweaked__md": "- **x**\n", "12__fixed__md": "no bullet\n"},
    )
    found = changelog.problems(log, folder)
    assert len(found) == 3
    assert any("3490.tweaked.md" in p for p in found)
    assert any("12.fixed.md" in p and "bullet" in p for p in found)
    assert any("Unreleased section must be empty" in p for p in found)


def test_collect_groups_orders_dates_and_deletes(tmp_path):
    log, folder = _setup(
        tmp_path,
        **{
            "9__security__md": "- **Pinned.**\n",
            "2__added__md": "- **Second.**\n",
            "1__added__md": "- **First new.**\n",
            "3__removed__md": "- **Gone.**\n",
        },
    )
    assert (
        changelog.collect(
            "0.0.2", "2026-11-14", "Ships with protocol version **0.8**.", log, folder
        )
        == 4
    )
    text = log.read_text()
    assert text.startswith(
        HEAD + "## [0.0.2] - 2026-11-14\n\nShips with protocol version **0.8**.\n"
    )
    new = text[len(HEAD) : text.index("## [0.0.1]")]
    assert new.index("### Added") < new.index("### Removed") < new.index("### Security")
    assert new.index("First new.") < new.index("Second.")
    assert [p.name for p in folder.iterdir()] == ["README.md"]
    assert changelog.problems(log, folder) == []  # Unreleased is empty again
    assert OLD in text


def test_semver_bumps_while_the_version_is_0x():
    assert changelog.bump("0.0.21", ["added", "fixed"], False)[0] == "0.0.22"
    assert changelog.bump("0.0.21", ["changed"], True)[0] == "0.1.0"
    assert changelog.bump("0.0.21", ["removed"], False)[0] == "0.1.0"
    assert changelog.bump("0.3.4", ["fixed"], False)[0] == "0.3.5"


def test_semver_bumps_from_1_0():
    assert changelog.bump("1.2.3", ["fixed"], False)[0] == "1.2.4"
    assert changelog.bump("1.2.3", ["added", "fixed"], False)[0] == "1.3.0"
    assert changelog.bump("1.2.3", ["added"], True)[0] == "2.0.0"


def test_a_fragment_marked_breaking_bumps_the_minor(tmp_path, monkeypatch):
    folder = tmp_path / "changelog.d"
    folder.mkdir()
    (folder / "1.added.md").write_text("- **New.** A thing (#1).\n")
    monkeypatch.setattr(changelog, "marker_changed", lambda since: None)
    assert changelog.propose("0.0.21", "v0.0.21", folder)[0] == "0.0.22"
    (folder / "2.changed.md").write_text(f"- {changelog.BREAKING} The CLI drops `--x` (#2).\n")
    version, reasons = changelog.propose("0.0.21", "v0.0.21", folder)
    assert version == "0.1.0" and any("2.changed.md" in r for r in reasons)


def test_a_protocol_change_bumps_the_minor(tmp_path, monkeypatch):
    folder = tmp_path / "changelog.d"
    folder.mkdir()
    (folder / "1.fixed.md").write_text("- **Fix.** A fix (#1).\n")
    monkeypatch.setattr(changelog, "marker_changed", lambda since: "PROTOCOL_VERSION")
    version, reasons = changelog.propose("0.0.21", "v0.0.21", folder)
    assert version == "0.1.0" and any("PROTOCOL_VERSION" in r for r in reasons)


def test_collect_moves_relative_links_to_the_changelogs_folder(tmp_path):
    fragment = (
        "- **Reads.** [reads](../open_familyoffice/regimes/reads.py), "
        "[a section](../docs/PROTOCOL.md#6-versions), ![fig](../papers/p/fig.svg), "
        "[web](https://example.com/a/b), [here](#top), [root](/abs/path.md) (#2607).\n"
        "  [ref]: ../docs/development.md\n"
    )
    log, folder = _setup(tmp_path, **{"2607__fixed__md": fragment})
    changelog.collect("0.0.2", "2026-12-11", "", log, folder)
    text = log.read_text()
    assert "[reads](open_familyoffice/regimes/reads.py)" in text
    assert "[a section](docs/PROTOCOL.md#6-versions)" in text
    assert "![fig](papers/p/fig.svg)" in text
    assert "[ref]: docs/development.md" in text
    assert "[web](https://example.com/a/b)" in text
    assert "[here](#top)" in text
    assert "[root](/abs/path.md)" in text
    assert "../" not in text


def test_collect_leaves_one_blank_line_before_the_previous_version(tmp_path):
    log, folder = _setup(tmp_path, **{"1__added__md": "- **New.**\n"})
    changelog.collect("0.0.2", "2026-12-11", "", log, folder)
    text = log.read_text()
    assert "\n\n\n" not in text
    assert "- **New.**\n\n## [0.0.1]" in text


def test_relink_keeps_a_link_already_in_the_target_folder(tmp_path):
    assert changelog.relink("[x](a.md?raw=1)", tmp_path, tmp_path) == "[x](a.md?raw=1)"
    sub = tmp_path / "changelog.d"
    assert changelog.relink("[x](README.md)", sub, tmp_path) == "[x](changelog.d/README.md)"


def _git(root, *args):
    subprocess.run(["git", "-c", "user.name=a", "-c", "user.email=a@example.com", *args],
                   cwd=root, check=True, capture_output=True)  # fmt: skip


@pytest.fixture
def tagged(tmp_path):
    """A repository whose tag v1 has the rule's version at pkg/verdict.py, since moved."""
    (tmp_path / "pyproject.toml").write_text(
        '[tool.labinacan.breaking]\nfile = "pkg/evaluation/verdict.py"\nmarker = "VERSION ="\n'
    )
    (tmp_path / "pkg" / "evaluation").mkdir(parents=True)
    (tmp_path / "pkg" / "verdict.py").write_text("# VERSION = 9\nVERSION = 15  # the rule\n")
    (tmp_path / "pkg" / "other.py").write_text("VERSION = 16\n")
    _git(tmp_path, "init")
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-m", "first")
    _git(tmp_path, "tag", "v1")
    (tmp_path / "pkg" / "verdict.py").rename(tmp_path / "pkg" / "evaluation" / "verdict.py")
    return tmp_path


@pytest.mark.parametrize(("now", "want"), [
    ("VERSION = 15  # the decision rule", None),  # only the folder and the comment changed
    ("VERSION = 16", "VERSION"),  # other.py's 16 at the tag doesn't count
    ("VERSION = 9", "VERSION"),  # neither does a comment's 9
    ("RENAMED = 15", "VERSION"),
])  # fmt: skip
def test_the_marker_changed_only_when_its_value_did(tagged, now, want):
    (tagged / "pkg" / "evaluation" / "verdict.py").write_text(now + "\n")
    assert changelog.marker_changed("v1", tagged) == want


def test_a_marker_that_the_tag_lacks_has_changed_and_an_unknown_tag_is_an_error(tagged):
    (tagged / "pyproject.toml").write_text(
        '[tool.labinacan.breaking]\nfile = "pkg/new.py"\nmarker = "RULE ="\n'
    )
    (tagged / "pkg" / "new.py").write_text("RULE = 1\n")
    assert changelog.marker_changed("v1", tagged) == "RULE"
    with pytest.raises(RuntimeError, match="^git grep at v2: "):
        changelog.marker_changed("v2", tagged)
    (tagged / "pyproject.toml").write_text("")
    assert changelog.marker_changed("v1", tagged) is None
