# Three hourly Kalshi rules under hierarchical risk parity

## The claim

The registry's three Kalshi rules that decide each hour, held as sleeves of one bankroll under hierarchical risk parity (HRP), give a Sharpe ratio over cash above that of the best member alone.

## The mechanism

The three members trade the same Kalshi Fed, CPI and payrolls markets, and each holds a contract to its payout:

- `kalshi-hourly-dip-buy` buys a side that just traded at its five-day low, in a market's last 30 days.
- `kalshi-quiet-dip-buy` is the same rule, but only from 30 to 7 days before a market closes. It is a revision in the family of `kalshi-hourly-dip-buy`, so most of its bets are also bets of `kalshi-hourly-dip-buy`.
- `kalshi-hourly-jump-fade` buys the side that fell 10c or more in one hour.

So two of the three sleeves are nearly one bet, and the third is a different one. 1/N would give the dip-buy bet two thirds of the bankroll. HRP first clusters the sleeves by the correlation of their returns, then splits the bankroll between the clusters by the inverse of each cluster's variance (López de Prado, 2016). So it should give the two dip-buy sleeves about half of the bankroll together, and the jump fade about half. That is the case for which HRP was made: a correlated pair beside a third asset.

Who loses: the takers whose orders push a thin market to a low or move it 10c in an hour, if the members have an edge. This portfolio adds no edge. It only sets how much of the bankroll each member's edge gets.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: "Building Diversified Portfolios that Outperform Out-of-Sample", *The Journal of Portfolio Management* 42(4). Its tests are on simulated returns, so it states no sample end. It was published in 2016, before the Kalshi data starts. The spec has no `source`.
- Dujava (2026), the source of the two dip-buy members, as their write-ups give it.
- The three members' own runs, all rejected alone, on the stored Kalshi pull from July 2021 to December 2026:
  - `kalshi-hourly-dip-buy`: Sharpe ratio −0.54, and +1.6% a year against bills' +3.7%.
  - `kalshi-quiet-dip-buy`: Sharpe ratio −0.25, and +2.8% a year.
  - `kalshi-hourly-jump-fade`: Sharpe ratio +0.02, and +3.7% a year.

## The exact rule

- Strategies: `kalshi-hourly-dip-buy`, `kalshi-hourly-jump-fade` and `kalshi-quiet-dip-buy`, each run alone with its own parameters through the contract replay, into its bankroll's daily returns.
- Weighting: `hrp`, with `window: 250`. HRP reads each sleeve's daily returns less the bill rate on the 250 dates before each rebalance. A sleeve that bet on none of those dates has excess returns of 0, so it gets weight 0.
- Rebalance: at the first date of each period of the finest member horizon, hourly. The contract sleeves' returns are daily, so this is each date. Money moved between contract sleeves is cash, so it costs nothing.
- Costs: each member pays Kalshi's taker fee on its own fills. Idle cash earns the three-month bill rate (`DTB3`).
- Benchmark: cash, as for every contract portfolio.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash below 0, between the dip-buy members' and the jump fade's, so the portfolio is rejected. Each member's mean gross exposure is under 1% of its bankroll, so the portfolio's returns are mostly the bill rate. HRP can move the bankroll toward the jump fade, the only member with a Sharpe ratio above 0, but it gives weight by variance, not by mean return. So it can't do better than the jump fade alone unless the dip-buy losses and the jump fade's returns are negatively correlated.

Refuted if the portfolio's Sharpe ratio over cash is at or below its best member's (`kalshi-hourly-jump-fade`, +0.02) on the same dates. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0.
