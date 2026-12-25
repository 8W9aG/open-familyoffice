# AMD VIX regime and trend volatility targeting

## In brief

- **Claim:** Combining a 126-day trend, `VIXCLS < 30`, and 25% volatility targeting improves risk-adjusted compounding on `AMD`.
- **Rule:** Hold `AMD` weekly at a 25% volatility target when 126-day return is positive and `VIXCLS < 30`, else bills.
- **Result:** Sharpe +0.38 against `AMD`'s +0.47 from 1990 to 2026, with a drawdown of 59.7% against 96.6%; candidate.

## Thesis

- **Claim:** Combining a 126-day price trend filter, a `VIXCLS < 30` macro-volatility gate, and 25% annualized volatility targeting on `AMD` clears DSR and cuts maximum drawdown dramatically relative to buy-and-hold `AMD` across 1990–2026.
- **Mechanism:** `AMD` exhibits beta 1.59 to `SPY`, 59.61% realized volatility, strong volatility clustering (lag-1 absolute autocorrelation 0.147), negative mean return in high-VIX Condition 4 (−0.029%/day), and a −96.59% historical crash. Moreira and Muir (2017) show that scaling down when volatility spikes protects compounding.
- **Sources:** Moreira and Muir (2017), *Volatility-Managed Portfolios* (`docs/literature/volatility-managed-portfolios.md`, sample end 2015, published 2017), and `docs/tickers/AMD.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py AMD` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `AMD`. When `return(price, 126) > 0` and `series(fred.VIXCLS) < 30`, hold `AMD` scaled to a 25% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to cut maximum drawdown well below buy-and-hold and clear DSR. Refuted if weekly turnover, AMD's 27.63 bp spread proxy, and UK tax drag fail DSR.

## Result

- **Outcome (`candidate`, DSR 0.991):** Over 1990-01-09 to 2026-12-22 (9,307 bars, 4,915 in market, 52.8% time in market), the rule returned **+8.96%/yr** net of costs and before UK tax at 19.4% volatility (**Sharpe +0.389**, Sortino +0.58, max drawdown **−59.2%**) against buy-and-hold `AMD`'s +13.94%/yr at 61.6% volatility (Sharpe +0.473, max drawdown −96.6%).
- **Thesis evaluation:** Passed DSR (0.991) and cut volatility by more than two-thirds (19.4% vs. 61.6%) and drawdown by 37.4 percentage points (−59.2% vs. −96.6%), though AMD's 27.63 bp spread proxy and VIX-cutoff re-entry lag left net Sharpe below raw buy-and-hold and below sector-conditioned rules (`amd-smh-industry-momentum`).
