# Follow the news and fade the noise in prediction markets, by the hour, under inverse-volatility weights

Draw `draw-1230205807`: an explore draw for a portfolio in prediction markets, at the hourly horizon. The draw suggested `inverse_volatility`. This thesis was written before any test of the portfolio.

## The claim

A price move in a prediction market means one thing when public news came with it, and the opposite when none did. A portfolio that follows moves after news and fades moves without news has a Sharpe ratio over cash above that of its best member alone.

## The mechanism

The three members split the hours by one question: did public news just come out?

| Member | Its test for news | Its bet |
| --- | --- | --- |
| `kalshi-release-morning-follow` | up to 6 hours after a CPI, payrolls, PPI or retail sales release | with the move, in Fed and GDP markets |
| `kalshi-quiet-dip-maker` | the market closes more than 7 days later, so its own release is not near | against the fall, in Fed, CPI and payrolls markets |
| `polymarket-btc-daily-quiet-flow-fade` | Bitcoin's own price barely moved in 3 hours | against one-sided takers, in the daily Bitcoin markets |

- **After news,** traders who can each stake only a limited amount move the price too little. The loser is the holder who sells to the first hours' buyers at a price that doesn't yet hold all the news.
- **Without news,** a move comes from takers who want to trade now. The loser is the taker who pays for that haste.

The portfolio adds no edge of its own. It can only gain because the members' bets are nearly unrelated. The two Kalshi members can hold the same Fed market, but they enter it at different times and for opposite reasons. The Polymarket member's bets pay on Bitcoin's move in one day, which has little to do with a macro release.

Inverse-volatility weights give each sleeve about equal risk. Otherwise the Polymarket sleeve, with the highest volatility, would take most of it.

It may fail for these reasons, known before the test:

- The quiet dip maker's test for news is weak. Seven days before its own release, a Fed market still moves on other releases. So it may buy the falls that the first member sells.
- Two of the three members have a small edge or a short sample.

## How the members were chosen

The rule: one hourly member for each side of the question on each venue, whose own rule contains a test for news. The members' results were known, so this choice carries hindsight. These hourly rules also have such a test, and are left out:

- `kalshi-fed-post-decision-follow` follows the Fed's own statement. It lost to bills (a Sharpe ratio of −0.78), with a mean gross exposure of 0.02%. An inverse-volatility weight would give this almost-cash sleeve most of the bankroll.
- `polymarket-btc-daily-news-surge-favourites` is a favourites rule that uses news as a filter. It doesn't follow a move.
- `polymarket-btc-daily-quiet-jump-fade` and `polymarket-btc-monthly-quiet-flow-fade` fade quiet moves on Polymarket too. They had weaker records than the member taken, so this is a choice by results.
- `kalshi-quiet-dip-against-yield` is a later revision of the dip family, with a worse record than the member taken. This is a choice by results too.

The members' recorded runs, all rejected:

| Member | Span | Sharpe | A year | Bills a year | Volatility | Mean gross exposure |
| --- | --- | --- | --- | --- | --- | --- |
| `kalshi-release-morning-follow` | 2021–2026 | +0.91 | +6.7% | +3.7% | 3.8% | 1.55% |
| `kalshi-quiet-dip-maker` | 2021–2026 | +0.20 | +4.9% | +3.7% | 7.5% | 2.35% |
| `polymarket-btc-daily-quiet-flow-fade` | 2025–2026 | +1.02 | +17.4% | +4.0% | 12.8% | 0.09% |

The last two were also members of `prediction-hourly-two-venues-invvol`, which was rejected with a Sharpe ratio of +0.01. That portfolio held no rule that follows news.

## The sources

- Ottaviani and Sørensen (2015), on binary markets that underreact to news when each trader can invest only a bounded amount (issue #1682), as `kalshi-release-morning-follow` cites it.
- Bürgi, Deng and Whelan (2025), in `docs/literature/kalshi-makers-takers.md`: takers lose much more than makers.
- Maillard, Roncalli and Teïletche (2010), in `docs/literature/equal-risk-contribution.md`: with correlations near 0, inverse-volatility weights are the equal-risk weights.
- DeMiguel, Garlappi and Uppal (2009), in `docs/literature/optimal-versus-naive-diversification.md`: a rule that reads estimates seldom beats 1/N out of sample. Inverse volatility reads only the variances.

A portfolio spec has no `source` field, so there is no check after a source's date. This unattended run searched no web.

## What the dependency graph says

The members trade event contracts. The thesis uses no graph edge.

## The exact rule

- Strategies: the three members above, each run alone with its own parameters through the contract replay, into its bankroll's daily returns.
- Weighting: `inverse_volatility` over each sleeve's last 250 daily returns less the bill rate (`window: 250`), as in the earlier hourly portfolios. No other window is tried.
- Calendar: the union of the members' dates, from July 2021 to December 2026. Before March 2025, the Polymarket sleeve is cash.
- Rebalance: at each date. Money moved between contract sleeves is cash, so it costs nothing.
- Costs: each member pays its venue's fees on its own fills. Idle cash earns the three-month bill rate (`DTB3`).
- Benchmark: cash, as for every contract portfolio.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash from +0.7 to +1.0, a mean gross exposure from 1% to 2%, and a drawdown below 8%. With correlations of 0 and equal risk, two sleeves at +0.91 and +0.20 make about +0.79 together, which is below the best one alone. So the claim needs the Polymarket sleeve's 21 months, or a negative correlation between the two Kalshi sleeves.

The claim is refuted if the portfolio's Sharpe ratio over cash is at or below that of its best member alone on the same calendar. The mechanism is refuted if the correlation between the two Kalshi sleeves' daily excess returns is above +0.3, because the clock then doesn't separate two kinds of move.
