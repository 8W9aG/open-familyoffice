# Follow the news and fade the noise in prediction markets, by the hour, under inverse-volatility weights

Draw `draw-1230205807`: an explore draw for a portfolio in prediction markets, at the hourly horizon. The draw suggested `inverse_volatility`. This thesis was written before any test of the portfolio.

## In brief

- **Claim:** Following moves that come with public news, and fading moves that come without it, beats the best member's Sharpe ratio over cash.
- **Rule:** Hold three hourly rules on Kalshi and Polymarket, each weighted by the inverse of its last 250 days' volatility, set again each day.
- **Result:** Sharpe +0.94 and +6.3% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 3.4%; candidate.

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

## The test

`scripts/backtest_portfolios.py --betting prediction-hourly-news-noise-invvol` ran on a private store. The store held all of Kalshi's Fed, GDP, CPI and payrolls markets, Polymarket's daily Bitcoin markets, the release dates, FRED's `DTB3` and Coinbase's hourly BTC-USD, as they were on the Modal Volume on 30 December 2026. Each sleeve's daily returns are the same as in the member's own record, on every day that both hold.

**The backtest ran twice.** The first run's verdict was "paper trade". Its spec left out `chosen_by_results`, although the section on the members, written before the test, says that two of them were taken over their siblings by their results. The registry requires the field in that case, so the second run sets it, with the date 2026-12-30. The returns didn't change. The change can only make the verdict stricter.

## The result

**Candidate.** From 2 July 2021 to 30 December 2026 (2,008 daily periods), the portfolio made +6.3% a year against bills' +3.7% a year: +40.0% in all, against +22.4%. Its Sharpe ratio was +0.94, or +0.84 over cash, and its largest drawdown 3.4%. These figures are net of costs and before UK tax. One check failed, `member selection`: no return comes after the choice of the members, so nothing yet confirms them. Every other check passed.

**The claim held, but by less than the noise.** All Sharpe ratios below are over cash, on one calendar, at 365 periods a year:

| Span | Portfolio | `kalshi-release-morning-follow` | `kalshi-quiet-dip-maker` | `polymarket-btc-daily-quiet-flow-fade` |
| --- | --- | --- | --- | --- |
| July 2021 to December 2026 | +0.84 | +0.77 | +0.19 | +0.59 |
| July 2021 to 15 March 2025 | +0.25 | +0.68 | −0.75 | cash |
| 16 March 2025 to December 2026 | +1.72 | +1.85 | +1.06 | +1.03 |

- **The gap over the best member is +0.07 a year.** A bootstrap of 1,000 draws, in blocks of 20 days, puts it from −0.62 to +0.62 (5% to 95%), and at or below 0 in 48% of the draws. So the test can't tell the portfolio from its best member.
- **In each span alone, the best member did better.** The portfolio leads only over the whole run.
- **The gain is recent.** The sum of the daily excess returns was −0.6% in 2021, −0.9% in 2022, +2.3% in 2023, +2.2% in 2024, +6.8% in 2025 and +3.9% in 2026.
- **The fade on Kalshi didn't help.** In a rebuild of the weights from the record, the portfolio without `kalshi-quiet-dip-maker` had +1.00. Without the Polymarket sleeve it had +0.53, and without the news sleeve +0.39. Equal weights gave +0.79. These four are splits seen after the test, not candidates.

**The mechanism wasn't refuted.** The correlation of the two Kalshi sleeves' daily excess returns was −0.19, under the limit of +0.3. The Polymarket sleeve's correlation with each was from −0.00 to +0.05. So the clock does separate two kinds of bet. But only the side that follows news made money on Kalshi over the whole run.

**The deflated Sharpe ratio counts one trial, and that is too few.** The harness gives 0.986. The registry holds 18 portfolios of Kalshi and prediction-market rules, this one included, and one other of them passed. With the variance of those 18 Sharpe ratios, the same formula gives 0.94 for 2 trials, 0.82 for 5 and 0.60 for 18. The level is 0.95. So a count of even two trials would reject the portfolio.

The Sharpe ratio and the drawdown of 3.4% are inside the ranges expected. The harness reports no mean gross exposure for a contract portfolio now, so the expected 1% to 2% was not checked. It counted 551 filled orders. The mean weights were 60% `kalshi-release-morning-follow`, 32% `kalshi-quiet-dip-maker` and 8% `polymarket-btc-daily-quiet-flow-fade`.

## What the portfolio had to do without

- **A long Polymarket history.** That sleeve is cash until March 2025, for 3.7 of the 5.5 years.
- **Quotes.** All three members fill from trades alone: a resting bid fills only when a later trade crosses it, and a taker pays a later trade's price, not the ask.
- **An unseen sample.** The members were chosen after their records were read. Only returns after 30 December 2026 can confirm the portfolio.

## Datasets that would make it better

Recorded under `wanted` in the spec: Kalshi's historical order book.

## Literature issues

None opened. Ottaviani and Sørensen (2015) is issue #1682, and the other sources have pages in `docs/literature/`.
