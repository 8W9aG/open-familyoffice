## In brief

- **Claim:** Rising filed gross profitability signals liquefaction train completions and expanding contracted cash flow (Novy-Marx, 2011; Esty, 2004).
- **Rule:** Quarterly, hold `LNG` long when point-in-time `(revenue - cogs) / assets` is positive and exceeds its prior filing; else bills.
- **Result:** +8.01%/yr, Sharpe +0.354, DD −57.5%, DSR 0.865 over 2,444 days; rejected.

## Thesis

Novy-Marx (2011) links gross profitability to forward equity returns, and Esty (2004) shows that project-financed infrastructure de-risks once construction converts to operating cash flow. Holding `LNG` only when filed gross profitability is positive and rising should capture post-completion expansions.

## Result

From `2017-04-04` to `2026-12-22` (2,444 trading days), `lng-gross-profitability-cycle` earned +8.01%/yr at 28.3% volatility (Sharpe +0.354, max drawdown −57.5%, DSR 0.865). Buy-and-hold `LNG` earned +21.99%/yr at 32.5% volatility (Sharpe +0.745, max drawdown −57.5%). The strategy failed DSR (0.865 vs. 0.950), StepM, and the 50% drawdown cap.

## Caveats

- Annual `sec-xbrl` filings lag operational turns, and Henry Hub pass-through revenue plus non-cash derivative swings create false profitability declines even while contracted cash flow grows.
- Quarterly point-in-time revenue and COGS filings would reduce filing lag but would not remove pass-through accounting noise.
