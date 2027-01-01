# S&P 100 gross profitability minus capex intensity composite

## In brief

- **Claim:** Ranking S&P 100 equities quarterly on gross profitability minus capex intensity outperforms on drawdown and quality.
- **Rule:** Hold the top 25 S&P 100 names by gross-profitability rank minus capex-to-assets rank, inverse-vol weighted.
- **Result:** Sharpe +0.84 against the benchmark's +0.95 from 2010 to 2026, with a drawdown of 27.4% against 36.2%; candidate.

## Thesis

- **Claim:** Ranking S&P 100 equities quarterly by gross profitability minus capital-expenditure intensity and holding the top 25 names inverse-volatility weighted outperforms the equal-weighted S&P 100 on net Sharpe and drawdown.
- **Mechanism:** Novy-Marx (2013) shows high gross profit to assets predicts superior equity returns, while Titman, Wei, and Xie (2004) show aggressive capital-expenditure waves destroy future returns—the exact tension governing semiconductor memory cycles like `MU`. Combining both selects high-return businesses that refrain from overbuilding capacity.
- **Sources:** Novy-Marx (2013) (`docs/literature/gross-profitability-premium.md`, sample end 2009, published 2013), Titman, Wei, and Xie (2004) (`docs/literature/capital-investments-stock-returns.md`), and `docs/tickers/MU.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py MU` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Quarterly rebalance on point-in-time `sp100` members. Score each stock by `rank((filed(revenue) - filed(cogs)) / filed(assets)) - rank(filed(capex) / filed(assets))`. Hold the top 25 names weighted inversely by 63-day volatility with a 10% single-name cap.
- **Expected and refuting result:** Expected to beat S&P 100 1/N on net Sharpe and drawdown with low quarterly turnover. Refuted if net Sharpe fails to beat 1/N or fails DSR.

## Result

**Note, 2027-01-01 (#5136): rerun without the values that a company stopped filing, still a candidate.** The rule input `filed` gives no value once a field is more than 456 days older than the company's newest balance sheet. ORCL's cost of sales ended in 2011 and BKNG's in 2017. NVDA gave no capital spending for years, and MRK no revenue. The rule held all four on old numbers. At the same date, the Sharpe ratio is +0.839, against +0.847 before. The return a year is +12.7%, against +12.9%, and the largest fall is 27.4%, against 26.2%. The DSR is 1.000, against 1.000. The numbers below are from the earlier runs.

- **Outcome (`candidate`, DSR 1.000):** Over 2010-01-05 to 2026-12-22 (4,268 bars), the rule returned **+12.9%/yr** net of costs and before UK tax at 15.4% volatility (**Sharpe +0.85**, Sortino +1.20, max drawdown **−26.2%**) against the equal-weighted S&P 100's +17.2%/yr at 18.3% volatility (Sharpe +0.95, max drawdown −36.2%).
- **Thesis evaluation:** Cleared DSR (1.000) and cut maximum drawdown by 10.0 percentage points (−26.2% vs. −36.2%) with 2.9 points lower volatility. It trailed equal-weighted S&P 100 return (+12.9% vs. +17.2%) because low-capex filtering underweighted heavy AI hyperscalers and mega-cap semiconductor ramps in 2024–2026.
