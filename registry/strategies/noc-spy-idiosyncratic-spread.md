# NOC versus SPY market-neutral idiosyncratic momentum spread

## In brief

- **Claim:** Ranking `NOC` and `SPY` monthly by 126-day return and trading long-short isolates defense alpha with near-zero market beta.
- **Rule:** Monthly, rank `NOC` and `SPY` by 126-day return and hold the leader long and the laggard short in equal dollar weights.
- **Result:** Net -1.04%/yr at 12.51% volatility (Sharpe -0.22, max drawdown -54.43%) from 1993-08-03 to 2026-12-29, failing DSR and StepM; rejected.

## Thesis

Grounded in Goldman, Rocholl, and So (2013), Jegadeesh and Titman (1993), and [NOC.md](../../docs/tickers/NOC.md) (`data_through: 2026-12-29`). With a 0.403 daily correlation between `NOC` and `SPY`, a dollar-neutral relative-momentum spread tests whether idiosyncratic defense cycles survive shorting the broad equity index.

## Result

Across 8,409 trading days (1993-08-03 to 2026-12-29), net return was -0.89%/yr at 12.51% volatility (Sharpe -0.211, Sortino -0.28, max drawdown -53.46%) against +2.56%/yr for three-month Treasury bills. It failed both DSR (0.111) and StepM, posting an FF5+Mom market beta of +0.045 ± 0.015 (`R^2 = 0.024`) and annualized alpha of -3.80% ± 2.10%. Post-2004 out-of-sample Sharpe was -0.047, confirming that shorting `SPY` destroys the positive carry earned by long-only low-beta defense sleeves.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from -0.89% to -1.04%, and the daily Sharpe ratio over bills went from -0.211 to -0.224. The figures above, other than those in the summary, are from earlier runs.
