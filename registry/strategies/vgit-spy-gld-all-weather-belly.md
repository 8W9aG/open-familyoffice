# VGIT SPY and GLD all-weather belly sleeve

## In brief

- **Claim:** Combining equities (`SPY`), gold (`GLD`), and intermediate Treasuries (`VGIT`) balances growth, inflation, and deflation regimes (Asness, Moskowitz, and Pedersen, 2013).
- **Rule:** Monthly rebalance equal-weighting up to the top two of `SPY`, `GLD`, and `VGIT` by 126-day return with positive 200-day trend.
- **Result:** 8.1% a year, Sharpe 0.63, max drawdown -20.4% over 1993-12-02 to 2026-12-28; candidate.

## Thesis

Pairing equities (`SPY`), gold (`GLD`), and intermediate Treasuries (`VGIT`) spans three distinct macro drivers: corporate earnings, real-rate inflation hedging, and flight-to-safety duration (`docs/tickers/VGIT.md`). Holding the top two trending assets tests whether an all-weather belly sleeve outperforms static 1/N across 33 years.

## Rule

At each monthly rebalance, rank `SPY`, `GLD`, and `VGIT` by trailing 126-day return. Equal-weight up to the top two ETFs whose trailing 200-day return is positive, scaled by trailing 63-day volatility to a 10% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 1993-12-02 to 2026-12-28, net annual return reaches 8.12% at 9.54% volatility, producing a 0.634 Sharpe ratio (Sortino 0.881) versus 0.570 for 1/N buy-and-hold. Maximum drawdown falls by more than half from -46.50% to -20.41%. Both deflated Sharpe (1.000) and Romano-Wolf StepM (true) pass (candidate), with FF5 plus momentum alpha +1.78% +/- 1.25% ($R^2 = 38.0\%$, market beta 0.272). Post-2011 out-of-sample gross Sharpe is 0.881 versus 0.904 for 1/N.

## Caveats

Because `GLD` launched in November 2004 and `VGIT` in November 2009, the first decade trades `SPY` and bills only. Exposure-null p-value is 0.446, indicating that much of the return reflects passive exposure to trending risk assets rather than pure timing skill.
