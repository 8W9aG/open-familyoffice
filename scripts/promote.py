"""Open the PR that promotes the best portfolio to live, when rule (b) says so (#1835).

``home.judge`` decides, as it does for the home page. The best portfolio replaces the live one
when its verdict is "paper trade" and it has led the ranking for ``home.LEAD`` (#1708). The
decision reads the portfolios' evaluations from the Modal Volume, and never writes to it.

    uv run python scripts/promote.py          # print the promotion that is due, or nothing
    uv run python scripts/promote.py --open   # open its PR, when one is due

The ``next-issue`` preflight runs the check, and the agent runs ``--open``. A GitHub workflow
can't: this repository doesn't let Actions open pull requests, and a PR that the workflow
token opens starts no CI.

One lead of the ranking gets one PR. The branch's name holds the portfolio and the day its
lead began, and the push only creates the branch. So two agents never open two PRs, and a
promotion PR that the maintainer closed is not opened again while its branch exists.

It needs ``gh``, and a Modal token that can read the Volume.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from store_from_volume import Volume, VolumeError, copy  # noqa: E402

from open_familyoffice import backtests, units  # noqa: E402
from open_familyoffice.site import home, unit_index  # noqa: E402
from open_familyoffice.store.store import EVALUATIONS, VOLUME  # noqa: E402
from open_familyoffice.units import LIVE, PRELIVE, RETIRED  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
KIND = "portfolios"
PREFIX = "promote/"  # the start of each promotion branch's name
STATUS = re.compile(r"^status:[ \t]*\w+", re.M)  # a unit's status line, up to any comment


class PromotionError(Exception):
    """The promotion can't be made. Its message says why."""


def _run(args: Sequence[str], cwd: Path) -> str:
    """Run a command and give its output.

    Args:
        args: The command and its arguments.
        cwd: The folder to run it in.

    Returns:
        What it printed, with no space at either end.

    Raises:
        PromotionError: It failed. The message has its error output.
    """
    done = subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=False)  # noqa: S603
    if done.returncode != 0:
        raise PromotionError(f"{' '.join(args[:3])} failed: {done.stderr.strip()}")
    return done.stdout.strip()


def decide(volume: Volume, now: datetime, root: Path, folder: Path) -> home.PaperTrade:
    """Judge the promotion rule on the registry and the Volume's evaluations.

    Args:
        volume: The Modal Volume that holds the store.
        now: The time to judge at.
        root: The registry's folder, inside the git checkout.
        folder: The folder of the recorded backtests.

    Returns:
        The same decision that the home page shows.
    """
    registry = units.load(root)
    portfolios = list(registry.portfolios.values())
    with tempfile.TemporaryDirectory() as scratch:
        store = Path(scratch)
        copy(volume, store, now, (EVALUATIONS,), KIND)
        facts = unit_index.facts(KIND, portfolios, store, folder, registry, root)
        rows = [facts[p.id]["row"] for p in portfolios]
        return home.judge(registry, rows, root, store, folder, now)


def branch(trade: home.PaperTrade) -> str:
    """The branch of a promotion: one for each portfolio and each lead of it.

    Args:
        trade: A decision that is due, so its lead has a start.

    Returns:
        The branch's name, such as ``promote/crypto-signal-mix-2026-12-04``.
    """
    return f"{PREFIX}{trade.best.unit.id}-{str(trade.since)[:10]}"


def taken(name: str, cwd: Path) -> str | None:
    """Why no new promotion PR may open, if there is a reason.

    Args:
        name: The promotion's branch.
        cwd: A folder in the checkout.

    Returns:
        The open promotion PR's address, or a note that the branch exists. Else None.
    """
    fields = "headRefName,isCrossRepository,url"
    listed = _run(["gh", "pr", "list", "--state", "open", "--limit", "1000", "--json", fields], cwd)
    for pr in json.loads(listed):
        # A fork's branch can have any name, so it can't hold a promotion back.
        if pr["headRefName"].startswith(PREFIX) and not pr["isCrossRepository"]:
            return f"{pr['url']} is open"
    if _run(["git", "ls-remote", "origin", f"refs/heads/{name}"], cwd):
        return f"the branch {name} exists, so this lead had its PR"
    return None


def changes(registry: units.Registry, best: str, old: str | None) -> dict[tuple[str, str], str]:
    """Each unit whose status a promotion changes, and its new status.

    A strategy of the old portfolio stays live while another live portfolio, or the new one,
    holds it. The lifecycle check refuses a retired strategy in a prelive portfolio, so one
    that a prelive portfolio holds goes back to prelive. Any other is retired.

    Args:
        registry: The registry before the change.
        best: The id of the portfolio to promote.
        old: The id of the live portfolio that it replaces, or None.

    Returns:
        The new status by the unit's kind and id, without the units that have it already.
    """
    new = {(KIND, best): LIVE}
    new |= {("strategies", h.strategy): LIVE for h in registry.portfolios[best].holdings}
    if old is not None:
        new[KIND, old] = RETIRED
        for h in registry.portfolios[old].holdings:
            holders = {new.get((KIND, p), registry.portfolios[p].status)
                       for p in registry.strategies[h.strategy].portfolios}  # fmt: skip
            if LIVE not in holders:
                new["strategies", h.strategy] = PRELIVE if PRELIVE in holders else RETIRED
    return {(kind, i): status for (kind, i), status in new.items()
            if getattr(registry, kind)[i].status != status}  # fmt: skip


def apply(root: Path, new: dict[tuple[str, str], str]) -> None:
    """Write the new statuses into the registry, and check that it still loads.

    Args:
        root: The registry's folder.
        new: The new status of each unit (:func:`changes`).

    Raises:
        PromotionError: A unit's YAML doesn't have exactly one status line.
    """
    for (kind, unit), status in new.items():
        path = root / kind / f"{unit}.yaml"
        text, found = STATUS.subn(f"status: {status}", path.read_text(encoding="utf-8"))
        if found != 1:
            raise PromotionError(f"{kind}/{unit}.yaml has {found} status lines, not 1")
        path.write_text(text, encoding="utf-8")
    units.load(root)


def describe(trade: home.PaperTrade, new: dict[tuple[str, str], str]) -> str:
    """The PR's body: the rule, what it rests on, and each change.

    Args:
        trade: The decision.
        new: The new status of each unit.

    Returns:
        The body, in Markdown.
    """
    best = trade.best
    old = f"`{trade.live.unit.id}`" if trade.live is not None else "no portfolio"
    lines = [f"`{best.unit.id}` replaces {old} as the portfolio that we paper trade, by rule (b) "
             "on #1708. `scripts/promote.py` opened this PR (#1835).", "",
             f"- Its verdict is \"{best.verdict}\", and its net Sharpe ratio is {best.sharpe:.2f}.",
             f"- It has led the ranking since {trade.since}, for {home.LEAD.days} days or more.",
             "", "| Unit | New status |", "| --- | --- |"]  # fmt: skip
    lines += [f"| `{kind}/{unit}` | {status} |" for (kind, unit), status in new.items()]
    lines += ["", "The old portfolio's paper record stays on its page." if trade.live is not None
              else "No portfolio was live before.", "",
              "🤖 Generated with [Claude Code](https://claude.com/claude-code)"]  # fmt: skip
    return "\n".join(lines)


def open_pr(trade: home.PaperTrade, cwd: Path) -> str:
    """Make the change on a new branch from ``origin/main``, and open its PR.

    The work is in a temporary worktree, so the caller's checkout doesn't change.

    Args:
        trade: A decision that is due.
        cwd: The checkout's top folder.

    Returns:
        The PR's address.

    Raises:
        PromotionError: ``main`` already has the change, or a command failed. With a failed
            ``gh pr create``, the pushed branch is deleted, so that a later run can try again.
    """
    name, best = branch(trade), trade.best.unit.id
    title = f"Promote the portfolio {best} to live"
    _run(["git", "fetch", "origin", "main"], cwd)
    with tempfile.TemporaryDirectory() as scratch:
        tree = Path(scratch) / "tree"
        _run(["git", "worktree", "add", "--detach", str(tree), "origin/main"], cwd)
        try:
            root = tree / "registry"
            old = trade.live.unit.id if trade.live is not None else None
            new = changes(units.load(root), best, old)
            if not new:
                raise PromotionError(f"origin/main has {best} live already")
            apply(root, new)
            fragment = tree / "changelog.d" / f"promote-{best}.changed.md"
            entry = (
                f"- **{title}** (`registry/`, #1835). It led the ranking for "
                f'{home.LEAD.days} days with the verdict "{trade.best.verdict}".\n'
            )
            fragment.write_text(entry, encoding="utf-8")
            _run(["git", "add", "registry", "changelog.d"], tree)
            _run(["git", "commit", "-m", f"{title} (#1835)"], tree)
            ref = f"refs/heads/{name}"
            # The empty lease makes the push fail when the branch exists.
            _run(["git", "push", f"--force-with-lease={ref}:", "origin", f"HEAD:{ref}"], tree)
            try:
                return _run(["gh", "pr", "create", "--base", "main", "--head", name,
                             "--title", title, "--body", describe(trade, new)], tree)  # fmt: skip
            except PromotionError:
                _run(["git", "push", "origin", f":{ref}"], tree)
                raise
        finally:
            _run(["git", "worktree", "remove", "--force", str(tree)], cwd)


def due(volume: Volume | None = None, now: datetime | None = None,
        cwd: Path = ROOT) -> home.PaperTrade | None:  # fmt: skip
    """The promotion to make now, if there is one.

    Args:
        volume: The Modal Volume. None looks it up with this machine's Modal token.
        now: The time to judge at. None reads the clock.
        cwd: The checkout's top folder.

    Returns:
        The decision, when it is due and its PR may open. Else None.
    """
    if volume is None:
        import modal  # noqa: PLC0415 (only a real run needs it)

        volume = modal.Volume.from_name(VOLUME)
    trade = decide(volume, now or datetime.now(UTC), cwd / "registry",
                   cwd / backtests.BACKTESTS.name)  # fmt: skip
    return trade if trade.due and taken(branch(trade), cwd) is None else None


def line() -> str | None:
    """The preflight's line: the promotion that is due, or why the check failed.

    Returns:
        The line, or None when nothing is due.
    """
    try:
        trade = due()
    except (PromotionError, VolumeError) as error:
        return f"promotion not checked: {error}"
    if trade is None:
        return None
    return (f"promotion due: {trade.best.unit.id} (it has led since {trade.since}); run "
            "uv run python scripts/promote.py --open")  # fmt: skip


def main(argv: Sequence[str]) -> int:
    """Print the promotion that is due, or open its PR.

    Args:
        argv: Nothing, or ``--open``.

    Returns:
        0 when it is done or nothing is due, 1 when it failed, and 2 for bad arguments.
    """
    if list(argv) not in ([], ["--open"]):
        print("usage: promote.py [--open]", file=sys.stderr)
        return 2
    if not argv:
        if found := line():
            print(found)
        return 0
    try:
        trade = due()
        print(open_pr(trade, ROOT) if trade is not None else "No promotion is due.")
    except (PromotionError, VolumeError, units.RegistryError) as error:
        print(f"No PR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
