# STX timed by hyperscaler customer diffusion

## In brief

- **Claim:** Timing volatility-managed `STX` on cloud customer (`MSFT`, `AMZN`) momentum captures downstream demand diffusion.
- **Rule:** Hold `STX` weekly at a 25% volatility target when both `MSFT` and `AMZN` have positive trailing 63-day returns, else bills.
- **Result:** Sharpe -0.082 against `STX`'s +0.622 from 2003 to 2026, with -1.27%/yr net return and DSR 0.344; rejected.

## Thesis

- **Claim:** Holding 25% volatility-targeted `STX` weekly whenever major nearline HDD cloud buyers `MSFT` and `AMZN` both post positive trailing 63-day returns captures delayed supply-chain information diffusion from cloud capex leaders to storage hardware suppliers.
- **Mechanism:** Cohen and Frazzini (2008) document predictable return lead-lags from economically linked customers to suppliers, and Hou (2007) shows information diffuses from large liquid leaders to smaller peers. `MSFT` and `AMZN` have low daily correlation with `STX` (0.137 and 0.272 in 2025–2026), suggesting potential non-redundant timing information.
- **Sources:** Cohen and Frazzini (2008), *Economic Links and Predictable Returns* (`docs/literature/customer-momentum.md`, sample end 2004, published 2008), Hou (2007) (`docs/literature/industry-information-diffusion.md`), and `docs/tickers/STX.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py STX` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `STX`. When `return(MSFT, 63) > 0` and `return(AMZN, 63) > 0`, hold `STX` scaled to a 25% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to produce positive excess return and pass DSR. Refuted if mega-cap software/retail return drivers disconnect from HDD cycles and leave net Sharpe negative.

## Result

- **Outcome (`rejected`, DSR 0.344, StepM not passed):** Over 2003-03-18 to 2026-12-21 (5,980 bars, 2,815 in market, 47.1% time in market), the rule returned **−1.27%/yr** net of costs and before UK tax at 18.0% volatility (**Sharpe −0.082**, Sortino −0.11, max drawdown **−80.1%**) against buy-and-hold `STX`'s +22.56%/yr at 47.1% volatility (Sharpe +0.622, max drawdown −88.9%).
- **Thesis evaluation:** Decisively refuted. Just as on `AMD` (`amd-hyperscaler-capex-diffusion`), mega-cap hyperscaler equity returns fail as a timing proxy for upstream hardware suppliers: `MSFT` and `AMZN` rallied during software-driven periods while HDD hardware sold off, and sold off during early hardware inflections, producing a negative net Sharpe (−0.082) and −80.1% drawdown.
