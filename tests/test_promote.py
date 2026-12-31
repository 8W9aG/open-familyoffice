"""The promotion PR of rule (b) (#1835). The remote is a local folder. No test uses Modal."""

# Reads data: units

import importlib.util
import json
import shutil
import subprocess
import sys
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest

from open_familyoffice import units
from open_familyoffice.evaluation.evaluation import Check
from open_familyoffice.evaluation.out_of_sample import SELECTION
from open_familyoffice.site import home, site
from open_familyoffice.store.store import Store
from tests.test_home import _paper_trade_store
from tests.test_store_from_volume import FakeVolume
from tests.test_tearsheet import _record, _series
from tests.test_units import root  # noqa: F401  (a fixture)

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
_SPEC = importlib.util.spec_from_file_location("promote", SCRIPTS / "promote.py")
promote = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(promote)

EARLY = datetime(2026, 3, 10, tzinfo=UTC)  # mix has led since 1 Mar 2026, for 9 days
LATE = datetime(2026, 4, 1, tzinfo=UTC)  # for more than 4 weeks
BRANCH = "promote/mix-2026-03-01"
URL = "https://github.com/o/r/pull/7"


def _git(cwd, *args):
    done = subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)
    return done.stdout.strip()


def _status(where, kind, unit):
    return getattr(units.load(where), kind)[unit].status


def _portfolio(where, name, status, *strategies):
    held = "".join(f"  - strategy: {s}\n" for s in strategies)
    (where / "portfolios" / f"{name}.yaml").write_text(
        f"name: {name}\ndescription: D\nstatus: {status}  # why\nstrategies:\n{held}"
    )


def _set(where, kind, unit, status):
    path = where / kind / f"{unit}.yaml"
    path.write_text(path.read_text().replace("status: prelive", f"status: {status}"))


def _save(clone):
    """Commit the clone's files and push them to the remote's main."""
    _git(clone, "add", "-A")
    _git(clone, "commit", "-qm", "registry")
    _git(clone, "push", "-q", "origin", "HEAD:main")


@pytest.fixture
def repo(root, tmp_path, monkeypatch):  # noqa: F811
    """A clone whose registry has the portfolios mix and a-00, both prelive."""
    for name in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{name}_NAME", "t")
        monkeypatch.setenv(f"GIT_{name}_EMAIL", "t@t")
    clone, origin = tmp_path / "clone", tmp_path / "origin.git"
    _git(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    _git(tmp_path, "clone", "-q", str(origin), str(clone))
    _paper_trade_store(root, tmp_path)
    for kind in units.KINDS:
        shutil.copytree(root / kind, clone / "registry" / kind)
    (clone / "changelog.d").mkdir()
    (clone / "changelog.d" / "README.md").write_text("Fragments.\n")
    _save(clone)
    monkeypatch.setattr(promote, "ROOT", clone)
    return clone


@pytest.fixture
def volume(repo, tmp_path):
    """The Volume, where mix's one evaluation makes it a paper trade that leads."""
    store = tmp_path / "store"
    files = {str(p.relative_to(store)): p.read_bytes() for p in store.rglob("*.jsonl")}
    return FakeVolume(files | {"evaluations/strategies/pair.jsonl": b"not read"})


@pytest.fixture
def github(monkeypatch):
    """A stand-in for gh: its open PRs, the PRs that it created, and whether it fails."""
    real, state = promote._run, {"open": [], "created": [], "fail": False}  # noqa: SLF001

    def run(args, cwd):
        if args[0] != "gh":
            return real(args, cwd)
        if args[:3] == ["gh", "pr", "list"]:
            return json.dumps(state["open"])
        assert args[:3] == ["gh", "pr", "create"]
        if state["fail"]:
            raise promote.PromotionError("gh pr create failed: no")
        state["created"].append(dict(zip(args[3::2], args[4::2], strict=True)))
        return URL

    monkeypatch.setattr(promote, "_run", run)
    return state


def _at(monkeypatch, volume, now):
    """Make a run with no arguments of its own use this Volume and this time."""
    real = promote.due
    monkeypatch.setattr(promote, "due", lambda: real(volume, now, promote.ROOT))


def test_nothing_happens_before_the_lead_is_long_enough(repo, volume, github, monkeypatch, capsys):
    _at(monkeypatch, volume, EARLY)
    assert promote.main([]) == 0 and capsys.readouterr().out == ""
    assert promote.main(["--open"]) == 0
    assert capsys.readouterr().out == "No promotion is due.\n"
    assert (
        github["created"] == [] and _git(repo, "ls-remote", "origin", "refs/heads/promote/*") == ""
    )


def test_a_due_promotion_opens_one_pr(repo, volume, github, monkeypatch, capsys, tmp_path):
    _at(monkeypatch, volume, LATE)
    assert promote.main([]) == 0
    assert capsys.readouterr().out == (
        "promotion due: mix (it has led since 2026-03-01T00:00:00+00:00); run "
        "uv run python scripts/promote.py --open\n"
    )
    assert github["created"] == []  # the check only reads
    assert volume.reads == ["evaluations/portfolios/mix.jsonl"]
    assert promote.main(["--open"]) == 0
    assert capsys.readouterr().out == URL + "\n"
    (made,) = github["created"]
    assert (made["--base"], made["--head"]) == ("main", BRANCH)
    assert made["--title"] == "Promote the portfolio mix to live"
    assert "`mix` replaces no portfolio" in made["--body"]
    assert "No portfolio was live before." in made["--body"]
    # The caller's checkout is as it was, and the temporary worktree is gone.
    assert _git(repo, "status", "--porcelain") == "" and _status(repo / "registry", "portfolios",
                                                                 "mix") == "prelive"  # fmt: skip
    assert len(_git(repo, "worktree", "list").splitlines()) == 1
    _git(tmp_path, "clone", "-qb", BRANCH, str(tmp_path / "origin.git"), "pr")
    found = units.load(tmp_path / "pr" / "registry")  # the registry loads after the change
    assert found.portfolios["mix"].status == "live" and found.portfolios["a-00"].status == "prelive"
    assert {s.status for s in found.strategies.values()} == {"live"}
    fragment = (tmp_path / "pr" / "changelog.d" / "promote-mix.changed.md").read_text()
    assert fragment.startswith("- **Promote the portfolio mix to live** (`registry/`, #1835).")
    # The branch holds this lead's place, also when the maintainer closed its PR.
    assert promote.main([]) == 0 and capsys.readouterr().out == ""
    assert promote.main(["--open"]) == 0
    assert capsys.readouterr().out == "No promotion is due.\n" and len(github["created"]) == 1


def test_no_second_pr_while_one_is_open(repo, volume, github):
    pr = {"headRefName": "promote/other-2026-01-01", "isCrossRepository": False, "url": URL}
    github["open"] = [pr]
    assert promote.taken(BRANCH, repo) == f"{URL} is open"
    assert promote.due(volume, LATE, repo) is None
    # A fork's branch and another branch don't hold it back.
    github["open"] = [pr | {"isCrossRepository": True}, pr | {"headRefName": "feat/promote/x"}]
    assert promote.taken(BRANCH, repo) is None
    assert promote.due(volume, LATE, repo).best.unit.id == "mix"


def test_the_push_never_overwrites_another_agent_s_branch(repo, volume, github):
    trade = promote.due(volume, LATE, repo)
    _git(repo, "push", "-q", "origin", f"HEAD:refs/heads/{BRANCH}")  # after the check
    before = _git(repo, "ls-remote", "origin", BRANCH)
    with pytest.raises(promote.PromotionError, match="^git push --force-with-lease"):
        promote.open_pr(trade, repo)
    assert github["created"] == [] and _git(repo, "ls-remote", "origin", BRANCH) == before
    assert len(_git(repo, "worktree", "list").splitlines()) == 1


def test_a_failed_pr_leaves_no_branch(repo, volume, github, monkeypatch, capsys):
    _at(monkeypatch, volume, LATE)
    github["fail"] = True
    assert promote.main(["--open"]) == 1
    assert capsys.readouterr().err == "No PR: gh pr create failed: no\n"
    assert _git(repo, "ls-remote", "origin", BRANCH) == ""
    github["fail"] = False
    assert promote.main(["--open"]) == 0 and len(github["created"]) == 1


def test_main_already_promoted_opens_no_pr(repo, volume, github):
    trade = promote.due(volume, LATE, repo)
    for kind, unit in (("strategies", "hold-a"), ("strategies", "pair"), ("portfolios", "mix")):
        _set(repo / "registry", kind, unit, "live")
    _save(repo)
    with pytest.raises(promote.PromotionError, match="^origin/main has mix live already$"):
        promote.open_pr(trade, repo)
    assert github["created"] == []


def test_the_old_live_portfolio_is_retired(repo, volume, github):
    where = repo / "registry"
    _set(where, "strategies", "pair", "live")
    _portfolio(where, "a-00", "live", "pair")
    _save(repo)
    trade = promote.due(volume, LATE, repo)
    assert trade.live.unit.id == "a-00"
    assert promote.open_pr(trade, repo) == URL
    body = github["created"][0]["--body"]
    assert "`mix` replaces `a-00`" in body and "paper record stays on its page" in body
    assert "| `portfolios/a-00` | retired |" in body and "strategies/pair" not in body
    _git(repo, "fetch", "-q", "origin", BRANCH)
    _git(repo, "checkout", "-q", "FETCH_HEAD")
    assert _status(where, "portfolios", "a-00") == "retired"
    assert "status: retired  # why\n" in (where / "portfolios" / "a-00.yaml").read_text()
    assert _status(where, "strategies", "pair") == "live"  # mix holds it


@pytest.mark.parametrize(("stepm", "due"), [(True, False), (False, True)])
def test_a_live_portfolio_that_only_its_choice_caps_is_not_replaced(
    repo, volume, github, tmp_path, stepm, due
):
    where = repo / "registry"
    _set(where, "strategies", "pair", "live")
    _portfolio(where, "a-00", "live", "pair")
    names = ("oracle", "dsr", "stepm", "excess", "drawdown")
    checks = [Check(n, n != "stepm" or stepm, "") for n in names]
    rows = _series([0.01 * ((-1) ** i) + 0.005 for i in range(60)])  # a higher ratio than mix's
    found = replace(_record(rows, unit="a-00"), kind="portfolios",
                    checks=(*checks, Check(SELECTION, False, "")))  # fmt: skip
    Store(tmp_path / "live").evaluate(found)
    path = "evaluations/portfolios/a-00.jsonl"
    volume.files[path] = (tmp_path / "live" / path).read_bytes()
    trade = promote.decide(volume, LATE, where, repo / "backtests")
    assert (trade.live.unit.id, trade.best.unit.id) == ("a-00", "mix")
    assert trade.live.verdict == "candidate" and trade.live.sharpe > trade.best.sharpe
    assert (trade.due, trade.held) == (due, not due)
    assert (promote.due(volume, LATE, repo) is not None) == due


@pytest.mark.parametrize(
    ("other", "expected"),
    [(None, "retired"), ("retired", "retired"), ("prelive", "prelive"), ("live", None)],
)
def test_an_old_strategy_s_status_depends_on_who_else_holds_it(root, other, expected):  # noqa: F811
    (root / "portfolios" / "mix.yaml").unlink()
    _set(root, "strategies", "pair", "live")
    _portfolio(root, "old", "live", "pair")
    _portfolio(root, "new", "prelive", "hold-a")
    if other:
        _portfolio(root, "other", other, "pair")
    new = promote.changes(units.load(root), "new", "old")
    assert new.pop(("strategies", "pair"), None) == expected
    assert new == {("portfolios", "new"): "live", ("strategies", "hold-a"): "live",
                   ("portfolios", "old"): "retired"}  # fmt: skip
    promote.apply(root, promote.changes(units.load(root), "new", "old"))  # it loads
    assert _status(root, "strategies", "pair") == (expected or "live")


def test_a_unit_with_no_status_line_is_refused(root):  # noqa: F811
    path = root / "portfolios" / "mix.yaml"
    path.write_text(path.read_text().replace("status: prelive", '"status": prelive'))
    with pytest.raises(promote.PromotionError, match="^portfolios/mix.yaml has 0 status lines"):
        promote.apply(root, {("portfolios", "mix"): "live"})


def test_a_retired_portfolio_s_page_keeps_its_paper_record(root, tmp_path, monkeypatch):  # noqa: F811
    asked = []
    monkeypatch.setattr(Store, "ledger", lambda self, kind, unit: asked.append((kind, unit)) or [])
    _set(root, "portfolios", "mix", "retired")
    registry = units.load(root)
    (tmp_path / "store").mkdir()
    site._tearsheet("portfolios", registry.portfolios["mix"], tmp_path / "store",  # noqa: SLF001
                    tmp_path / "backtests", registry)  # fmt: skip
    assert ("portfolios", "mix") in asked


def test_the_check_says_why_it_failed(repo, monkeypatch, capsys):
    import modal

    broken = FakeVolume({}, fail=RuntimeError("no token"))
    monkeypatch.setattr(modal.Volume, "from_name", lambda name: broken)
    reason = "can't read the Volume open-familyoffice-data: no token"
    assert promote.main([]) == 0
    assert capsys.readouterr().out == f"promotion not checked: {reason}\n"
    assert promote.main(["--open"]) == 1 and capsys.readouterr().err == f"No PR: {reason}\n"


def test_main_refuses_other_arguments(capsys):
    assert promote.main(["--now"]) == 2
    assert capsys.readouterr().err == "usage: promote.py [--open]\n"


def test_the_script_and_the_home_page_share_the_decision(repo, volume):
    trade = promote.decide(volume, LATE, repo / "registry", repo / "backtests")
    assert isinstance(trade, home.PaperTrade) and trade.due
    assert promote.branch(trade) == BRANCH
