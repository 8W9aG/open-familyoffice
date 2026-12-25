# SPY in calm markets and gold in VIX stress, switched by a regime, weekly

Issue #3126: the first portfolio with the `regime` weighting. It is one of the six regime portfolios of the paper [Regime Switches That Static Mixes Beat](../../papers/regime-switching-portfolios/README.md), registered so that the weighting has one recorded backtest. The thesis below was fixed before the run.

## In brief

- **Claim:** A switch to gold in VIX stress, and to SPY otherwise, beats the static mixes of the same two sleeves.
- **Rule:** Hold `volatility-managed-spy` while the VIX z-score is at most 1, else `gold-real-yield-shock-exit`; keep each state 4 weeks.
- **Result:** Sharpe +0.49 against buy and hold's +0.59 from 1993 to 2026, and also below a static equal mix; candidate.

## The claim

A portfolio that holds `volatility-managed-spy` in calm markets and `gold-real-yield-shock-exit` in VIX stress has a higher net Sharpe ratio than the equal, inverse-volatility and matched static mixes of the same two strategies, on the same market and costs.

## The mechanism

- **Gold is a haven in the first weeks of equity stress.** When the VIX is far above its mean of the past year, equities tend to fall and gold tends to hold its value. A switch to gold then should keep the return that an equity sleeve loses.
- **The SPY sleeve earns in calm markets.** `volatility-managed-spy` holds SPY at a target volatility, so it holds most in calm months, when the equity premium is earned with the least risk.
- **The hold limits whipsaw.** The VIX z-score can cross 1 several times in a few weeks. A new state is kept for at least 4 weekly decisions, so each spell lasts about a month or more.

Who loses: an allocator who keeps a fixed mix through stress and gives up the gold sleeve's better return in those weeks.

## The exact rule

- Weighting: `regime`. The condition is `zscore(series(fred.VIXCLS), 252) > 1`, read on SPY's bars at each weekly decision.
- While the condition holds: all of the capital in `gold-real-yield-shock-exit`. Otherwise: all of it in `volatility-managed-spy`.
- Hold: 4 decisions. The portfolio acts weekly, when its finest strategy, `gold-real-yield-shock-exit`, is due.
- Venue and tax: Interactive Brokers US stocks (`ibkr-us-stocks`), UK tax regime, `DTB3` risk-free rate.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above that of the equal mix of the two sleeves. Refuted if the equal mix's Sharpe ratio is higher on the same days.

## The result

The test: `scripts/backtest_portfolios.py --only equities-gold-weekly-vix-regime`, from 1993-02-01 to 2026-12-15 (8,527 daily periods). Before November 2004 there is no gold price, so the gold sleeve holds bills.

**Verdict label: candidate.** The deflated Sharpe ratio passed (DSR 0.997 over 1 trial). StepM did not reject zero alpha, and the excess over the benchmark after costs and tax was below zero.

| Net, 1993-02-01 to 2026-12-15 | Total | A year | Volatility | Sharpe | Max drawdown |
| --- | --- | --- | --- | --- | --- |
| **`equities-gold-weekly-vix-regime`** | **+1,331%** | **+8.2%** | **13.1%** | **0.48** | **−35.6%** |
| Buy and hold of SPY and GLD | +2,849% | +10.5% | 15.3% | 0.59 | −47.8% |

The condition held at 20.8% of the decisions, and the state changed 132 times. The mean weights were 79% on `volatility-managed-spy` and 21% on `gold-real-yield-shock-exit`.

**Did the thesis hold? No.** The paper runs the same portfolio beside its static mixes on the same days. The equal mix has a Sharpe ratio of 0.65, so the switch trails it by 0.17 (95% interval −0.40 to 0.06). It also trails the matched mix, which holds 21% in gold at all times, by 0.12. Its returns are close to the matched mix's, but its volatility is 2.7 points higher, because it holds one sleeve at a time. The switch's timing is inside the range of 100 random shifts of its own switches (p = 0.32).

## What it did without

- **Paper trading.** The hourly tick can paper trade a regime portfolio (#3272). This one isn't live, because its verdict is "candidate".
- **A blend.** A weight that moves with the condition's strength, in place of a hard switch, is #3274.

## Literature issues opened

None. The paper cites the reviews in `docs/literature/` that it uses.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.48 to +0.50, the maximum drawdown from 36% to 34%, and the turnover from 2.75% to 2.55% a period. The verdict stays "candidate". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Note, 2026-12-20: each member's book drifts between its decisions

Before 2026-12-20, the portfolio rebalanced each member to its last target weights each time the portfolio acted, also between the member's own decisions (#2068). Now the member's book drifts with its tickers' prices between its decisions, as it does when the member runs alone. On the rerun at the same date, the Sharpe ratio goes from +0.50 to +0.50, the maximum drawdown from 34% to 34%, and the turnover from 2.55% to 2.54% a period. The verdict stays "candidate". The line "Result" above gives the new numbers.
