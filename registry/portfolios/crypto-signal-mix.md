# Three crypto signals in equal shares

Draw `draw-1202083231`: an explore draw for a portfolio in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** Three crypto timing signals are imperfectly correlated, so an equal-share mix earns a higher net Sharpe ratio than the best of them, `bitcoin-momentum-180d`.
- **Rule:** Hold `bitcoin-momentum-180d`, `crypto-m2-liquidity` and `crypto-trend-ma` at a third of the capital each, with trades netted before costs.
- **Result:** Sharpe +0.59 against buy and hold's +1.00 from 2015 to 2026, with a drawdown of 89% against 90%; candidate.

## The claim

Three crypto strategies that time the same coins with different signals, a 180-day trend, money-supply liquidity and a 20-day moving average, are imperfectly correlated. So a portfolio of the three in equal shares earns a higher net Sharpe ratio than the best of them alone, `bitcoin-momentum-180d` at 1.02.

## The mechanism

Each signal is out of the market at different times. The 180-day trend exits only in long bear markets. The liquidity rule exits when money supply growth slows, which can come before or after a price fall. The 20-day average exits on any month-long dip. When one is wrong, another is often right, so the combined book's swings partly cancel, while each keeps its own positive return. The draw's other suggestions were left out: `commodity-etf-intraday-momentum` is rejected, and `gold-vix-safe-haven` isn't a crypto strategy.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: equal weights are hard to beat out of sample, because weights estimated from data carry error. Kritzman, Page and Turkington's reply (`docs/literature/fallacy-of-1-over-n.md`) argues for optimised weights with long windows. (This line first cited the reply as DeMiguel's review. It was corrected before the test.)
- The three members' own runs: `bitcoin-momentum-180d` (net Sharpe 1.02), `crypto-m2-liquidity` (0.86) and `crypto-trend-ma` (0.60), all candidates.

## The exact rule

- Strategies: `bitcoin-momentum-180d`, `crypto-m2-liquidity` and `crypto-trend-ma`, one from each of three families, so no two are revisions of each other.
- Weighting: `equal`, a third each, with trades netted across the three before costs (`portfolios.combined`).

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 1.02, and a drawdown smaller than the members' (−69.6% to −87.9%).

Refuted if the portfolio's net Sharpe ratio is at or below its best member's 1.02, or the deflated Sharpe ratio is below the harness's level. All three hold BTC for much of the time, and two hold ETH too, so their correlation may be high and the gain small.

## The result

The test: `scripts/backtest_portfolios.py`, with the three strategies' daily records from 2014-09-18 to 2026-12-02 (4,458 periods), trades netted across them before costs, idle cash at the three-month bill rate and UK tax. The script needed two fixes to run it (#1278, #1286): it read only the first portfolio's strategies, and its summary assumed every portfolio trades on the same calendar.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.999 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha, and the mean excess over its benchmark after costs and tax is −0.000502 a period.

| Metric | Portfolio, net | `bitcoin-momentum-180d`, net | Buy and hold of the coins |
| --- | --- | --- | --- |
| A year | +40.2% | +49.0% | +49.1% |
| Volatility | 50.6% | 52.8% | 65.8% |
| Sharpe ratio | +0.92 | +1.02 | +0.94 |
| Max drawdown | −73.4% | −69.6% | −83.4% |
| Turnover a period | 6.07% | 0.67% | |
| Costs' share of the Sharpe ratio | 93% | 57% | |

Mean gross exposure was 69.8%.

**The thesis did not hold.** It named a net Sharpe ratio at or below its best member's 1.02 as a refutation, and the portfolio's is 0.92. Its drawdown, −73.4%, was deeper than its best member's too. The volatility barely fell, from 52.8% to 50.6%, so the three signals were more alike than the claim needed. A likely reason, not measured here, is that all three hold BTC through most bull markets and are out of it through most bear markets.

**The costs took the rest.** Turnover was nine times `bitcoin-momentum-180d`'s, and costs took 93% of the Sharpe ratio before costs. Keeping three sleeves at equal shares means trading between them as they drift, as `bitcoin-momentum-180d` found for two coins. And `crypto-trend-ma` trades daily. Crypto spreads are range-estimated (#1175), so the costs are likely overstated, but the small fall in volatility means the mix gained little before costs either.

## What it did without

- **Its family's trials.** Portfolios aren't in #1217's families, so the DSR counts 1 trial.
- **Quoted spreads for crypto.** BTC-USD and ETH-USD are on the range estimate (#1175).
- **Less correlated members.** No crypto strategy here is short, or holds another asset.

## Literature issues opened

None. Its sources are reviewed already. PRs #1278 and #1286, not literature: the portfolio script's fixes.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.54 to +0.58, the maximum drawdown from 91% to 90%, and the turnover from 6.73% to 6.48% a period. The verdict stays "candidate". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Note, 2026-12-20: each member's book drifts between its decisions

Before 2026-12-20, the portfolio rebalanced each member to its last target weights each time the portfolio acted, also between the member's own decisions (#2068). Now the member's book drifts with its tickers' prices between its decisions, as it does when the member runs alone. On the rerun at the same date, the Sharpe ratio goes from +0.58 to +0.62, the maximum drawdown from 90% to 89%, and the turnover from 6.48% to 6.33% a period. The verdict stays "candidate". The line "Result" above gives the new numbers.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from +0.56 to +0.59, and the largest drawdown goes from 90.6% to 88.8%. The verdict stays *candidate*. The text above keeps the figures of the earlier run.
