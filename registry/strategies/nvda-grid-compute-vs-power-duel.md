# NVDA versus GRID compute-and-power duel

## In brief

- **Claim:** Tests whether rotating between AI silicon (`NVDA`) and electrical-grid infrastructure (`GRID`) captures capital shifts from chips to physical power bottlenecks (Bresnahan and Trajtenberg, 1995; Antonacci, 2014).
- **Rule:** Monthly dual-momentum switch between `NVDA` and `GRID` using 126-day relative return, 200-day trend gate, and 15% target volatility.
- **Result:** 12.0% a year, Sharpe 0.73, max drawdown -32.7% over 1999-12-02 to 2026-12-24; candidate.

## Thesis

AI data-center buildouts require both upstream accelerators (`NVDA`) and physical grid transformers, switchgear, and transmission equipment (`GRID`, `docs/tickers/GRID.md`). Grounded in [General Purpose Technologies 'Engines of Growth'?](../../docs/literature/general-purpose-technologies.md) and Antonacci (2014), switching monthly between compute and power tests whether industrial grid equities provide a productive alternative leg during semiconductor drawdowns.

## Rule

At each monthly rebalance, rank `NVDA` and `GRID` by trailing 126-day return. Hold the stronger asset if its trailing 200-day return is positive, scaled by trailing 63-day volatility to a 15% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 1999-12-02 to 2026-12-24, net annual return is 11.97% at 14.81% volatility, giving a Sharpe ratio of 0.733 (Sortino 1.139) and a -32.67% maximum drawdown versus 0.703 Sharpe and -89.72% drawdown for 1/N buy-and-hold. It beats 1/N on Sharpe, achieves a 1.000 deflated Sharpe ratio, and passes Romano-Wolf StepM at 10% FWER. FF5 plus momentum alpha is +8.08% +/- 2.47% ($R^2 = 25.2\%$, market beta 0.32), and post-2013 out-of-sample Sharpe is 1.345 versus 1.219 for 1/N.

## Caveats

`GRID` launched in November 2009, so the first decade of the backtest trades only `NVDA` and Treasury bills. Exposure-null testing fails (`p = 0.692`), keeping the strategy out of the shared pool.
