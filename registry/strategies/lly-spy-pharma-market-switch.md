## In brief

- **Claim:** Monthly momentum switching between `LLY` and `SPY` captures pharma innovation rallies while avoiding multi-year patent-cliff drawdowns (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `LLY` or `SPY` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +8.55%/yr, Sharpe +0.341, DD −36.42%, DSR 0.994 over 13,547 days; candidate.

## Thesis

`LLY` compounded at 14.36% a year over 54 years with a 0.458 daily correlation to `SPY`, yet suffered a 68.24% drawdown from 2000 to 2009 after Prozac lost exclusivity. Monthly dual-momentum switching tests whether stepping into `SPY` or Treasury bills compresses single-stock patent-cliff risk without sacrificing long-run participation.

## Result

From `1973-04-03` to `2026-12-24` (13,547 trading days), `lly-spy-pharma-market-switch` returned +8.55%/yr at 13.70% volatility (Sharpe +0.341, Sortino +0.491, max drawdown −36.42%, DSR 0.994), earning a `candidate` verdict. It failed StepM and excess-over-benchmark checks. Across 31 trades (76.0% time in market), it cut maximum drawdown by 24.9 percentage points versus equal-weight `{LLY, SPY}` (−36.42% vs. −61.35%) at lower annualized return (+8.55% vs. +11.88%). Post-2013 out-of-sample Sharpe was +0.923 vs. +1.125 for equal weight.

## Caveats

- Before `SPY` listed in January 1993, the rule held `LLY` or three-month Treasury bills alone.
- `LLY` is a single survivor from the S&P 100 universe, so multi-decade backtest returns reflect survivorship in the stock selection.
