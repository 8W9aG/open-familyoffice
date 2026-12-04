# Three hourly Kalshi rules under hierarchical risk parity

## In brief

- **Claim:** Hierarchical risk parity on Kalshi's three hourly rules gives a Sharpe ratio over cash above that of the best member alone.
- **Rule:** Hold the two dip-buy rules and the jump-fade rule as sleeves of one bankroll, weighted each day by HRP over their last 250 daily excess returns.
- **Result:** Sharpe +0.28 and +4.5% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 4.6%; rejected.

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

## The result

The test: `scripts/backtest_portfolios.py --betting kalshi-hourly-three-rules-hrp --store <folder>`, one run, through the contract-portfolio harness (`betting_portfolios.evaluate_contracts`). The store held the stored Kalshi pull that the members read and FRED's three-month bill rate (DTB3). The run has 1,982 daily periods, from 2 July 2021 to 4 December 2026, and 978 bets in all. On average the weights were 52.1% to `kalshi-hourly-jump-fade`, 27.2% to `kalshi-quiet-dip-buy` and 20.6% to `kalshi-hourly-dip-buy`, close to the half and half that the thesis expected.

| (net, 2021-07-02 to 2026-12-04) | Sharpe over cash | A year | Max drawdown | Share of the portfolio's risk |
| --- | --- | --- | --- | --- |
| **The portfolio** | **+0.28** | **+4.5%** | **−4.6%** | |
| `kalshi-hourly-dip-buy` | −0.54 | +1.6% | −7.6% | 15% |
| `kalshi-hourly-jump-fade` | +0.02 | +3.7% | −6.2% | 55% |
| `kalshi-quiet-dip-buy` | −0.24 | +2.9% | −4.3% | 30% |
| Bills | | +3.7% | | |

Its verdict is **rejected** (`backtests/portfolios/kalshi-hourly-three-rules-hrp.json`):

- The look-ahead oracle was caught.
- The deflated Sharpe ratio is 0.75, below the level of 0.95, over 1 trial.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- The mean excess over cash after costs and tax is above 0, at 0.000022 a day.
- The position check fails: the mean gross exposure is 0.62%, under the least of 1%. So the returns are mostly the bill rate.

**The thesis held, but the portfolio is rejected.** Its Sharpe ratio over cash, +0.28, is above the best member's +0.02, so the refutation in the thesis did not happen. But the result is not the one that the thesis expected (a Sharpe ratio below 0), and the reason is not the one that the mechanism gave:

- The clusters were the expected ones. The two dip-buy sleeves' excess returns have a correlation of 0.91, and each has a correlation of 0.34 or 0.41 with the jump fade.
- The average weights do not explain the result. The same member series held at fixed weights each day lose to bills: at 1/N, +2.8% a year and a Sharpe ratio over cash of −0.31; at HRP's average weights, +3.1% a year and −0.21.
- The gain comes from when HRP moves the weights. HRP weights by the inverse of variance. The jump fade bets seldom: it bet on only 28 of the 250 days before 7 May 2022, and the dip-buy sleeves bet on about 160. So its variance is small and HRP gives it most of the bankroll while it is idle. When it then bets, the bet has a large weight. On 7 May 2022 its sleeve earned +2.4% over bills, and the portfolio +2.3%, so the jump fade then held about 94% of the bankroll. A windowed weighting acts as a clock here, as `commodities-hourly-minvar` and `futures-hourly-clock-hrp` found for price sleeves, but the clock is the jump fade's own rare bets.
- The gain is mostly early. From July 2021 to 2022, the portfolio's excess over bills was +1.8% a year, against the best member's +0.7%. From 2023 to December 2026 it was +0.4% a year, against the jump fade's +0.65%.

There is no `source`, so there is no `after the source` check.

## What it had to do without

- **Fills for a larger sleeve.** A contract sleeve's returns come from its own run, with orders of 2% of its own bankroll, filled only up to the size of later taker trades. The harness scales those returns by the sleeve's weight. When HRP gives the jump fade 94% of the bankroll, the portfolio holds about three times the contracts that 1/N would, but no fill was checked for that size, and money moved into a sleeve with open contracts costs nothing. Kalshi's thin Fed, CPI and payrolls markets may not have filled those orders, so the portfolio's gain over its members is an upper bound.
- **A source date.** No `source`, so there is no split after a source's date.
- **Order books.** Each member reads last trades, not quotes. See `wanted` in the spec.
- **A long hourly sample is not the limit here.** The draw's note on Yahoo's two years of hourly bars does not apply: the stored Kalshi pull starts in July 2021.

## Literature issues

None opened. López de Prado (2016) is reviewed in `docs/literature/hierarchical-risk-parity.md`, and Dujava (2026) in `docs/literature/polymarket-mean-reversion.md`.
