# VGSH versus GLD gold-and-Treasury monetary barbell

## In brief

- **Claim:** Rotating between gold (`GLD`) and short-term U.S. Treasuries (`VGSH`) balances inflation protection against sovereign liquidity with near-zero equity beta (Antonacci, 2014).
- **Rule:** Monthly dual-momentum switch between `GLD` and `VGSH` using 126-day relative return, 200-day trend gate, and 10% target volatility.
- **Result:** 7.3% a year, Sharpe 0.64, max drawdown -19.9% over 2005-10-04 to 2026-12-24; candidate.

## Thesis

Gold (`GLD`) protects against inflation and sovereign debasement while `VGSH` delivers liquid short-term sovereign yield (`0.257` daily correlation, `docs/tickers/VGSH.md`). Switching monthly between the two monetary assets tests whether a pure non-equity barbell generates independent alpha across inflation and tightening regimes.

## Rule

At each monthly rebalance, rank `GLD` and `VGSH` by trailing 126-day return. Hold the stronger asset if its trailing 200-day return is positive, scaled by trailing 63-day volatility to a 10% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 2005-10-04 to 2026-12-24, net annual return is 7.32% at 9.08% volatility, delivering a Sharpe ratio of 0.640 (Sortino 0.912) versus 0.494 for 1/N buy-and-hold and cutting maximum drawdown from -29.41% to -19.91%. It clears every statistical gate: deflated Sharpe ratio 0.998, Romano-Wolf StepM pass, and **shared-pool qualification (`null_p = 0.021`)**. FF5 plus momentum alpha is +5.46% +/- 1.92% with just 2.5% $R^2$ and 0.03 market beta, and post-2013 out-of-sample Sharpe is 0.791 versus 0.586 for 1/N.

## Caveats

`VGSH` launched in November 2009, so the 2005 to 2009 period uses `GLD` and Treasury bills only. Performance relies on multi-year gold trends during inflationary and geopolitical cycles.
