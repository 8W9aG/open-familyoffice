"""``scripts/refresh_result_lines.py``, which refreshes the write-ups from the records (#4252)."""

import json

import pytest

from scripts import refresh_result_lines
from tests.test_result_line import RECORD, TEXT


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """Two strategies and a portfolio with records. One strategy's line is up to date."""
    folders = {
        "strategies": tmp_path / "backtests",
        "portfolios": tmp_path / "backtests/portfolios",
    }
    for kind, unit, text in (("strategies", "old", TEXT), ("portfolios", "pool", TEXT),
                             ("strategies", "new", TEXT.replace("+0.73", "-0.11"))):  # fmt: skip
        note = tmp_path / "registry" / kind / f"{unit}.md"
        note.parent.mkdir(parents=True, exist_ok=True)
        note.write_text(text, encoding="utf-8")
        folders[kind].mkdir(parents=True, exist_ok=True)
        (folders[kind] / f"{unit}.json").write_text(json.dumps(RECORD))
    monkeypatch.setattr(refresh_result_lines, "FOLDERS", folders)
    return tmp_path / "registry"


def test_all_refreshes_every_unit_and_prints_the_changed_files(repo, capsys):
    refresh_result_lines.main(["--all"])
    out = capsys.readouterr().out.splitlines()
    assert out[-3:] == ["registry/strategies/old.md", "registry/portfolios/pool.md",
                        "2 of 3 Result lines changed"]  # fmt: skip
    for path in ("strategies/old.md", "strategies/new.md", "portfolios/pool.md"):
        assert "- **Result:** Sharpe -0.11; x." in (repo / path).read_text(encoding="utf-8")


def test_only_the_named_unit_is_refreshed(repo, capsys):
    refresh_result_lines.main(["pool"])
    assert capsys.readouterr().out.endswith("1 of 1 Result lines changed\n")
    assert (repo / "strategies/old.md").read_text(encoding="utf-8") == TEXT


def test_a_ratio_that_the_record_does_not_hold_is_named(repo, capsys):
    note = repo / "strategies/new.md"
    note.write_text(TEXT.replace("+0.73; x.\n\n## Body", "-0.11, and +1.96 since; x.\n\n## Body"))
    (repo / "strategies/old.md").write_text("# A thesis with no summary\n", encoding="utf-8")
    (repo / "portfolios/pool.md").unlink()
    refresh_result_lines.main(["--all"])
    assert capsys.readouterr().out.splitlines()[-2:] == [
        "registry/strategies/new.md: +1.96 is not in the record", "0 of 3 Result lines changed"
    ]  # fmt: skip


def test_a_unit_with_no_record_is_an_error_that_names_it(repo):
    with pytest.raises(SystemExit, match="no record in .* for gone, lost"):
        refresh_result_lines.main(["old", "lost", "gone"])


@pytest.mark.parametrize("args", [[], ["old", "--all"]])
def test_the_units_or_all_must_be_given_and_not_both(repo, capsys, args):
    with pytest.raises(SystemExit) as stop:
        refresh_result_lines.main(args)
    assert stop.value.code == 2 and "name the units, or pass --all" in capsys.readouterr().err
