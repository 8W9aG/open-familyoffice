"""What a contract strategy's ``step`` may know at each decision, fed in time order.

:class:`SignalFeed` gives each signal's bars as they were known then, in ``params[SIGNALS]``.
:class:`SettledFeed` gives each payout from the time its contract settled, in
``params[SETTLED]`` (#3041). :mod:`event_replay` feeds both. :mod:`event_contracts` reads the
contracts and the signals' lines.
"""

from __future__ import annotations

import bisect
from collections.abc import Mapping, Sequence
from datetime import datetime
from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from open_familyoffice.data.markets.fetchers import backfill
from open_familyoffice.schedule import DAILY
from open_familyoffice.store.records import known_times
from open_familyoffice.store.store import Bar
from open_familyoffice.units import Source

if TYPE_CHECKING:
    from open_familyoffice.betting.event_contracts import Contract

SIGNALS = "signals"  # the key of the signals' bars in the params that step gets
# The key of the payouts known at a decision, in the params that step gets (#3041). Its value
# holds the payout of each contract that settled by then, by its market id. The key must not be
# a spec's own parameter: "settled" hid one strategy's parameter of that name (#3483).
SETTLED = "known_payouts"
Signals = Mapping[Source, Sequence[dict[str, Any]]]  # each signal's stored lines


class SignalFeed:
    """The signals' bars as they were known at each decision, for decisions in time order.

    A line is known from its ``known`` time, such as a FRED vintage's. A line with none is
    known from its ``seen_at``. A back-filled line can be known earlier: at its own time plus
    its dataset's delay (``fetchers.backfill``). This is :func:`records.known_times`' rule. For
    each time, the line that became known last wins.

    A replay decides at thousands of hours, and an hourly series has about 100,000 lines. So
    the feed sorts the lines once, by when they became known. Each decision then adds only the
    lines that are new since the last one.
    """

    def __init__(self, records: Signals, bars: str = DAILY) -> None:
        """Sort each signal's lines by when they became known.

        Args:
            records: Each signal's lines, from ``event_contracts.signal_records``.
            bars: The bars of the strategy's horizon (``schedule.bar_horizon``). They choose
                each dataset's delay: an hourly Coinbase bar is known an hour after its start,
                and a daily one a day after it.
        """
        delays = backfill(bars)
        self._waiting = {  # the newest first, so that pop() gives the next line
            source: sorted(known_times(list(lines), delays.get(source.dataset)),
                           key=lambda pair: pair[0])[::-1]
            for source, lines in records.items()
        }  # fmt: skip
        self._times: dict[Source, list[str]] = {s: [] for s in records}
        self._bars: dict[Source, list[Bar]] = {s: [] for s in records}

    def params(self, params: Mapping[str, Any], at: datetime) -> Mapping[str, Any]:
        """The params that ``step`` gets at ``at``: the spec's, with each signal as known then.

        Args:
            params: The spec's parameters.
            at: The time of the decision. It can't be before the last call's.

        Returns:
            ``params`` itself when there is no signal. Else a copy with :data:`SIGNALS`: each
            signal's series and its bars known at ``at``, in time order.
        """
        if not self._waiting:
            return params
        cutoff = at.timestamp()
        for source, waiting in self._waiting.items():
            times, bars = self._times[source], self._bars[source]
            while waiting and waiting[-1][0] <= cutoff:
                line = waiting.pop()[1]
                bar = Bar(line["time"], line["values"])
                k = bisect.bisect_left(times, bar.time)
                if k < len(times) and times[k] == bar.time:
                    bars[k] = bar  # a revision
                else:
                    times.insert(k, bar.time)
                    bars.insert(k, bar)
        # A copy of each list, so that a step that changes one can't change a later decision.
        return {**params, SIGNALS: {s: list(bars) for s, bars in self._bars.items()}}


class SettledFeed:
    """The payouts known at each decision, for decisions in time order (#3041).

    A contract's payout is known from its ``settled`` time, and not before. A strategy that
    ranks traders by their record, such as a copy-trading rule, reads them.
    """

    def __init__(self, contracts: Sequence[Contract]) -> None:
        """Sort the settled contracts by when they settled.

        Args:
            contracts: The contracts, with their payouts (``event_contracts.load``).
        """
        done = [(c.settled, c.market, c.payout) for c in contracts
                if c.settled is not None and c.payout is not None]  # fmt: skip
        self._waiting = sorted(done, key=lambda d: d[0])[::-1]  # the newest first, for pop()
        self._known: dict[str, float] = {}
        self._view = MappingProxyType(self._known)

    def params(self, params: Mapping[str, Any], at: datetime) -> Mapping[str, Any]:
        """The params that ``step`` gets at ``at``, with :data:`SETTLED`.

        Args:
            params: The params so far, such as :meth:`SignalFeed.params`' result.
            at: The time of the decision. It can't be before the last call's.

        Returns:
            A copy of ``params`` with :data:`SETTLED`: each payout known at ``at``, by its
            market id. It is a read-only view, which later decisions add to.
        """
        while self._waiting and self._waiting[-1][0] <= at:
            _, market, payout = self._waiting.pop()
            self._known[market] = payout
        return {**params, SETTLED: self._view}


def with_signals(params: Mapping[str, Any], records: Signals, at: datetime,
                 bars: str = DAILY) -> Mapping[str, Any]:  # fmt: skip
    """The params that ``step`` gets at one decision, from a new :class:`SignalFeed`.

    Args:
        params: The spec's parameters.
        records: Each signal's lines, from ``event_contracts.signal_records``.
        at: The time of the decision.
        bars: The bars of the strategy's horizon, as :class:`SignalFeed` takes them.

    Returns:
        The params, from :meth:`SignalFeed.params`.
    """
    return SignalFeed(records, bars).params(params, at)
