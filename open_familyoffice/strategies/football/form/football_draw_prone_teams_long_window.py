"""Back the draw between two teams that drew at least 9 of their last 20 league matches.

This is :mod:`football_draw_prone_teams` with no change to its rule. Only the spec's
``window`` and ``min_draws`` differ: 20 and 9 in place of 10 and 5. The harness loads a betting
rule by the unit's id, so this module gives the revision's id the same ``step``.
"""

from __future__ import annotations

from open_familyoffice.strategies.football.form.football_draw_prone_teams import step

__all__ = ["step"]
