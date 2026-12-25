"""The ``copied`` input: what the chosen insiders of a company bought, on its bars (#3385).

A copy-trading rule follows the insiders who did well before. An insider's record here is each
of their past days with a net open-market trade in the company. The days come from
``sec-insider-owners`` (:mod:`open_familyoffice.data.markets.insider_owners`). Such a day is an
*event*. It is signed +1 for a net purchase and -1 for a net sale. Its outcome is the signed
return of the company's stock over ``hold`` bars. The return starts at the close of the first
bar at which the filing was public. An outcome counts only from the bar at which it ends, so no
choice reads a later price.

An insider's *skill* is the t-statistic of their outcomes: the mean over its standard error.
An insider is *eligible* with at least ``least`` outcomes. ``pick`` chooses among the eligible
insiders at each bar:

- ``skill``: the top ``share`` of them by skill, at least one, with a skill above 0. Ties go to
  the lower CIK.
- ``hash``: those whose CIK times the golden ratio has a fractional part below ``share``. It is
  the control of #3041: a choice with no skill in it, from the same insiders.

An optional field, ``trades``, says which events count, in the records and in the value (#3538):

- ``all``, the default: every event.
- ``purchases``: net purchases only, so a sale says nothing about an insider.
- ``opportunistic``: net purchases that are not routine (:func:`routine`), after Cohen, Malloy and
  Pomorski (2012).

At each bar, the value is the net dollars that the chosen insiders bought, over their events
that became public at that bar. A net sale adds nothing. The newest bar also takes the events
made public after it, up to the reading's time, as ``series`` does.

A backtest reads the rule again at each rebalance, on a feed that only grows. So the records
are kept, and a reading works out only the bars that came since the last one.
"""

from __future__ import annotations

import bisect
import math
from collections.abc import Collection, Mapping
from dataclasses import dataclass, field
from typing import Any

from open_familyoffice.data.filings.insiders import BUY_VALUE, SELL_VALUE
from open_familyoffice.data.markets.insider_owners import DATASET, OWNER, traded
from open_familyoffice.rules.tracks import _extend_track
from open_familyoffice.store.store import KNOWN

CLOSE = "Close"  # the field of a close, as ``price`` reads it
PICKS = ("skill", "hash")  # how ``copied`` chooses its insiders
ALL, PURCHASES, OPPORTUNISTIC = TRADES = ("all", "purchases", "opportunistic")  # what counts
ROUTINE_YEARS = 3  # the years before in which a routine insider traded in the same month
Month = tuple[int, int]  # a year and a month of it
GOLDEN = 0.6180339887498949  # the fractional part of the golden ratio, for the hash


def check_params(args: Mapping[str, Any], parameters: Mapping[str, Any], where: str) -> None:
    """Check a ``copied`` node's choice and numbers.

    Args:
        args: Its fields.
        parameters: The strategy's parameters.
        where: The node's place in the rule, for the error.

    Raises:
        SpecError: ``pick`` isn't one of :data:`PICKS`, ``trades`` isn't one of
            :data:`TRADES`, ``least`` isn't a whole number of at least 2, ``hold`` isn't a whole
            number of at least 1, or ``share`` isn't above 0 and at most 1.
    """
    from open_familyoffice.rules.spec import SpecError

    if args["pick"] not in PICKS:
        raise SpecError(f"{where}.copied.pick: one of {', '.join(PICKS)}")
    if args.get("trades", ALL) not in TRADES:
        raise SpecError(f"{where}.copied.trades: one of {', '.join(TRADES)}")
    least, hold = float(parameters[args["least"]]), float(parameters[args["hold"]])
    if not (least.is_integer() and least >= 2):
        raise SpecError(f"{where}.copied.least: a whole number, at least 2")
    if not (hold.is_integer() and hold >= 1):
        raise SpecError(f"{where}.copied.hold: a whole number, at least 1")
    if not 0 < float(parameters[args["share"]]) <= 1:
        raise SpecError(f"{where}.copied.share: above 0 and at most 1")


@dataclass
class Record:
    """An insider's outcomes, as sums.

    Attributes:
        n: The outcomes.
        total: Their sum.
        squares: The sum of their squares.
    """

    n: int = 0
    total: float = 0.0
    squares: float = 0.0

    def add(self, r: float) -> None:
        """Add one outcome.

        Args:
            r: The signed return.
        """
        self.n += 1
        self.total += r
        self.squares += r * r

    def t(self) -> float:
        """The t-statistic of the mean outcome.

        Returns:
            The mean over its standard error. With no spread, it is infinite with the sign of
            the mean, or 0 for a mean of 0. 0 with fewer than 2 outcomes.
        """
        if self.n < 2:
            return 0.0
        mean = self.total / self.n
        var = max(self.squares - self.n * mean * mean, 0.0) / (self.n - 1)
        if var == 0:
            return math.copysign(math.inf, mean) if mean else 0.0
        return mean / math.sqrt(var / self.n)


def month_of(time: str) -> Month:
    """The calendar month of an event's filing date.

    Args:
        time: The bar's time, in ISO 8601.

    Returns:
        The year and the month.

    Examples:
        >>> month_of("2020-03-31T00:00:00+00:00")
        (2020, 3)
    """
    return int(time[:4]), int(time[5:7])


def routine(months: Collection[Month], month: Month) -> bool:
    """Whether a trade is routine: its insider traded in this month of each year before.

    It is the trade-level rule of Cohen, Malloy and Pomorski (2012), read on filing dates. An
    insider with no trade in one of the :data:`ROUTINE_YEARS` years before has no routine trade.

    Args:
        months: The months in which the insider filed an open-market trade in the company.
        month: The trade's own month.

    Returns:
        True when ``months`` holds the same month of each of the years before.

    Examples:
        >>> routine({(2017, 3), (2018, 3), (2019, 3)}, (2020, 3))
        True
        >>> routine({(2017, 3), (2018, 4), (2019, 3)}, (2020, 3))
        False
    """
    return all((month[0] - k, month[1]) in months for k in range(1, ROUTINE_YEARS + 1))


def counted(net: float, trades: str, months: Collection[Month], month: Month) -> float:
    """The net dollars of one event that ``trades`` counts.

    Args:
        net: The net dollars that the insider bought.
        trades: One of :data:`TRADES`.
        months: The months in which the insider filed an open-market trade in the company.
        month: The event's own month.

    Returns:
        ``net``, or 0 when ``trades`` leaves the event out.
    """
    if trades == ALL:
        return net
    if trades == OPPORTUNISTIC and routine(months, month):
        return 0.0
    return max(net, 0.0)


def hashed(owner: int, share: float) -> bool:
    """Whether the hash chooses an insider.

    Args:
        owner: The insider's CIK.
        share: The share of insiders that the hash chooses.

    Returns:
        True when the fractional part of ``owner`` times :data:`GOLDEN` is below ``share``.
    """
    return (owner * GOLDEN) % 1.0 < share


def chosen(records: Mapping[int, Record], pick: str, least: int, share: float) -> set[int]:
    """The insiders that ``pick`` chooses from their records.

    Args:
        records: Each insider's record, by CIK.
        pick: One of :data:`PICKS`.
        least: The fewest outcomes of an eligible insider.
        share: The share to choose.

    Returns:
        The chosen insiders' CIKs.
    """
    eligible = sorted(o for o, r in records.items() if r.n >= least)
    if pick == "hash":
        return {o for o in eligible if hashed(o, share)}
    top = math.ceil(share * len(eligible))
    ranked = sorted(eligible, key=lambda o: -records[o].t())[:top]
    return {o for o in ranked if records[o].t() > 0}


@dataclass
class Book:
    """One company's insiders, worked out up to the bars that a reading has seen."""

    stamps: Any  # the list of the ticker's bar times, which grows in place
    events: Any  # the list of the company's sec-insider-owners bars
    seen: int = 0  # how many events are placed on bars
    done: int = 0  # how many bars are worked out
    values: list[float] = field(default_factory=list)  # each bar worked out's value
    records: dict[int, Record] = field(default_factory=dict)
    # Each worked-out bar's events, by insider: the net dollars bought.
    at: dict[int, dict[int, float]] = field(default_factory=dict)
    picked: set[int] | None = None  # the chosen insiders, or None once an outcome came
    trades: str = ALL  # which events count
    # The months in which each insider filed a trade, of the events placed on bars.
    months: dict[int, set[Month]] = field(default_factory=dict)

    def net(self, bar: Any) -> float:
        """The net dollars of an event that count (:func:`counted`).

        Args:
            bar: The event's ``sec-insider-owners`` bar.

        Returns:
            The net dollars that the insider bought, or 0 when the event doesn't count.
        """
        net = bar.values[BUY_VALUE] - bar.values[SELL_VALUE]
        months = self.months.get(int(bar.values[OWNER]), ())
        return counted(net, self.trades, months, month_of(bar.time))


def _place(book: Book, upto: float) -> None:
    """Place the events made public by ``upto`` on the first bar at or after their time.

    An event is placed no earlier than the first bar not worked out yet. Events are in the
    order of their filing dates. A filing read from its XML can be public before one of the
    same day read from a zip. So an event can wait behind a later one, and then counts late,
    never early.

    Args:
        book: The company's book.
        upto: The time of the ticker's newest bar.
    """
    while book.seen < len(book.events):
        bar = book.events[book.seen]
        if bar.values[KNOWN] > upto:
            # pragma: no mutate, equivalent: nothing follows the loop, so return is the same
            break  # pragma: no mutate
        j = max(bisect.bisect_left(book.stamps, bar.values[KNOWN]), book.done)
        day = book.at.setdefault(j, {})
        owner = int(bar.values[OWNER])
        day[owner] = day.get(owner, 0.0) + book.net(bar)
        if traded(bar.values):  # not a day that only repeats an earlier filing (#3920)
            book.months.setdefault(owner, set()).add(month_of(bar.time))
        # pragma: no mutate, a mutant can loop forever, which a test sees only as a timeout
        book.seen += 1  # pragma: no mutate


def _bought(book: Book, events: Mapping[int, float], pick: str, least: int,
            share: float) -> float:  # fmt: skip
    """The net dollars that the chosen insiders bought in one bar's events.

    Args:
        book: The company's book, with its records as of the bar.
        events: The bar's events: each insider's net dollars.
        pick: One of :data:`PICKS`.
        least: The fewest outcomes of an eligible insider.
        share: The share to choose.

    Returns:
        The sum of the chosen insiders' net purchases.
    """
    if not any(net > 0 for net in events.values()):
        return 0.0
    if book.picked is None:
        book.picked = chosen(book.records, pick, least, share)
    nets = [net for owner, net in events.items() if owner in book.picked]
    # pragma: no mutate, equivalent: a net of 0 adds nothing to the sum
    return sum(net for net in nets if net > 0)  # pragma: no mutate


def book(ctx: Any, args: Mapping[str, Any]) -> Book:
    """The company's book, extended to the ticker's bars that came since the last reading.

    Args:
        ctx: The reading (``interpreter_context.Context``).
        args: The ``copied`` node's fields.

    Returns:
        The book.
    """
    from open_familyoffice.strategies.own import INSIDERS, _parts, _series_of

    parts = _parts(ctx.data.registry, ctx.ticker, INSIDERS)
    events = _series_of(ctx.data.series, DATASET, parts)
    stamps = ctx.priced_stamps()
    closes = _extend_track(
        ctx.history,
        # pragma: no mutate, equivalent: any key but the stamps' own works too
        (ctx.ticker, CLOSE, "closes"),  # pragma: no mutate
        ctx.data.ticker(ctx.ticker),
        lambda bs: [float(b.values[CLOSE]) for b in bs if CLOSE in b.values],
    )
    named = (str(args[k]) for k in ("pick", "least", "hold", "share"))
    trades = args.get("trades", ALL)
    # pragma: no mutate, equivalent: any other first part of the key works too
    key = ("copied", ctx.ticker, trades, *named)  # pragma: no mutate
    kept: Book | None = ctx.history.get(key)
    if (kept is None or kept.stamps is not stamps or kept.events is not events
            or kept.done > len(stamps)):  # fmt: skip
        kept = Book(stamps, events, trades=trades)
        ctx.history[key] = kept
    pick = args["pick"]
    least, hold = (int(ctx.number(args[k])) for k in ("least", "hold"))
    share = ctx.number(args["share"])
    if stamps:
        _place(kept, stamps[-1])
    for j in range(kept.done, len(stamps)):
        if (start := j - hold) in kept.at:  # the outcomes that end at this bar
            r = closes[j] / closes[start] - 1.0
            for owner, net in kept.at[start].items():
                if net:
                    kept.records.setdefault(owner, Record()).add(math.copysign(r, net))
                    kept.picked = None
        kept.values.append(_bought(kept, kept.at.get(j, {}), pick, least, share))
    kept.done = len(stamps)
    return kept


def on_bars(ctx: Any, args: Mapping[str, Any]) -> list[float]:
    """The ``copied`` values on the ticker's bars with a close, oldest first.

    Args:
        ctx: The reading (``interpreter_context.Context``).
        args: The ``copied`` node's fields.

    Returns:
        One value per bar. The newest bar also counts the events made public after it, up to
        the reading's time.
    """
    kept = book(ctx, args)
    out = list(kept.values)
    if not out:
        return out
    late: dict[int, float] = {}
    now = ctx.cutoff(0)
    for bar in kept.events[kept.seen :]:
        if bar.values[KNOWN] > now:
            break
        owner = int(bar.values[OWNER])
        late[owner] = late.get(owner, 0.0) + kept.net(bar)
    least = int(ctx.number(args["least"]))
    out[-1] += _bought(kept, late, args["pick"], least, ctx.number(args["share"]))
    return out
