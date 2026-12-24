# STX operating cash-flow margin leverage

## In brief

- **Claim:** Holding `STX` when point-in-time operating cash-flow margin is positive and expanding captures cash-generative HDD upcycles.
- **Rule:** Hold `STX` quarterly when `operating_cash_flow / revenue` from `sec-xbrl` is positive and exceeds its prior filing, else bills.
- **Result:** Sharpe +0.408 against `STX`'s +0.860 from 2011 to 2026, with DSR 0.944 (below 0.95) and 34.3% time in market; rejected.

## Thesis

- **Claim:** Holding `STX` quarterly only when point-in-time `operating_cash_flow / revenue` from `sec-xbrl` is positive and higher than its prior filing avoids low-quality accrual periods and captures operating-leverage cash surges.
- **Mechanism:** Novy-Marx (2011) links operating leverage to equity returns, and Sloan (1996) shows cash flows are more persistent than accruals. Because HDD manufacturing carries heavy depreciation and working-capital swings, operating cash-flow margin should track cash generation cleaner than GAAP earnings.
- **Sources:** Novy-Marx (2011), *Operating Leverage* (`docs/literature/operating-leverage-returns.md`, sample end 2009, published 2011), Sloan (1996), and `docs/tickers/STX.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py STX` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Quarterly rebalance on `STX`. Compute `ratio(filed(operating_cash_flow), filed(revenue))` from `sec-xbrl`. Hold `STX` long when positive and greater than its prior filing; otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to pass DSR and reduce drawdown relative to buy-and-hold `STX`. Refuted if noisy annual cash-flow timing sits out too much of the upcycle and fails DSR.

## Result

- **Outcome (`rejected`, DSR 0.944, StepM not passed):** Over 2011-10-04 to 2026-12-21 (3,826 bars, 1,311 in market, 34.3% time in market), the rule returned **+10.40%/yr** net of costs and before UK tax at 26.9% volatility (**Sharpe +0.408**, Sortino +0.57, max drawdown **−59.5%**) against buy-and-hold `STX`'s +36.24%/yr at 44.5% volatility (Sharpe +0.860, max drawdown −70.4%).
- **Thesis evaluation:** Refuted on DSR. Although the rule reduced volatility (26.9% vs. 44.5%) and drawdown (−59.5% vs. −70.4%), requiring year-over-year expansion in annual `operating_cash_flow / revenue` kept the strategy in bills 65.7% of the time, missing early recoveries (when working-capital builds temporarily depress OCF) and leaving DSR at 0.944, just below the 0.95 threshold.
