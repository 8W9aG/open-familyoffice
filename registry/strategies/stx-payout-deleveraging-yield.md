# STX free-cash-flow and balance-sheet deleveraging

## In brief

- **Claim:** Holding `STX` when free cash flow is positive and long-term debt is not rising avoids debt-funded payout traps.
- **Rule:** Hold `STX` quarterly when `operating_cash_flow > capex` and `long_term_debt` is at or below its prior filing, else bills.
- **Result:** Sharpe +0.515 against `STX`'s +0.860 from 2011 to 2026, with +14.55%/yr net return and DSR 0.978; candidate.

## Thesis

- **Claim:** Holding `STX` quarterly only when point-in-time `operating_cash_flow > capex` and `long_term_debt <= lag(long_term_debt, 1)` from `sec-xbrl` captures organic cash-return cycles while stepping aside when Seagate levers up its balance sheet during downturns.
- **Mechanism:** Boudoukh, Michaely, Richardson, and Roberts (2007) show that total and net payout yield carry strong asset-pricing power. For a cyclical hardware firm with high dividends and buybacks like `STX`, combining positive free cash flow with balance-sheet deleveraging separates sustainable shareholder returns from debt-financed payouts.
- **Sources:** Boudoukh, Michaely, Richardson, and Roberts (2007), *On the Importance of Measuring Payout Yield* (`docs/literature/payout-yield-asset-pricing.md`, sample end 2003, published 2007), and `docs/tickers/STX.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py STX` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Quarterly rebalance on `STX`. Hold `STX` long when `filed(operating_cash_flow) > filed(capex)` and `filed(long_term_debt) <= lag(filed(long_term_debt), 1)`; otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to pass DSR and filter out leveraged distress regimes. Refuted if debt-timing lags fail to reduce drawdown or fail DSR.

## Result

- **Outcome (`candidate`, DSR 0.981, StepM not passed):** Over 2011-10-04 to 2026-12-21 (3,826 bars, 2,578 in market, 67.4% time in market), the rule returned **+15.82%/yr** net of costs and before UK tax at 37.3% volatility (**Sharpe +0.531**, Sortino +0.77, max drawdown **−70.4%**) against buy-and-hold `STX`'s +36.24%/yr at 44.5% volatility (Sharpe +0.860, max drawdown −70.4%).
- **Thesis evaluation:** Partially held. The rule passed DSR (0.981) with solid +15.82%/yr net compounding and lower volatility (37.3% vs. 44.5%), but it did not reduce maximum drawdown (−70.4% matched buy-and-hold) because Seagate's sharpest equity drawdowns began before long-term debt rose on quarterly balance sheets.

**Note, 2027-01-01 (#5132): rerun with Seagate's debt under its other tags, still a candidate.** `long_term_debt` had gaps, such as from June 2013 to October 2014, when Seagate filed its debt under a tag that also covers leases. The rule now sees each rise in debt. The return goes from +15.7% to +14.6% a year, the Sharpe ratio from +0.53 to +0.51, and the maximum drawdown from −70.4% to −66.8%. The DSR is 0.978.
