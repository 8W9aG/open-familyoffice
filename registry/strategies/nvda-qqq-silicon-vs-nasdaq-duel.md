# NVDA versus QQQ silicon-and-Nasdaq duel

## In brief

- **Claim:** Tests upstream AI silicon against downstream Nasdaq-100 software and platform adopters across general purpose technology co-invention cycles (Bresnahan and Trajtenberg, 1995; Antonacci, 2014).
- **Rule:** Monthly dual-momentum switch between `NVDA` and `QQQ` using 126-day relative return, 200-day trend gate, and 15% target volatility.
- **Result:** 10.8% a year, Sharpe 0.64, max drawdown -29.3% over 1999-12-02 to 2026-12-24; candidate.

## Thesis

In [General Purpose Technologies 'Engines of Growth'?](../../docs/literature/general-purpose-technologies.md), upstream technology suppliers and downstream application sectors alternate leadership as co-invention waves unfold. Rotating monthly between `NVDA` and `QQQ` tests whether shifting into the broader Nasdaq-100 basket during silicon digestion phases improves risk-adjusted returns.

## Rule

At each monthly rebalance, rank `NVDA` and `QQQ` by trailing 126-day return. Hold the stronger asset if its trailing 200-day return is positive, scaled by trailing 63-day volatility to a 15% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 1999-12-02 to 2026-12-24, net annual return is 10.84% at 15.58% volatility, giving a Sharpe ratio of 0.640 (Sortino 0.971) and a -29.32% maximum drawdown versus 0.723 Sharpe and -87.23% drawdown for 1/N buy-and-hold. Deflated Sharpe ratio is 1.000, but Romano-Wolf StepM does not pass. FF5 plus momentum alpha is +6.36% +/- 2.43% ($R^2 = 33.5\%$, market beta 0.41), and post-2013 out-of-sample Sharpe is 1.135 versus 1.279 for 1/N.

## Caveats

`QQQ` cuts maximum drawdown to -29.32%, but high equity-market beta (0.41) and higher turnover (0.0106) produce the lowest Sharpe among the six two-asset pairs (0.640). Exposure-null testing fails sharply (`p = 0.969`).
