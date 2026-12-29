"""The figures of the papers on units with the verdict "paper trade" (#1846).

``scripts/paper_figures.py`` adds these to its registry, so ``tests/test_paper_figures.py``
checks each one. They are here to keep that file under the project's line limit.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import afl_credit_dollar_figures as afl_credit  # noqa: E402
import bonds_minvar_figures as bonds_minvar  # noqa: E402
import buy_write_fomc_figures as buy_write_fomc  # noqa: E402
import earning_families_hrp_figures as earning_hrp  # noqa: E402
import eight_sources_figures as eight_sources  # noqa: E402
import financial_slots_figures as financial_slots  # noqa: E402
import flb_margin_free_equal_figures as flb_mix  # noqa: E402
import flb_portugal_figures as flb_portugal  # noqa: E402
import futures_three_sources_figures as three_sources  # noqa: E402
import fx_positive_rules_figures as fx_positive_rules  # noqa: E402
import half_put_write_figures as half_put_write  # noqa: E402
import idle_capital_figures as idle_capital  # noqa: E402
import iyr_lending_figures as iyr_lending  # noqa: E402
import kalshi_pool_figures as kalshi_pool  # noqa: E402
import odds_named_books_figures as named_books  # noqa: E402
import past_risk_figures as past_risk  # noqa: E402
import payrolls_two_year_figures as payrolls_2y  # noqa: E402
import relegation_pool_figures as relegation_pool  # noqa: E402

FIGURES = {
    **flb_portugal.FIGURES,
    **flb_mix.FIGURES,
    **payrolls_2y.FIGURES,
    **earning_hrp.FIGURES,
    **three_sources.FIGURES,
    **named_books.FIGURES,
    **bonds_minvar.FIGURES,
    **eight_sources.FIGURES,
    **idle_capital.FIGURES,
    **past_risk.FIGURES,
    **relegation_pool.FIGURES,
    **afl_credit.FIGURES,
    **kalshi_pool.FIGURES,
    **financial_slots.FIGURES,
    **half_put_write.FIGURES,
    **buy_write_fomc.FIGURES,
    **fx_positive_rules.FIGURES,
    **iyr_lending.FIGURES,
}
