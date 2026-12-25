# Does Fading One-Sided Taker Flow Pay in Polymarket's Monthly Bitcoin Markets?

Polymarket lists monthly contracts that pay one dollar if Bitcoin touches a strike price during the month. We test a rule that reads which side the takers bought over the last week. When 85% or more of at least 500 contracts went to one side, the rule buys the other side and holds it to the end of the market. The rule and its parameters came unchanged from an earlier test on Kalshi, where it was rejected. From October 2024 to December 2026, a replay of the rule on 644 markets earned 14.0% a year against 4.1% a year for bills, with a Sharpe ratio over bills of 1.24 $\pm$ 0.68 and a drawdown of 4.7%. The repository's harness gives it the verdict "paper trade", with a deflated Sharpe ratio of 0.975 over one trial. Of its 28 settled positions, 19 won, against 14.7 that the prices paid imply (p = 0.044), and each dollar staked returned 35.8%. The rule that follows the takers lost 46.6% on each dollar. Only 3.2% of random sets of the same markets, bought on the same sides, did as well. But the evidence is thin. The four best positions, all bought at 23c to 28c, carry the whole result: without them the return is −3.7%. Upside strikes made 73% and downside strikes lost 19%. The flow that followed Bitcoin's move did not lose more often. Money beyond about $11,000 a position found no seller. A paper trade would need about 100 positions, or eight years at the rule's pace, to show the measured edge.

**Status:** Published 2026-12-10. Changes since are in the addenda at the end.

## Introduction

In an order-book market, a *maker* posts an offer and waits, and a *taker* accepts an offer that is already on the book. The taker pays for speed: the spread, and on most venues a fee. Bürgi et al. (2025, [review](../../docs/literature/kalshi-makers-takers.md)) find that on Kalshi, a regulated US prediction market, contracts bought by takers lost much more after fees than those bought by makers. If takers as a group pay too much, then the side that they crowd into should be priced above its chance. A contrarian who sells to them, or who buys the side that they leave, should then earn the premium that the makers earn.

That argument has a clear weakness, and the market studied here shows it in its strongest form. Each of Polymarket's monthly Bitcoin markets asks whether Bitcoin will touch one price in one month. Bitcoin trades all day on exchanges far deeper than Polymarket. So a taker who buys a strike after Bitcoin moves may be informed: the Polymarket quotes are stale, and the taker takes them before the makers update. Then the side that takers buy is the cheap side, and a rule that fades it loses. The repository's first test of the rule, on Kalshi's Fed, CPI and payrolls markets, was rejected, with a Sharpe ratio of 0.40 from 2021 to 2026. On payrolls, the side that the takers bought won.

This paper reports the evidence on the rule on Polymarket, [`polymarket-btc-monthly-taker-flow-fade`](https://open-familyoffice.com/strategies/polymarket-btc-monthly-taker-flow-fade.html). Its recorded backtest gives it the verdict "paper trade". That verdict lets a strategy run forward on live data with no money at risk. The project's rule is that each strategy with that verdict gets a paper, which states the claim, the test, and what paper trading must show before any capital goes in. This paper is that record. Its questions are whether the faded side won more often than its price, whether that comes from the flow or from the markets, and how much of the result a paper trade could show.

The contributions are these:

- A replication of the recorded backtest from the harness's own contract replay, exact on each of 793 days, with each position taken from the replay.
- A test of the wins against the prices paid, a bootstrap over positions, and the split of the positions by side, by strike, by period and by price.
- Two nulls that buy the same markets on random eligible days, and the mirror rule that follows the takers.
- A first test of the thesis's main risk: whether the flow that followed Bitcoin's move was informed.
- The rule's capacity, its fees, its sensitivity to its two parameters, and the length of paper trade that it needs.

The paper bears on research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks what the strategies with the verdict "paper trade" have found.

## Related work

Bürgi et al. (2025) study Kalshi's contracts from 2021 to April 2025. They report a favourite–longshot bias, in which cheap contracts win too rarely, and an average post-fee return of −31.46% for contracts bought by takers against −11.99% for those bought by makers. The repository's review of their paper notes that these are means over contracts in which a 1c contract counts as much as a 99c one, so a taker's loss on each dollar is far smaller. The review also notes that their maker and taker labels describe only each day's last trade. This paper uses their result only as a reason to expect a premium on the side that takers buy. The step from their finding to a rule that fades a week of flow is the repository's, not theirs.

Two other bodies of work bear on the claim. Snowberg and Wolfers (2010, [review](../../docs/literature/favourite-longshot-bias.md)) show that in horse racing the odds overprice long shots, and they trace the bias to misjudged probabilities rather than to a taste for risk. Page and Clemen (2013, [review](../../docs/literature/prediction-market-calibration.md)) find that prices on Intrade, an earlier prediction market, were poorly calibrated far from resolution, and they relate this to traders' reluctance to lock up capital. Both predict a bias by price, not by flow, so this paper tests whether the rule's edge survives once the markets and sides are held fixed. Le (2026, [review](../../docs/literature/crowd-wisdom-calibration.md)) finds, on Kalshi and Polymarket trades, that calibration varies by domain, by time to resolution and by trade size. So a bias confined to a market's first days, as this paper finds, fits a market whose calibration changes over its life. Wolfers and Zitzewitz (2004, [review](../../docs/literature/prediction-markets-survey.md)) name two known biases of prediction markets: a long-shot bias, and some lag behind deeper markets when a market is thin. That lag is the stale-quote risk that this rule takes. Against these, Mitts and Ofir (2026, [review](../../docs/literature/informed-trading-prediction-markets.md)) report that a screen of Polymarket's on-chain trades flagged 210,718 wallet–market pairs that won 69.9% of the time. The repository's review read only the authors' own summaries, and one of their screens is the profit itself. Their finding is still a warning that some flow on Polymarket is informed, which is the risk this rule takes.

Dujava (2026, [review](../../docs/literature/polymarket-mean-reversion.md)) tests a rule that buys the no side of three 2025 Polymarket contracts after its price dips. At no cost its variants mostly beat buying and holding. At 0.1% a trade the fast variants failed, and only the slow ones kept a positive return. That rule reads prices, and this one reads the side of the takers. Two other units of this repository traded the same Polymarket series by price alone, and both were rejected. One bought the favourite, and its positions on downside strikes lost. The other bought no in the middle of the price range.

The repository's evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) and the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)). [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of forward test that a Sharpe ratio needs.

## Method

**Terms.** A *contract* of a side pays $1 if that side wins and nothing if it loses, so its price in dollars reads as an *implied probability* of that side. Polymarket's book for a market is one book for both sides, so the no price is one less the yes price. The *margin* of a market is how far its two prices sum above $1. A trade on this book has no margin of its own, so the fee is the cost. A *taker* trade is one that accepted a resting offer. The *imbalance* of a set of trades is $(Y - N)/(Y + N)$. Here $Y$ is the contracts that takers bought on yes, and $N$ is those on no. The *return on each dollar staked* is what a set of positions paid over what it cost, with fees, less one. A day's *excess return* is the bankroll's return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times the root of the periods a year. The replay counts every calendar day as a period, so a year has about 365.7 periods. Its standard error is Lo's (2002) error for independent, normal returns. The *maximum drawdown* is the largest fall of wealth from a past peak.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict *paper trade* needs, among other checks, a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). It also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, and a positive mean excess return over the benchmark, which is cash. *Look-ahead bias* is the use of data that was not public at the time of the trade. The harness plants an oracle that reads the future, and it fails the run if it does not catch the oracle. *Data snooping* is the choice of a rule after tests of many rules on the same data. The DSR allows for it by counting the trials of the strategy's family. *In-sample* data is the data that the rule's source could have seen, and *out-of-sample* data came later.

**The market.** Polymarket's series `bitcoin-hit-price-monthly` holds one event a month, such as "What price will Bitcoin hit in March?". Each event is a ladder of markets, one for each strike, such as "Will Bitcoin reach \$150,000 in March?" or "Will Bitcoin dip to \$70,000 in March?". A market resolves yes when the one-minute candle of Binance's BTC/USDT pair touches its strike in the month. So each market is a one-touch barrier option on Bitcoin, sold as a binary contract. We call a market with a strike above the price at its decision an *upside strike*, and one below a *downside strike*. The series holds 644 markets from 1 October 2024 to 4 December 2026.

**The rule.** Once a day at 00:00 UTC, for each open market that closes within 30 days, the rule reads the trades of the last 7 days. With at least 500 contracts traded, it computes the takers' imbalance. At 0.7 or more, which is 85% of the contracts on yes, it buys no. At −0.7 or less, it buys yes. It trades only when the last traded yes price is from 15c to 85c. Each order spends 2% of the bankroll, and each market is bought at most once. Each position is held to its resolution. Idle cash earns the bill rate. The thesis fixed every parameter before the test. They are those of the Kalshi unit `kalshi-taker-flow-fade`, and they were not tuned on this series. The unit is a family of its own, so its DSR counts one trial. The test of the Kalshi unit is the context of that count, and we come back to it in the Discussion.

**Fills, costs and tax.** The repository holds no record of Polymarket's order book. So an order fills only at the trades after its decision in which a taker bought the same side, within one day, at each trade's price and up to its size. Each trade's size is cut by Polymarket's on-chain revert haircut. A fill can be outside the band of 15c to 85c, because the band applies to the last trade before the decision. Each fill pays Polymarket's taker fee for crypto markets, $0.01 \times C \times p (1 - p)$ for $C$ contracts at price $p$, as Polymarket's [fee page](https://docs.polymarket.com/trading/fees) gives it and the repository's cost model records it. This is the fee of today. The unit's write-up notes that Polymarket charged no fee on most markets for much of the sample. The replay applies no tax, so its returns are before tax. The repository's tax regime is the United Kingdom's, and the treatment of gains on these contracts under it is not tested here. Positions are marked each day at their side's last traded price.

**The split at the source's date.** Bürgi et al. (2025) state that their sample ends in April 2025, with no day. So the unit's spec gives no source dates, and the harness made no split. We split the positions by hand at 1 May 2025.

**The replication and the runs.** The script `scripts/taker_flow_fade_study.py` loads the contracts and the bills as the backtest did, and calls the harness's replay with the recorded run's time. Its daily returns equal the recorded backtest's on each of 793 days. The script wraps the replay's fill function, so each position's market, side, cost, fee and payout come from the replay itself. The variants use the same replay with one change each. The mirror rule buys the side that the takers bought. One run pays no fee. Three runs start with 10, 100 and 1,000 times the capital. A grid of 15 runs varies the imbalance edge and the lookback.

**The nulls.** A *market-day* is eligible when the rule could have traded it whatever the flow. The market is open, closes within 30 days and settles. It had 500 or more contracts traded in the last 7 days, and its last yes price is from 15c to 85c. The sample holds 2,414 eligible market-days in 288 markets. Each null draws 28 distinct markets and one eligible day of each, 10,000 times, with seed 0. The *random-side* null buys a side at random. The *same-sides* null buys the rule's own 17 no and 11 yes sides. Both price each position at the last trade at the decision, with the fee, and the rule's own positions are priced the same way for the comparison. This removes the fill rule from the comparison, and gives the rule a return of 35.0% on each dollar, close to the replay's 35.8%.

**Bitcoin's move.** From Coinbase's hourly BTC-USD bars, we take Bitcoin's log change over the 7 days before each decision. The takers' flow *followed the move* when the side that the takers bought gains from a move of that sign. Yes on an upside strike and no on a downside strike gain when Bitcoin rises. Hourly bars stand in for the minute bars that the unit's spec asks for.

**The figures.** Figure 1 moves: it builds the bankroll's path up one position at a time, because the claim is that each position, in order, added to the bankroll. The other figures are still.

## Does the rule beat bills?

The rule beat bills by a wide margin for its risk, but on a small exposure. Table 1 gives the recorded run and two variants. From 3 October 2024 to 4 December 2026 the bankroll earned 14.0% a year, against 4.1% a year for bills. Its Sharpe ratio over bills was 1.24, with a standard error of 0.68 by Lo's (2002) formula. So the ratio is about 1.8 standard errors from zero. The worst drawdown was 4.7%. The DSR is 0.975 over one trial, above the level of 0.95. StepM rejects a zero alpha, and the mean excess over bills is positive. So the harness gives the verdict "paper trade". The run had warnings that do not change the verdict. It covers none of the crisis windows that the harness knows. Its lower tail exponent, 1.18, is low enough that errors based on kurtosis may not hold.

**Table 1.** The recorded run, the same run with no fee, and the mirror rule, which buys the side that the takers bought. Returns are before tax. Fees are a share of the starting capital of \$100,000.

| Run | Return a year | Sharpe over bills | Max drawdown | Orders filled | Won | Return on each dollar | Fees |
| --- | --- | --- | --- | --- | --- | --- | --- |
| The rule | +14.0% | +1.24 | 4.7% | 29 of 37 | 67.9% | +35.8% | 0.28% |
| The rule before fees | +14.1% | +1.26 | 4.6% | 29 of 37 | 67.9% | +36.4% | 0.00% |
| The mirror: follow the takers | −6.5% | −1.56 | 16.3% | 29 of 37 | 32.1% | −46.6% | 0.23% |

The rule held contracts on 41% of the days, and its mean gross exposure was 1.46%, just above the harness's least of 1%. Over the run it staked \$63,238 in 29 positions. So the bankroll's return comes from a few positions that paid several times their cost, not from a large position held for long. Figure 1 shows the path. It rises in steps when a position wins and falls when one loses, with long flat spans in which the rule held nothing.

![Figure 1, animated: the bankroll's wealth against bills, built up one position at a time, with a dot for each position.](media/wealth.svg)

**Figure 1.** The bankroll and bills from 1 at 3 October 2024. A dot on the strip below marks each settled position's decision, filled when it won and open when it lost. The figure builds up one position at a time, and its last frame is the full run.

The fee hardly matters. With no fee the return a year rises by only 0.1 percentage points. The rule pays the fee on 29 fills, and at prices near 50c the fee is about a quarter of a cent a contract. Fees are therefore not the reason that the edge might fail.

## Did the faded side win more often than its price?

The faded side won more often than its price implied, by a margin that just reaches the usual level of evidence. Of the 28 positions that settled, 19 won. If each position's chance of winning were the price paid for it, the expected number of wins would be 14.7. A Poisson binomial test, which adds the 28 chances exactly, gives a probability of 0.044 of 19 wins or more. With the fee in the price, it is 0.046. A bootstrap over the 28 positions, with 10,000 draws and seed 0, gives a return on each dollar of 35.2% at the median and a 90% interval of −0.9% to 75.1%. In 5.5% of the draws the return is at or below zero. The bootstrap treats the positions as independent, although several were bought on the same day in markets of the same event.

**Table 2.** The settled positions by group. The price is the mean price of one contract of the side bought, before the fee. *Wins over the price* is the wins less the sum of the prices paid. Five positions filled outside the band of 15c to 85c, so the three price bands hold 23.

| Positions | Count | Won | Mean price | Wins over the price | Return on each dollar |
| --- | --- | --- | --- | --- | --- |
| All | 28 | 19 (68%) | 52.4c | +4.3 | +35.8% |
| Bought no (takers had bought yes) | 17 | 13 (76%) | 56.2c | +3.4 | +48.0% |
| Bought yes (takers had bought no) | 11 | 6 (55%) | 46.4c | +0.9 | +15.6% |
| Upside strikes ("reach") | 16 | 13 (81%) | 54.0c | +4.4 | +73.1% |
| Downside strikes ("dip to") | 12 | 6 (50%) | 50.2c | −0.0 | −18.7% |
| Decided before May 2025 | 6 | 4 (67%) | 36.2c | +1.8 | +70.0% |
| Decided from May 2025 | 22 | 15 (68%) | 56.8c | +2.5 | +27.8% |
| Price 15c to 40c | 8 | 4 (50%) | 25.6c | +2.0 | +97.8% |
| Price 40c to 60c | 5 | 3 (60%) | 48.4c | +0.6 | +17.5% |
| Price 60c to 85c | 10 | 9 (90%) | 73.9c | +1.6 | +22.0% |
| Without the 4 best | 24 | 15 (62%) | 56.7c | +1.4 | −3.7% |
| Flow with Bitcoin's move | 16 | 10 (62%) | 51.0c | +1.8 | +30.7% |
| Flow against Bitcoin's move | 12 | 9 (75%) | 54.2c | +2.5 | +42.3% |

Table 2 splits the positions by group. The return rests on four positions. Each was an upside strike bought at 23c to 28c, and each paid 3.6 to 4.3 times its cost. Without them, the other 24 positions returned −3.7% on each dollar, although they still won 1.4 more times than their prices implied. So the claim that the faded side is too cheap holds in the count of wins, but the money depends on a few cheap positions that won. The unit's own write-up estimated the return without the four best at +8.8%, from a rougher model of the fills. The replay's own positions give the lower figure.

The split by strike is the sharpest in the table, as Figure 2 shows. On upside strikes the rule won 13 of 16 positions and made 73.1% on each dollar. On downside strikes it won 6 of 12, exactly as often as the prices implied, and lost 18.7%. The favourite rule on this series, `polymarket-btc-monthly-favourites`, lost on downside strikes too, where Bitcoin fell further than the market priced. This suggests that the market's prices for a fall are harder to beat than its prices for a rise. With 12 positions, the difference could also be chance.

![Figure 2: each settled position's price, in a row for those that won and a row for those that lost, coloured by the strike's direction.](media/positions.svg)

**Figure 2.** Each settled position at the mean price that it paid for one contract, before the fee. The upper row holds the positions that won and the lower row those that lost. Dots are spread up and down within a row so that close prices stay visible.

Both sides of the rule earned. Buying no after takers bought yes made 48.0% on each dollar, and buying yes after takers bought no made 15.6%. The edge also held after the source's sample. The six positions decided before May 2025 made 70.0%, and the 22 from May 2025 made 27.8%. Six positions are too few to compare the two spans.

## Is the edge in the flow, or in the markets?

The flow carries information that the markets alone do not. Table 1's mirror rule buys the side that the takers bought, in the same markets on the same days. It won 32.1% of its positions and lost 46.6% on each dollar. That is the rule's result reversed, as it must nearly be when each market has two sides. The mirror alone cannot tell a bias in the flow from a bias in the markets that the rule picks. The two nulls can.

The eligible market-days are well calibrated as a whole. Over the 2,414 market-days, the mean last yes price was 39.6c and yes won 39.0% of the time. So the markets that the rule could trade are not cheap on either side on average. In the random-side null, the 28 positions return −8.9% on each dollar at the median, the cost of the fee and of the spread between the two sides' last trades. Only 4.3% of the draws do as well as the rule's 35.0%. In the same-sides null, which keeps the rule's mix of 17 no and 11 yes positions, only 3.2% do as well, as Figure 3 shows. So buying no in these markets is not where the edge comes from. The flow chose the market-days.

![Figure 3: a histogram of the mean return on each dollar of 10,000 random sets of 28 positions, with a line at the rule's return.](media/nulls.svg)

**Figure 3.** The same-sides null. Each draw buys 28 distinct markets on a random eligible day each, on the rule's own sides, at the last trade with the fee. The line marks the rule's return, priced the same way.

The nulls have a limit. They hold the markets and the sides fixed, but not the days on which the rule tends to trade. As the next sections show, most of the rule's decisions come in the first days of a market, when the market is young and its flow is thin. Prices may be worse on those days for a reason that has nothing to do with the takers. A null restricted to the first week of each market would test that, and it is a new trial that we have not run.

## Did the takers follow Bitcoin's move?

The thesis feared that the flow which follows a move in Bitcoin is informed, so fading it would lose. The data do not show this. Of the 28 settled positions, the takers' flow followed Bitcoin's move over the week in 16, and went against it in 12. The rule won 10 of the 16, 1.8 more than the prices implied, and made 30.7% on each dollar. It won 9 of the 12 against the move, 2.5 more than implied, and made 42.3%. Both groups earned, and the difference between them is less than one win in expectation.

The largest moves give two clear cases. In February 2026 Bitcoin had fallen 17.6% over the week. Takers bought yes on "dip to \$60,000" and on "reach \$80,000", two bets on opposite moves. The rule faded both and both won, at 66c and 70c. In November 2026, after a fall of 13.5%, takers bought yes on "dip to \$62,500". The rule bought no at 32.5c and lost: Bitcoin went on to touch the strike. So following a large move, the takers were right once and wrong twice. Three cases cannot say which is the rule. The hourly test also cannot see the flow within the hour after a move, which is where informed trading on stale quotes would show. The spec's wanted list keeps minute bars for that test.

## How sensitive is the result to the edge and the lookback?

The result is not a narrow peak in its two parameters. We ran the rule at imbalance edges from 0.5 to 0.9 and lookbacks of 3, 7 and 14 days. These 14 extra runs describe the rule. They are not trials, they do not change the rule or its verdict, and the DSR does not count them. Every one of the 15 runs made a positive return on each dollar staked, from 11.0% to 39.4%, as Figure 4 shows. A looser edge buys more markets for less on each one. At an edge of 0.5 and the spec's 7 days, 74 positions made 13.7% on each dollar, with a Sharpe ratio of 0.80. At 0.6 the rule made 29.1% on 42 positions, with a Sharpe ratio of 1.29, slightly above the spec's 1.24. At 0.8 and 0.9 the positions fall to 13 and 9, and the Sharpe ratio to about 0.6.

![Figure 4: the return on each dollar staked over the imbalance edge, one line for each lookback, with the spec's choice marked.](media/grid.svg)

**Figure 4.** The return on each dollar staked for each of 15 runs. The numbers above the 7-day line are its settled positions. The 14-day line lies under the 7-day line from an edge of 0.6.

The lookback matters less than the edge, for a reason in the markets' design. Each monthly market opens near the start of its month and closes at its end, so the rule's window of 30 days covers its whole life. A market's first signal usually comes in its first days: 20 of the rule's 29 positions were decided in the first eight days of a calendar month. In those days, 7 and 14 days of trades are the same trades. So from an edge of 0.6, the runs at 7 and 14 days bought the same positions. In effect, the rule reads the flow of a market's first week, when the market is new and its first prices are being set.

## What do costs and capacity allow?

The rule is small. Each order may fill only at the later trades in which a taker bought the same side, within a day. At the starting capital of \$100,000, orders filled 88% of their budget. Table 3 replays the rule with more capital. At \$1 million the orders filled 37.6% of their budget, and the return a year fell to 10.1%. At \$10 million they filled 5.1%, and the return was 4.8% a year, about the bill rate. Above that, nothing more filled: the replay staked \$316,106 in all, which is about \$11,000 a position. The Sharpe ratio rises with the capital because the bankroll is nearly all bills, so its ratio measures a tiny, smooth excess.

**Table 3.** The rule with more starting capital. The share filled is the money spent over the money that the orders could spend.

| Capital | Share of the budget filled | Return a year | Sharpe over bills | Return on each dollar | Money staked |
| --- | --- | --- | --- | --- | --- |
| \$100,000 | 88% | +14.0% | +1.24 | +35.8% | \$63,238 |
| \$1,000,000 | 37.6% | +10.1% | +2.03 | +54.3% | \$249,343 |
| \$10,000,000 | 5.1% | +4.8% | +2.22 | +49.8% | \$316,106 |
| \$100,000,000 | 0.5% | +4.2% | +2.22 | +49.8% | \$316,106 |

The return on each dollar rises with the capital, from 35.8% to about 50%. A larger order fills at more of the later trades, and in this sample those trades were at better prices than the first ones. This is the result of 29 paths, not a law, and a paper trade should not expect it.

These capacity numbers rest on a fill model that sees only trades. An order that rests on the book as a maker could fill when takers sell to it, and the rule's side is the one that the takers were not buying. So the true capacity could be larger than this model allows. But a resting order fills most often when an informed trader takes it, as the review of Mitts and Ofir (2026) notes, so the extra fills could cost edge. A record of the order book, which the spec asks for, would measure both.

## What do the Fama–French factors explain?

The factors explain almost none of the return. We fit the rule's excess return over bills on the Fama–French five factors plus momentum (#1842), over the 498 days on which the factors are published. The factors explain 1.0% of the variance. The rule's loadings are small: −0.016 ($\pm$ 0.015) on the stock market and −0.070 ($\pm$ 0.038) on value. Its alpha after the factors is 11.3% a year ($\pm$ 5.7%, t 2.0), and Carhart's four factors give 10.9% (t 1.9). A bet on Bitcoin's touch of a strike has no reason to load on US equity factors, and it does not.

## What must a paper trade show?

A paper trade cannot show the edge in a useful time. The rule makes about 12.9 positions a year. Each position's return on its cost has a mean of 30.9% and a standard deviation of 124%, since a position either loses everything or pays a multiple of its cost. A one-sided test at 5% with 80% power needs about $(2.49\,\sigma/\mu)^2$ positions, where $\mu$ and $\sigma$ are that mean and standard deviation. That is 100 positions, or 7.7 years at the rule's pace. If the true edge is half the measured one, it needs 400 positions, or 31 years. The paper-trading-length paper gives the same answer from the Sharpe ratio. At the measured 1.24 a forward test needs about 4.0 years, and at half of it 16 years. The two counts differ because the bankroll's daily returns hold many days with no position. Either way, the forward test is long compared with the 26 months of the sample.

The paper trade should therefore check what can be checked in months. First, the rule's orders must match the backtest's on the same data, which the live tick can compare day by day. Second, the fills must be found where the replay finds them: the paper trade should record, for each order, the quoted ask at the decision and the trades that would have filled it. That measures the fill model's error, which no backtest can. Third, it should record Bitcoin's price at each decision and in the hour after, which gives the test of informed flow that the hourly bars could not. It should run for at least 12 months, so that it sees about a dozen positions and each kind of month. The rule should go live, if at all, only at a size that the fills can bear, of a few thousand dollars a position.

Two results would refute the thesis. The first is a return at or below zero on each dollar over the next 30 positions, which would put the sample's result inside the bootstrap's lower tail. The second is a win count at or below the prices' sum over the same positions, which would show that the faded side is fairly priced.

## Discussion

The results fit one reading, with a clear second one. In the first, takers in these markets overpay for the side that they crowd into, most of all in a market's first days. The rule earns the premium. The evidence for it is the win count, which beats the prices at p = 0.044. The mirror rule loses heavily, and the nulls show that neither the markets nor the sides alone give the result. The result also held after the source's sample. The thesis's main fear, that flow after a Bitcoin move is informed, did not show at the hourly scale.

The second reading is luck in a few cheap positions. Four positions at 23c to 28c made all of the money, and the other 24 lost a little on each dollar. With 28 positions, the bootstrap puts 5.5% of its draws at or below zero, and the Sharpe ratio is 1.8 standard errors from zero. The Kalshi unit adds to this reading. The same rule with the same parameters earned a Sharpe ratio of 0.40 on Kalshi and was rejected. If the two tests are counted as one family, the deflated Sharpe ratio would fall. The trial count of one is the protocol's rule for a unit that is a family of its own, but it is generous here. Both readings agree that the rule's edge, if it exists, is small in dollars and short of capacity.

The split by strike points to a mechanism, which is our own inference. On upside strikes the rule won 13 of 16, and it won on both sides: it bought no 8 times, after takers bet on a rally, and yes 8 times, after takers bet against one. So the edge on upside strikes is not only the long-shot bias of Snowberg and Wolfers (2010), in which bettors overprice outcomes of low probability. Their review also notes that the bias is not an edge by itself. It suggests instead that a new upside strike's first prices overshoot in whichever direction the first week's takers push them. On downside strikes the rule only matched the prices. Four of its six losses there came after takers bought yes on a fall that then happened. Takers who bet on a fall may be better informed, or less biased, than those who bet on a rally.

Who loses to the rule, if it has an edge, is the taker who buys a week of one side in a new market. The rule's capacity is set by those takers' own size: about \$11,000 a position over the sample. Crowding would show as fills that come later or at worse prices, since other contrarians would take the same trades first. A change in Polymarket's rules could also end the edge. A higher fee would cut it, though the fee at today's rate costs only 0.1 percentage points a year. A change to the resolution source, Binance's minute candle, or to the markets' ladder of strikes would change the bets themselves.

## Limitations

- **Few positions.** The test has 28 settled positions over 26 months. The result rests on four of them, and no statistic computed on so few can show that the edge is stable.
- **A fill model from trades.** The repository has no order book for Polymarket. Orders fill only at later trades, within a day, so 8 of 37 orders bought nothing. The fill prices, the capacity and the share filled are all estimates of this model.
- **The fee of today.** The replay charges Polymarket's crypto fee on every fill, although Polymarket charged no fee on most markets for much of the sample. The run with no fee shows that this changes the return by only 0.1 points a year.
- **No tax.** The replay's returns are before tax. The treatment of these gains under the UK's regime is not tested.
- **Hourly bars for Bitcoin.** The test of informed flow reads Bitcoin's move over a week from hourly closes. It cannot see a taker who trades in the minutes after a move, which is the case that the thesis feared most.
- **A generous trial count.** The DSR counts one trial. The same rule was tried on Kalshi first, and was rejected there.
- **No crisis and no regime model.** The sample holds no crisis window that the harness knows, and its split at May 2025 is by hand. The strategy has code and no rule, so [the regime study](../../docs/analyses/regimes-for-strategies.md) can't gate it. So its recorded daily returns were split by the condition of the study's Markov model, fitted on earlier data only (#2345). Its 797 days fall in two of the four conditions: 317 in the calmest (0), with a Sharpe ratio of +1.58, and 480 in condition 2, with +1.14. Each earned more than bills, so the edge doesn't need the calmest condition. The sample has no day in conditions 1 or 3, so it can't say how the rule does there.
- **Independence.** The bootstrap and the win test treat positions as independent. Several were bought on the same day in markets of one event, whose outcomes are linked through Bitcoin's one path.

## Conclusion

A rule that fades a week of one-sided taker buying in Polymarket's monthly Bitcoin markets earned 14.0% a year from October 2024 to December 2026, against 4.1% for bills, with a Sharpe ratio of 1.24 and a drawdown of 4.7%. Its faded side won 19 of 28 times, against 14.7 that the prices implied, and the flow, not the choice of markets or sides, explains the result. But four cheap positions on upside strikes carry all of the money, and the capacity is about \$11,000 a position. The verdict "paper trade" is a reason to run the rule forward and record its fills and Bitcoin's price at each decision. It is not proof of an edge, which a paper trade could show only over several years.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Bürgi, C., Deng, W., & Whelan, K. (2025). *Makers and takers: The economics of the Kalshi prediction market*. UCD Centre for Economic Research Working Paper WP25/19. [ucd.ie](https://www.ucd.ie/economics/t4media/WP2025_19.pdf).
- Dujava, C. (2026). *Exploiting mean-reversion in decentralized prediction markets: Evidence from Polymarket binary contracts*. Quantpedia blog post. [quantpedia.com](https://quantpedia.com/exploiting-mean-reversion-in-decentralized-prediction-markets-evidence-from-polymarket-binary-contracts/).
- Le, N. A. (2026). *Decomposing crowd wisdom: Domain-specific calibration dynamics in prediction markets*. arXiv preprint. [arXiv:2602.19520](https://arxiv.org/abs/2602.19520).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Mitts, J., & Ofir, M. (2026). *From Iran to Taylor Swift: Informed trading in prediction markets*. SSRN working paper. [doi.org/10.2139/ssrn.6426778](https://doi.org/10.2139/ssrn.6426778).
- Page, L., & Clemen, R. T. (2013). *Do prediction markets produce well-calibrated probability forecasts?* The Economic Journal, 123(568), 491–513. [doi.org/10.1111/j.1468-0297.2012.02561.x](https://doi.org/10.1111/j.1468-0297.2012.02561.x).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Snowberg, E., & Wolfers, J. (2010). *Explaining the favorite–long shot bias: Is it risk-love or misperceptions?* Journal of Political Economy, 118(4), 723–746. [doi.org/10.1086/655844](https://doi.org/10.1086/655844).
- Wolfers, J., & Zitzewitz, E. (2004). *Prediction markets*. NBER Working Paper 10504. [nber.org/papers/w10504](https://www.nber.org/papers/w10504).

## Appendices

### Reproduce

The series is on the project's Modal Volume, under `observations/polymarket/`. The study reads it from the staging folder of `scripts/pull_series.py`, or from the local backtest store. The bills, the Fama–French factors and Coinbase's hourly BTC-USD bars come from the shared local cache, which `scripts/backtest.py` fills. The markets' questions come from Polymarket's Gamma API, and are kept in a local cache after the first read.

```bash
uv run python scripts/backtest.py polymarket-btc-monthly-taker-flow-fade   # the recorded run
uv run python scripts/taker_flow_fade_study.py    # results.jsonl, and the record's factor fits
uv run python scripts/paper_figures.py            # the figures
```

The study stops if its replay differs from the recorded backtest by more than $10^{-6}$ on any day. The bootstrap and both nulls use 10,000 draws with seed 0.

### The positions

**Table 4.** Each position of the recorded run, in the order of its decision. The price is the mean price of one contract of the side bought, before the fee. Bitcoin's move is its log change over the 7 days before the decision. The last position was still open at the end of the run.

| Decided | Market | Bought | Price | Bitcoin's 7-day move | Flow with the move | Result | Return |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2024-10-02 | Will Bitcoin reach \$70,000 in October? | yes | 27.8c | −5.6% | yes | won | +257% |
| 2024-11-02 | Will Bitcoin reach \$77,500 in November? | yes | 52.3c | +4.3% | no | won | +90% |
| 2024-11-02 | Will Bitcoin reach \$72,500 in November? | yes | 81.4c | +4.3% | no | won | +23% |
| 2024-11-08 | Will Bitcoin reach \$87,500 in November? | yes | 27.5c | +7.8% | no | won | +261% |
| 2025-01-03 | Will Bitcoin reach \$120,000 by January 31, 2025? | yes | 18.7c | +1.3% | no | lost | −100% |
| 2025-02-01 | Will Bitcoin dip to \$100,000 by February 28, 2025? | no | 9.8c | −2.4% | yes | lost | −100% |
| 2025-05-02 | Will Bitcoin dip to \$80k in May? | yes | 15.1c | +2.6% | yes | lost | −100% |
| 2025-09-02 | Will Bitcoin reach \$125K in September? | no | 79.8c | −0.8% | no | won | +25% |
| 2025-11-02 | Will Bitcoin reach \$115,000 in November? | no | 27.5c | −1.5% | no | won | +261% |
| 2025-12-03 | Will Bitcoin reach \$95,000 by December 31, 2025? | no | 23.0c | +4.5% | yes | won | +331% |
| 2026-02-07 | Will Bitcoin reach \$80,000 in February? | no | 70.0c | −17.6% | no | won | +42% |
| 2026-02-07 | Will Bitcoin dip to \$60,000 in February? | no | 66.1c | −17.6% | yes | won | +51% |
| 2026-04-22 | Will Bitcoin dip to \$70,000 in April? | no | 85.8c | +2.9% | no | won | +16% |
| 2026-04-23 | Will Bitcoin dip to \$75,000 in April? | no | 46.4c | +4.4% | no | lost | −100% |
| 2026-04-23 | Will Bitcoin reach \$82,500 in April? | yes | 32.4c | +4.4% | no | lost | −100% |
| 2026-05-28 | Will Bitcoin dip to \$72,500 in May? | no | 57.7c | −4.2% | yes | won | +73% |
| 2026-07-03 | Will Bitcoin reach \$67,500 in July? | no | 63.2c | +2.9% | yes | won | +58% |
| 2026-07-06 | Will Bitcoin reach \$72,500 in July? | no | 86.0c | +6.7% | yes | won | +16% |
| 2026-08-13 | Will Bitcoin reach \$65,000 in August? | yes | 71.1c | −1.9% | yes | won | +40% |
| 2026-09-02 | Will Bitcoin dip to \$67,500 in September? | no | 80.2c | −1.4% | yes | won | +25% |
| 2026-09-02 | Will Bitcoin dip to \$65,000 in September? | no | 87.0c | −1.4% | yes | won | +15% |
| 2026-09-19 | Will Bitcoin dip to \$77,500 in September? | yes | 40.1c | +4.6% | yes | lost | −100% |
| 2026-10-16 | Will Bitcoin dip to \$80,000 in October? | yes | 69.5c | +0.5% | yes | won | +43% |
| 2026-10-23 | Will Bitcoin reach \$82,500 in October? | yes | 74.7c | −1.0% | yes | lost | −100% |
| 2026-11-02 | Will Bitcoin reach \$82,500 in November? | no | 45.8c | −2.3% | no | won | +117% |
| 2026-11-02 | Will Bitcoin reach \$90,000 in November? | no | 83.3c | −2.3% | no | won | +20% |
| 2026-11-05 | Will Bitcoin dip to \$77,500 in November? | no | 12.0c | −1.0% | yes | lost | −100% |
| 2026-11-16 | Will Bitcoin dip to \$62,500 in November? | no | 32.5c | −13.5% | yes | lost | −100% |
| 2026-12-04 | Will Bitcoin reach \$55,000 in December? | no | 19.1c | −13.7% | no | open | — |

## Addenda

### 2026-12-11

**The DSR now counts the Kalshi trial, and the verdict holds by 0.002 (#2596).** The section *Limitations* called the trial count of one generous. The strategy now names `kalshi-taker-flow-fade` as its family, so the harness counts both units as trials of one rule. On the rerun of 2026-12-11 (3 October 2024 to 11 December 2026, 800 days), the DSR is 0.952 over 2 trials, against the level of 0.95. The other checks and the returns did not change, so the verdict stays "paper trade".

The harness takes the Kalshi unit's Sharpe ratio on this unit's days only. On those days the Kalshi rule earned a Sharpe ratio of 0.71 over bills, not the 0.40 of its whole span from 2021. So the best of two trials by luck is a Sharpe ratio of 0.20 a year. Other counts put the DSR under the level:

**Table 5.** The DSR of the recorded run under each trial count. $SR_0$ is the best Sharpe ratio a year that the trials would give by chance. The grid runs are the 14 runs of *How sensitive is the result to the edge and the lookback?*, with the rule's own run.

| Trials | $SR_0$ a year | DSR |
| --- | --- | --- |
| 1, the first record | 0 | 0.976 |
| 2, with the Kalshi unit on the same days (the harness) | 0.20 | 0.952 |
| 2, with the Kalshi unit's whole span | 0.31 | 0.930 |
| 15, the rule and its grid runs | 0.50 | 0.879 |
| 16, the grid runs and the Kalshi unit | 0.50 | 0.881 |

The DSR is 0.95 when $SR_0$ is 0.21 a year. So the verdict rests on the protocol's choice to compare trials on the same days, and on the paper's choice not to count the grid runs as trials. This agrees with the paper's Discussion: the evidence is thin, and the verdict is a reason to run the rule forward, not proof of an edge. The text above did not change. Its statements about one trial describe the record that it read.

### 2026-12-12

**A third trial puts the DSR under the level, and the verdict is now "rejected".** The family has a third trial: `kalshi-taker-flow-fade-maker` (draw-1212032227) bids as a maker against the same flow on Kalshi's Fed, CPI and payrolls markets. It was rejected. On the rerun of 2026-12-12 (3 October 2024 to 12 December 2026), this unit's DSR is 0.919 over 3 trials, against the level of 0.95. The returns did not change: 14.0% a year, with a Sharpe ratio of 1.24. StepM still rejects a zero alpha. So the trial count alone moves the verdict from "paper trade" to "rejected", as the addendum of 2026-12-11 said a third trial could. The text above did not change. Its statements about the verdict describe the records that it read.

### 2026-12-24

**The rule still earns on two more weeks of data, and the verdict stays "rejected" (#4044).** The published run and its data both ended on 4 December 2026, so the text above is complete for its span. The later reruns are not. They ran to 11, 12 and 18 December, but they read a local copy of Polymarket's data that still ended on 4 December. So the position still open on that day had no later price, and the orders since then were missing. We ran the backtest again to 18 December, with the same rule and code, on data that holds every trade and payout.

**Table 6.** The published run, the recorded run to 18 December on the old copy, and the same run on complete data. The harness has changed since the paper: the replay now charges Polymarket's fee only from the date that each fee began, and the family has seven trials.

| | As published | To 18 December, old copy | To 18 December, complete data |
| --- | ---: | ---: | ---: |
| Return a year | 14.0% | 13.9% | 16.7% |
| Sharpe ratio over bills | 1.24 $\pm$ 0.68 | 1.15 $\pm$ 0.67 | 1.40 $\pm$ 0.67 |
| Maximum drawdown | 4.7% | 4.7% | 4.7% |
| DSR | 0.975, one trial | 0.707, seven trials | 0.755, seven trials |
| StepM and the excess check | pass | fail | pass |
| Verdict | paper trade | rejected | rejected |

**What changed.** The rule bought two more positions, decided on 10 and 11 December. From 4 to 11 December, Bitcoin fell from about \$53,000 to \$47,000. The first of the two, yes on "dip to \$45,000" at 69c, settled and won. Two positions were open at the run's end: the one of 4 December and the one of 11 December. They bet that Bitcoin does not reach \$55,000 and \$50,000 in December. The run holds them at their last prices, so a part of the new gain is not yet paid.

**What still holds.** The rule has now won 20 of 29 settled positions, against 15.4 that the prices imply (p = 0.035, before 0.044). Each dollar staked returned 36.5%, and the opposite side lost 48.1%. Only 2.7% of random sets on the same sides do as well. The evidence stays thin: without its four best positions, the rule still loses 1.2% on each dollar.

**The trial count decides the verdict.** Judged alone, as one trial, this run has a DSR of 0.981 and would get "paper trade". But the family now holds seven trials of the idea on two venues, and over them the DSR is 0.755, under the level of 0.95. One more winning position is not a reason to leave those trials out.

To reproduce these numbers, refresh the local copy of Polymarket's data and run `uv run python scripts/taker_flow_fade_study.py`. Its results on complete data are in `rerun.jsonl`. The tables and figures above, and `results.jsonl`, stay as published.
