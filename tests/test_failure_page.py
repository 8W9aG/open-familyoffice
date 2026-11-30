"""A strategy's failed automatic evaluation, on its page (#894)."""

from datetime import UTC, datetime

from open_familyoffice import autoeval, site, units
from open_familyoffice.backtests import fingerprint
from tests.test_backtests_site import _build
from tests.test_tearsheet import _record, _series
from tests.test_units import root  # noqa: F401  (a fixture)

LATER = datetime(2026, 12, 1, tzinfo=UTC)  # after the evaluation that _record makes
EARLIER = datetime(2026, 2, 1, tzinfo=UTC)  # before it


def _fail(root, store, at, version=None):  # noqa: F811
    unit = units.load(root).strategies["pair"]
    autoeval.Evaluations(store).fail(
        "pair", at, version or fingerprint(unit), "ValueError: 0 shared time(s)"
    )


def test_a_failure_with_no_evaluation_shows_with_its_reason(root, tmp_path):  # noqa: F811
    _fail(root, tmp_path / "store", LATER)
    page, _ = _build(root, tmp_path, tmp_path / "store")
    assert "Automatic evaluation failed on 2026-12-01" in page
    assert "ValueError: 0 shared time(s)" in page
    assert "It won't be tried again until the strategy changes." in page


def test_a_failure_for_an_older_version_says_it_will_be_tried_again(root, tmp_path):  # noqa: F811
    _fail(root, tmp_path / "store", LATER, version="0" * 64)
    page, _ = _build(root, tmp_path, tmp_path / "store")
    assert "The strategy has changed since, so it will be tried again." in page


def test_a_failure_older_than_the_latest_evaluation_is_hidden(root, tmp_path):  # noqa: F811
    store = autoeval.Evaluations(tmp_path / "store")
    store.evaluate(_record(_series([0.01, -0.02, 0.03, 0.01])))  # at 2026-03-01
    _fail(root, tmp_path / "store", EARLIER)
    page, _ = _build(root, tmp_path, tmp_path / "store")
    assert "Automatic evaluation failed" not in page
    _fail(root, tmp_path / "store", LATER)  # a newer failure shows, beside the evaluation
    page, _ = _build(root, tmp_path, tmp_path / "store")
    assert "Automatic evaluation failed on 2026-12-01" in page
    assert 'Verdict: <span class="font-semibold">candidate</span>' in page


def test_no_store_or_no_failure_shows_none_and_portfolios_never(root, tmp_path):  # noqa: F811
    page, _ = _build(root, tmp_path)
    assert "Automatic evaluation failed" not in page
    page, _ = _build(root, tmp_path, tmp_path / "store")
    assert "Automatic evaluation failed" not in page
    autoeval.Evaluations(tmp_path / "store").fail("mix", LATER, "0" * 64, "boom")
    _build(root, tmp_path, tmp_path / "store")
    mix = (tmp_path / "dist" / "portfolios" / "mix.html").read_text()
    assert "Automatic evaluation failed" not in mix


def test_the_failure_is_read_for_strategies_only_and_by_the_unit_s_own_id(root, tmp_path):  # noqa: F811
    unit = units.load(root).strategies["pair"]
    _fail(root, tmp_path, LATER)
    found = site._failure("strategies", unit, tmp_path, None)
    assert found == {"at": LATER.isoformat(), "reason": "ValueError: 0 shared time(s)",
                     "changed": False}  # fmt: skip
    assert site._failure("portfolios", unit, tmp_path, None) is None
    older = type("Record", (), {"at": "2026-03-01T00:00:00+00:00"})()
    newer = type("Record", (), {"at": "2027-01-01T00:00:00+00:00"})()
    assert site._failure("strategies", unit, tmp_path, older) == found  # the failure is newer
    assert site._failure("strategies", unit, tmp_path, newer) is None
    same = type("Record", (), {"at": LATER.isoformat()})()  # a tie: the evaluation wins
    assert site._failure("strategies", unit, tmp_path, same) is None
    assert site._failure("strategies", unit, tmp_path / "empty", None) is None
