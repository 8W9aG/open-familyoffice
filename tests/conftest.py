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


API_KEYS = ("ALPHA_VANTAGE_API_KEY", "FRED_API_KEY", "SEC_USER_AGENT")  # the keys fetchers read


@pytest.fixture(autouse=True)
def _no_api_keys(monkeypatch):
    """No test sees this machine's API keys, so none can reach a live API with them (#1420).

    A test that wants a key sets a fake one with ``monkeypatch.setenv``.
    """
    for key in API_KEYS:
        monkeypatch.delenv(key, raising=False)
