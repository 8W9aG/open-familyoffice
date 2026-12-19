"""The survivorship check: whether a strategy's universe can lose assets that its data drop (#1058).

A dataset with ``survivorship: biased``, such as Yahoo Finance, keeps only the assets that
still trade. That matters only to a strategy that chooses from a universe that changes over
time: index members (``member``) or spin-off cohorts (``since(distribution)``). Such a
universe had members that failed or were delisted. The data don't show them, so a backtest on
it sees only the winners. A strategy that names a fixed set of funds, such as ``SPY``,
doesn't choose from a changing universe. So a delisting can't drop one of its assets.

A fixed list of single stocks has another problem (#3682). Whoever wrote the strategy chose
the stocks after the backtest's start, and knew by then which ones had done well. So the
harness warns for such a list too, also when its data keep delisted assets.

Before #1058 the harness warned for each strategy that read a biased dataset, which was most
of them (#231). Now it warns only for those two kinds of universe. Where ``index-history`` gives the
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
from open_familyoffice.strategies.own import INDEX, XBRL, _own
from open_familyoffice.units import Registry, Source, Strategy

NAME = "survivorship"  # the check's name in a record
SHOWN = 5  # the most stocks that the warning for a chosen list names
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


def stock(registry: Registry, ticker: str) -> bool:
    """Whether a ticker is a single company's stock, and not a fund, a future or a coin.

    Args:
        registry: The registry.
        ticker: The ticker's id.

    Returns:
        True when one of its sources is the accounts that a company files (``own.XBRL``).
        ``tests/test_survivorship.py`` checks that each other equity is a fund.
    """
    return any(s.dataset == XBRL for s in registry.tickers[ticker].sources)


def picked(registry: Registry, strategies: Iterable[Strategy]) -> list[str]:
    """The single stocks that strategies name, with no rule for who was in the universe (#3682).

    Args:
        registry: The registry.
        strategies: The strategies, such as a portfolio's holdings.

    Returns:
        The stocks' tickers, sorted, from each strategy whose rule doesn't choose from a
        changing universe (:func:`changing`). A strategy with no rule counts.
    """
    return sorted({t for s in strategies if not changing(s.rule)
                   for t in s.tickers if stock(registry, t)})  # fmt: skip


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


def _chosen(stocks: Sequence[str], start: str) -> str:
    """Why a list of single stocks is suspect, as a warning's reason (#3682).

    Args:
        stocks: The stocks, at least one (:func:`picked`).
        start: The run's first time, ISO 8601.

    Returns:
        The reason, with the first :data:`SHOWN` stocks.
    """
    names = ", ".join(stocks[:SHOWN]) + (", ..." if len(stocks) > SHOWN else "")
    many = f"{len(stocks)} single stock{'s' if len(stocks) > 1 else ''}"
    return (f"it names {many} ({names}), and its rule doesn't read which stocks were in the "
            f"universe at the time. The list was chosen after the run's start on {start[:10]}, "
            "so it can favour stocks that did well since")  # fmt: skip


def check(registry: Registry, tickers: Sequence[str], moves: bool, gap: str = "",
          stocks: Sequence[str] = (), start: str = "") -> Check:  # fmt: skip
    """The survivorship check of a strategy or a portfolio (#231, #1058, #3682).

    Args:
        registry: The registry.
        tickers: The tickers that it trades.
        moves: Whether it chooses from a universe that changes over time (:func:`changing`).
        gap: The members that its data miss (:func:`gaps`), or "".
        stocks: The single stocks that it names with no such universe (:func:`picked`).
        start: The run's first time, ISO 8601. The warning for ``stocks`` names its day.

    Returns:
        A warning when it chooses from a changing universe and reads a dataset that drops
        delisted assets, or when it names single stocks. Otherwise a check that passes, with
        the reason.
    """
    sources = {s for t in tickers for s in registry.tickers[t].sources}
    biased = sorted({s.dataset for s in sources
                     if registry.datasets[s.dataset].survivorship == "biased"})  # fmt: skip
    names = ", ".join(biased)
    chosen = _chosen(stocks, start) if stocks else ""
    if moves and biased:
        return Check(NAME, False, f"{WARNING} (#231, #1058): it chooses from a universe that "
                     f"changes over time and reads {names}, which drop delisted assets"
                     + (f": {gap}" if gap else "." if chosen else "")
                     + (f" Also (#3682), {chosen}" if chosen else ""))  # fmt: skip
    if chosen:
        return Check(NAME, False, f"{WARNING} (#3682): {chosen}")
    if not biased:
        return Check(NAME, True, f"{WARNING} (#231): its data keep delisted assets")
    return Check(NAME, True, f"not applicable (#1058): it reads {names}, which drop delisted "
                 "assets, but it names a fixed set of tickers, so no asset leaves its "
                 "universe")  # fmt: skip


def of(registry: Registry, records: Records, tickers: Sequence[str],
       strategies: Sequence[Strategy], times: Sequence[str], at: datetime) -> Check:  # fmt: skip
    """The survivorship check of a run, from its strategies (#1058, #3682).

    Args:
        registry: The registry.
        records: The stored lines of the run's series.
        tickers: The tickers that it trades.
        strategies: The strategy, or each holding's strategy for a portfolio.
        times: The run's times, ISO 8601, at least one.
        at: When the evaluation is made.

    Returns:
        :func:`check`, which warns when any rule chooses from a changing universe, or when
        any strategy names single stocks with no such rule.
    """
    moving = [s.rule for s in strategies if changing(s.rule)]
    gap = gaps(registry, records, tickers, moving, times, at) if moving else ""
    return check(registry, tickers, bool(moving), gap, picked(registry, strategies), times[0])
