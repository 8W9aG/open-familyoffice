"""Shared pytest fixtures: keep per-tick fetcher caches isolated between tests."""

import pytest

from open_familyoffice.fetchers import clear_xbrl


@pytest.fixture(autouse=True)
def _clear_xbrl_cache():
    clear_xbrl()
    yield
    clear_xbrl()
