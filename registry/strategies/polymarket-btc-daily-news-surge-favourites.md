# Buy the favourite of Polymarket's daily Bitcoin market in hours of a surge in the world's news

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1214031032`: an explore draw for an hourly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill (`event_contracts.DATASETS` reads only `kalshi` and `polymarket`). Its markets also last months, not hours. So this unit trades `POLYMARKET-BTC-DAILY`, whose markets last a day and have trades. It reads a signal that the draw suggests and that no strategy reads yet: GDELT's count of the world's news articles in each batch of 15 minutes (`gdelt`, series `_all`). The rule buys the favourite side, so it is a new trial in the family `polymarket-btc-daily-favourites` (`family: polymarket-btc-daily-favourites`). This thesis was written before any test of this rule.

What I read before it, and so what this thesis may have seen:

- The summaries (the "In brief" lines) of the family's members and of the other daily Bitcoin units. The best of them, `polymarket-btc-daily-favourites`, bought the favourite at 00:00 UTC and got a Sharpe ratio of +0.93; it was rejected. The favourites in the last three hours before noon lost money (`polymarket-btc-daily-final-hours-favourites`, Sharpe -0.55).
- The modules of `polymarket-btc-daily-final-hours-favourites` and `polymarket-btc-daily-quiet-flow-fade`, for the market's window, the signals and the fill rules.
- The first and last lines of GDELT's `_all` series on the Volume, to see its span: from 2023-01-01 to 2026-12-14, a bar every 15 minutes. I read no count of articles in the market's period, and no price or payout of a market.

## In brief

- **Claim:** In an hour when the world's news is much heavier than usual, the favourite of Polymarket's daily Bitcoin market is too cheap.
- **Rule:** In an hour with 22% more GDELT news articles than the median of that hour in 8 weeks, buy a side at 70c to 95c with 5% of the bankroll, and hold it.
- **Result:** Sharpe -1.01 and -4.9% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 13.6%; rejected.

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

## The test

`uv run python scripts/backtest.py polymarket-btc-daily-news-surge-favourites` replayed the rule on the 631 days from 2025-03-16 to 2026-12-06, with the parameters above and with no others. The rule is `open_familyoffice/strategies/polymarket/polymarket_btc_daily_news_surge_favourites.py`, with its tests in `tests/test_polymarket_btc_daily_news_surge_favourites.py`. GDELT's `_all` series had no ticker, so this PR registers it as `GDELT-NEWS-ALL`, which is not tradable. The unit is the sixth trial of the family `polymarket-btc-daily-favourites`, so `--family` reran the other five members, so that each record counts 6 trials. Their verdicts didn't change.

After the test, I counted the surges in the GDELT series alone, with the rule's own function: 132 of the 15,120 hours in the replay's span were surges (0.9%), and 447 hours had no count. So a surge is rare, as the thesis feared.

## The result

The verdict is **rejected**. The bankroll lost 5.0% a year (8.5% in all), against bills' 4.0% a year (7.0% in all), with a Sharpe of -1.02, a Sortino of -1.06 and a drawdown of 13.6%. Four checks failed:

- **Deflated Sharpe ratio:** 0.014, under the level of 0.95, over 6 trials.
- **StepM:** at a family-wise error of 10%, it doesn't reject a zero alpha.
- **Excess after costs and tax:** the mean excess over bills is -0.024% a day.
- **Position:** the mean gross exposure is 0.03%, under the least of 1%. As for the family's other members, each position opens and settles between two marks at 00:00 UTC, so the check sees few of them.

The thesis is refuted, and it also failed its own test of size. The rule gave 49 orders, and only 31 filled at later trades, under the 50 markets that the thesis expected. The fees were 0.02% of the starting capital. On 5 days the bankroll lost about a whole stake of 5%, and on the other days with a position it made from 0.1% to 1.8%. Favourites at 70c to 95c must win about 4 times in 5 to break even. Here the losses were too many for that, but 31 positions can't separate a small loss from a small gain.

The world's news may not reach the traders of these markets. The thesis named that risk first. A count of articles about Bitcoin, or about the economy, might, but GDELT's series in this repo are the world's total and the equity tickers only.

The spec has no `source`, because the main source's rule is on stocks and searches, so there is no after-the-source check.

## What it had to do without

- **A count of Bitcoin's own news.** GDELT's series here are the world's total and the S&P 100 tickers. A series of the articles that name Bitcoin or crypto would measure attention to these markets more closely.
- **The quote at the decision.** There is no historical order book of Polymarket. A fill takes only the size of the trades in the hour after the decision, so 18 of 49 orders didn't fill.
- **A longer sample.** The series starts in March 2025, and a surge is rare.

The `wanted` entries in the spec give the data that would help. No new source was cited, so no literature issue was opened. Each source is already in `docs/literature/`.

## Note, 2026-12-17 (draw-1216210735)

`polymarket-btc-weekend-settled-favourites` is a new trial in this family, so this unit was rerun to count it. The record now reads: DSR 0.010 against the level 0.95, over 7 trial(s). The verdict stays rejected.

## Note, 2026-12-29 (draw-1229134641)

`polymarket-btc-daily-volume-surge-favourites` is a new trial in this family, so this unit was rerun to count it. The record now reads: DSR 0.010 against the level 0.95, over 9 trial(s). The verdict stays rejected. The new unit reads a surge in Bitcoin's own volume in place of the world's news, and buys only a favourite that has held for three hours. It filled 174 markets, against 31 here, and made -0.1% a dollar staked, so it was rejected too.
