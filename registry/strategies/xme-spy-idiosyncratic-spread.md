# XME versus SPY market-neutral idiosyncratic momentum spread

## In brief

- **Claim:** Equal-dollar relative momentum between `XME` and `SPY` tests whether cyclical mining divergence generates positive market-neutral alpha.
- **Rule:** Monthly rank `XME` and `SPY` by 126-day return, holding the leader long and laggard short in equal weights.
- **Result:** 2007-01-04 to 2026-12-30: +5.63%/yr, 13.99% vol, Sharpe +0.34, max drawdown -37.77%; rejected.

## Thesis

Grounded in Fama and French (1988), Jegadeesh and Titman (1993), and `docs/tickers/XME.md` (`data_through: 2026-12-30`). `XME`'s `1.39` Newey-West beta to `SPY` and sharp commodity cycles create large relative swings against the S&P 500. This falsification test checks whether simple 6-month relative momentum captures those swings net of short-borrow and financing costs.

## Evidence

Over 5,029 bars (`2007-01-04` to `2026-12-30`), the spread returned `+5.75%/yr` with `13.99%` volatility, Sharpe `+0.35`, and max drawdown `-37.56%`. Under FF5 plus momentum, it achieved near-zero market beta (`+0.006 ± 0.015`, $R^2 = 0.079$) and `+4.25% ± 2.93%` annualized alpha, passing StepM at 10% FWER. However, its deflated Sharpe ratio (`0.942`) fell just short of the `0.95` threshold, resulting in a `rejected` verdict.

## Next

Keep `xme-spy-idiosyncratic-spread` rejected as a borderline near-miss showing that dollar-neutral relative momentum removes market beta but lacks sufficient net Sharpe after costs.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from +5.75% to +5.63%, and the daily Sharpe ratio over bills went from +0.352 to +0.344. The figures above, other than those in the summary, are from earlier runs.
