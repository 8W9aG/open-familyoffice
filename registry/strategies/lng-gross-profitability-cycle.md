## In brief

- **Claim:** Rising filed gross profitability signals liquefaction train completions and expanding contracted cash flow (Novy-Marx, 2011; Esty, 2004).
- **Rule:** Quarterly, hold `LNG` long when point-in-time `(revenue - cogs) / assets` is positive and exceeds its prior filing; else bills.
- **Result:** +1.85%/yr, Sharpe +0.083, DD −57.5%, DSR 0.603 over 2,444 days; rejected.

## Thesis

Novy-Marx (2011) links gross profitability to forward equity returns, and Esty (2004) shows that project-financed infrastructure de-risks once construction converts to operating cash flow. Holding `LNG` only when filed gross profitability is positive and rising should capture post-completion expansions.

## Result

**Note, 2027-01-01 (#5136): rerun without the values that a company stopped filing, still rejected.** The rule input `filed` gives no value once a field is more than 456 days older than the company's newest balance sheet. Cheniere's cost of sales ended 2,830 days before its newest balance sheet. So from October 2020 the rule held LNG on an old number. Now it holds bills there. At the same date, the Sharpe ratio is +0.083, against +0.354 before. The return a year is +1.8%, against +8.0%, and the largest fall is 57.5%, against 57.5%. The DSR is 0.603, against 0.865. The numbers below are from the earlier runs.

From `2017-04-04` to `2026-12-22` (2,444 trading days), `lng-gross-profitability-cycle` earned +8.01%/yr at 28.3% volatility (Sharpe +0.354, max drawdown −57.5%, DSR 0.865). Buy-and-hold `LNG` earned +21.99%/yr at 32.5% volatility (Sharpe +0.745, max drawdown −57.5%). The strategy failed DSR (0.865 vs. 0.950), StepM, and the 50% drawdown cap.

## Caveats

- Annual `sec-xbrl` filings lag operational turns, and Henry Hub pass-through revenue plus non-cash derivative swings create false profitability declines even while contracted cash flow grows.
- Quarterly point-in-time revenue and COGS filings would reduce filing lag but would not remove pass-through accounting noise.
