# Half Size in Bitcoin and Ether After the Dollar Rises: The Gate, Not the Exposure, Earned the "Paper Trade" Verdict

Earlier work reports that a strong dollar tightens global bank leverage and risk-taking. We test a quarterly rule that holds bitcoin and ether in equal shares, at full size after the Federal Reserve's broad dollar index fell over its last 63 daily values, and at half size after it rose. From October 2015 to December 2026, net of trading costs, the rule grew 1 to 1,205, with a Sharpe ratio over bills of 1.33 and a maximum drawdown of 78%. The repository's harness gives it the verdict "paper trade". The rule's mean exposure is only 74%, so it could have earned that verdict from its size alone. We therefore compare it with a control that holds the same book at the same mean size each quarter, with no gate. The control grew 1 to 315, with a Sharpe ratio of 1.15. The gate's gain in the Sharpe ratio, 0.18, has a 95% bootstrap interval from −0.01 to 0.38. Only 1.1% of 2,000 random gates with the same count of half-size quarters reach the rule's Sharpe ratio, and none of the 44 gates shifted in time does. The two coins returned 53% a quarter on average after the dollar fell and 9% after it rose (Welch t = 2.1). The gap is positive in both halves of the record, and the gate beats a flat book of the same mean size at each half size from 0 to 0.75. The evidence is in-sample, from 45 quarters and three trials of one family. A paper trade can check the rule's orders, but it cannot test the gate's edge in a useful time: at the measured gain, that needs over a century of quarters.

**Status:** Published 2026-12-09. Changes since are in the addenda at the end.

## Introduction

Investors who take risk and use leverage hold much of the supply of bitcoin and ether. If the supply of dollar credit drives their demand, then the price of the dollar may say something about the coins' next quarter. A body of work on the "risk-taking channel" of the dollar finds that a stronger dollar goes with less dollar lending by global banks and with wider deviations from covered interest parity. That work does not test crypto. The question is whether a quarterly reading of the dollar separates good quarters for the coins from bad ones, by enough to pay for a trading rule.

The rule tested here is [`crypto-dollar-rising-half`](https://open-familyoffice.com/strategies/crypto-dollar-rising-half.html), from this repository's registry. It is the third member of a family. The first member, `crypto-dollar-falling`, held the two coins only after the dollar fell, and held bills otherwise. The second added a trend condition on each coin, which entered the quarters after a peak. This third member drops the trend condition, and holds half of the book after the dollar rose, in place of none. Its recorded backtest gives it the verdict "paper trade". That verdict lets a strategy run forward on live data with no money at risk. The project's rule is that each strategy with that verdict gets a paper, which states the claim, the test, and what paper trading must show before any capital goes in. This paper is that record.

A rule that holds a volatile asset at three quarters of full size on average can beat its benchmarks because of the size alone, or because of how the size is spread across the quarters. The strategy's own write-up names this problem. The parent, at 49% exposure, has almost the same Sharpe ratio, and the harness does not separate the dollar gate from the quarterly reset of the two coins' weights. The main question of this paper is therefore whether the gate beats the same exposure with no gate.

The contributions are these:

- A replication of the recorded backtest from the harness's own market, policy and simulation, which matches the record on each of 4,086 days.
- A control that holds the rule's own book at its mean size each quarter, with no gate, and a split of the rule's excess over bitcoin into the gate, the size and the book.
- The mean return of the full-size book in the quarters after the dollar rose and after it fell, with a permutation test, a test by shifts in time, and a test that leaves out each quarter.
- The rule against 2,000 random gates and 44 shifted gates with the same count of half-size quarters.
- The rule's result at other half sizes, in each half of the record, and after costs, with its factor loadings, and what a paper trade can show.

The paper bears on research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks what the strategies with the verdict "paper trade" have found.

## Related work

The rule's mechanism comes from Avdjiev et al. (2019). They argue that the value of the dollar acts as a barometer of risk-taking capacity in capital markets, through the balance sheets of banks. When the dollar strengthens, borrowers outside the United States who owe dollars look weaker. Then cross-border bank lending in dollars grows more slowly, and deviations from covered interest parity widen. They test this on cross-border bank flows, the cross-currency basis and the equity prices of international banks, from 2002 to 2015, not on crypto. Our description follows their working paper, revised in July 2017. So the step from their result to a quarterly gate on two coins is ours. Gârleanu and Pedersen (2011, [review](../../docs/literature/margin-based-asset-pricing.md)) give a related account, in which funding constraints raise the return that investors require on assets with high margins. A leveraged holder of crypto is such an investor, but we do not test their model here.

The gate reads the last quarter's change in the dollar to set the next quarter's size. That use rests on some persistence in the dollar's moves at a horizon of months. Moskowitz et al. (2012, [review](../../docs/literature/time-series-momentum.md)) find that the past 12 months' return of a futures contract, currencies included, predicts its next month's return. Menkhoff et al. (2012, [review](../../docs/literature/currency-momentum.md)) find momentum across currencies, but that result ranks currencies against each other, so it does not bear on the persistence of the broad dollar index. We do not test the dollar's persistence. The circular-shift test in this paper keeps the gate's own persistence, so it does not depend on it.

Crypto returns have factors of their own. Liu et al. (2022, [review](../../docs/literature/crypto-risk-factors.md)) find that three factors built from the coins themselves, the crypto market, size and momentum, price the cross-section of weekly crypto returns. This paper reports the stock-market factors only because the harness records them, and does not fit the coins' own factors.

This paper follows two earlier papers in the repository on the same two coins and venue. [A trend condition that random gates match](../crypto-vol-managed-trend/README.md) compares a gated rule with random gates that close as often, and finds that 36% of them do at least as well. It concludes that a revision should be judged against its parent. [The paper on `crypto-mayer-multiple`](../crypto-mayer-multiple/README.md) finds that a verdict of "paper trade" came from a quarterly reset of the weights, not from the rule's signal. This paper applies both lessons. It compares the gate with random gates, with its parent, and with a control that has the same reset and the same mean size.

The benchmark question has a literature of its own. DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) find that, out of sample, a portfolio with equal weights in each asset usually has a higher Sharpe ratio than portfolios that are optimised on estimated means and covariances. That is why the harness reports equal weights, called 1/N, beside each strategy with two or more tickers. Two coins chosen in 2026 are survivors. Ammann et al. (2022, [review](../../docs/literature/crypto-survivorship-bias.md)) find that a third of the coins that traded from 2014 to 2021 left the market. Bitcoin and ether were among the largest coins by value through the sample, so the bias of this test is in the choice of the two, not in delisted coins.

The repository's evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)), and the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)). [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of forward test that a Sharpe ratio needs.

## Method

**Terms.** A day's *excess return* is the book's return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times $\sqrt{365}$, because crypto trades on every day of the year. Its standard error is Lo's (2002) error for independent, normal returns. The scaling by $\sqrt{365}$ also assumes independent returns, and Lo shows that serial correlation can make such a scaling overstate the yearly ratio. The *Sortino ratio* divides the mean excess return by the standard deviation of the returns below the bills. The *maximum drawdown* is the largest fall of wealth from a past peak. *Turnover* is the mean of the summed absolute changes in the weights, each day. The *mean gross exposure* is the mean, over the days, of the summed absolute weights of the coins. A *quarter's state* is "rose" when the dollar index rose over the window that the rule reads at the quarter's first day, and "fell" otherwise.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict "paper trade" needs a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). It also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, and a positive mean excess return over the benchmark after costs and tax. *Look-ahead bias* is the use of data that was not public at the time of the trade. The harness plants an oracle that reads the future, and fails the run if it does not catch the oracle. *Data snooping* is the choice of a rule after tests of many rules on the same data. The DSR allows for it by counting the trials of the strategy's family. *In-sample* data is the data that the rule's source could have seen, and *out-of-sample* data came later.

**The market and the data.** The rule trades `BTC-USD` and `ETH-USD` on Coinbase Exchange, from daily closes. Coinbase holds New York's BitLicense, and Cong et al. (2023, [review](../../docs/literature/crypto-wash-trading.md)) find no sign of wash trading on the regulated exchanges in 2019. The dollar is FRED's nominal broad U.S. dollar index, `DTWEXBGS`, which the Federal Reserve publishes on business days. The rule reads the last value that was public at each bar. The sample runs from 2 October 2015 to 8 December 2026, 4,086 days and 45 quarters, the last of them in progress. Ether's closes on Coinbase start in May 2016, so the rule held bitcoin alone in its first three quarters.

**The rule.** At the first daily bar of each calendar quarter, the rule reads the dollar index's return over its last 63 values, about one quarter of business days. When that return is at or below zero, the rule holds the two coins in equal shares at full size. When it is above zero, it holds each coin at half its full share, and the rest of the book in bills. The weights then drift until the next quarter. The thesis fixed the window and the half size before the test, with no sweep. The half is the midpoint between the parent's bills and full size.

**The family and its trials.** The rule is the third trial of the `crypto-dollar-falling` family, so the DSR counts three trials. The first two are `crypto-dollar-falling`, which holds bills in place of half, and `crypto-dollar-falling-or-trend`, which adds a 90-day trend condition on each coin. The reruns over three trials leave both at the verdict "candidate". The family tried no other parameter set before this one.

**Costs and tax.** Each fill pays the cost model's fee for Coinbase Advanced and half of a proportional spread, which the harness estimates each month from daily highs and lows. The harness caps each fill at a share of the bar's traded volume, and fills the rest at the next bar. The returns in this paper are net of costs and before tax. The harness applies the United Kingdom's tax regime in its check of the excess over the benchmark, with open positions not sold at the end. The test assumes an individual resident in the UK.

**The split at the source's date.** No source tests this rule on crypto. Avdjiev et al. (2019) give the mechanism, and the strategy's spec therefore names no source. So the harness makes no split into in-sample and out-of-sample data, and the whole record is in-sample for the family. The mechanism's own evidence ends in 2015, so in time this record is after it, although no one tested the rule on crypto before the family did. We split the record by hand at the start of 2020, into 17 quarters before and 28 after, to see whether the result rests on the early years.

**The replication and the runs.** The script `scripts/dollar_rising_half_study.py` builds the harness's market from the shared local store, with the recorded run's time. It runs the harness's own policy and simulation. Its net daily returns equal the recorded backtest's on each of 4,086 days, to $10^{-6}$. It keeps the rule's target weights at each quarter's first day, and splits each into a full-size book and a size. Each other run holds the same full-size book at another size, so only the size of each quarter differs:

- *The control*: the rule's mean gross exposure, 74.4%, in each quarter. Its own mean exposure is 75.8%, because the coins' weights drift up as they rise.
- *Full size*: 100% in each quarter.
- *The parent's gate*: 0% after the dollar rose, and 100% after it fell.
- *The inverted gate*: 50% after the dollar fell, and 100% after it rose.

The study also runs the harness's 1/N benchmark, which resets equal weights in each listed coin each day, and bitcoin bought and held, the verdict's benchmark. Every run pays the same costs as the rule. No run is recorded as a backtest, so none adds a trial to the family.

**The tests.** The block bootstrap draws circular blocks of 30 days, with 5,000 replicates and seed 0, and takes the same days for both runs in each replicate. It gives percentile intervals, not the studentized intervals that Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) recommend for a difference of Sharpe ratios, so its intervals may be too narrow. The permutation test shuffles the quarters' states 2,000 times with seed 0, and keeps the count of each state. The shift test moves the sequence of states by 1 to 44 quarters, so it keeps the runs of rises and falls. The placebo runs the harness on 2,000 random orders of the states, with seed 1, and on the 44 shifted orders.

**The figures.** Figure 1 moves: it adds the quarters one year at a time, then each state's mean, because the argument is about whether the quarters after a rise of the dollar differ from the others. The other figures are still.

## Did the coins do worse after the dollar rose?

The two coins did much worse, on average, in the quarters after the dollar rose. Figure 1 shows the return of the full-size book in each of the 45 quarters. In the 22 quarters after the dollar fell, the mean return was 53.4%, and the median 46.2%. In the 23 quarters after it rose, the mean was 8.7%, and the median −5.9%. The gap in the means is 44.7 percentage points a quarter, with a Welch t of 2.12.

![Figure 1. In the 22 quarters after the dollar fell, the coins returned 53% on average. In the 23 after it rose, 9%. The medians are 46% and −6%.](media/quarters.svg)

**Figure 1.** Each quarter's return on the rule's book of bitcoin and ether at full size, net of costs, on a log scale of growth. Filled dots: quarters after the dollar fell, in which the rule held full size. Rings: quarters after it rose, in which it held half. The level lines give each state's mean. The animation adds one year at a time, then the means.

The quarters are few and their returns are far from normal, so the t-statistic alone is weak evidence. Three other tests agree with it. Of 2,000 random orders of the states, 2.3% give a gap at least as large. The dollar's states come in runs, such as the five rises from the end of 2021 to the end of 2022, and a random order breaks those runs. A shift of the whole sequence in time keeps them. Of the 44 shifts, one gives a gap at least as large, a p-value of 0.044 with the observed order counted. When each quarter is left out in turn, the gap stays between 34.6 points, without the second quarter of 2017, and 56.1 points, without the first quarter of 2017.

The largest single quarter is against the gate. In the first quarter of 2017, after the dollar rose, the full-size book gained 261%, because ether rose about sixfold. The rule held half size and gained 131%. Without that quarter, the gap would be larger. The quarters that favour the gate are of two kinds. The first is the large falls after a rise, such as the first quarter of 2018 (−49.9%) and the second quarter of 2022 (−63.9%). The second is the strong quarters after a fall, such as the second quarter of 2019, the fourth quarter of 2020 and the first quarter of 2021.

## Does the gate beat the same exposure with no gate?

At the same mean size, the gate earned more and had a higher Sharpe ratio than the control. Table 1 sets the rule beside the control, the full-size book, the two other gates and the benchmarks. The rule grew 1 to 1,205, and the control 1 to 315. The rule's Sharpe ratio over bills is 1.33, and the control's 1.15. The two drawdowns are close: 78.1% for the rule and 76.5% for the control. So the gate's gain came from the mean, not from a smaller loss.

**Table 1.** Each run over the whole record, net of costs, before tax: 2 October 2015 to 8 December 2026, 4,086 days. The Sharpe ratio's standard error is 0.30 for each run.

| Run | Growth of 1 | A year | Volatility | Sharpe ratio | Sortino ratio | Max drawdown | Mean exposure |
| --- | --- | --- | --- | --- | --- | --- | --- |
| The rule | 1,205 | 88.5% | 59.5% | 1.33 | 2.09 | 78.1% | 74.4% |
| The control: 74.4% each quarter | 315 | 67.2% | 57.1% | 1.15 | 1.78 | 76.5% | 75.8% |
| Full size each quarter | 553 | 75.8% | 74.1% | 1.10 | 1.69 | 88.0% | 99.9% |
| The parent's gate: bills after a rise | 811 | 81.9% | 53.0% | 1.35 | 2.16 | 75.7% | 48.6% |
| The inverted gate: half after a fall | 35 | 37.5% | 60.1% | 0.79 | 1.21 | 82.6% | 78.0% |
| The harness's 1/N, reset each day | 169 | 58.2% | 73.0% | 0.97 | 1.46 | 88.7% | 100.0% |
| Bitcoin bought and held | 196 | 60.2% | 66.8% | 1.01 | 1.55 | 83.8% | 100.0% |

Figure 2 shows the growth of the rule, the control, the full-size book and bitcoin. The rule pulls away from the control in the strong quarters after a fall of the dollar, such as those of 2017 and of 2020 to 2021, and in the falls of 2018 and 2022. The control and the full-size book have almost the same Sharpe ratio, 1.15 and 1.10, as they should. A Sharpe ratio over bills does not change when a constant scales a book, apart from costs and drift. So a size that is the same in every quarter cannot raise the Sharpe ratio. Only a size that changes with the quarters can.

![Figure 2. At the same mean size, the gate ends at 1205 times its start and the control at 315. The same book at full size ends at 553, and bitcoin at 196.](media/growth.svg)

**Figure 2.** The growth of 1, net of costs, before tax, each week, on a log scale. The control holds the rule's book at the rule's mean exposure each quarter, with no gate. The full-size book holds it at 100%.

The gate's gain is near the edge of what the sample can show. Table 2 gives a block bootstrap of the difference between the rule's Sharpe ratio and each other run's. Against the control, the difference is 0.18, with a 95% interval from −0.01 to 0.38, and 3.2% of the replicates are at or below zero. Against the full-size book, it is 0.22, from 0.02 to 0.44. Against the inverted gate, it is 0.53, from 0.15 to 0.92. Against the parent, it is −0.03, from −0.31 to 0.26. So the data cannot tell the rule from its parent on the Sharpe ratio, although the rule grew 1.5 times as much.

**Table 2.** The rule's Sharpe ratio over bills less each other run's, with a circular-block bootstrap of 30-day blocks, 5,000 replicates and seed 0, and the ratio of their ending wealth.

| Against | Difference | 2.5% | 97.5% | Replicates at or below 0 | Ratio of ending wealth |
| --- | --- | --- | --- | --- | --- |
| The control | 0.18 | −0.01 | 0.38 | 3.2% | 3.83 |
| Full size | 0.22 | 0.02 | 0.44 | 1.5% | 2.18 |
| The parent's gate | −0.03 | −0.31 | 0.26 | 57.7% | 1.49 |
| The inverted gate | 0.53 | 0.15 | 0.92 | 0.4% | 34.1 |
| The harness's 1/N, reset each day | 0.36 | 0.14 | 0.59 | 0.1% | 7.12 |
| Bitcoin bought and held | 0.32 | −0.04 | 0.70 | 4.3% | 6.15 |

## Could a random gate have done as well?

Few random gates did as well as the dollar's gate. Figure 3 shows the Sharpe ratio of the rule's book with its 23 half-size quarters put in a random order, over 2,000 orders. The median is 1.07, below the control's 1.15, and 95% of the orders are below 1.26. Of the 2,000, 1.1% reach the rule's 1.33. On ending wealth over the control, 0.65% reach the rule's ratio of 3.83. Of the 44 orders shifted in time, none reaches the rule's Sharpe ratio, and the highest is 1.26.

![Figure 3. Of 2,000 random gates with the same count of half-size quarters, 1.1% reach the rule's Sharpe ratio of 1.33. None of the 44 gates shifted in time reaches it.](media/placebo.svg)

**Figure 3.** Bars: the Sharpe ratio over bills, net of costs, of the rule's book with its half-size quarters in a random order, over 2,000 orders with seed 1. Ticks below the axis: the same with the rule's own sequence of states shifted by 1 to 44 quarters. The vertical line marks the rule.

This result differs from that of the earlier paper on a trend condition for the same two coins, where 36% of random gates did at least as well. That condition's signal, a coin's last 90 days, had a rank correlation of −0.01 with the next quarter. The dollar's signal separates the quarters by 45 points on average, as the last section showed. The random gates test the timing of the half-size quarters, given their count. They do not test the choice of the window, the half size or the family's earlier trials. The DSR covers the trials, and the next sections look at the size.

## Where did the excess over bitcoin come from?

The rule's ending wealth is 6.15 times bitcoin's. Table 3 splits that ratio into three steps, each a pair of runs that differ in one thing. The steps multiply to the whole. The gate, against the control at the same mean size, gives a factor of 3.83. The size, from the control's 74% to full size, gives a factor of 0.57, because the coins earned far more than bills. The book, two coins reset each quarter against bitcoin alone, gives a factor of 2.82.

**Table 3.** The rule's ending wealth over bitcoin's, split into steps. Each step is the ending wealth of the first run over the second, net of costs, before tax.

| Step | First run | Second run | Ratio of ending wealth |
| --- | --- | --- | --- |
| The gate | The rule | The control | 3.83 |
| The size | The control | Full size | 0.57 |
| The book | Full size | Bitcoin | 2.82 |
| The whole | The rule | Bitcoin | 6.15 |

The third step is not the rule's signal. It comes from ether, which rose more than bitcoin over the sample, and from the quarterly reset of two volatile coins. The earlier paper on `crypto-mayer-multiple` found the same kind of step against a 1/N book that resets each day. The verdict's check of the excess over the benchmark reads bitcoin, because ether lists later. So that check would pass for the full-size book with no gate, as Table 1 suggests. The gate step is the part that the thesis claims, and it is the largest of the three.

## How does the result depend on the half size?

The gate beat a flat book of the same mean size at each size after a rise from 0 to 0.75. Figure 4 shows the Sharpe ratio of the rule's book with sizes of 0, 0.25, 0.5, 0.75 and 1 after a rise, beside the same book held at that run's own mean size in each quarter. A size of 0 is the parent's gate, and a size of 1 is no gate. The gated runs' Sharpe ratios are 1.35, 1.39, 1.33, 1.23 and 1.10. The flat runs' are 1.17, 1.16, 1.15, 1.13 and 1.10. These five runs are a diagnostic, not trials, and none would be a fair choice after seeing them.

![Figure 4. At each size below full, the gate's Sharpe ratio is above that of a flat book of the same mean size, by 0.10 to 0.23.](media/sizes.svg)

**Figure 4.** The Sharpe ratio over bills, net of costs, of the rule's book with the given size after a rise of the dollar, and of the same book at its mean size each quarter, with no gate. The registered size, 0.5, has the larger dot.

The Sharpe ratio is almost flat from a size of 0 to 0.5, and then falls. So the half size did not add to the Sharpe ratio over the parent's bills. It added to the mean: the rule's 88.5% a year is above the parent's 81.9%. The rule's thesis expected this. A smaller size after a rise trades mean for a better ratio, and the choice between them is a choice of risk, not a test of the signal.

## Did the result hold in both halves of the record?

The gate's gain is in both halves of the record. Table 4 gives each run in 2015–2019 and in 2020–2026, and Table 5 gives the gap between the states. In the first half, the rule's Sharpe ratio is 1.74 against the control's 1.59. In the second, it is 1.02 against 0.82. The gap in the quarterly means is 57.9 points in the first half, over 17 quarters, and 38.2 points in the second, over 28. Only the second is clear of chance on the permutation test, with a p-value of 0.016 against 0.13 in the first half.

**Table 4.** Each run's yearly return, Sharpe ratio and maximum drawdown in each half of the record, net of costs, before tax.

| Span | Run | A year | Sharpe ratio | Max drawdown |
| --- | --- | --- | --- | --- |
| 2015–2019 | The rule | 162.2% | 1.74 | 78.1% |
| 2015–2019 | The control | 130.0% | 1.59 | 76.5% |
| 2015–2019 | The parent's gate | 128.6% | 1.66 | 75.7% |
| 2015–2019 | Bitcoin | 122.0% | 1.41 | 83.8% |
| 2020–2026 | The rule | 54.0% | 1.02 | 66.6% |
| 2020–2026 | The control | 37.5% | 0.82 | 62.1% |
| 2020–2026 | The parent's gate | 58.2% | 1.14 | 67.3% |
| 2020–2026 | Bitcoin | 31.2% | 0.71 | 76.7% |

**Table 5.** The full-size book's mean quarterly return after a fall and after a rise of the dollar, in each half of the record and over the whole, with the gap and its tests.

| Span | Quarters, fell and rose | Mean after a fall | Mean after a rise | Gap | Welch t | Permutation p |
| --- | --- | --- | --- | --- | --- | --- |
| 2015–2019 | 8 and 9 | 82.5% | 24.6% | 57.9 points | 1.20 | 0.134 |
| 2020–2026 | 14 and 14 | 36.7% | −1.5% | 38.2 points | 2.26 | 0.016 |
| All | 22 and 23 | 53.4% | 8.7% | 44.7 points | 2.12 | 0.023 |

We chose the split at 2020 for this paper, after the strategy's write-up showed the whole record. It is not a test out of sample, because the family's thesis saw the same years. It shows only that the result does not rest on 2017 alone.

## What do costs, drawdowns and factors show?

Costs are a small part of the result. The rule changes size often, so its turnover is 0.43% of the book a day, against 0.16% for the control. It pays 2.6% of its capital a year in fees and spreads, against 1.1% for the control. Costs take 3.1% of its Sharpe ratio before costs, and the harness's trading-speed check passes. The cost model's spreads are estimates from daily highs and lows, and the strategy's spec lists quoted spreads as data it wants.

The gate did not prevent large drawdowns. The rule's maximum drawdown, 78.1%, came in 2018, and its drawdown from 2020 to 2026 was 66.6%. Both are close to the control's. Half of a coin's book still falls by half of a crash. The gate cut the losses of 2018 and 2022 because those years' falls came after rises of the dollar. The fall of the fourth quarter of 2018 came after a fall of the dollar, and the rule took it at full size. The harness also warns that the lower tail exponent of the rule's returns is 2.35 $\pm$ 0.16. So the Sharpe ratio's errors, which assume finite kurtosis, may be too small.

The stock-market factors explain little of the rule's return. We take the fits from the record, on the 2,786 days on which the Fama–French factors are published. On the Fama–French five factors with momentum, the factors explain 6.8% of the variance. The rule's loading on the stock market is 0.71 ($\pm$ 0.17), on size 0.33 ($\pm$ 0.13), and on profitability −0.37 ($\pm$ 0.14). Its alpha after the factors is 76% a year ($\pm$ 19%). Carhart's four factors give a market loading of 0.75 ($\pm$ 0.17) and an alpha of 75% a year ($\pm$ 19%). The alpha is mostly the coins' own premium, which the stock factors do not span. The control would have a similar alpha, so the alpha is not evidence for the gate. The rule's beta on the stock market is 0.83 in falling markets and 0.71 in rising ones.

## What could make it fail?

Four things could make the rule fail. First, its capacity is not likely to be a limit at the size of a private book, because the rule trades at most four times a year in two of the most liquid coins. Second, crowding could remove the effect. A dollar-based gate is simple, and if many holders of crypto cut their size after a rise of the dollar, the price may move at the quarter's start, before the rule trades. Third, the market's rules could change the mechanism. Exchange-traded funds of bitcoin and ether, and the coins' use as collateral, may change who holds them and how they are financed. If the marginal holder of crypto no longer depends on dollar credit, the gate loses its reason. Fourth, the effect may be a coincidence of a few episodes. The gate's largest savings in falls came in 2018 and 2022, years in which the Federal Reserve raised its rate and the dollar rose.

The result that would refute the gate is a gap of zero or less between the two states in the quarters after this record. The test should be the same as here: the full-size book's mean return after a fall, less its mean after a rise. A gate that beats random gates in sample and then shows no gap out of sample would be an overfit, or an effect of the rate cycles of 2018 and 2022.

## What must a paper trade show?

A paper trade can check that the rule runs as specified, but it cannot test the gate's gain in a useful time. The paper-trading-length paper gives the length that a Sharpe ratio needs. A one-sided test at 5% with 80% power needs about $(z_{0.95} + z_{0.80})^2 / S^2$ years, where $S$ is the true yearly Sharpe ratio over bills. At the rule's 1.33, that is 3.5 years. That length tests whether the rule earns more than bills, which the coins' premium alone would give. It does not test the gate.

The gate's own gain is the difference of 0.18 in the Sharpe ratio over the control. At that size, the same test needs about 190 years. A test on the quarterly gap needs fewer years, but still many. The gap's standard error over 45 quarters is about 21 points, so a paper trade of one year adds four quarters, two of each state on average, and cannot change the estimate much.

The paper trade should therefore check what can be checked. First, the rule's orders must match the backtest's on the same data, each quarter, including the dollar index's value as known at the quarter's first day. Second, it should report the control beside the rule, so that each quarter adds one pair to the comparison in this paper. Third, it should record the full-size book's return in each quarter by state, and update the gap and its tests. The rule should not go live on the strength of the gate until that gap stays above zero over a span that includes a cycle of the Federal Reserve's rate.

## Discussion

The verdict "paper trade" holds by the harness's rules, and the rule beat its benchmark after costs and tax. Unlike the earlier papers on the same two coins, this one finds that the rule's signal, not its design, earned most of the excess. At the same mean size, the gate ended with 3.8 times the control's wealth, and it beat about 99% of random gates and all of the shifted ones. The coins' mean quarter after a rise of the dollar was 45 points worse than after a fall, in both halves of the record.

The evidence is still weak in absolute terms. The bootstrap interval on the gate's gain in the Sharpe ratio includes zero by a small margin. The gap rests on 45 quarters, and a few of them, such as the falls of 2018 and 2022, carry much of it. The DSR counts three trials of the family. It does not count the many other macro signals that a researcher could have tried on crypto. Harvey and Liu (2015, [review](../../docs/literature/backtesting-haircut-sharpe.md)) show how much a Sharpe ratio must be cut for such tests, and an unknown count of them makes that cut unknown here.

Other explanations fit some of the facts. A rising dollar often comes with rising interest rates in the United States, and both 2018 and 2022 were years of rate rises. The gate may read the rate cycle rather than the dollar's effect on bank leverage. Our test cannot separate the two. A second explanation is general risk appetite: the dollar tends to rise when markets fall, and crypto may simply follow other risky assets. The rule's beta on the stock market is 0.71 to 0.83, and its downside beta is the higher of the two. That is consistent with a common factor of risk, and it does not test the channel of Avdjiev et al. (2019).

The parent and the rule have almost the same Sharpe ratio, and the data cannot tell them apart. The half size is a choice between a higher mean and a lower volatility, not a new test of the signal. Each trial of the family reads the same 45 quarters, so the family's evidence on the dollar signal is one result, not three.

## Limitations

- **An in-sample record.** No source dates the rule, and the family's thesis came after the record began. The split at 2020 is descriptive.
- **Few quarters.** The gap rests on 45 quarters, and a few large ones move it. The tests that keep the quarters as units have little power.
- **Three trials, and others not counted.** The DSR counts the family's three trials, but not other macro gates that a researcher could try on crypto.
- **Survivors.** Bitcoin and ether were chosen in 2026, after they survived. A dollar gate might act differently on coins that rose and failed.
- **The cost model.** The fee is today's Coinbase Advanced schedule, and the spreads are estimates from daily highs and lows. Both are uncertain for 2015 to 2017.
- **The harness's capital.** The fills in 2016 and 2017 depend on the harness's starting capital and its volume cap.
- **Serial correlation and fat tails.** The Sharpe ratios scale daily ratios by $\sqrt{365}$, which assumes independent returns. The lower tail exponent of 2.35 suggests that errors based on kurtosis may be too small.
- **No test of the mechanism.** We do not measure bank leverage, dollar lending or interest rates, so the paper cannot say why the gate worked.

## Conclusion

The rule's verdict "paper trade" comes mostly from its dollar gate, not from its mean exposure. At the same mean size, a book with no gate grew 1 to 315 and the rule 1 to 1,205. The rule beat about 99% of random gates with the same count of half-size quarters, and all 44 gates shifted in time. The coins returned 45 points more a quarter, on average, after the dollar fell than after it rose, in both halves of the record. The gain in the Sharpe ratio, 0.18, is near the edge of what the sample can show. The evidence is in-sample, from three trials of one family, and may reflect the rate cycles of 2018 and 2022. A paper trade can check the rule's orders and add quarters to the comparison with the control, but it cannot test the gate within a few years.

## References

- Ammann, M., Burdorf, T., Liebi, L. J., & Stöckl, S. (2022). *Survivorship and delisting bias in cryptocurrency markets*. Working paper, University of St. Gallen. [alexandria.unisg.ch](https://www.alexandria.unisg.ch/handle/20.500.14171/108037).
- Avdjiev, S., Du, W., Koch, C., & Shin, H. S. (2019). *The dollar, bank leverage, and deviations from covered interest parity*. American Economic Review: Insights, 1(2), 193–208. [doi.org/10.1257/aeri.20180322](https://doi.org/10.1257/aeri.20180322).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Cong, L. W., Li, X., Tang, K., & Yang, Y. (2023). *Crypto wash trading*. Management Science, 69(11), 6427–6454. [doi.org/10.1287/mnsc.2021.02709](https://doi.org/10.1287/mnsc.2021.02709).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Gârleanu, N., & Pedersen, L. H. (2011). *Margin-based asset pricing and deviations from the law of one price*. Review of Financial Studies, 24(6), 1980–2022. [doi.org/10.1093/rfs/hhr027](https://doi.org/10.1093/rfs/hhr027).
- Harvey, C. R., & Liu, Y. (2015). *Backtesting*. Journal of Portfolio Management, 42(1), 13–28. [doi.org/10.3905/jpm.2015.42.1.013](https://doi.org/10.3905/jpm.2015.42.1.013).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Liu, Y., Tsyvinski, A., & Wu, X. (2022). *Common risk factors in cryptocurrency*. Journal of Finance, 77(2), 1133–1177. [doi.org/10.1111/jofi.13119](https://doi.org/10.1111/jofi.13119).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Menkhoff, L., Sarno, L., Schmeling, M., & Schrimpf, A. (2012). *Currency momentum strategies*. Journal of Financial Economics, 106(3), 660–684. [doi.org/10.1016/j.jfineco.2012.06.009](https://doi.org/10.1016/j.jfineco.2012.06.009).
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). *Time series momentum*. Journal of Financial Economics, 104(2), 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Reproduce

The coins' daily closes and the dollar index are on the project's Modal Volume. The study reads them, with the bills, from the shared local cache that `scripts/backtest.py` fills.

```bash
uv run python scripts/backtest.py crypto-dollar-rising-half   # the recorded run
uv run python scripts/dollar_rising_half_study.py             # results.jsonl
uv run python scripts/paper_figures.py                        # the figures
```

The study stops if its net run differs from the recorded backtest by more than $10^{-6}$ on any day, if the rule's book at its own sizes differs from the rule, or if any run is on other days. The bootstrap uses 5,000 replicates with seed 0, the permutation test 2,000 orders with seed 0, and the placebo 2,000 orders with seed 1. No run is recorded, so none adds a trial.

### Each quarter

**Table A1.** Each quarter's state of the dollar, the rule's size, and the return of the full-size book, the rule and the control, net of costs. The quarter starts at its first daily bar. The last quarter ends on 8 December 2026. The rule held bitcoin alone until the third quarter of 2016.

| Quarter | Dollar over the last 63 values | Size | Full-size book | Rule | Control |
| --- | --- | --- | --- | --- | --- |
| 2015Q4 | rose | 0.50 | +80.6% | +40.6% | +60.2% |
| 2016Q1 | rose | 0.50 | −4.1% | −2.3% | −3.2% |
| 2016Q2 | fell | 1.00 | +62.4% | +61.4% | +46.4% |
| 2016Q3 | rose | 0.50 | +2.6% | −1.6% | +0.6% |
| 2016Q4 | fell | 1.00 | +11.4% | +11.0% | +8.5% |
| 2017Q1 | rose | 0.50 | +261.3% | +131.2% | +195.8% |
| 2017Q2 | fell | 1.00 | +264.8% | +266.1% | +197.0% |
| 2017Q3 | fell | 1.00 | +46.5% | +46.5% | +34.3% |
| 2017Q4 | fell | 1.00 | +177.2% | +177.2% | +132.0% |
| 2018Q1 | rose | 0.50 | −49.9% | −25.5% | −37.2% |
| 2018Q2 | fell | 1.00 | +6.2% | +5.1% | +4.5% |
| 2018Q3 | rose | 0.50 | −22.9% | −11.1% | −16.9% |
| 2018Q4 | fell | 1.00 | −40.9% | −41.3% | −30.3% |
| 2019Q1 | rose | 0.50 | +4.5% | +1.5% | +3.3% |
| 2019Q2 | fell | 1.00 | +131.9% | +130.6% | +98.3% |
| 2019Q3 | rose | 0.50 | −30.8% | −15.9% | −22.9% |
| 2019Q4 | rose | 0.50 | −20.1% | −9.9% | −14.9% |
| 2020Q1 | fell | 1.00 | −1.4% | −2.0% | −0.9% |
| 2020Q2 | rose | 0.50 | +53.9% | +25.2% | +40.1% |
| 2020Q3 | fell | 1.00 | +33.6% | +33.0% | +25.0% |
| 2020Q4 | fell | 1.00 | +141.4% | +141.4% | +105.2% |
| 2021Q1 | fell | 1.00 | +133.9% | +133.9% | +99.7% |
| 2021Q2 | rose | 0.50 | −18.1% | −9.7% | −13.5% |
| 2021Q3 | fell | 1.00 | +49.6% | +49.0% | +37.0% |
| 2021Q4 | rose | 0.50 | +6.3% | +2.3% | +4.6% |
| 2022Q1 | rose | 0.50 | −5.7% | −2.8% | −4.2% |
| 2022Q2 | rose | 0.50 | −63.9% | −31.8% | −47.5% |
| 2022Q3 | rose | 0.50 | +11.9% | +5.9% | +8.7% |
| 2022Q4 | rose | 0.50 | −11.4% | −5.2% | −8.2% |
| 2023Q1 | fell | 1.00 | +61.5% | +60.5% | +46.1% |
| 2023Q2 | fell | 1.00 | +6.4% | +6.4% | +5.1% |
| 2023Q3 | fell | 1.00 | −9.2% | −9.2% | −6.5% |
| 2023Q4 | rose | 0.50 | +46.8% | +23.3% | +35.2% |
| 2024Q1 | fell | 1.00 | +53.1% | +52.6% | +39.9% |
| 2024Q2 | rose | 0.50 | −5.9% | −3.2% | −4.2% |
| 2024Q3 | rose | 0.50 | −16.1% | −7.4% | −11.6% |
| 2024Q4 | fell | 1.00 | +45.8% | +45.4% | +34.4% |
| 2025Q1 | rose | 0.50 | −26.5% | −13.1% | −19.5% |
| 2025Q2 | fell | 1.00 | +24.7% | +25.4% | +18.7% |
| 2025Q3 | fell | 1.00 | +46.5% | +46.5% | +34.8% |
| 2025Q4 | rose | 0.50 | −28.3% | −13.6% | −20.9% |
| 2026Q1 | fell | 1.00 | −26.0% | −27.6% | −19.2% |
| 2026Q2 | rose | 0.50 | −18.5% | −9.7% | −13.6% |
| 2026Q3 | rose | 0.50 | +54.7% | +27.9% | +41.0% |
| 2026Q4 | fell | 1.00 | −45.8% | −46.1% | −33.9% |

### The models used

Claude Opus 5.5 ran the study, wrote this paper and drew its figures, from the strategy that an earlier session of the same model proposed and tested. A separate session of the same model reviewed the citations.

## Addenda

### 2026-12-11

**The verdict is now "candidate" (#1422, #2591).** #1422 changed the harness's buy and hold. It now buys each ticker at its first close, and gives each listed ticker an equal share of the book. The verdict's benchmark for this rule is therefore the two coins at full size, reset to equal shares each quarter, with ether bought when it lists. It is the full-size book of Table A1. The old check read bitcoin alone, as the section *Where did the excess over bitcoin come from?* explains. On the rerun of 2026-12-10 (October 2015 to December 2026, 4,087 days), the rule's Sharpe ratio is 1.40 against the benchmark's 1.08. Its maximum drawdown is 67% against 88%. But its mean excess over the benchmark after costs and tax is −0.000053 a day. The DSR is still 1.000, now over 4 trials of the family, because #2561 added a member. StepM still rejects a zero alpha. One check fails, so the verdict is "candidate".

The failed check compares the mean daily return of a book at half size in about half of the quarters with the same book at full size. The coins' premium is large, so a book with less exposure has a lower mean return, even when its returns for each unit of risk are higher. The check does not ask whether the gate adds value at the same exposure. That is the comparison with the control in this paper, and the new benchmark does not change it. The gate's gain in the Sharpe ratio of 0.18, its interval, and the random and shifted gates stand as reported.

The strategy stays `prelive`. Its status does not follow its verdict label (`registry/README.md`): the hourly tick still pulls its data, and it still passes the check for the pool that the climb chooses from. The section *What must a paper trade show?* still says what a forward run can check.

### 2026-12-14

**The verdict is "paper trade" again (#2948).** From protocol version 11, the check of the excess after costs and tax reads the Sharpe ratio over the bills, not the mean return. This is the change that the addendum of 2026-12-11 asks for: a book with less exposure no longer fails for its lower mean. On the rerun of 2026-12-14, the rule's mean excess over the benchmark is still −0.000068 a day, but its Sharpe ratio after tax beats the benchmark's by 0.0122 a day. The DSR and StepM still pass, so the verdict is "paper trade". The comparison with the control at the same mean size stands as reported.

### 2026-12-16

**The verdict is now candidate, for its drawdown (#3118).** From protocol version 13 (#3118), a paper trade's maximum drawdown must be at most 50%, or at most 50% once vol-targeted to its benchmark's volatility. On the rerun of 16 December 2026, the rule's maximum drawdown is 66.6%. The rule is already less volatile than its benchmark, so vol-targeting does not scale it down, and the exemption does not apply. So its verdict is now *candidate*. Its other checks still pass.

### 2026-12-24

**The studentised test puts the gate's gain at the 5% level (#4022).** The paper gives percentile intervals for its differences of Sharpe ratios, not the studentised bootstrap of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)). We ran that test on the paper's own returns, with 4,999 draws in the same blocks. The study's rerun gives each published interval again. The two-sided p-value of the gate's gain of 0.18 over the control is 0.049, although the published interval, −0.01 to 0.38, includes zero by a small margin. The two methods sit on either side of the same line, so the reading stands: the gain is near the edge of what the sample can show. Against the full-size book the p-value is 0.03, against the inverted gate 0.004, against the parent 0.84 and against bitcoin 0.07. The p-values are in `rerun.jsonl`, and `scripts/studentised_gap.py` is the test.
