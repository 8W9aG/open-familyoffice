"""The survivorship check: whether a strategy's universe can lose assets that its data drop (#1058).

A dataset with ``survivorship: biased``, such as Yahoo Finance, keeps only the assets that
still trade. That matters only to a strategy that chooses from a universe that changes over
time: index members (``member``) or spin-off cohorts (``since(distribution)``). Such a
universe had members that failed or were delisted. The data don't show them, so a backtest on
it sees only the winners. A strategy that names a fixed set of funds, such as ``SPY``,
doesn't choose from a changing universe. So a delisting can't drop one of its assets.

A fixed list of single stocks has another problem (#3682). Whoever wrote the strategy chose
the stocks after the backtest's start, and knew by then which ones had done well. So the
harness warns for such a list too, also when its data keep delisted assets. A list of coins
has the same problem, unless it names only the coins of :data:`LARGEST` (#3684).

Before #1058 the harness warned for each strategy that read a biased dataset, which was most
of them (#231). Now it warns only for those two kinds of universe. Where ``index-history`` gives the
index's membership, the warning also counts the members that have no price here.
"""

from __future__ import annotations

import bisect
from collections.abc import Callable, Iterable, Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.data.macro.membership import ARTICLES, COMPANIES, FIELD
from open_familyoffice.data.markets.coinbase import DATASET as COINBASE
from open_familyoffice.data.markets.options.listing_fees import DATASET as LISTING_FEES
from open_familyoffice.evaluation.evaluation import WARNING, Check
from open_familyoffice.rules.spec import COHORTS, events, indexes, uses
from open_familyoffice.store.records import known_lines
from open_familyoffice.strategies.own import INDEX, XBRL, _own
from open_familyoffice.units import Registry, Source, Strategy

NAME = "survivorship"  # the check's name in a record
EDGAR = "sec-edgar"  # a ticker's source here has its issuer's CIK
ISSUERS = "rights-offering-companies"  # the basket of companies, and of the funds that hedge them
SHOWN = 5  # the most stocks or coins that the warning for a chosen list names
# The coins that a strategy can name with no hindsight, because their size alone chose them from
# the start (#3684). registry/README.md, *Universes*, gives the ranking behind them.
LARGEST = frozenset({"BTC-USD", "ETH-USD"})
Records = Mapping[Source, Sequence[dict[str, Any]]]


def changing(rule: Any) -> bool:
    """Whether a rule chooses from a universe that changes over time.

    Args:
        rule: A checked rule, or None for a strategy with no rule.

    Returns:
        True when the rule reads index membership, or days since an event that makes a cohort
        (:data:`spec.COHORTS`). Also when it reads rights offerings, because each offer chooses
        its issuer (#4813), or new listings (#4865). Days since an earnings release don't choose
        a universe.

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
    return (uses(rule, "member") or bool(events(rule) & set(COHORTS))
            or uses(rule, "offering") or uses(rule, "listing"))  # fmt: skip


def stock(registry: Registry, ticker: str) -> bool:
    """Whether a ticker is a single company's stock, and not a fund, a future or a coin.

    Args:
        registry: The registry.
        ticker: The ticker's id.

    Returns:
        True when one of its sources is the accounts that a company files (``own.XBRL``), or it
        is an A share (#1547) or a UK REIT (#4569), which have no such source here. Or it is an
        issuer in :data:`ISSUERS`, which has only its prices and its CIK here (#4813), or a new
        stock with a fee to borrow (#4865).
        ``tests/test_survivorship.py`` checks that each other equity is a fund.
    """
    info, sold = registry.tickers[ticker], registry.baskets.get(ISSUERS)
    if sold and ticker in sold.members and any(s.dataset == EDGAR for s in info.sources):
        return True
    if any(s.dataset == LISTING_FEES for s in info.sources):
        return True
    return info.a_share is not None or info.uk_reit or any(s.dataset == XBRL for s in info.sources)


def smaller_coin(registry: Registry, ticker: str) -> bool:
    """Whether a ticker is a coin other than the largest ones (:data:`LARGEST`, #3684).

    Args:
        registry: The registry.
        ticker: The ticker's id.

    Returns:
        True when one of its sources is a product of Coinbase Exchange, and it isn't in
        :data:`LARGEST`. A fund that holds a coin, such as ``BITO``, is not a coin.
    """
    sources = registry.tickers[ticker].sources
    return ticker not in LARGEST and any(s.dataset == COINBASE for s in sources)


def picked(registry: Registry, strategies: Iterable[Strategy],
           single: Callable[[Registry, str], bool] = stock) -> list[str]:  # fmt: skip
    """The single assets that strategies name, with no rule for who was in the universe (#3682).

    Args:
        registry: The registry.
        strategies: The strategies, such as a portfolio's holdings.
        single: Which tickers count: :func:`stock` or :func:`smaller_coin`.

    Returns:
        Those tickers, sorted, from each strategy whose rule doesn't choose from a
        changing universe (:func:`changing`). A strategy with no rule counts.
    """
    return sorted({t for s in strategies if not changing(s.rule)
                   for t in s.tickers if single(registry, t)})  # fmt: skip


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


def _named(tickers: Sequence[str], noun: str) -> str:
    """A list of tickers as a count and its first names, for a warning.

    Args:
        tickers: The tickers, at least one.
        noun: What one of them is, such as "single stock".

    Returns:
        Such as ``2 single stocks (AAPL, MSFT)``, with the first :data:`SHOWN` tickers.
    """
    names = ", ".join(tickers[:SHOWN]) + (", ..." if len(tickers) > SHOWN else "")
    return f"{len(tickers)} {noun}{'s' if len(tickers) > 1 else ''} ({names})"


def _chosen(stocks: Sequence[str], coins: Sequence[str], start: str) -> str:
    """Why a list of single stocks or smaller coins is suspect, as a warning's reason.

    Args:
        stocks: The single stocks (:func:`picked`, #3682).
        coins: The coins other than the largest ones (:func:`smaller_coin`, #3684).
        start: The run's first time, ISO 8601.

    Returns:
        The reason, or "" when both lists are empty.
    """
    after = f"The list was chosen after the run's start on {start[:10]}, so it can favour"
    out = []
    if stocks:
        out.append(f"it names {_named(stocks, 'single stock')}, and its rule doesn't read which "
                   f"stocks were in the universe at the time. {after} stocks that did well "
                   "since")  # fmt: skip
    if coins:
        out.append(f"it names {_named(coins, 'coin')} other than bitcoin and ether, and its "
                   "rule doesn't read which coins were the largest at the time. "
                   f"{after} coins that lasted or did well since")  # fmt: skip
    return ". Also (#3684), ".join(out)


def check(registry: Registry, tickers: Sequence[str], moves: bool, gap: str = "",
          stocks: Sequence[str] = (),
          start: str = "",  # pragma: no mutate, equivalent: read only with a chosen list
          coins: Sequence[str] = ()) -> Check:  # fmt: skip
    """The survivorship check of a strategy or a portfolio (#231, #1058, #3682, #3684).

    Args:
        registry: The registry.
        tickers: The tickers that it trades.
        moves: Whether it chooses from a universe that changes over time (:func:`changing`).
        gap: The members that its data miss (:func:`gaps`), or "".
        stocks: The single stocks that it names with no such universe (:func:`picked`).
        start: The run's first time, ISO 8601. The warning for a chosen list names its day.
        coins: The coins that it names other than the largest (:func:`smaller_coin`).

    Returns:
        A warning when it chooses from a changing universe and reads a dataset that drops
        delisted assets, or when it names single stocks or smaller coins. Otherwise a check
        that passes, with the reason.
    """
    sources = {s for t in tickers for s in registry.tickers[t].sources}
    biased = sorted({s.dataset for s in sources
                     if registry.datasets[s.dataset].survivorship == "biased"})  # fmt: skip
    names = ", ".join(biased)
    chosen = _chosen(stocks, coins, start)
    issue = "#3682" if stocks else "#3684"  # the first list that the reason names
    if moves and biased:
        return Check(NAME, False, f"{WARNING} (#231, #1058): it chooses from a universe that "
                     f"changes over time and reads {names}, which drop delisted assets"
                     + (f": {gap}" if gap else "." if chosen else "")
                     + (f" Also ({issue}), {chosen}" if chosen else ""))  # fmt: skip
    if chosen:
        return Check(NAME, False, f"{WARNING} ({issue}): {chosen}")
    if not biased:
        return Check(NAME, True, f"{WARNING} (#231): its data keep delisted assets")
    return Check(NAME, True, f"not applicable (#1058): it reads {names}, which drop delisted "
                 "assets, but it names a fixed set of tickers, so no asset leaves its "
                 "universe")  # fmt: skip


def of(registry: Registry, records: Records, tickers: Sequence[str],
       strategies: Sequence[Strategy], times: Sequence[str], at: datetime) -> Check:  # fmt: skip
    """The survivorship check of a run, from its strategies (#1058, #3682, #3684).

    Args:
        registry: The registry.
        records: The stored lines of the run's series.
        tickers: The tickers that it trades.
        strategies: The strategy, or each holding's strategy for a portfolio.
        times: The run's times, ISO 8601, at least one.
        at: When the evaluation is made.

    Returns:
        :func:`check`, which warns when any rule chooses from a changing universe, or when
        any strategy names single stocks or smaller coins with no such rule.
    """
    moving = [s.rule for s in strategies if changing(s.rule)]
    gap = gaps(registry, records, tickers, moving, times, at)  # "" when no rule is moving
    return check(registry, tickers, bool(moving), gap, picked(registry, strategies), times[0],
                 picked(registry, strategies, smaller_coin))  # fmt: skip
