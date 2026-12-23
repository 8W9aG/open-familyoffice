"""More paper figure registrations split out of ``scripts/paper_figures.py``."""

from __future__ import annotations

import orb_figures
import retinal_biotech_figures as retinal_biotech
import retirement_rules_figures as retirement_rules
import skill_rating_figures as wallets
import spillover_figures
import weather_kalshi_figures as weather_kalshi

FIGURES = {
    **weather_kalshi.FIGURES,
    **wallets.FIGURES,
    **retinal_biotech.FIGURES,
    **retirement_rules.FIGURES,
    **orb_figures.FIGURES,
    **spillover_figures.FIGURES,
}
