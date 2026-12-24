# WDC timed by hyperscaler customer momentum

## In brief

- **Claim:** Holding volatility-managed `WDC` when cloud hyperscalers `MSFT` and `AMZN` show positive momentum captures customer-to-supplier lead-lag.
- **Rule:** Hold `WDC` weekly at 25% target volatility when both `MSFT` and `AMZN` post positive 63-day returns, else bills.
- **Result:** Returned −3.34%/yr and Sharpe −0.237 against `WDC`'s +0.412 from 1997 to 2026 (DSR 0.100, drawdown 85.7%); rejected.

## Thesis

- **Claim:** Because cloud hyperscalers account for 88% of `WDC`'s Q1 FY2027 revenue yet co-move weakly with `WDC` daily (`0.141` for `MSFT`, `0.337` for `AMZN` post-spin), positive 63-day returns in both buyers should lead `WDC` returns.
- **Mechanism:** Patatoukas (2012) links concentrated customer bases to supplier performance, and Cohen and Frazzini (2008) document customer-momentum return predictability when investors underreact to supply-chain links.
- **Sources:** Patatoukas (2012) (`docs/literature/customer-base-concentration.md`), Cohen and Frazzini (2008) (`docs/literature/economic-links-predictable-returns.md`), and `docs/tickers/WDC.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py WDC` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `WDC`. Hold `WDC` scaled to 25% annualized volatility (63-day window) when `return(MSFT, 63) > 0` and `return(AMZN, 63) > 0`, else three-month Treasury bills.
- **Expected and refuting result:** Expected to pass DSR and harvest customer-supplier lead-lag. Refuted if mega-cap equity returns fail to lead `WDC` and deliver negative net Sharpe.

## Result

- **Outcome (`rejected`, DSR 0.100, StepM not passed):** Over 1997-08-19 to 2026-12-21 (7,381 bars, 3,420 in market, 46.3% time in market), the rule lost **−3.34%/yr** net of costs and before UK tax at 17.6% volatility (**Sharpe −0.237**, Sortino −0.33, max drawdown **−85.7%**) against `WDC`'s +8.83%/yr at 60.7% volatility (Sharpe +0.412, max drawdown −96.2%).
- **Thesis evaluation:** Decisively refuted. This marks the third consecutive hardware ticker (`AMD`, `STX`, and now `WDC`) where conditioning on `MSFT` and `AMZN` equity momentum fails outright. Hyperscaler stock prices respond to software and ad margins rather than nearline HDD supply-demand cycles.
