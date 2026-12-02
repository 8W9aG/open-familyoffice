"""Shared pytest fixtures: keep per-tick fetcher caches isolated between tests."""

import pytest

from open_familyoffice.fetchers import clear_xbrl


@pytest.fixture(autouse=True)
def _clear_xbrl_cache():
    clear_xbrl()
    yield
    clear_xbrl()


@pytest.fixture(autouse=True)
def _no_modal_volume(monkeypatch):
    """No test reads the Modal Volume, whatever credentials this machine has (#1108).

    A test that wants a Volume passes a fake one.
    """
    from open_familyoffice import volume_seed

    monkeypatch.setattr(volume_seed, "from_env", lambda *_a, **_k: None)
