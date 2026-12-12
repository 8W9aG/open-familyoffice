# Five hourly prediction-market rules on two venues, under inverse-volatility weights

Draw `draw-1212111015`: an explore draw for a portfolio in prediction markets, at the hourly horizon. The draw suggested `inverse_volatility`. This thesis was written before any test of the portfolio.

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
