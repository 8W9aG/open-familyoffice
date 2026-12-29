"""A filing whose reply gives no reading keeps the earlier bars, and waits a day to be asked."""

import json
import urllib.error
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.data.filings import narrative, narrative_reply
from open_familyoffice.data.markets.fetchers import PARTIAL, FetchSkipped

SYMBOL = "1.deepseek-flash.v1"
SINCE = "2025-12-31T00:00:00+00:00"
FIRST, SECOND = "0000000001-26-000001", "0000000001-26-000002"
PAGE = {
    "form": ["8-K", "8-K"],
    "items": ["2.02", "2.02"],
    "acceptanceDateTime": ["2026-01-01T00:00:00Z", "2026-02-01T00:00:00Z"],
    "accessionNumber": [FIRST, SECOND],
    "primaryDocument": ["a.htm", "b.htm"],
}
STORIES = [
    {"name": name, "probability": share, "narrative": "", "revenue_growth": 0.05,
     "operating_margin": 0.1, "sales_to_capital": 2, "cost_of_capital": 0.08, "failure_prob": 0.1}
    for name, share in (("bear", 0.3), ("base", 0.4), ("bull", 0.3))
]  # fmt: skip


def _get(url):
    if "submissions" in url:
        return json.dumps({"filings": {"recent": PAGE}}).encode()
    if "companyfacts" in url:
        return b'{"facts": {}}'
    return b"first" if "a.htm" in url else b"second"


class Model:
    """A model that answers with ``bad`` for each filing whose text is in ``fails``."""

    def __init__(self, fails, bad):
        self.fails, self.bad, self.asked = fails, bad, []

    def __call__(self, system, content, model_id):
        assert (system, model_id) == (narrative.PROMPTS["v1"], "deepseek-flash")
        text = "first" if "first" in content else "second"
        self.asked.append(text)
        if text not in self.fails:
            return {"stories": STORIES}, model_id
        if isinstance(self.bad, BaseException):
            raise self.bad
        return self.bad, model_id


def _pull(root, model, last=SINCE):
    return narrative.fetch(SYMBOL, "daily", last, _get, root=root, caller=model)


def _mark(root):
    path = narrative.artifact_path(root, "deepseek-flash", "v1", 1, SECOND)
    return path.with_suffix(".failed")


@pytest.mark.parametrize("bad", [{"stories": []}, [], ValueError("LLM stopped with 'length'")])
def test_the_bars_before_a_bad_reply_are_kept_and_the_filing_waits(tmp_path, bad):
    model = Model({"second"}, bad)
    for _ in range(2):
        with pytest.raises(FetchSkipped, match=f"^{PARTIAL}ValueError: {SECOND}: ") as skipped:
            _pull(tmp_path, model)
        assert [b.time for b in skipped.value.bars] == ["2026-01-01T00:00:00+00:00"]
    assert model.asked == ["first", "second"]  # the second pull asks for neither
    assert "asked again from" in str(skipped.value)


def test_after_the_wait_the_filing_is_asked_about_again(tmp_path):
    with pytest.raises(FetchSkipped):
        _pull(tmp_path, Model({"second"}, {"stories": []}))
    stamp = datetime.fromisoformat(_mark(tmp_path).read_text())
    assert datetime.now(UTC) - stamp < timedelta(minutes=5)
    good = Model((), None)
    _mark(tmp_path).write_text(
        (stamp - narrative_reply.RETRY_AFTER + timedelta(hours=1)).isoformat()
    )
    with pytest.raises(FetchSkipped):
        _pull(tmp_path, good)
    assert good.asked == []
    _mark(tmp_path).write_text((stamp - narrative_reply.RETRY_AFTER).isoformat())
    assert len(_pull(tmp_path, good)) == 2
    assert good.asked == ["second"]
    assert not _mark(tmp_path).exists()  # the reading is kept, so nothing waits


def test_with_no_earlier_bar_the_error_itself_is_raised(tmp_path):
    with pytest.raises(ValueError, match=f"^{FIRST}: ValueError: stories must contain"):
        _pull(tmp_path, Model({"first"}, {"stories": []}))


@pytest.mark.parametrize("why", [urllib.error.URLError("down"), FetchSkipped("no key: set X")])
def test_a_failure_that_is_no_reply_does_not_wait(tmp_path, why):
    model = Model({"second"}, why)
    for _ in range(2):
        with pytest.raises(FetchSkipped, match=f"^{PARTIAL}") as skipped:
            _pull(tmp_path, model)
        assert len(skipped.value.bars) == 1
    assert model.asked == ["first", "second", "second"]
    assert not _mark(tmp_path).exists()


class _Stopped(BaseException):
    """What a stopped tick raises: no ``except Exception`` catches it."""


@pytest.mark.parametrize("why", [TimeoutError("timed out"), ConnectionResetError("reset"),
                                 _Stopped()])  # fmt: skip
def test_a_call_that_was_cut_off_waits_because_it_can_be_paid(tmp_path, why):  # #4805
    model = Model({"second"}, why)
    with pytest.raises((FetchSkipped, _Stopped)):
        _pull(tmp_path, model)
    assert datetime.now(UTC) - datetime.fromisoformat(_mark(tmp_path).read_text()) < timedelta(
        minutes=5
    )
    with pytest.raises(FetchSkipped, match=f"{SECOND}: no reading, asked again from"):
        _pull(tmp_path, model)
    assert model.asked == ["first", "second"]
    # By its name in the folder, because a file system can ignore the case.
    assert {p.name for p in _mark(tmp_path).parent.iterdir()} == {
        f"{FIRST}.json", f"{SECOND}.failed"}  # fmt: skip


def test_the_time_is_written_before_the_model_is_asked(tmp_path):
    seen = []

    def ask():
        seen.append((tmp_path / "x.failed").is_file())
        return {"stories": STORIES}, "m"

    payload, model, stories = narrative_reply.ask_once(tmp_path / "x.failed", FIRST, ask)
    assert seen == [True] and (payload, model) == ({"stories": STORIES}, "m")
    assert [s.name for s in stories] == ["bear", "base", "bull"]
    assert (tmp_path / "x.failed").is_file()  # the caller removes it once the reading is kept


def test_the_key_is_sent_without_its_newline(monkeypatch):
    sent = []

    def refuse(request, timeout):
        sent.append(request.get_header("Authorization"))
        raise urllib.error.URLError("down")

    monkeypatch.setattr(narrative.urllib.request, "urlopen", refuse)
    monkeypatch.setenv(narrative.API_KEY_ENV, "abc\n")
    with pytest.raises(urllib.error.URLError):
        narrative.call_llm("s", "u", "m", api_key="mine")
    with pytest.raises(urllib.error.URLError):
        narrative.call_llm("s", "u", "m")
    assert sent == ["Bearer mine", "Bearer abc"]
    monkeypatch.setenv(narrative.API_KEY_ENV, "\n")
    with pytest.raises(FetchSkipped, match="no key"):
        narrative.call_llm("s", "u", "m")
    monkeypatch.delenv(narrative.API_KEY_ENV)
    with pytest.raises(FetchSkipped, match="no key"):
        narrative.call_llm("s", "u", "m")
