# VGSH versus QQQ Nasdaq safe-harbor switch

## In brief

- **Claim:** Switching between growth equities (`QQQ`) and short-term Treasuries (`VGSH`) avoids catastrophic tech bear markets (Antonacci, 2014).
- **Rule:** Monthly dual-momentum switch between `QQQ` and `VGSH` using 126-day relative return, 200-day trend gate, and 12% target volatility.
- **Result:** 5.9% a year, Sharpe 0.41, max drawdown -23.1% over 2000-01-04 to 2026-12-24; candidate.

## Thesis

`QQQ` suffered an -82.96% dot-com crash and repeated rate-sensitive drawdowns. Pairing `QQQ` with low-volatility `VGSH` under monthly dual momentum tests whether short-term Treasuries preserve capital during prolonged growth selloffs.

## Rule

At each monthly rebalance, rank `QQQ` and `VGSH` by trailing 126-day return. Hold the stronger asset if its trailing 200-day return is positive, scaled by trailing 63-day volatility to a 12% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 2000-01-04 to 2026-12-24, net annual return is 5.90% at 11.54% volatility, lifting Sharpe from 0.282 (1/N buy-and-hold) to 0.407 (Sortino 0.560) and slashing maximum drawdown from -82.96% to -23.11%. Deflated Sharpe ratio is 0.983 and Romano-Wolf StepM passes at 10% FWER, with FF5 plus momentum alpha of +0.79% +/- 1.52% ($R^2 = 51.0\%$, market beta 0.40).

## Caveats

`VGSH` enters the sample in November 2009, so the 2000 to 2009 protection comes from `QQQ`'s 200-day trend gate into Treasury bills. Exposure-null testing fails (`p = 0.432`), keeping the strategy out of the shared pool.
