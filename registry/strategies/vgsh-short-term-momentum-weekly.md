# VGSH weekly short-term momentum

## In brief

- **Claim:** Tests whether fast weekly trend following on `VGSH` captures Fed policy pivots or loses to lag-1 daily mean reversion (`-0.078`).
- **Rule:** Weekly momentum on `VGSH`, volatility-scaled to 3%, holding `VGSH` when both 21-day and 63-day returns are positive.
- **Result:** 1.2% a year, Sharpe -0.44, max drawdown -4.3% over 2010-03-02 to 2026-12-24; rejected.

## Thesis

`VGSH` displays strong volatility clustering (0.278 lag-1 absolute autocorrelation) alongside statistically significant negative lag-1 raw autocorrelation (-0.078, SE 0.015). Testing weekly 21-day and 63-day momentum measures whether faster rebalancing helps or gets eroded by mean reversion and spread costs.

## Rule

At each weekly rebalance, hold `VGSH` scaled to a 3% annualized volatility target (63-day window) when both trailing 21-day and 63-day returns are positive, holding three-month Treasury bills otherwise.

## Results

Over 2010-03-02 to 2026-12-24, net annual return is 1.23% at 0.82% volatility, yielding a -0.444 Sharpe ratio (worse than buy-and-hold's -0.322) and a -4.33% maximum drawdown. Deflated Sharpe ratio collapses to 0.034 and Romano-Wolf StepM fails, resulting in rejection.

## Caveats

Weekly rebalancing raises turnover more than sixfold over `vgsh-yield-curve-steep-trend` (0.0376 vs 0.0059), confirming that short-horizon whipsaw destroys value on a 1.39%-volatility Treasury ETF.
