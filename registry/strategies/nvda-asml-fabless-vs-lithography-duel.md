# NVDA versus ASML fabless-and-lithography duel

## In brief

- **Claim:** Pairs the fabless AI platform leader (`NVDA`) with the EUV lithography monopoly (`ASML`) to capture shifts between chip demand and wafer-fab capex (Rochet and Tirole, 2003; Antonacci, 2014).
- **Rule:** Monthly dual-momentum switch between `NVDA` and `ASML` using 126-day relative return, 200-day trend gate, and 15% target volatility.
- **Result:** 12.2% a year, Sharpe 0.71, max drawdown -39.2% over 1996-01-03 to 2026-12-24; candidate.

## Thesis

`NVDA` dominates fabless AI compute platforms while `ASML` holds a sole-source monopoly on extreme-ultraviolet lithography tools needed to manufacture leading-edge nodes. Rotating monthly between the two tests whether upstream wafer-equipment leadership cushions downstream GPU inventory cycles across a 31-year semiconductor tape.

## Rule

At each monthly rebalance, rank `NVDA` and `ASML` by trailing 126-day return. Hold the stronger asset if its trailing 200-day return is positive, scaled by trailing 63-day volatility to a 15% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 1996-01-03 to 2026-12-24, net annual return is 12.22% (highest CAGR in the ten-strategy suite) at 14.79% volatility, giving a Sharpe ratio of 0.709 (Sortino 1.093) and a -39.20% maximum drawdown versus 0.777 Sharpe and -88.30% drawdown for 1/N buy-and-hold. Deflated Sharpe ratio is 1.000 and Romano-Wolf StepM passes at 10% FWER. FF5 plus momentum alpha is +7.04% +/- 2.34% ($R^2 = 24.2\%$, market beta 0.33), and post-2013 out-of-sample Sharpe is 1.273 versus 1.257 for 1/N.

## Caveats

Because `ASML` traded before `NVDA`'s 1999 IPO, the first three years rely solely on `ASML` and Treasury bills. Shared semiconductor capex exposure leaves a deeper drawdown (-39.20%) than non-equity barbells (`GLD` -25.29%, `TLT` -27.55%), and exposure-null testing fails (`p = 0.854`).
