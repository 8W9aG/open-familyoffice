"""Keys that let one run's records hold a series at two bars (#2614).

A portfolio can hold an hourly strategy and a slower strategy that read the same series.
``strategies.records`` then keeps the hourly bars under the series' source, and the daily
bars under :class:`DailyBars`. :func:`at_bars` gives a strategy, or a group of strategies, the
bars that it reads.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from open_familyoffice.schedule import HOURLY, bar_horizon
from open_familyoffice.units import Registry, Source, Strategy


@dataclass(frozen=True)
class DailyBars(Source):
    """A key of a run's records that holds a series' daily bars (#2614).

    ``strategies.records`` uses this key only for a series that some strategies read as hourly
    bars and others read as daily bars. The plain :class:`~open_familyoffice.units.Source` key
    then holds the hourly bars. A ``DailyBars`` key is never equal to a plain key, because a
    dataclass compares the class too. :func:`at_bars` puts the daily bars back under the plain
    key for the strategies that read daily bars.
    """


def at_bars(registry: Registry, records: Mapping[Source, Any],
            held: Sequence[Strategy]) -> dict[Source, Any]:  # fmt: skip
    """The records that a group of strategies reads, at the bars of its finest member (#2614).

    When one member reads hourly bars, the records are as given. Else each
    :class:`DailyBars` key replaces its plain key. A ticker that the group trades or reads can
    have an hourly source (``Ticker.hourly``, #1360). When the records hold its first source
    too, the hourly source is dropped, so that ``Ticker.price_in`` gives the daily series.

    Args:
        registry: The registry.
        records: Each series' lines, as ``strategies.records`` gives them.
        held: The strategies, such as one strategy or a portfolio's holdings.

    Returns:
        The records at the group's bars, with no :class:`DailyBars` key when the bars are
        daily.
    """
    if any(bar_horizon(s.horizon) == HOURLY for s in held):
        return dict(records)
    tickers = [registry.tickers[t] for s in held for t in (*s.tickers, *s.reads)]
    hourly = {k.hourly for k in tickers if k.hourly is not None and k.sources[0] in records}
    out = {k: v for k, v in records.items() if k not in hourly and not isinstance(k, DailyBars)}
    out.update({Source(k.dataset, k.symbol): v for k, v in records.items()
                if isinstance(k, DailyBars)})  # fmt: skip
    return out
