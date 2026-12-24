## In brief

- **Claim:** Joint crude oil and S&P 500 strength proxies a global demand expansion that lifts `XOM` (Kilian and Park, 2009).
- **Rule:** Weekly, hold `XOM` at 20% target vol when trailing 63-day `DCOILWTICO` and `SPY` returns are both positive; else bills.
- **Result:** +2.03%/yr, Sharpe +0.009, DD −62.4%, DSR 0.520 over 8,469 days; rejected.

## Thesis

Kilian and Park (2009) separate oil price shocks into supply shocks, global aggregate demand shocks, and precautionary oil-specific demand shocks. Requiring positive 63-day returns in both WTI crude (`DCOILWTICO`) and `SPY` provides a causal proxy for demand-driven oil rallies rather than stagflationary supply shocks.

## Result

From `1993-05-04` to `2026-12-23` (8,469 trading days), `xom-oil-demand-shock-regime` returned +2.03%/yr at 11.1% volatility (Sharpe +0.009, max drawdown −62.4%, DSR 0.520), trailing buy-and-hold `XOM` (+9.92%/yr, Sharpe +0.427, max drawdown −63.6%). Out of sample after 2006, Sharpe fell to +0.044 against +0.408 for buy-and-hold. It stayed invested 40.9% of days across 124 trades and failed DSR, StepM, excess return, and drawdown checks.

## Caveats

- Requiring `SPY` to be positive locks the rule out during inflation-driven energy booms when equities fall, notably 2022 when `XOM` gained +87.4%.
- The rule suffered nearly the same drawdown as buy-and-hold (−62.4% vs −63.6%) while forfeiting almost 8 percentage points of annual return.
