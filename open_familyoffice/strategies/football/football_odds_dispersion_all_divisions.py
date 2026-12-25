"""Back the best price when it beats the bookmakers' consensus, in all twelve divisions.

This module uses the step of ``football_odds_dispersion`` (Kaunitz, Zhong and Kreiner 2017),
unchanged. Only the spec's divisions are different.
"""

from __future__ import annotations

from open_familyoffice.strategies.football.pricing.football_odds_dispersion import step

__all__ = ["step"]
