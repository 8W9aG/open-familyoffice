# NVDA versus TLT growth-and-duration barbell

## In brief

- **Claim:** Long-duration Treasuries carry near-zero bond-equity correlation (`-0.011` with `AGG`) and cushion deflationary equity crashes (Antonacci, 2014).
- **Rule:** Monthly dual-momentum switch between `NVDA` and `TLT` using 126-day relative return, 200-day trend gate, and 12% target volatility.
- **Result:** 10.3% a year, Sharpe 0.71, max drawdown -27.5% over 1999-12-02 to 2026-12-24; candidate.

## Thesis

Pairing high-beta semiconductor growth (`SPY` beta 1.65) with long-duration U.S. Treasuries (`TLT`) tests whether flight-to-safety bond rallies offset equity selloffs while the 200-day trend gate avoids holding duration during inflationary rate hikes such as 2022.

## Rule

At each monthly rebalance, rank `NVDA` and `TLT` by trailing 126-day return. Hold the stronger asset if its trailing 200-day return is positive, scaled by trailing 63-day volatility to a 12% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 1999-12-02 to 2026-12-24, net annual return is 10.25% at 12.60% volatility, giving a Sharpe ratio of 0.710 (Sortino 1.095) and a -27.55% maximum drawdown versus 0.737 Sharpe and -82.67% drawdown for 1/N buy-and-hold. Deflated Sharpe ratio is 1.000, Romano-Wolf StepM passes at 10% FWER, FF5 plus momentum alpha is +7.57% +/- 2.23% ($R^2 = 15.6\%$, market beta 0.17), and post-2013 out-of-sample Sharpe is 1.410 versus 1.260 for 1/N.

## Caveats

`TLT` launched in July 2002, so the 1999 to 2002 period relies on `NVDA` and Treasury bills alone. Compared with `nvda-gld-silicon-gold-barbell`, `TLT` delivers slightly lower Sharpe (0.710 vs 0.758) and slightly deeper drawdown (-27.55% vs -25.29%) because bond drawdowns in 2022 to 2023 limited its defensive utility.
