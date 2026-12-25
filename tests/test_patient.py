"""store/patient.py: ask the Modal Volume again after its rate limit (#3953). No test uses Modal."""

import pytest
from modal.exception import ResourceExhaustedError

from open_familyoffice.store import patient


@pytest.fixture
def slept(monkeypatch):
    pauses = []
    monkeypatch.setattr(patient.time, "sleep", pauses.append)
    return pauses


def _reader(refusals, error):
    """A read that fails this many times, then gives "read"."""
    left = [error] * refusals

    def read():
        if left:
            raise left.pop()
        return "read"

    return read


@pytest.mark.parametrize("refusals", range(5))
def test_a_refused_read_is_asked_again_after_each_wait(refusals, slept, capsys):
    limit = ResourceExhaustedError("Rate limit exceeded.")
    assert patient.patiently(_reader(refusals, limit)) == "read"
    assert slept == [15, 30, 60, 120][:refusals]
    out, err = capsys.readouterr()
    assert out == ""  # a backtest prints its result there
    assert err == "".join(
        f"Rate limit exceeded. Asking again in {pause} seconds.\n" for pause in slept)  # fmt: skip


def test_a_limit_that_outlasts_the_waits_goes_to_the_caller(slept):
    limit = ResourceExhaustedError("Rate limit exceeded.")
    with pytest.raises(ResourceExhaustedError) as caught:
        patient.patiently(_reader(5, limit))
    assert caught.value is limit
    assert slept == [15, 30, 60, 120]


def test_another_error_goes_to_the_caller_at_once(slept):
    with pytest.raises(ConnectionError, match="^gone$"):
        patient.patiently(_reader(1, ConnectionError("gone")))
    assert slept == []
