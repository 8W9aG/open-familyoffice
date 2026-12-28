"""More paper figure registrations split out of ``scripts/paper_figures.py``."""

from __future__ import annotations

import causal_filters_figures as causal_filters
import cdx_lead_figures as cdx_lead
import closed_end_fund_discounts_figures as cef_discounts
import coherent_ladders_figures as coherent_ladders
import election_forecast_figures as election_forecast
import industry_links_figures as industry_links
import matrix_profile_figures as matrix_profile
import metric_trial_figures as metric_trial
import orb_figures
import regime_credit_figures as regime_credit
import retinal_biotech_figures as retinal_biotech
import retirement_rules_figures as retirement_rules
import skill_rating_figures as wallets
import spillover_figures
import spillover_wide_figures
import weather_kalshi_figures as weather_kalshi

FIGURES = {
    **weather_kalshi.FIGURES,
    **wallets.FIGURES,
    **retinal_biotech.FIGURES,
    **retirement_rules.FIGURES,
    **orb_figures.FIGURES,
    **spillover_figures.FIGURES,
    **spillover_wide_figures.FIGURES,
    **matrix_profile.FIGURES,
    **coherent_ladders.FIGURES,
    **causal_filters.FIGURES,
    **cdx_lead.FIGURES,
    **cef_discounts.FIGURES,
    **election_forecast.FIGURES,
    **industry_links.FIGURES,
    **metric_trial.FIGURES,
    **regime_credit.FIGURES,
}
