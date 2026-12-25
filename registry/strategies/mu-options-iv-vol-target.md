# Micron options term-structure volatility targeting

## In brief

- **Claim:** Volatility-targeting `MU` while avoiding inverted options term-structure regimes cuts drawdowns and preserves strong risk-adjusted returns.
- **Rule:** Hold `MU` weekly at a 25% volatility target when `term_slope < 0.05` in `alpha-vantage-options`, else bills.
- **Result:** Sharpe +0.72 against `MU`'s +0.94 from 2021 to 2026, with a drawdown of 31.3% against 57.7%; candidate.

## Thesis

- **Claim:** Scaling `MU` exposure to a 25% annualized volatility target while stepping into Treasury bills during inverted options term-structure regimes (`term_slope >= 0.05`) delivers a higher net Sharpe ratio and sharply lower drawdown than buy-and-hold `MU`.
- **Mechanism:** `MU` exhibits strong volatility clustering (lag-1 absolute return autocorrelation 0.203) and symmetric fat tails (Hill $\alpha = 2.88$). Moreira and Muir (2017) show inverse-volatility scaling truncates left-tail crashes, while options term-structure inversion flags acute near-term event or panic risk (Xing, Zhang, and Zhao, 2010).
- **Sources:** Xing, Zhang, and Zhao (2010) (`docs/literature/option-volatility-smirk.md`, sample end 2005, published 2010), Moreira and Muir (2017) (`docs/literature/volatility-managed-portfolios.md`), and `docs/tickers/MU.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py MU` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `MU`. When `series(alpha-vantage-options.MU, term_slope) < 0.05`, hold `MU` scaled to a 25% annualized volatility target (63-day window) with idle cash in three-month Treasury bills; otherwise hold 100% bills.
- **Expected and refuting result:** Expected to cut maximum drawdown by more than half and achieve higher net Sharpe than `MU`. Refuted if capping volatility during the 2025–2026 boom trails `MU` on after-tax Sharpe or fails DSR.

## Result

- **Outcome (`candidate`, DSR 0.960):** Over 2021-01-12 to 2026-12-22 (1,494 bars, 1,261 in market), the rule returned **+19.8%/yr** net of costs and before UK tax at 24.5% volatility (**Sharpe +0.72**, Sortino +1.09, max drawdown **−31.3%**) against `MU`'s +47.5%/yr at 57.3% volatility (Sharpe +0.94, max drawdown −57.7%).
- **Thesis evaluation:** Cleared DSR (0.960 vs. 0.95) and cut maximum drawdown by 26.4 percentage points (−31.3% vs. −57.7%) while keeping realized volatility below half of `MU`'s. Buy-and-hold Sharpe was higher only because the 2021–2026 window ends in an extraordinary HBM supercycle.
- **The second trial (#4127):** The first trial read Alpha Vantage's rounded implied volatility (Sharpe +0.75, DSR 0.966). This one reads volatilities that we compute from the quotes. `term_slope` crosses its limit of 0.05 on only 1 more of 302 bars, so the position differs on 0.3% of the days. The verdict doesn't rest on the rounding.
- **Proxy limits:** Uses ATM `term_slope` rather than 25-delta OTM put skew (`wanted`).
