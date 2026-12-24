"""When the tick pulls the odds of a league that a live betting strategy holds (#3598).

The Odds API's free plan gives 500 credits a month. A pull of a league's odds costs 1 credit,
and a pull of its events costs none (:func:`odds_api.events`). The maintainer chose on #3598 to
stay on the free plan. So the tick reads a league's events each hour, and pulls its odds only
when a match needs a quote:

- **The need.** A match needs a quote when it kicks off in the next :data:`PULL_WITHIN`. It
  needs none when a pull has quoted it in its decision window (:func:`quoted`). The window is
  the :data:`DECIDE_WITHIN` before the kick-off.
- **One pull for a round.** A pull quotes the whole league, and the strategy then decides each
  match of the next :data:`DECIDE_WITHIN` (``betting.decide``). That time is longer than
  :data:`PULL_WITHIN`, so one pull covers the matches of about two days.
- **The least gap.** Two such pulls are at least :data:`RETRY_AFTER` apart. A pull can fail, or
  a match can have no quote yet, and each try can cost a credit.

A match that was quoted but not decided does not start a pull. A strategy that fails in every
tick would otherwise spend a credit at each try.

On past kick-offs, 13 leagues stay under the 500 credits in every month.
``docs/analyses/odds-api-credits.md`` gives the numbers.

A division whose rules decide at the start of a match has its own times
(:mod:`paper_trading.at_start`, #3982).
"""

from __future__ import annotations

from collections.abc import Collection, Iterable, Mapping
from datetime import datetime, timedelta
from typing import Any

DECIDE_WITHIN = timedelta(hours=48)  # how long before kick-off a match can be decided
PULL_WITHIN = timedelta(hours=24)  # a match this near to its kick-off needs a quote
RETRY_AFTER = timedelta(hours=3)  # the least time between two pulls for a quote


def quoted(rows: Iterable[Mapping[str, Any]],
           within: timedelta = DECIDE_WITHIN) -> set[str]:  # fmt: skip
    """The events that a pull quoted in their decision window.

    Args:
        rows: The rows of a division's odds table (:func:`odds_api.read`).
        within: The length of the decision window.

    Returns:
        The id of each event with a row pulled at most ``within`` before the
        kick-off that the row gives.
    """
    return {row["id"] for row in rows
            if datetime.fromisoformat(row["kickoff"]) - datetime.fromisoformat(row["pulled"])
            <= within}  # fmt: skip


def due(events: Iterable[Mapping[str, Any]], done: Collection[str], last: datetime | None,
        now: datetime, within: timedelta = PULL_WITHIN) -> bool:  # fmt: skip
    """Whether a division's odds must be pulled now, to quote a match before its kick-off.

    Args:
        events: The division's upcoming matches, each with ``id`` and ``kickoff``
            (:func:`odds_api.events`).
        done: The events that need no quote (:func:`quoted`).
        last: When the division's odds were last pulled, or None.
        now: The tick's time.
        within: How near to its kick-off a match needs a quote.

    Returns:
        True when a match needs a quote, and the last pull was at least :data:`RETRY_AFTER` ago.
    """
    if last is not None and now - last < RETRY_AFTER:
        return False
    return any(e["id"] not in done
               and now < datetime.fromisoformat(e["kickoff"]) <= now + within
               for e in events)  # fmt: skip
