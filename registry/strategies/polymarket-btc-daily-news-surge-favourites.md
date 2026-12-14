# Buy the favourite of Polymarket's daily Bitcoin market in hours of a surge in the world's news

Draw `draw-1214031032`: an explore draw for an hourly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill (`event_contracts.DATASETS` reads only `kalshi` and `polymarket`). Its markets also last months, not hours. So this unit trades `POLYMARKET-BTC-DAILY`, whose markets last a day and have trades. It reads a signal that the draw suggests and that no strategy reads yet: GDELT's count of the world's news articles in each batch of 15 minutes (`gdelt`, series `_all`). The rule buys the favourite side, so it is a new trial in the family `polymarket-btc-daily-favourites` (`family: polymarket-btc-daily-favourites`). This thesis was written before any test of this rule.

What I read before it, and so what this thesis may have seen:

- The summaries (the "In brief" lines) of the family's members and of the other daily Bitcoin units. The best of them, `polymarket-btc-daily-favourites`, bought the favourite at 00:00 UTC and got a Sharpe ratio of +0.93; it was rejected. The favourites in the last three hours before noon lost money (`polymarket-btc-daily-final-hours-favourites`, Sharpe -0.55).
- The modules of `polymarket-btc-daily-final-hours-favourites` and `polymarket-btc-daily-quiet-flow-fade`, for the market's window, the signals and the fill rules.
- The first and last lines of GDELT's `_all` series on the Volume, to see its span: from 2023-01-01 to 2026-12-14, a bar every 15 minutes. I read no count of articles in the market's period, and no price or payout of a market.

## The claim

In an hour when the world's news is much heavier than usual for that hour of the week, the favourite side of Polymarket's daily Bitcoin market is too cheap. Buying a side that costs 70c to 95c in such an hour, as a taker, and holding it to resolution earns more than bills after Polymarket's fee.

## The mechanism

Da, Engelberg and Gao (2011, `docs/literature/in-search-of-attention.md`) find that abnormal attention brings retail buyers, whose orders push prices away from value for a time. A surge in the world's news draws attention to markets in general, and Polymarket's Bitcoin markets are open around the clock to anyone with a wallet. The favourite–longshot bias (`docs/literature/favourite-longshot-bias.md`, `docs/literature/kalshi-makers-takers.md`) says that such traders overpay for cheap contracts. When they buy the longshot, they sell the favourite below its chance. The losers are the takers who bet on a big move on a news day. The winners are those who buy the favourite from them.

It may fail for four reasons, known before this test:

- The world's news is not Bitcoin's news. Most surges are about war, elections or disasters, and the traders of these markets may not notice them.
- A surge can also move Bitcoin itself. Then the favourite is less sure than its price says, and a buyer of it loses.
- The favourites in the last hours before noon lost money in the family's third trial. This rule can buy at any hour of the market's day, so some of its purchases fall in those hours.
- A surge may be rare. Then the test has too few purchases to judge.

## The sources

- Da, Z., Engelberg, J. and Gao, P. (2011), "In Search of Attention", *The Journal of Finance* 66(5), pp. 1461–1499. The measure of abnormal attention is theirs: the log of the attention now less the log of the median of the last eight weeks. Their data are from 2004 to June 2008, on stocks. Their sample end is 2008-06-30, and the article was published in October 2011. The spec gives no `source`: their rule is on weekly searches for stocks, not on the world's news and a prediction market, so a split at their date tests nothing of theirs.
- Bürgi, Deng and Whelan (2025), in `docs/literature/kalshi-makers-takers.md`, for the favourite–longshot bias and the takers' losses in prediction markets.

## What the dependency graph says

The graph (`registry/graphs/all.json`) has no edge to or from `POLYMARKET-BTC-DAILY`, and there is no ticker report for it in `docs/tickers/`. GDELT's series are not in the graph. The thesis uses no edge.

## The exact rule

- **Markets:** each market of Polymarket's daily Bitcoin up-or-down series (`POLYMARKET-BTC-DAILY`). Yes is "Up". A market compares Bitcoin's price at noon New York time with its price at noon the day before (`polymarket_btc_daily_fair_value.window`).
- **Signal:** GDELT's `_all` series, hourly (`gdelt`, `_all`). Each bar is a batch of 15 minutes and holds its count of `articles`. A bar is known at its time.
- **News in an hour:** the sum of the articles in the four batches with a time in the hour before the decision, from `at` − 1 hour to `at`, the end not included. An hour with fewer than four batches has no count.
- **Abnormal news:** the log of the count of the last hour less the log of the median count of the same hour 1 to `weeks` = 8 weeks before. The same hour of the week removes the cycle of the day and of the week, as Da, Engelberg and Gao's median removes seasons. Weeks with no count are left out of the median. With fewer than `min_weeks` = 4 counts, or no count in the last hour, the rule buys nothing.
- **Surge:** abnormal news of at least `surge` = 0.2, which is about 22% more articles than usual.
- **When:** each hour on the hour in a surge, from 1 hour after the market's first noon to 1 hour before its second.
- **Price:** the market's last traded Up price, from a trade in the last hour (`fresh` = 1). With no such trade, the rule buys nothing.
- **Side:** the side that costs `low` = 70c to `high` = 95c (`kalshi_macro_favourites.side`), the band of the family's first member.
- **Size:** `stake` = 5% of the bankroll for each market, and at most one purchase in a market.
- **Fill:** as a taker, at the prices of trades in the next hour in which a taker bought the same side, with Polymarket's taker fee. The position is held to resolution.
- **Benchmark:** cash.

No other value of these parameters will be tried.

## The result expected, and what refutes it

Expected: a purchase in at least 50 markets, a positive mean return on each dollar staked after the fee, and a return a year above bills'.

Refuted: a mean return on each position at or below zero, a return a year at or below bills', or a rejection by the harness. That would say that a surge in the world's news doesn't make the favourites of these markets cheap.
