# VGSH VIX-stress flight-to-safety

## In brief

- **Claim:** Short-term Treasuries earn their strongest daily returns during equity volatility spikes as investors seek safe liquidity (Krishnamurthy and Vissing-Jorgensen, 2012).
- **Rule:** Monthly 63-day trend on `VGSH`, volatility-scaled to 3%, gated on FRED `VIXCLS` above 20.
- **Result:** 1.6% a year, Sharpe -0.02, max drawdown -0.9% over 2010-03-02 to 2026-12-24; rejected.

## Thesis

In `docs/tickers/VGSH.md`, `VGSH` averages +0.059% per day in Condition 3 and +0.011% per day in Condition 4 versus +0.001% in calm markets. Holding `VGSH` only when `VIXCLS > 20` and 63-day trend is positive tests whether a pure flight-to-safety gate beats `DTB3`.

## Rule

At each monthly rebalance, hold `VGSH` scaled to a 3% annualized volatility target (63-day window) when FRED `VIXCLS` exceeds 20 and trailing 63-day return is positive, holding three-month Treasury bills otherwise.

## Results

Over 2010-03-02 to 2026-12-24, net annual return is 1.56% at 0.55% volatility, producing a -0.016 Sharpe ratio and the tightest maximum drawdown in the suite (-0.91% vs -5.87% for buy-and-hold). Deflated Sharpe ratio is 0.473 and Romano-Wolf StepM does not pass, so the strategy is rejected.

## Caveats

The strategy spends only 13.2% of days in `VGSH`, earning mostly Treasury bill yield and failing to generate statistically significant excess returns over `DTB3`.
