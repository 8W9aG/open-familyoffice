# Five hourly prediction-market rules on two venues, under inverse-volatility weights

Draw `draw-1212111015`: an explore draw for a portfolio in prediction markets, at the hourly horizon. The draw suggested `inverse_volatility`. This thesis was written before any test of the portfolio.

## In brief

- **Claim:** Inverse-volatility weights on two Kalshi and three Polymarket hourly rules beat the best member's Sharpe ratio over cash.
- **Rule:** Hold the newest revision in each of the five hourly prediction-market families, each weighted by the inverse of its last 250 days' volatility, set again each day.
- **Result:** Sharpe +0.01 and +3.6% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 9.5%; rejected.

## The claim

Inverse-volatility weights on five hourly prediction-market rules, two on Kalshi and three on Polymarket, give a Sharpe ratio over cash above that of the best member alone.

No portfolio in the registry holds a Polymarket rule yet. All the earlier prediction-market portfolios hold Kalshi rules only.

## The members

The members are chosen by one rule: **the newest revision in each family of hourly prediction-market rules.** There are five such families:

| Family | Newest hourly member | Venue |
| --- | --- | --- |
| `kalshi-hourly-dip-buy` | `kalshi-quiet-dip-maker` | Kalshi |
| `kalshi-hourly-jump-fade` | `kalshi-jump-fade-maker` | Kalshi |
| `polymarket-btc-daily-fair-value` | `polymarket-btc-daily-fair-value-hourly-vol` | Polymarket |
| `polymarket-btc-daily-quiet-flow-fade` | `polymarket-btc-daily-quiet-flow-fade` | Polymarket |
| `polymarket-btc-daily-favourites` | `polymarket-btc-weekend-fresh-favourites` | Polymarket |

The members are not chosen by their results. Their results were known when this thesis was written, and they are given below. The rule takes a member with a Sharpe ratio of −0.39 (`kalshi-jump-fade-maker`) in place of a better earlier trial in its family.

## The mechanism

The portfolio adds no edge of its own. It can only gain from diversification. The two venues bet on different events:

- The Kalshi members bid for a side that other traders just sold, in the Fed, CPI and payrolls markets. Those markets pay on macro releases, some days or weeks away.
- The Polymarket members trade the daily Bitcoin up-or-down markets, which pay each day at noon New York time on Bitcoin's move.

A macro release and Bitcoin's move in one day are nearly unrelated. So the sleeves of the two venues should have a correlation near 0, and a sleeve's loss on one venue should seldom come on the same day as a loss on the other. Who loses, if the members have an edge: on Kalshi, sellers who push a thin market too far; on Polymarket, takers who buy one side in a rush, or who price a side without Bitcoin's hourly volatility.

Inverse-volatility weights give each sleeve about equal risk, so a sleeve with large bets doesn't take all the risk of the bankroll.

## The sources

- Maillard, Roncalli and Teïletche (2010), in `docs/literature/equal-risk-contribution.md`: equal risk in place of equal capital. With a correlation near 0 between each pair of sleeves, inverse-volatility weights are the equal-risk weights.
- DeMiguel, Garlappi and Uppal (2009), in `docs/literature/optimal-versus-naive-diversification.md`: a rule that reads estimates seldom beats 1/N out of sample. Inverse volatility reads only each sleeve's variance, the estimate with the least error.
- Bürgi, Deng and Whelan (2025), in `docs/literature/kalshi-makers-takers.md`, on Kalshi's makers and takers.
- The members' sources, as their write-ups give them.

A portfolio spec has no `source` field, so there is no check after a source's date.

The members' recorded runs, all rejected:

| Member | Span | Sharpe | A year | Bills a year | Mean gross exposure |
| --- | --- | --- | --- | --- | --- |
| `kalshi-quiet-dip-maker` | 2021–2026 | +0.18 | +4.8% | +3.7% | 2.35% |
| `kalshi-jump-fade-maker` | 2021–2026 | −0.39 | −0.1% | +3.7% | 0.96% |
| `polymarket-btc-daily-fair-value-hourly-vol` | 2025–2026 | −0.01 | −12.9% | +4.0% | 0.94% |
| `polymarket-btc-daily-quiet-flow-fade` | 2025–2026 | +1.00 | +17.3% | +4.0% | 0.06% |
| `polymarket-btc-weekend-fresh-favourites` | 2025–2026 | +0.56 | +16.0% | +4.0% | 0.19% |

## What the dependency graph says

The members trade event contracts (`KALSHI-FED`, `KALSHI-CPI`, `KALSHI-PAYROLLS` and `POLYMARKET-BTC-DAILY`). None has a ticker report in `docs/tickers/`, and the graph has no edge into them. The thesis uses no graph edge.

## The exact rule

- Strategies: the five members above, each run alone with its own parameters through the contract replay, into its bankroll's daily returns.
- Weighting: `inverse_volatility` over each sleeve's last 250 daily returns less the bill rate (`window: 250`). A sleeve whose last 250 excess returns don't vary gets 0. While any sleeve has fewer than 250 returns, the weights are equal.
- Calendar: the union of the members' dates, from July 2021 to December 2026. Before March 2025, a Polymarket sleeve is cash, with an excess return of 0.
- Rebalance: at each date. Money moved between contract sleeves is cash, so it costs nothing.
- Costs: each member pays its venue's fees on its own fills. Idle cash earns the three-month bill rate (`DTB3`).
- Benchmark: cash, as for every contract portfolio.

## The result expected, and what refutes it

Expected: rejected, for two reasons.

1. **The weights act as a clock.** An excess return that is near 0 counts as 0. A sleeve that seldom bets has many such days, so its volatility is small and its weight large. `polymarket-btc-daily-quiet-flow-fade` has a mean gross exposure of 0.06%. From soon after March 2025 it should take most of the bankroll, and the bankroll should then hold mostly cash. Before March 2025, the Polymarket sleeves have no variance and get 0, so the portfolio is the two Kalshi sleeves alone.
2. **Too little money at work.** For the reason above, the mean gross exposure should be under the harness's least of 1%, so the position check should fail.

The Sharpe ratio over cash should be near that of the two Kalshi sleeves together until 2025, near −0.1, and above it after. Over the whole run it should be below that of `polymarket-btc-daily-quiet-flow-fade` alone.

The claim is refuted if the Sharpe ratio over cash is at or below that of the best member alone. It is also not useful if the mean gross exposure is under 1%, whatever the Sharpe ratio.

## The test

`scripts/backtest_portfolios.py --betting prediction-hourly-two-venues-invvol`, on a store of the staged Kalshi and Polymarket series, FRED's `DTB3` and Coinbase's BTC-USD. The run is one trial. It records `backtests/portfolios/prediction-hourly-two-venues-invvol.json`.

## The result

**Rejected.** From 2 July 2021 to 12 December 2026 (1,990 daily periods), the portfolio made +3.6% a year against bills' +3.7% a year. Its Sharpe ratio over cash was +0.01, and its largest drawdown 9.5%. The deflated Sharpe ratio was 0.51, under the level of 0.95, and StepM didn't reject a zero alpha. The mean gross exposure was 1.20%, so the position check passed.

**The thesis didn't hold.** The best member alone on the same calendar was `polymarket-btc-daily-quiet-flow-fade`, with a Sharpe ratio over cash of +0.57 (cash before March 2025). The portfolio's +0.01 is far below it.

The run has two parts:

| Span | Portfolio Sharpe over cash | A year | Bills a year | Best member's Sharpe over cash |
| --- | --- | --- | --- | --- |
| July 2021 to March 2025 | −0.55 | +1.2% | +3.6% | −0.48 (`kalshi-jump-fade-maker`) |
| March 2025 to December 2026 | +0.61 | +9.0% | +4.0% | +1.05 (`kalshi-quiet-dip-maker`) |

(The two spans are computed from the record's daily series, at 365 periods a year, as the harness does.)

- **Before March 2025,** only the two Kalshi makers bet, and both lost to bills. Those 3.7 years take the whole run's result to about 0.
- **After March 2025,** the five sleeves together had a Sharpe ratio of +0.61, but two members alone did better: `kalshi-quiet-dip-maker` (+1.05) and `polymarket-btc-daily-quiet-flow-fade` (+1.00). The losing sleeves, `kalshi-jump-fade-maker` (−0.42) and `polymarket-btc-daily-fair-value-hourly-vol` (+0.03), had about 31% of the bankroll in that span.

**The correlations were near 0, as the mechanism said.** After March 2025, the correlation of the sleeves' daily excess returns was at most +0.20 (between the two Kalshi sleeves). Between a Kalshi sleeve and a Polymarket sleeve, it was from −0.03 to +0.05. The diversification was there. What failed is that two of the five sleeves have no edge, and inverse-volatility weights give them as much risk as the others.

**The clock that the thesis expected didn't come.** `polymarket-btc-daily-quiet-flow-fade` has the smallest exposure, but its bets are 5% of its bankroll on binary payouts, so the days on which it bets have large returns. Its volatility wasn't small, and its mean weight after March 2025 was about 25%, not most of the bankroll. Over the whole run, the mean weights were 43% `kalshi-jump-fade-maker`, 35% `kalshi-quiet-dip-maker`, 10% `polymarket-btc-daily-quiet-flow-fade`, 7% `polymarket-btc-weekend-fresh-favourites` and 5% `polymarket-btc-daily-fair-value-hourly-vol`. The exposure was 1.20%, not under 1% as expected.

There is no check after a source's date, because a portfolio spec has no `source`.

## What the portfolio had to do without

- **A long Polymarket history.** The Polymarket data starts in March 2025, so three of the five sleeves are cash for 3.7 of the 5.4 years. For that time, the portfolio is a pair of Kalshi rules.
- **Quotes.** All five members fill from trades alone, so a resting bid fills only when a later trade crosses it, and a taker pays the last trade's price, not the ask. The members' write-ups give the details.

## Datasets that would make it better

Recorded under `wanted` in the spec: Kalshi's and Polymarket's historical order books. With quotes, each member's fills would be at the prices that the venue showed.

## Literature issues

None. Each source that the thesis cites has a page in `docs/literature/`.
