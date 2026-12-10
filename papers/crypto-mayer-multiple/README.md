# A Bubble Cap on Bitcoin and Ether That Closed Twice and Cost Money: Where a "Paper Trade" Verdict Came From

The Mayer Multiple, a coin's price over its 200-day mean, is reported as a sign of a bubble, with a rule that buying above 2.4 does badly. We test a quarterly rule that holds bitcoin and ether in equal shares and leaves out a coin that starts the quarter at 2.4 times its 200-day mean or more. From April 2016 to December 2026, net of trading costs, the rule grew 1 to 305, with a Sharpe ratio over bills of 1.07 and a maximum drawdown of 88%. The repository's harness gives it the verdict "paper trade", because it beat the harness's 1/N benchmark, which grew 1 to 109. The cap did not earn that verdict. It closed at only 2 of 83 coin-quarter starts, both for ether in 2017, and those two quarters cost the rule money. The same rule with no cap grew 1 to 428. The excess over 1/N comes from two other parts of the design. The rule resets its weights each quarter, whereas the harness's 1/N resets them each day, which is worth a factor of 3.2 in ending wealth. The rule also could not read ether's 200-day mean until December 2016, so it held bitcoin alone while ether fell, which is worth a factor of 1.23. From 2018 to 2026 the cap never closed, and the rule was a 50/50 book of the two coins, with a Sharpe ratio of 0.53. A grid of other caps and windows shows that the cap's effect changes sign with the few quarters that it happens to close. A paper trade can check that the rule runs as specified, but it cannot test the cap until a coin starts a quarter above it, which happened twice in ten years.

**Status:** Published 2026-12-04. Changes since are in the addenda at the end.

## Introduction

Bitcoin and ether have no cash flows, so no cash-flow model says what either coin should cost. In this sample, a book of the two coins fell 88% from a peak, and investors look for a sign that a run went too far. One reported sign is the Mayer Multiple: a coin's price over the mean of its last 200 daily closes. The strategy's write-up records the claim that buying bitcoin when the multiple was above 2.4 gave worse long-run results than buying at other times. If that claim holds, a holder of crypto should step aside when a coin is far above its long mean, and so miss part of the fall after a bubble.

The claim has two weaknesses. First, a ratio of 2.4 is rare, so any test of it rests on a few episodes. Second, a rule that steps aside changes more than its exposure in those episodes. It must also choose how often to trade and what to hold when it is out, and these choices can change the result more than the signal does. This paper shows both weaknesses in one strategy.

The strategy is [`crypto-mayer-multiple`](https://open-familyoffice.com/strategies/crypto-mayer-multiple.html), from this repository's registry. Its recorded backtest gives it the verdict "paper trade". That verdict lets a strategy run forward on live data with no money at risk. The project's rule is that each strategy with that verdict gets a paper, which states the claim, the test, and what paper trading must show before any capital goes in. This paper is that record. The strategy's own write-up already noted that the cap closed only twice and lost money when it did. So the question here is where the verdict came from, if not from the cap.

The contributions are these:

- A replication of the recorded backtest from the harness's own market, policy and simulation, which matches the record on each of 3,898 days.
- A split of the rule's excess over the harness's 1/N into three steps, each a run that changes one part of the design: the cap, the 200-day warm-up, and how often the book resets.
- The multiple at each of the 83 coin-quarter starts, and the days on which the multiple was above the cap between starts.
- The rule's results in 2016–2017 and in 2018–2026, a bootstrap of its Sharpe ratio against each benchmark, a grid of 35 caps and windows, its fills, its costs and its factor loadings.
- What a paper trade can and cannot show about the cap.

The paper bears on research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks what the strategies with the verdict "paper trade" have found.

## Related work

The Mayer Multiple is a practitioner's indicator, not the subject of a paper that we could find. The strategy's write-up records that its page, mayermultiple.info, now redirects to a chart. So neither the write-up nor this paper could read the original rule, its sample or its dates. The 200-day window and the cap of 2.4 are the values that are reported for it, and the thesis fixed them before the test. The strategy's write-up also cites a paper that dates the bubbles in the two coins. Its publisher has retracted that paper, so this paper does not use its dates (#2009).

The benchmark question has a literature of its own. DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) find that, out of sample, a portfolio with equal weights in each asset usually has a higher Sharpe ratio than portfolios that are optimised on estimated means and covariances. That result is why the repository's harness reports equal weights, called 1/N, for each strategy with two or more tickers. Kritzman et al. (2010, [review](../../docs/literature/fallacy-of-1-over-n.md)) argue the other side: with better inputs, long-only optimised portfolios beat 1/N out of sample. An equal-weight benchmark still needs a choice of how often to reset its weights, and DeMiguel et al. reset theirs each month. This paper shows that, for two coins that trend, that choice can matter more than the strategy's signal.

The reason for that is consistent with momentum in crypto returns. Liu et al. (2022, [review](../../docs/literature/crypto-risk-factors.md)) find, in the working-paper version of their study, that from 2014 to 2018 coins with high returns over three weeks went on to earn more in the next week than coins with low returns. A daily reset sells the coin that has just risen and buys the one that has just fallen. So, where returns persist over days or weeks, a daily reset loses against a book that drifts. We did not test momentum here, and the step from their weekly cross-section to two coins is ours. The evidence is mixed: Ammann et al. (2022, [review](../../docs/literature/crypto-survivorship-bias.md)) find no significant one-week momentum when coins are weighted by value, and a strong reversal when they have equal weights. Moskowitz et al. (2012, [review](../../docs/literature/time-series-momentum.md)) report a related persistence in futures markets, at horizons of 1 to 12 months.

The repository's [paper on `crypto-vol-managed`](../crypto-vol-managed/README.md) tests the same two coins on the same venue against a 1/N book that resets each quarter, and that book grew 1 to 355 over its sample.

Two coins chosen in 2026 are survivors. Ammann et al. (2022) find that a third of the coins that traded from 2014 to 2021 left the market, most at a total loss. Their bias is large for a book with equal weights across many coins, and under 1% a year for a book weighted by market value. Bitcoin and ether were among the largest coins by value through the sample. So the selection bias of this test is in the choice of the two survivors, not in the loss of delisted coins from the data.

The repository's evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)), and the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)). [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of forward test that a Sharpe ratio needs.

## Method

**Terms.** A coin's *multiple* on a day is its close that day over the mean of its last 200 daily closes, that day's close included. A day's *excess return* is the book's return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times $\sqrt{365}$, because crypto trades on every day of the year. Its standard error is Lo's (2002) error for independent, normal returns. The *Sortino ratio* divides the mean excess return by the standard deviation of the returns below the bills. The *maximum drawdown* is the largest fall of wealth from a past peak. *Turnover* is the mean of the summed absolute changes in the weights, each day. *Capital efficiency* is the harness's measure of the return earned on the capital that the book uses. A *coin-quarter start* is one coin at the first day of one quarter.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict "paper trade" needs a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). It also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, and a positive mean excess return over each benchmark after costs and tax. *Look-ahead bias* is the use of data that was not public at the time of the trade. The harness plants an oracle that reads the future, and fails the run if it does not catch the oracle. *Data snooping* is the choice of a rule after tests of many rules on the same data. The DSR allows for it by counting the trials of the strategy's family. *In-sample* data is the data that the rule's source could have seen, and *out-of-sample* data came later.

**The market.** The rule trades `BTC-USD` and `ETH-USD` on Coinbase Exchange, from daily closes. Coinbase holds New York's BitLicense, and Cong et al. (2023, [review](../../docs/literature/crypto-wash-trading.md)) find no sign of wash trading on the regulated exchanges in 2019, so its volumes are a fair base for the harness's volume cap. The sample runs from 2 April 2016 to 3 December 2026, 3,898 days. Ether's closes on Coinbase start on 18 May 2016, and bitcoin's in July 2015.

**The rule.** At the first daily bar of each calendar quarter, the rule reads each coin's multiple. It holds each coin whose multiple is below 2.4, and it divides the book in equal shares among the coins that it holds. A coin with fewer than 200 closes has no multiple, so the rule does not hold it. The book holds bills only when no coin passes. The weights then drift until the next quarter. The thesis fixed the window and the cap before the test, from the values reported for the Mayer Multiple, and did not tune them. The unit is a family of its own, and this is its first trial, so the DSR counts one trial.

The thesis stated that a coin left out would be held as bills. That was wrong: the equal weights divide the whole book among the coins held, so when ether was out, bitcoin had the whole book. The mean gross exposure is 99.97%.

**Costs and tax.** Each fill pays Coinbase Advanced's fee for its lowest US tier, 0.9% for a taker, as the repository's cost model records it. It also pays half of a proportional spread, which the harness estimates each month from daily highs and lows. The median estimate is 0.99% for bitcoin and 1.42% for ether. The harness caps each fill at a share of the bar's traded volume, and fills the rest at the next bar. The returns in this paper are net of costs and before tax. The harness applies the United Kingdom's tax regime of 2026/27 in its check of the excess over the benchmarks, with open positions not sold at the end. The test assumes an individual who is resident in the UK, with capital gains taxed at 24%.

**The split at the source's date.** The source states no sample end or publication date that the thesis could read. So the spec gives no source dates, and the harness makes no split into in-sample and out-of-sample data. We split the record by hand at the start of 2018, because the cap never closed after 2017.

**The replication and the runs.** The script `scripts/mayer_multiple_study.py` builds the harness's market from the shared local store, with the recorded run's time. It runs the harness's own policy and simulation, and its net daily returns equal the recorded backtest's on each of 3,898 days, to $10^{-6}$. Each other run changes one thing:

- *No cap*: the same rule with a cap that no multiple reaches. It keeps the rule's 200-day warm-up and its quarterly reset.
- *50/50 quarterly*: equal weights in each coin that is listed, reset at the start of each quarter. It holds ether from the first quarter start after its listing, 1 July 2016.
- *1/N daily*: the harness's 1/N benchmark, with equal weights in each listed coin, reset each day. It holds ether from 18 May 2016.
- *Bitcoin*: bitcoin bought and held, the harness's buy-and-hold benchmark.

Each of these runs pays the same costs as the rule. Three of them also run with no fee and no spread, to separate the costs from the rest. No run is recorded as a backtest, so none adds a trial to the family.

**The figures.** Figure 1 moves: it builds the two coins' multiples one year at a time, because the argument is about when the multiple was high and whether a quarter started then. The other figures are still.

## How often did the cap close?

The cap closed at 2 of 83 coin-quarter starts. Figure 1 shows each coin's multiple each week, with the value that the rule read at each quarter's first day. Bitcoin had a multiple at all 43 quarter starts, because its closes start in 2015. Ether had one at 40, from the first quarter of 2017. Only ether's starts of the second and third quarters of 2017 were at or above the cap, at 3.47 and 3.16. Bitcoin's highest multiple at a quarter start was 2.18, at the start of 2021, and its next highest was 2.16, at the start of 2018. So the cap did not leave out bitcoin before either of its two largest falls.

![Figure 1. Each coin's multiple each week, from 2016 to 2026, with the 2.4 cap as a level line. The coins spent 271 coin-days at the cap or above, but only two quarter starts, both ether's in 2017, were above it.](media/multiples.svg)

**Figure 1.** Each coin's close over the mean of its last 200 daily closes, each week, with the cap of 2.4. The dots are the multiples that the rule read at each quarter's first day. The rings mark the two quarter starts at or above the cap. The figure builds one year at a time, and the last frame shows all of them.

The multiple was often above the cap between quarter starts. Bitcoin's multiple was at 2.4 or above on 62 days: 34 in 2017, 3 in 2018, 1 in 2019 and 24 in 2021. Ether's was there on 209 days: 127 in 2017, 23 in 2018 and 59 in 2021. A rule that reads the multiple once a quarter sees few of these 271 days. In January 2018 and in the first half of 2021, both coins passed the cap after a quarter had started, and fell back below it before the next start. The quarterly horizon is part of the rule as registered, so this is not a fault of the test. It does mean that this test is of a quarterly gate, not of the Mayer Multiple as a daily signal.

## Did the cap help in the quarters it closed?

The cap cost the rule money in both quarters that it closed. Table 1 gives each coin's return and each run's return in the quarters of 2016 and 2017. In the second quarter of 2017, ether rose 418.9% and bitcoin rose 121.9%. The rule had left ether out, so it earned 113.0%, whereas the rule with no cap earned 265.0%. In the third quarter, ether rose 15.3% and bitcoin rose 81.3%. The rule held bitcoin alone and earned 81.3%, against 46.5% with no cap. Over the two quarters together, the rule grew 1 to 3.86 and the rule with no cap grew 1 to 5.35. The thesis named a refutation in advance: that the quarters which the cap left out would earn more than bills. Ether earned far more than bills in both.

**Table 1.** Each quarter of 2016 and 2017, and the first of 2018. The multiples are those read at the quarter's first day. A dash means that the coin had fewer than 200 closes, or no close, at that time. The coin returns are close to close over the quarter. The runs' returns are net of costs.

| Quarter | Bitcoin's multiple | Ether's multiple | Bitcoin | Ether | Rule | No cap | 50/50 quarterly | 1/N daily |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2016 Q2 | 1.14 | – | 62.4% | – | 60.5% | 60.5% | 60.5% | 21.9% |
| 2016 Q3 | 1.47 | – | −9.2% | 7.1% | −9.2% | −9.2% | 0.6% | −1.4% |
| 2016 Q4 | 1.11 | – | 61.3% | −38.1% | 61.3% | 61.3% | 11.4% | 0.1% |
| 2017 Q1 | 1.47 | 0.73 | 10.0% | 519.9% | 240.4% | 240.4% | 262.6% | 170.6% |
| 2017 Q2 | 1.27 | **3.47** | 121.9% | 418.9% | 113.0% | 265.0% | 264.8% | 246.0% |
| 2017 Q3 | 1.70 | **3.16** | 81.3% | 15.3% | 81.3% | 46.5% | 46.5% | 42.8% |
| 2017 Q4 | 1.70 | 1.49 | 206.7% | 150.3% | 173.9% | 177.2% | 177.2% | 182.2% |
| 2018 Q1 | 2.16 | 2.15 | −49.4% | −50.2% | −49.9% | −49.9% | −49.9% | −50.2% |

The rule with no cap and the 50/50 quarterly book differ in 2016 and in the first quarter of 2017. In 2016 the rule could not read ether's multiple, so it held bitcoin alone. That helped in the fourth quarter, when bitcoin rose 61.3% and ether fell 38.1%. In the first quarter of 2017, the rule bought ether for the first time, and the harness's volume cap spread the purchase over three days. Ether rose 519.9% in that quarter, so the delay cost the rule part of the gain. From the fourth quarter of 2017 on, the two runs hold the same weights, and from 2018 the rule is the 50/50 quarterly book. The first quarter of 2018 shows what the cap was meant to avoid: both coins lost about half their value. Both started that quarter at 2.15 to 2.16, below the cap, so the rule held them.

## Where did the excess over 1/N come from?

The rule's excess over the harness's 1/N comes from its quarterly reset and its warm-up, not from its cap. Figure 2 shows the growth of 1 in the rule, the rule with no cap, and the two 1/N books. Table 2 gives their measures. The rule grew 1 to 305, a return of 70.9% a year, with a Sharpe ratio over bills of 1.07 $\pm$ 0.31. The rule with no cap grew 1 to 428, at 76.4% a year, with a Sharpe ratio of 1.11. The 50/50 quarterly book grew 1 to 348, with a Sharpe ratio of 1.08. The harness's 1/N grew 1 to 109, at 55.1% a year, with a Sharpe ratio of 0.94. So the rule beats 1/N daily and bitcoin bought and held, but it trails the two books that reset when it does.

![Figure 2. The growth of 1 on a log scale for the rule, the rule with no cap, the 50/50 quarterly book and the harness's daily 1/N, from 2016 to 2026. The rule with no cap ends highest and the daily 1/N lowest.](media/growth.svg)

**Figure 2.** The growth of 1, net of costs and before tax, each week, on a log scale. The rule with no cap keeps the rule's warm-up and quarterly reset. The two 1/N books hold each coin from its listing.

**Table 2.** Each run from 2 April 2016 to 3 December 2026, net of costs and before tax, with a year of 365 days. The Sharpe ratios are over bills. The standard errors are Lo's (2002) and are about 0.31 for each.

| Run | Growth of 1 | Return a year | Volatility | Sharpe ratio | Sortino ratio | Maximum drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| The rule | 305 | 70.9% | 73.0% | 1.07 | 1.63 | 88.0% |
| The rule with no cap | 428 | 76.4% | 74.0% | 1.11 | 1.70 | 88.0% |
| 50/50, reset each quarter | 348 | 73.0% | 74.6% | 1.08 | 1.66 | 88.0% |
| 1/N, reset each day (the harness's) | 109 | 55.1% | 73.3% | 0.94 | 1.42 | 88.7% |
| Bitcoin bought and held | 125 | 57.1% | 66.9% | 0.98 | 1.51 | 83.8% |

Figure 3 splits the rule's ending wealth over the harness's 1/N into three steps. Each step is the ratio of two runs that differ in one part of the design, and the three ratios multiply to the whole, 2.81. The quarterly reset is worth 3.21: the 50/50 quarterly book over the daily 1/N. The 200-day warm-up is worth 1.23: the rule with no cap over the 50/50 quarterly book. The cap is worth 0.71: the rule over the rule with no cap. So the cap removed about 29% of the wealth that the rest of the design had earned.

![Figure 3. The rule's ending wealth over the harness's 1/N, split into three steps: a quarterly reset gives 3.21 times, the warm-up 1.23 times, and the cap 0.71 times.](media/attribution.svg)

**Figure 3.** Each step's ratio of ending wealth, net of costs and before tax, on a log scale. The ratios multiply to the rule's ending wealth over the harness's 1/N.

The quarterly reset's step has two parts, costs and the path of the weights. With no fee and no spread, the 50/50 quarterly book grew 1 to 396 and the daily 1/N grew 1 to 213. So before costs the quarterly reset is worth 1.86, a log gap of 0.62 of the 1.17 after costs. The rest, a log gap of 0.55, is the daily book's costs. The daily 1/N pays 6.3% of its capital a year in costs, which take 8.1% of its Sharpe ratio before costs. The rule pays 1.3% a year, which takes 1.6% of its Sharpe ratio. The gap before costs fits a daily reset that sells the coin which has just risen, while returns persist over days. Table 1 shows the largest case. In the second quarter of 2016, the daily 1/N bought ether at its listing on 18 May and reset to it each day, and it earned 21.9% against bitcoin's 62.4%.

The warm-up's step comes from 2016. The rule could not read ether's multiple before December 2016, so it held bitcoin alone in the third and fourth quarters of 2016, whereas the 50/50 quarterly book held both. In the fourth quarter, bitcoin rose 61.3% and ether fell 38.1%. The harness's 1/N holds each coin from its listing, so it held ether in that fall too. The harness's warning for this unit says so: its buy-and-hold benchmark holds bitcoin only, and its 1/N holds ether from its listing. The warm-up is a property of a 200-day window on a coin with a short history, not a skill of the rule.

The record that this paper read gives a 1/N Sharpe ratio of 0.97, not the 0.94 of Table 2. That record gave the strategy's Sharpe ratio over bills, but 1/N's on the raw returns. Over bills, the 1/N run's Sharpe ratio is 0.94. Issue #2015 fixed the harness, and the rerun record gives 0.94. The verdict's excess check reads the runs' returns, not this number, so the fix did not change the verdict.

## Did the rule differ from its benchmarks after 2017?

From 2018 the rule was a 50/50 quarterly book of the two coins. Table 3 gives each run over 2016–2017 and over 2018–2026. In 2018–2026 the rule, the rule with no cap and the 50/50 quarterly book have the same returns, to rounding. They grew 1 to 3.59, at 15.4% a year, with a Sharpe ratio of 0.53 $\pm$ 0.33 and a drawdown of 88.0%. Bitcoin bought and held grew 1 to 3.81, with a Sharpe ratio of 0.52. The daily 1/N grew 1 to 2.39, with a Sharpe ratio of 0.46. So every difference between the rule and the books that reset each quarter comes from the first 21 months of the record.

**Table 3.** Each run in two periods, net of costs and before tax. The periods split at 1 January 2018, after the cap's last closure. The drawdowns are within each period.

| Run | 2016–2017: growth of 1 | Sharpe ratio | Maximum drawdown | 2018–2026: growth of 1 | Sharpe ratio | Maximum drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| The rule | 85.0 | 3.57 | 36.3% | 3.59 | 0.53 | 88.0% |
| The rule with no cap | 119.3 | 3.62 | 50.8% | 3.59 | 0.53 | 88.0% |
| 50/50, reset each quarter | 97.1 | 3.40 | 50.8% | 3.59 | 0.53 | 88.0% |
| 1/N, reset each day | 45.5 | 3.02 | 47.2% | 2.39 | 0.46 | 88.7% |
| Bitcoin bought and held | 32.8 | 2.94 | 36.3% | 3.81 | 0.52 | 81.4% |

In 2016–2017 the cap did lower the drawdown. The rule's worst fall in those two years was 36.3%, against 50.8% for the rule with no cap, because it held bitcoin alone while ether rose and fell in 2017. But it also cost the rule 29% of its ending wealth over the same months. Its Sharpe ratio, 3.57, was a little below the rule with no cap's 3.62. The cap did not help in the fall that followed. In 2018–2026 the rule's largest fall was 88.0%, the same as that of each book that resets each quarter.

## How sure are the comparisons?

None of the rule's comparisons with the books that reset each quarter is distinguishable from zero. We bootstrapped the difference between the rule's Sharpe ratio and each benchmark's, with circular blocks of 30 days, 5,000 replicates and seed 0, and the same days for both runs in each replicate. Table 4 gives the results. Against the rule with no cap, the difference is −0.04, with a 95% interval from −0.18 to 0.07. Against the 50/50 quarterly book, it is −0.01, from −0.16 to 0.12. Against the harness's 1/N, it is 0.13, from −0.03 to 0.29, and 5.0% of the replicates are at or below zero. Against bitcoin, it is 0.09, from −0.21 to 0.44.

**Table 4.** The rule's Sharpe ratio over bills less each benchmark's, with a circular-block bootstrap of 30-day blocks, 5,000 replicates and seed 0.

| Against | Difference | 2.5% | 97.5% | Replicates at or below 0 |
| --- | --- | --- | --- | --- |
| The rule with no cap | −0.04 | −0.18 | 0.07 | 70.0% |
| 50/50, reset each quarter | −0.01 | −0.16 | 0.12 | 52.1% |
| 1/N, reset each day | 0.13 | −0.03 | 0.29 | 5.0% |
| Bitcoin bought and held | 0.09 | −0.21 | 0.44 | 29.5% |

The verdict's checks compare the rule with its benchmarks in other ways. The DSR is 1.000 over one trial, StepM rejects a zero alpha, and the mean excess over the worse of the two benchmarks, after costs and tax, is 0.000205 a day. Those checks test whether the rule beats its benchmarks, and it does beat the daily 1/N. They do not ask which part of the rule earns the excess, which is the question of this paper.

## How sensitive is the cap to its two parameters?

The cap's effect changes sign with the few quarters that it closes. Figure 4 shows the rule's ending wealth over the same window with no cap, for 7 caps from 2.0 to 3.5 and 5 windows from 100 to 300 days. Each cell keeps its window's warm-up on both sides, so only the cap differs. These 35 runs are a diagnostic. None is recorded, so none is a trial, and none would be a fair choice after seeing this grid.

![Figure 4. A grid of 5 windows by 7 caps. A cap beat no cap in 4 cells, lost in 26 and closed nothing in 5.](media/grid.svg)

**Figure 4.** Each cell gives the ending wealth of the rule with that cap and window over the same window with no cap, net of costs and before tax, and the number of coin-quarter starts that the cap closed. The registered cell, a window of 200 days and a cap of 2.4, is outlined.

A cap beat no cap in 4 of the 35 cells, lost in 26, and closed nothing in 5. Every cell that closes only ether's quarters of 2017 loses, at ratios of 0.57 to 0.75. The four cells that win, at ratios of 1.44 to 1.93, close more starts. Each of them leaves out one or both coins at the start of 2018, and at least one quarter in 2021. Those are the falls that the thesis wanted to avoid. A cap of 2.0 at the registered window wins, at 1.59, and a cap of 2.2 at the same window loses, at 0.68, because both coins started 2018 at 2.15 to 2.16. Leaving out the start of 2018 is not enough alone. A cap of 2.4 at a window of 250 days and a cap of 2.2 at a window of 300 days also close it, and still lose. With two coins and a quarterly gate, no value of the cap in this range can be told from luck.

## What do costs, fills and factors show?

Costs are a small part of the rule's result. The rule resets four times a year, so its turnover is 0.21% a day, and it pays 1.3% of its capital a year in fees and spreads. Before costs it grew 1 to 350, with a Sharpe ratio of 1.09, against 305 and 1.07 after them. The harness's trading-speed check reports that costs take 2% of the Sharpe ratio before costs, within the limit of a third that it applies.

The volume cap cut the rule's fills of ether in 2017. At the start of 2017, the book of about \$235,000 reached its ether weight of a half only on the third day: its weight was 0.21 on the first day and 0.46 on the second. At the start of the second quarter, with about \$800,000, the sale of ether took one extra day, and the book held a quarter of its value in ether on top of a full weight in bitcoin for that day. At the start of the fourth quarter, with about \$3.1 million, the purchase of ether took one extra day. These are the harness's capital and fills, not a live account's. They show that Coinbase's ether market in 2017 was thin, and that a book of a few million dollars took days to move. At the start of 2018, with about \$8.5 million, both fills completed on the first day. The rule trades four times a year, so capacity is not likely to limit it at the size of a private book.

The stock-market factors explain almost none of the rule's return. We take the fits from the record (#1842), on the 2,639 days on which the Fama–French factors are published. On the Fama–French five factors with momentum, the factors explain 9.9% of the variance. The rule's loading on the stock market is 1.01 ($\pm$ 0.17), and on profitability it is −0.67 ($\pm$ 0.18). Its alpha after the factors is 71% a year ($\pm$ 22%). Carhart's four factors give a market loading of 1.07 ($\pm$ 0.16) and an alpha of 70% a year ($\pm$ 22%). The alpha is the coins' own return, which the stock factors do not span. It is not evidence for the cap, because the rule with no cap has the same exposure.

## What must a paper trade show?

A paper trade cannot test the cap in a useful time. The cap closed at 2 of 83 coin-quarter starts in ten years. A forward test with the same rate would wait about five years for one closure, and one closure cannot show whether the cap helps. Until a coin starts a quarter above 2.4, the rule is the 50/50 quarterly book, and the paper trade measures that book.

The paper-trading-length paper gives the length that a Sharpe ratio needs. A one-sided test at 5% with 80% power needs about $(z_{0.95} + z_{0.80})^2 / S^2$ years, where $S$ is the true yearly Sharpe ratio over bills. At the record's 1.07, that is 5.4 years, and at half of it 21.6 years. But the record's Sharpe ratio comes mostly from 2016–2017. At the 0.53 of 2018–2026, a forward test needs 22.4 years. Even then, it would test the two coins held in equal shares, which the 50/50 quarterly book already gives without the cap.

The paper trade should therefore check what can be checked. First, the rule's orders must match the backtest's on the same data, each quarter. Second, it should record the multiple that the rule reads at each quarter start, and the days between starts on which either coin is above the cap. That gives a count of missed episodes, which this paper found to be large. Third, it should report the rule beside the rule with no cap, so that a closure, when one comes, shows its effect directly. A paper trade of one year shows four decisions, and probably no closure.

Two results would refute the cap. The first is a closure after which the coin left out earns more than bills over its quarter, as both closures in 2017 did. The second is a quarter in which a coin loses half its value after it starts below the cap and passes it within the quarter, as ether did in the first quarter of 2018. That would show that a quarterly reading misses the episodes that the cap is meant to catch.

## Discussion

The verdict "paper trade" holds by the harness's rules, and the rule did beat its recorded benchmarks after costs and tax. But the parts of the rule that earned the verdict are not the parts that the thesis names. The quarterly reset and the warm-up earned the excess over the daily 1/N. The cap took back 29% of the wealth that they earned. The strategy's own write-up named the cap's two losing quarters. It traced the excess to ether's early start, which this paper finds is the smaller part. The larger part is that the harness's 1/N resets each day, at a cost of 6.3% a year, against coins whose returns persisted over days in 2016 and 2017.

This has a lesson for the harness's benchmarks. A strategy that trades each quarter is compared with a benchmark that trades each day. For two coins that trend, with spreads of about 1%, the benchmark's costs and its path both favour the strategy. A benchmark that resets on the strategy's own horizon would remove that advantage. The harness already runs buy and hold on the strategy's days and costs. It could also run 1/N on the strategy's own horizon. We have not opened an issue for that, because the change would change the excess check of each unit with two or more tickers, and that is a decision for the protocol.

Other explanations of the result fit worse. The cap could have worked through its lower drawdown in 2017. But the rule's lower drawdown in 2016–2017 came at a cost of 29% of its wealth, and its Sharpe ratio in those years was a little below the uncapped rule's. The warm-up could be counted as part of the rule's skill. But it comes from a short history, and it is gone once each coin has 200 closes. The quarterly reset could be counted as the rule's skill. But it is a property of the horizon, not of the multiple, and the 50/50 quarterly book has it with no signal at all.

The result agrees with the thesis's own caution, that a pass on so few closed quarters is weak evidence. It does not refute the Mayer Multiple as a daily signal, or as a guide to when to buy rather than when to hold. The daily multiple passed 2.4 on 271 coin-days. A daily version of this rule would be a different trial, with its own costs and its own few episodes.

## Limitations

- **Two coins and two closures.** The whole effect of the cap rests on two coin-quarters of ether in 2017. No statistic on this sample can show whether the cap helps.
- **The source not read.** The Mayer Multiple's page redirects to a chart, so the original rule, its sample and its dates are not known to us. The one paper that the write-up cites for bubble dates is retracted, so no dated set of bubbles is compared with the cap's closures here.
- **Survivors.** Bitcoin and ether were chosen in 2026, after they survived. A cap on the multiple might act differently on coins that rose and then failed.
- **The harness's capital.** The fills in 2017 depend on the harness's starting capital of \$100,000 and on its volume cap. A larger or smaller book would have filled ether on other days, which changes the first quarters of 2017.
- **The cost model.** The fee is Coinbase's lowest US tier today, and the spreads are estimates from daily highs and lows. Both are larger than many traders pay now, and both are uncertain for 2016 and 2017. The daily 1/N's costs, and so the size of the quarterly reset's step, depend on them.
- **The split after the fact.** The split at the start of 2018 was chosen after seeing that the cap never closed later. It describes the record, and it is not a test.
- **Serial correlation and fat tails.** The Sharpe ratios scale daily ratios by $\sqrt{365}$, which assumes independent returns. The harness warns that the lower tail exponent of the rule's returns is 2.74 $\pm$ 0.20, so errors based on kurtosis may not hold.

## Conclusion

The rule's verdict "paper trade" does not come from its cap on the Mayer Multiple. The cap closed twice in ten years, both times on ether in 2017, and both times the coin that it left out earned far more than bills. The same rule with no cap would have ended with 40% more wealth. The rule beat the harness's 1/N because it reset its weights each quarter rather than each day, and because its 200-day window kept it out of ether in late 2016. From 2018 the cap never acted, and the rule was a 50/50 book of bitcoin and ether. A paper trade can check that the rule runs as specified. It cannot test the cap until a coin starts a quarter above 2.4, and on the record so far that is rare.

## References

- Ammann, M., Burdorf, T., Liebi, L. J., & Stöckl, S. (2022). *Survivorship and delisting bias in cryptocurrency markets*. Working paper, University of St. Gallen. [alexandria.unisg.ch](https://www.alexandria.unisg.ch/handle/20.500.14171/108037).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Cong, L. W., Li, X., Tang, K., & Yang, Y. (2023). *Crypto wash trading*. Management Science, 69(11), 6427–6454. [doi.org/10.1287/mnsc.2021.02709](https://doi.org/10.1287/mnsc.2021.02709).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Kritzman, M., Page, S., & Turkington, D. (2010). *In defense of optimization: The fallacy of 1/N*. Financial Analysts Journal, 66(2), 31–39. [doi.org/10.2469/faj.v66.n2.6](https://doi.org/10.2469/faj.v66.n2.6).
- Liu, Y., Tsyvinski, A., & Wu, X. (2022). *Common risk factors in cryptocurrency*. Journal of Finance, 77(2), 1133–1177. [doi.org/10.1111/jofi.13119](https://doi.org/10.1111/jofi.13119).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). *Time series momentum*. Journal of Financial Economics, 104(2), 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Reproduce

The coins' daily closes are on the project's Modal Volume, under `observations/coinbase-exchange/`. The study reads them, with the bills, from the shared local cache that `scripts/backtest.py` fills.

```bash
uv run python scripts/backtest.py crypto-mayer-multiple   # the recorded run
uv run python scripts/mayer_multiple_study.py             # results.jsonl
uv run python scripts/paper_figures.py                    # the figures
```

The study stops if its net run differs from the recorded backtest by more than $10^{-6}$ on any day, or if any run is on other days. The bootstrap uses 5,000 replicates with seed 0. The grid's 35 runs are not recorded, so they add no trial.

### The models used

Claude Opus 5.5 ran the study, wrote this paper and drew its figures, from the strategy that an earlier session of the same model proposed and tested. A separate session of the same model reviewed the citations.

## Addenda

### 2026-12-11

**The verdict is now "candidate" (#1422, #2591).** #1422 changed the harness's buy and hold. It now buys each ticker at its first close, and gives each listed ticker an equal share of the book. The verdict's benchmark for this rule is therefore the two coins, reset to equal shares each quarter, with ether bought when it lists. That is close to the rule with no cap, which this paper found to be the source of the old verdict. On the rerun of 2026-12-10 (April 2016 to December 2026, 3,904 days, one trial), the rule's Sharpe ratio is 1.06 against the benchmark's 1.04. Its mean excess over the benchmark after costs and tax is −0.000026 a day, and StepM no longer rejects a zero alpha at a 10% family-wise error. The DSR is still 1.000. Two checks fail, so the verdict is "candidate".

This agrees with the paper. The cap closed twice in ten years, and the excess over the old 1/N came from the quarterly reset and the warm-up of 2016, not from the cap. A benchmark with the same reset and the same listing dates leaves the cap as the only difference, and the cap did not earn an excess. The text above did not change. Its statements about the verdict "paper trade" describe the record that it read.

The strategy stays `prelive`. Its status does not follow its verdict label (`registry/README.md`): the hourly tick still pulls its data, and it can still enter the pool that the climb chooses from. The section *What must a paper trade show?* still says what a forward run can check. It cannot test the cap until a coin starts a quarter above 2.4.
