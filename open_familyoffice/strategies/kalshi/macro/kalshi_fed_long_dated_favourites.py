"""Buy the favourite side of Kalshi's Fed decision markets one to four months before close.

A revision of ``kalshi-fed-far-favourites``, in its family. The rule is that unit's
``step``. Each day, it reads each open market that closes from ``min_days_to_close`` to
``days_to_close`` days later. It buys the favourite side between ``low`` and ``high``. Only the
spec's parameters differ: a window to 120 days out, and a band from 75c.
"""

from __future__ import annotations

from open_familyoffice.strategies.kalshi.macro.kalshi_fed_far_favourites import step as step

__all__ = ["step"]
