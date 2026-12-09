"""The survivorship check: whether a strategy's universe can lose assets that its data drop (#1058).

A dataset with ``survivorship: biased``, such as Yahoo Finance, keeps only the assets that
still trade. That matters only to a strategy that chooses from a universe that changes over
time: index members (``member``) or spin-off cohorts (``since(distribution)``). Such a
universe had members that failed or were delisted. The data don't show them, so a backtest on
it sees only the winners. A strategy that names a fixed set of tickers, such as ``SPY``,
doesn't choose from a changing universe. So a delisting can't drop one of its assets.

Before #1058 the harness warned for each strategy that read a biased dataset, which was most
of them (#231). Now it warns only for a changing universe. Where ``index-history`` gives the
index's membership, the warning also counts the members that have no price here.
"""

from __future__ import annotations

import bisect
from collections.abc import Iterable, Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.evaluation import WARNING, Check
from open_familyoffice.membership import ARTICLES, COMPANIES, FIELD
from open_familyoffice.records import known_lines
from open_familyoffice.spec import COHORTS, events, indexes, uses
from open_familyoffice.strategies.own import INDEX, _own
from open_familyoffice.units import Registry, Source

NAME = "survivorship"  # the check's name in a record
Records = Mapping[Source, Sequence[dict[str, Any]]]


def changing(rule: Any) -> bool:
    """Whether a rule chooses from a universe that changes over time.

    Args:
        rule: A checked rule, or None for a strategy with no rule.

    Returns:
        True when the rule reads index membership, or days since an event that makes a cohort
        (:data:`spec.COHORTS`). Days since an earnings release don't choose a universe.

    Examples:
        >>> changing({"gt": {"a": {"member": {"index": "sp100"}}, "b": {"value": {"name": "z"}}}})
        True
        >>> changing({"since": {"event": "distribution"}})
        True
        >>> changing({"since": {"event": "earnings"}})
        False
        >>> changing({"price": {}})
        False
        >>> changing(None)
        False
    """
    return uses(rule, "member") or bool(events(rule) & set(COHORTS))


def _member_at(changes: tuple[list[str], list[float]], when: str) -> bool:
    """Whether a ticker was a member at a time, from its membership changes.

    Args:
        changes: Its membership bars' times, ISO 8601 and in order, and their values, 1 or 0.
        when: The time, ISO 8601.

    Returns:
        The value of the last bar at or before ``when``. False before the first bar.
    """
    i = bisect.bisect_right(changes[0], when)
    return i > 0 and changes[1][i - 1] == 1


def gaps(registry: Registry, records: Records, tickers: Sequence[str], rules: Iterable[Any],
         times: Sequence[str], at: datetime) -> str:  # fmt: skip
    """The members of each index that the rules read that have no price here, at the worst time.

    It starts at the index's first known members table. At each time of the run, it counts
    the tickers that were members then and had a price by then. It reads ``index-history``
    as it was known at ``at``. The index holds about
    :data:`membership.COMPANIES` members. The rest are members with no series here, such as
    the delisted ones that a biased dataset drops.

    Args:
        registry: The registry.
        records: The stored lines of the run's series: each ticker's first source and each
            ``index-history`` series.
        tickers: The tickers that the strategy can hold.
        rules: The rules, each checked, or None.
        times: The run's times, ISO 8601.
        at: When the evaluation is made. Only what was known by then is used.

    Returns:
        One sentence for each index with a missing member, joined by spaces, or "" for none.
    """
    out = []
    for index in sorted({i for r in rules for i in indexes(r)}):
        members: dict[str, tuple[list[str], list[float]]] = {}
        starts: dict[str, str] = {}  # the first price of each ticker that has one
        for t in tickers:
            symbol = _own(registry, t, INDEX)
            lines = records.get(Source(INDEX, f"{index}.{symbol}"), ()) if symbol else ()
            known = sorted(known_lines(list(lines), at).items())
            members[t] = ([k for k, _ in known], [float(v["values"][FIELD]) for _, v in known])
            prices = known_lines(list(records.get(registry.tickers[t].sources[0], ())), at)
            if prices:
                starts[t] = min(prices)
        # Before the index's first known table, its membership is unknown, not missing.
        firsts = [m[0][0] for m in members.values() if m[0]]
        known_times = [w for w in times if firsts and w >= min(firsts)]
        if not known_times:
            continue
        count, worst = min(
            (sum(1 for t in starts if starts[t] <= w and _member_at(members[t], w)), w)
            for w in known_times
        )
        missing = COMPANIES[index] - count
        if missing > 0:
            out.append(f"on {worst[:10]} only {count} of the {ARTICLES[index]}'s about "
                       f"{COMPANIES[index]} members have prices here, so at least {missing} "
                       "are missing, such as delisted members.")  # fmt: skip
    return " ".join(out)


def check(registry: Registry, tickers: Sequence[str], moves: bool, gap: str = "") -> Check:
    """The survivorship check of a strategy or a portfolio (#231, #1058).

    Args:
        registry: The registry.
        tickers: The tickers that it trades.
        moves: Whether it chooses from a universe that changes over time (:func:`changing`).
        gap: The members that its data miss (:func:`gaps`), or "".

    Returns:
        A warning when it chooses from a changing universe and reads a dataset that drops
        delisted assets. Otherwise a check that passes, with the reason.
    """
    sources = {s for t in tickers for s in registry.tickers[t].sources}
    biased = sorted({s.dataset for s in sources
                     if registry.datasets[s.dataset].survivorship == "biased"})  # fmt: skip
    if not biased:
        return Check(NAME, True, f"{WARNING} (#231): its data keep delisted assets")
    names = ", ".join(biased)
    if not moves:
        return Check(NAME, True, f"not applicable (#1058): it reads {names}, which drop delisted "
                     "assets, but it names a fixed set of tickers, so no asset leaves its "
                     "universe")  # fmt: skip
    return Check(NAME, False, f"{WARNING} (#231, #1058): it chooses from a universe that changes"
                 f" over time and reads {names}, which drop delisted assets"
                 + (f": {gap}" if gap else ""))  # fmt: skip


def of(registry: Registry, records: Records, tickers: Sequence[str], rules: Sequence[Any],
       times: Sequence[str], at: datetime) -> Check:  # fmt: skip
    """The survivorship check of a run, from the rules of its strategies (#1058).

    Args:
        registry: The registry.
        records: The stored lines of the run's series.
        tickers: The tickers that it trades.
        rules: The rules of its strategies: one for a strategy, each holding's for a portfolio.
        times: The run's times, ISO 8601.
        at: When the evaluation is made.

    Returns:
        :func:`check`, which warns when any rule chooses from a changing universe.
    """
    moving = [r for r in rules if changing(r)]
    gap = gaps(registry, records, tickers, moving, times, at) if moving else ""
    return check(registry, tickers, bool(moving), gap)
