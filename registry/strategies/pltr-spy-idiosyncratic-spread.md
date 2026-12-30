# PLTR versus SPY market-neutral idiosyncratic momentum spread

## In brief

- **Claim:** Equal-dollar long-short relative momentum between `PLTR` and `SPY` captures Palantir's idiosyncratic divergence from the broad market at near-zero equity beta.
- **Rule:** Monthly, rank `PLTR` and `SPY` by trailing 126-day return, holding the leader long and the laggard short in equal dollar weights against a cash (three-month T-bill) benchmark.
- **Result:** 2021-05-04 to 2026-12-29: +2.10%/yr, 30.36% vol, Sharpe +0.10 (benchmark +3.63%/yr), max drawdown -62.96% (benchmark 0.00%); rejected.

## Thesis

Grounded in Ritter and Welch (2002) and Jegadeesh and Titman (1993), this strategy tests whether a zero-net-dollar long-short momentum spread between `PLTR` and `SPY` earns positive alpha after financing, short-borrow costs, and turnover.

## Backtest results

Over 1,421 periods from 2021-05-04 through 2026-12-29, `pltr-spy-idiosyncratic-spread` returned just +2.10%/yr (trailing three-month T-bills at +3.63%/yr) with 30.36% volatility, a +0.10 Sharpe ratio, and a -62.96% maximum drawdown. Mean gross exposure was 1.01 (100% time in market).

- **Multiple-testing and factor checks:** Failed DSR (0.591) and failed StepM on alpha. FF5 + momentum alpha was -5.21% ± 12.94% with a market beta of +0.191 ± 0.060 ($R^2 = 0.103$).
- **Excess-over-benchmark check:** Failed (p = 0.3690 over 68 months).

## Caveats and next steps

Equal-dollar pairing of a 69%-volatility, 1.95-beta stock (`PLTR`) against a ~17%-volatility, 1.00-beta index (`SPY`) is not beta-neutral: `PLTR` dominates the spread's variance, leaving residual market beta (+0.191) and severe whipsaw losses (-62.96% drawdown) around regime turns while paying short-borrow costs. Marked `rejected`.
