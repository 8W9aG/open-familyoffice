"""Buy the favourite side of Polymarket's Fed markets one to four months before the close.

This is the rule of ``kalshi-fed-long-dated-favourites`` on another venue's series, in the
same family. Each day, it reads each open market that closes from ``min_days_to_close`` to
``days_to_close`` days later. It buys the favourite side between ``low`` and ``high``. So this
module uses the first unit's ``step``, with the spec's own parameters.
"""

from __future__ import annotations

from open_familyoffice.strategies.kalshi.macro.kalshi_fed_far_favourites import step

__all__ = ["step"]
