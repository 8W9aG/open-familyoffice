# VGSH versus SMH semiconductor safe-harbor switch

## In brief

- **Claim:** Pairing cyclical semiconductors (`SMH`) with short-term U.S. Treasuries (`VGSH`) cuts chip-cycle drawdowns while preserving upside (Antonacci, 2014).
- **Rule:** Monthly dual-momentum switch between `SMH` and `VGSH` using 126-day relative return, 200-day trend gate, and 12% target volatility.
- **Result:** 7.1% a year, Sharpe 0.57, max drawdown -19.6% over 2001-04-03 to 2026-12-24; candidate.

## Thesis

Semiconductor equities (`SMH`) endure deep inventory and capex busts (-72.98% drawdown). Pairing `SMH` with 1.39%-volatility `VGSH` under monthly dual momentum tests whether short-term Treasuries improve risk-adjusted returns across multiple chip cycles.

## Rule

At each monthly rebalance, rank `SMH` and `VGSH` by trailing 126-day return. Hold the stronger asset if its trailing 200-day return is positive, scaled by trailing 63-day volatility to a 12% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 2001-04-03 to 2026-12-24, net annual return is 7.06% at 10.55% volatility, lifting Sharpe from 0.449 (1/N buy-and-hold) to 0.570 (Sortino 0.805) and slashing maximum drawdown from -72.98% to -19.58%. Deflated Sharpe ratio is 0.998, Romano-Wolf StepM passes, FF5 plus momentum alpha is +2.85% +/- 1.64% ($R^2 = 33.0\%$, market beta 0.28), and post-2013 out-of-sample Sharpe is 1.104 versus 0.984 for 1/N.

## Caveats

`VGSH` enters the sample in November 2009, so the 2001 to 2009 span uses `SMH` and Treasury bills only. Exposure-null testing fails (`p = 0.545`), keeping the strategy out of the shared pool.
