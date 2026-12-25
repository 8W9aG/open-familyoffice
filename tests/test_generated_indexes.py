"""No test writes the real generated indexes, which the site's builds read (#3701)."""

import os
from pathlib import Path

import pytest

from open_familyoffice.site import literature, paper_index, site

ROOT = Path(__file__).parents[1]
INDEXES = (literature.LITERATURE / literature.INDEX, paper_index.PAPERS / paper_index.INDEX)


def _state(path: Path) -> tuple[int, int] | None:
    """The file's inode and time of its last change, or None when there is no file."""
    return (path.stat().st_ino, path.stat().st_mtime_ns) if path.exists() else None


@pytest.mark.parametrize("index", INDEXES, ids=str)
def test_a_test_that_opens_a_real_index_to_write_fails(index, monkeypatch):
    monkeypatch.chdir(ROOT)
    before = _state(ROOT / index)
    # Append mode keeps the file's text if the hook does not work.
    for path in (index, ROOT / index, str(index), os.fsencode(index)):
        with pytest.raises(AssertionError, match="use tmp_path"), open(path, "a"):
            pass
    with pytest.raises(AssertionError, match="use tmp_path"):
        os.open(index, os.O_RDWR)
    assert _state(ROOT / index) == before


def test_reads_and_other_files_stay_allowed(tmp_path):
    for index in INDEXES:
        if (ROOT / index).exists():
            assert (ROOT / index).read_text(encoding="utf-8")
        (tmp_path / index).parent.mkdir(parents=True)
        (tmp_path / index).write_text("mine", encoding="utf-8")
        assert (tmp_path / index).read_text(encoding="utf-8") == "mine"


def test_the_site_command_leaves_the_real_indexes_alone(monkeypatch, tmp_path):
    monkeypatch.chdir(ROOT)
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    monkeypatch.setattr(site.build, "main", lambda argv, sections: None)
    before = [_state(ROOT / index) for index in INDEXES]
    site.main(["--output-dir", str(tmp_path / "out")])
    assert [_state(ROOT / index) for index in INDEXES] == before


@pytest.mark.parametrize("module", [literature, paper_index], ids=["literature", "papers"])
def test_another_folder_still_gets_its_index(module, tmp_path):
    assert module.write_index(tmp_path) == tmp_path / module.INDEX
    assert (tmp_path / module.INDEX).read_text(encoding="utf-8").startswith(module.HEADER)
