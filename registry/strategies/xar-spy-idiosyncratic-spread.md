# XAR versus SPY market-neutral idiosyncratic momentum spread

## In brief

- **Claim:** A monthly long-short 126-day momentum spread between `XAR` and `SPY` isolates defense budget cycles with zero equity beta.
- **Rule:** Monthly, rank `XAR` and `SPY` by trailing 126-day return and hold the leader long and the laggard short in equal dollars.
- **Result:** Net +1.81%/yr, Sharpe +0.04, max drawdown -20.49%, DSR 0.563, StepM fail; rejected.

## Thesis

`docs/tickers/XAR.md` (`data_through: 2026-12-29`) records a 0.746 daily correlation between `XAR` and `SPY`, leaving meaningful idiosyncratic dispersion driven by defense budgets and aerospace cycles ([Fisher and Peters, 2010](../../docs/literature/defense-stock-fiscal-shocks.md)). Ranking the pair on six-month relative momentum tests whether that dispersion converts into pure zero-beta alpha.

## Result

Net annual return reached +1.92% at 7.52% volatility (+0.056 Sharpe, -20.27% max drawdown) with -0.007 market beta (`FF5 + momentum` alpha +0.47% ± 1.86%). Both DSR (0.585) and StepM fail. Stripping out the equity risk premium via a two-asset long-short pair leaves turnover and mean-reverting sector whipsaws, confirming that multi-asset risk parity beats naive market-neutral spreads.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from +1.92% to +1.81%, and the daily Sharpe ratio over bills went from +0.056 to +0.041. The figures above, other than those in the summary, are from earlier runs.
