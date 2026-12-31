"""The caches that the site's build keeps between builds (site_cache/caches.py, #3353)."""

import pytest
from labinacan.site import pii

from open_familyoffice.charts import monte_carlo
from open_familyoffice.site_cache import caches as site_caches
from open_familyoffice.site_cache import memo as site_memo


def test_the_build_keeps_the_personal_data_matches_and_then_turns_that_off(tmp_path):
    folder = tmp_path / "pii"
    with site_caches.pii_cache(folder) as kept:
        assert kept == folder and pii._cache_file().parent == folder
        pii.redact_text("Write to the author on 555-0100 today.")
    assert pii._cache_file() is None  # off again after the build
    assert [p.suffix for p in folder.iterdir()] == [".sqlite"]
    with pytest.raises(RuntimeError), site_caches.pii_cache(tmp_path / "failed"):
        pii.redact_text("Another text, with 555-0199 in it.")
        raise RuntimeError
    assert pii._cache_file() is None and not (tmp_path / "failed").exists()


def test_on_turns_every_cache_on_in_one_folder_and_off_after(tmp_path, monkeypatch):
    with site_caches.on(tmp_path) as root:
        assert root == tmp_path
        assert monte_carlo._ACTIVE_CACHE[0] == tmp_path / monte_carlo.FOLDER
        assert site_memo._ACTIVE[0] == tmp_path / site_memo.FOLDER
        assert pii._cache_file().parent == tmp_path / site_caches.PII_FOLDER
    assert site_memo._ACTIVE[0] is None and pii._cache_file() is None
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "xdg"))
    assert site_caches.folder() == tmp_path / "xdg" / "open-familyoffice"
    with site_caches.on() as root:
        assert root == tmp_path / "xdg" / "open-familyoffice"


def test_only_uncapped_builds_start_parallel_warming(tmp_path, monkeypatch):
    from open_familyoffice.site_cache import warm

    monkeypatch.setattr(warm, "warm", lambda *args: 7)
    monkeypatch.setenv("CAPPED_REPORT", str(tmp_path / "report"))
    assert site_caches.warm(None, None, tmp_path) == 0
    monkeypatch.delenv("CAPPED_REPORT")
    assert site_caches.warm(None, None, tmp_path) == 7
