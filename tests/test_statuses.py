"""Each strategy's status against its verdict, by the rule of registry/README.md (#3942)."""

# Reads data: backtests, site, units

import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

from open_familyoffice import units
from open_familyoffice.phases import statuses
from open_familyoffice.phases.statuses import DEMOTE, HELD, PROMOTE, WAIT
from tests.test_backtests_site import _build, _kept
from tests.test_home import _git
from tests.test_units import root  # noqa: F401  (a fixture)

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import statuses as script  # noqa: E402

NOW = datetime(2026, 12, 23, tzinfo=UTC)


def _set(root, kind, unit, status):  # noqa: F811
    path = root / kind / f"{unit}.yaml"
    path.write_text(path.read_text().replace("status: prelive", f"status: {status}"))


def _review(root, verdict, since=None):  # noqa: F811
    found = statuses.review(units.load(root), {"pair": verdict, "hold-a": None}, NOW,
                            lambda strategy: since)  # fmt: skip
    return [(s.strategy, s.status, s.verdict, s.action) for s in found], found


def test_a_rejected_live_strategy_goes_back_to_prelive_at_once(root):  # noqa: F811
    _set(root, "strategies", "pair", "live")
    found, full = _review(root, "rejected")
    assert found == [("pair", "live", "rejected", DEMOTE)]
    assert full[0].note == "It goes back to prelive: no live portfolio holds it."
    assert statuses.due(full) == [
        'demotion due: strategies/pair is live with the verdict "rejected". It goes back to '
        "prelive: no live portfolio holds it. Set `status: prelive` in its YAML."
    ]


def test_a_live_candidate_has_30_days_from_its_change_of_verdict(root):  # noqa: F811
    _set(root, "strategies", "pair", "live")
    found, full = _review(root, "candidate", NOW - timedelta(days=30) + timedelta(seconds=1))
    assert found == [("pair", "live", "candidate", WAIT)] and statuses.due(full) == []
    assert full[0].note == (
        'It stays live until 2026-12-23, unless a rerun gives the verdict "paper trade" '
        "before then."
    )
    found, full = _review(root, "candidate", NOW - timedelta(days=30))
    assert found == [("pair", "live", "candidate", DEMOTE)] and len(statuses.due(full)) == 1
    assert full[0].note == ("It goes back to prelive: its 30 days of grace ended on 2026-12-23.")
    found, full = _review(root, "candidate")  # a shallow clone doesn't know the time
    assert found == [("pair", "live", "candidate", WAIT)] and statuses.due(full) == []
    assert full[0].note == (
        "It stays live for 30 days after its verdict changed. Git doesn't say when that was."
    )


def test_a_strategy_of_a_live_portfolio_stays_live_whatever_its_verdict(root):  # noqa: F811
    for unit in ("pair", "hold-a"):
        _set(root, "strategies", unit, "live")
    assert _review(root, "rejected")[0] == [("pair", "live", "rejected", DEMOTE)]  # mix is prelive
    _set(root, "portfolios", "mix", "live")
    for verdict in ("rejected", "candidate"):
        found, full = _review(root, verdict, NOW - timedelta(days=300))
        assert found == [("pair", "live", verdict, HELD)] and statuses.due(full) == []
        assert full[0].note == (
            "It stays live because the live portfolio mix holds it. The portfolio's own "
            "verdict is the ground."
        )
    mix = (root / "portfolios" / "mix.yaml").read_text()
    (root / "portfolios" / "other.yaml").write_text(mix)
    assert "the live portfolio mix, other holds it" in _review(root, "rejected")[1][0].note


def test_a_status_that_follows_its_verdict_is_not_listed(root):  # noqa: F811
    for verdict in ("rejected", "candidate", None):
        assert _review(root, verdict)[0] == []  # prelive
    found, full = _review(root, "paper trade")
    assert found == [("pair", "prelive", "paper trade", PROMOTE)] and statuses.due(full) == []
    assert full[0].note == "It can be paper traded. A person decides."
    _set(root, "strategies", "pair", "live")
    assert _review(root, "paper trade")[0] == []
    _set(root, "strategies", "pair", "retired")
    path = root / "strategies" / "pair.yaml"
    path.write_text(path.read_text().replace("status: live", "status: retired"))
    (root / "portfolios" / "mix.yaml").unlink()  # a prelive portfolio holds no retired strategy
    for verdict in ("rejected", "paper trade"):
        assert _review(root, verdict)[0] == []


def test_the_verdict_is_read_from_its_own_line_and_from_any_layout(tmp_path):
    (tmp_path / "a.json").write_text('{\n  "run": "x",\n  "verdict": "candidate",\n  not json')
    (tmp_path / "b.json").write_text('{"series": [], "verdict": "paper trade"}')
    (tmp_path / "c.json").write_text(
        '{\n  "checks": {\n    "verdict": 1\n  },\n  "verdict": "x"\n}'
    )
    (tmp_path / "portfolios").mkdir()
    assert statuses.verdicts(tmp_path) == {"a": "candidate", "b": "paper trade", "c": "x"}


def test_the_change_of_verdict_is_the_last_commit_that_changed_its_line(tmp_path):
    folder = tmp_path / "backtests"
    folder.mkdir()
    path = folder / "a.json"
    _git(tmp_path, "init", "-q")
    path.write_text('{\n  "run": "1",\n  "verdict": "paper trade"\n}\n')
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "add", when="2026-10-01T00:00:00+00:00")
    path.write_text('{\n  "run": "1",\n  "verdict": "candidate"\n}\n')
    _git(tmp_path, "commit", "-qam", "verdict", when="2026-11-01T00:00:00+00:00")
    path.write_text('{\n  "run": "2",\n  "verdict": "candidate"\n}\n')
    _git(tmp_path, "commit", "-qam", "rerun", when="2026-12-01T00:00:00+00:00")
    assert statuses.changed("a", folder) == datetime(2026, 11, 1, tzinfo=UTC)
    assert statuses.changed("b", folder) is None  # no such record
    assert statuses.changed("a", tmp_path / "none") is None  # no such folder
    outside = tmp_path / "backtests"
    subprocess.run(["rm", "-rf", str(tmp_path / ".git")], check=True)
    assert statuses.changed("a", outside) is None  # no git


def test_a_page_reads_when_the_verdict_changed_from_its_own_folder(root, tmp_path, monkeypatch):  # noqa: F811
    folder, asked = tmp_path / "backtests", []

    def changed(strategy, folder):
        asked.append((strategy, folder))
        return datetime(2026, 12, 20, tzinfo=UTC)

    monkeypatch.setattr(statuses, "changed", changed)
    _kept(root, folder)
    path = folder / "pair.json"
    path.write_text(path.read_text().replace('"verdict": "rejected"', '"verdict": "candidate"'))
    _set(root, "strategies", "pair", "live")
    page, _ = _build(root, tmp_path)
    assert asked == [("pair", folder)]
    assert "Status live, verdict candidate." in page


def test_a_live_strategy_s_page_says_why_it_keeps_its_status(root, tmp_path):  # noqa: F811
    mix = root / "portfolios" / "mix.yaml"
    (mix.parent / "pair.yaml").write_text(mix.read_text())  # a portfolio with the strategy's id
    _kept(root, tmp_path / "backtests")  # rejected
    page, _ = _build(root, tmp_path)
    assert "Status prelive" not in page and "Status live" not in page
    _set(root, "strategies", "pair", "live")
    page, _ = _build(root, tmp_path)
    assert "Status live, verdict rejected. It goes back to prelive: no live portfolio" in page
    other = (tmp_path / "dist" / "strategies" / "hold-a.html").read_text()
    assert "Status live" not in other
    for unit in ("mix", "pair"):
        assert "Status live" not in (tmp_path / "dist" / "portfolios" / f"{unit}.html").read_text()


def test_the_script_prints_a_table_or_says_there_is_nothing(monkeypatch):
    assert script.table([]) == "Every strategy's status follows its verdict."
    one = statuses.Standing("a", "live", "rejected", DEMOTE, "Why.")
    assert script.table([one]).splitlines()[1:] == [
        "| --- | --- | --- | --- | --- |",
        "| `a` | live | rejected | demote | Why. |",
    ]
    monkeypatch.setattr(script, "current", lambda: [one])
    assert script.due() == statuses.due([one]) != []


def test_no_rejected_strategy_is_live_without_a_live_portfolio():
    """The rule on the real registry. A grace that ran out doesn't fail here: the clock would."""
    found = [s for s in script.current() if s.verdict == "rejected" and s.action == DEMOTE]
    assert found == [], script.table(found)
