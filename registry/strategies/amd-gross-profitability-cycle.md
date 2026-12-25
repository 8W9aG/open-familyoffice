# AMD fabless gross-profitability cycle timing

## In brief

- **Claim:** Holding `AMD` only when point-in-time gross profitability is positive and rising captures Data Center mix expansion.
- **Rule:** Hold `AMD` quarterly when `sec-xbrl` `(revenue - cogs) / assets` is positive and exceeds its prior filing, else bills.
- **Result:** Sharpe +0.77 and +30.1% a year, against `AMD`'s +0.94 and +46.8% a year, from 2013 to 2026; candidate.

## Thesis

- **Claim:** Holding `AMD` quarterly only when point-in-time `sec-xbrl` gross profitability `(revenue - cogs) / assets` is positive and higher than its prior filing clears DSR with high compounding across 2013–2026.
- **Mechanism:** Novy-Marx (2013) shows gross profitability scaled by assets is a robust predictor of equity returns. In fabless semiconductors, expanding gross profitability reflects high-margin server CPU (EPYC) and AI accelerator (Instinct) mix gains overtaking lower-margin PC and gaming cycles.
- **Sources:** Novy-Marx (2013), *The Other Side of Value: The Gross Profitability Premium* (`docs/literature/gross-profitability-premium.md`, sample end 2009, published 2013), and `docs/tickers/AMD.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py AMD` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Quarterly rebalance on `AMD`. Hold `AMD` long when `ratio(difference(filed(revenue), filed(cogs)), filed(assets))` is positive and strictly above its 1-filing lag; otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to clear DSR with strong compounding and low turnover. Refuted if annual filing lag leaves net Sharpe below DSR threshold.

## Result

- **Outcome (`candidate`, DSR 0.998):** Over 2013-04-02 to 2026-12-22 (3,454 bars, 2,321 in market, 67.2% time in market), the rule returned **+30.12%/yr** net of costs and before UK tax at 48.5% volatility (**Sharpe +0.770**, Sortino +1.18, max drawdown **−74.4%**) against buy-and-hold `AMD`'s +46.81%/yr at 59.0% volatility (Sharpe +0.939, max drawdown −65.4%).
- **Thesis evaluation:** Cleared DSR decisively (0.998) and posted the highest annual return (+30.12%) and Sharpe (+0.770) among all ten strategies. However, because `sec-xbrl` currently stores annual rather than quarterly revenue and COGS for CIK 2488, filing lag left the strategy exposed through the 2022–2025 drawdown (−74.4%).
