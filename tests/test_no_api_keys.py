"""No test sees the machine's API keys (#1420): ``tests/conftest.py`` deletes them."""

import os

from tests.conftest import API_KEYS


def test_no_api_key_is_set_inside_a_test():
    assert [k for k in API_KEYS if k in os.environ] == []


def test_a_test_can_still_set_a_fake_key(monkeypatch):
    monkeypatch.setenv("FRED_API_KEY", "fake")
    assert os.environ["FRED_API_KEY"] == "fake"
