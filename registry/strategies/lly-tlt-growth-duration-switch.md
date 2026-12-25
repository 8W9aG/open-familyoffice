## In brief

- **Claim:** Monthly momentum switching between `LLY` and `TLT` pairs long-duration pharma growth with long-dated Treasury recession hedging (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `LLY` or `TLT` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +6.99%/yr, Sharpe +0.232, DD −60.20%, DSR 0.955 over 13,547 days; candidate.

## Thesis

High-multiple pharmaceutical compounders depend on long-dated patent cash flows, while long Treasuries historically rally in deflationary slowdowns. Monthly switching under a 200-day trend gate tests whether `TLT` buffers `LLY` drawdowns across shifting interest-rate and growth regimes.

## Result

From `1973-04-03` to `2026-12-24` (13,547 trading days), `lly-tlt-growth-duration-switch` returned +6.99%/yr at 13.47% volatility (Sharpe +0.232, Sortino +0.335, max drawdown −60.20%, DSR 0.955), barely clearing the `candidate` DSR threshold. It failed StepM, excess-over-benchmark, and maximum-drawdown checks. Across 43 trades (72.6% time in market), it trailed equal-weight `{LLY, TLT}` in return (+6.99% vs. +10.89%) and Sharpe (+0.232 vs. +0.350) while barely reducing drawdown (−60.20% vs. −61.35%). Post-2013 out-of-sample Sharpe was +0.855 vs. +1.042 for equal weight.

## Caveats

- Before `TLT` listed in July 2002, the rule held `LLY` or three-month Treasury bills alone.
- Rising interest rates in 2022–2023 impaired `TLT` as a defensive refuge, exposing the weakness of duration hedges in inflationary regimes.
