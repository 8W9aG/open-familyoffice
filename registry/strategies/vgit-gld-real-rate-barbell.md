# VGIT versus GLD real-rate barbell

## In brief

- **Claim:** Switching between gold (`GLD`) and intermediate Treasuries (`VGIT`) captures falling real rates while hedging inflationary bond shocks (Erb and Harvey, 2013).
- **Rule:** Monthly dual-momentum switch holding the stronger of `GLD` or `VGIT` by 126-day return if 200-day return is positive.
- **Result:** 7.3% a year, Sharpe 0.64, max drawdown -21.3% over 2005-10-04 to 2026-12-28; candidate.

## Thesis

Both gold (`GLD`) and intermediate Treasuries (`VGIT`) react to real interest rates (0.283 daily correlation), yet gold thrives during inflationary fiscal shocks that punish nominal Treasury duration (`docs/literature/bond-supply-excess-bond-returns.md`). Switching between them tests whether a real-rate barbell generates uncorrelated alpha.

## Rule

At each monthly rebalance, rank `GLD` and `VGIT` by trailing 126-day return. Hold the stronger ETF if its trailing 200-day return is positive, scaled by trailing 63-day volatility to a 10% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 2005-10-04 to 2026-12-28, net annual return reaches 7.29% at 9.13% volatility, delivering a 0.635 Sharpe ratio (Sortino 0.902) versus 0.499 for 1/N buy-and-hold. Maximum drawdown improves from -29.41% to -21.35%. Every statistical gate passes: deflated Sharpe 0.998, Romano-Wolf StepM true, exposure-null p-value 0.022, and FF5 plus momentum alpha +5.48% +/- 1.93% at 0.011 market beta ($R^2 = 2.4\%$). Post-2012 out-of-sample gross Sharpe is 0.709 versus 0.394 for 1/N.

## Caveats

Because `VGIT` launched in November 2009, the 2005 to 2009 span trades `GLD` and Treasury bills only. Performance leans heavily on gold's multi-year secular bull runs in 2005 to 2011 and 2023 to 2026.
