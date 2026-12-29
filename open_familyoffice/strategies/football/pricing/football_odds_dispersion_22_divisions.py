"""Back a named bookmaker's price when it beats the bookmakers' consensus, in 22 divisions.

This module uses the step of ``football_odds_dispersion_named_books``, unchanged. Only the spec's
divisions are different (#4813).
"""

from __future__ import annotations

from open_familyoffice.strategies.football.pricing.football_odds_dispersion_named_books import step

__all__ = ["step"]
