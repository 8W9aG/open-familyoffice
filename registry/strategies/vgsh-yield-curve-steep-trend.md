# VGSH steep yield-curve trend

## In brief

- **Claim:** Holding 1- to 3-year Treasuries only when the yield curve is positively sloped captures roll-down and term premiums (Fama and Bliss, 1987).
- **Rule:** Monthly 200-day trend on `VGSH`, volatility-scaled to 3%, gated on FRED `T10Y2Y` above zero.
- **Result:** 1.7% a year, Sharpe 0.15, max drawdown -1.0% over 2010-10-04 to 2026-12-24; rejected.

## Thesis

[The Information in Long-Maturity Forward Rates](../../docs/literature/fama-bliss-forward-rates.md) shows that forward-spot spreads predict excess returns on 2- to 5-year Treasuries through time-varying term premiums. Gating `VGSH` on both `T10Y2Y > 0` and positive 200-day trend tests whether avoiding inverted curves produces a reliable standalone edge over bills.

## Rule

At each monthly rebalance, hold `VGSH` scaled to a 3% annualized volatility target (63-day window) when FRED `T10Y2Y` is positive and trailing 200-day return is positive, holding three-month Treasury bills otherwise.

## Results

Over 2010-10-04 to 2026-12-24, net annual return is 1.73% at 0.82% volatility, lifting Sharpe from -0.391 (buy-and-hold) to 0.148 (Sortino 0.212) and cutting maximum drawdown from -5.87% to -0.97%. Romano-Wolf StepM passes and exposure-null `p` is 0.052, with FF5 plus momentum alpha of +0.25% +/- 0.18% ($R^2 = 6.8\%$). Still, deflated Sharpe ratio is 0.725 (below 0.95), resulting in rejection.

## Caveats

This is the strongest of the four standalone `VGSH` timers, confirming Fama and Bliss (1987) directionally, yet standalone excess return over `DTB3` remains too small to clear the deflated Sharpe ratio gate.
