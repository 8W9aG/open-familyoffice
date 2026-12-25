# A Daily Trend Rule in Six Financial Futures: The Contracts Earn the Return, and the Signal May Limit the Losses

A daily rule holds each of six futures on United States stock indices, Treasury bonds, the euro and gold while its 50-day mean price is above its 200-day mean. Each contract has a fixed slot of one sixth of the capital, and an empty slot earns Treasury bills. From June 2001 to December 2026 the rule earned 6.1% a year net of costs, with a Sharpe ratio over bills of 0.72 and a maximum drawdown of 9.7%. The evaluator gave it the verdict "paper trade", although the test of timing that its own thesis set before the run is at its limit and settles nothing ($p = 0.099$ against 0.10, and 0.111 with more draws). We ask what earned the profit. Always holding the same six contracts gives a Sharpe ratio of 0.63, and the difference of 0.09 is well inside its error ($p = 0.55$). Before costs, 79% of the rule's return over bills comes from its mean exposure to the six contracts, 7% from holding some of them more often than others, and 13% from the choice of days. We run the rule on every set of six of 21 futures. Only 0.1% of the 54,264 sets have as high a Sharpe ratio under the rule, and only 0.6% have as high a ratio when always held, but 42% gain at least as much from the rule. The six contracts were chosen after an earlier result was read, and they are unusual for how much they rose, not for how well the rule timed them. The lower drawdown is better supported. Only 0.4% of random timings with the same exposure have a drawdown as small, although the interval against the same contracts at equal volatility includes zero. With the 37 trials of a related trend family counted, the deflated Sharpe ratio falls from 0.995 to 0.82, below the evaluator's level of 0.95.

**Status:** Published 2026-12-25. Changes since are in the addenda at the end.

## Introduction

A trend rule holds an asset while its price has been rising, and leaves it otherwise. On an asset that rises for decades such a rule makes money even if its signal has no information, because the rule is invested most of the time. A backtest that compares the rule only with cash cannot tell the two apart. The question matters for any investor who pays for trend following. If the return comes from the assets, a fixed holding gives it with no signal. If the signal lowers the losses, the investor pays for insurance, and should judge it as insurance.

We study one rule that raises this question sharply. The strategy `futures-dual-ma-trend-financial-slots` ([its page](https://open-familyoffice.com/strategies/futures-dual-ma-trend-financial-slots.html)) passed the project's evaluator with the verdict "paper trade", the highest that a backtest alone can give. Its thesis, written before the test, said that the trend signal works in financial futures and not in crops or livestock. The thesis named four tests that could refute it, and the test of timing is the one in doubt. In the first run, random timing did as well as the rule in 10.4% of draws, against a limit of 10%, so the thesis was refuted. After a correction to the evaluator the share is 9.9%, and it is 11.1% with more draws. The strategy is also a revision. An earlier version held the euro, the Treasury bond, wheat, soybeans and cattle, and was rejected. The revision replaced the three physical contracts and changed the position sizes in one step.

The paper makes these contributions:

- It splits the rule's return into exposure, tilt and timing, and tests the timing by moving each contract's own days held.
- It runs the rule on every set of six of 21 futures, which measures how much the choice of contracts gave.
- It runs each of the two changes alone, and restates the deflated Sharpe ratio with those runs and a related family of trials counted.
- It tests whether the smaller drawdown is reliable, at the same exposure and at the same volatility.
- It finds two data faults that bear on the thesis. Unadjusted rolls made two of the dropped contracts look worse than they were. Bars with a volume of 0 left some of the rule's orders unfilled in its first run.

The paper bears on question 13 of the project's [research questions](../../docs/research-questions.md): what have the strategies with the verdict "paper trade" found?

## Related work

The main source of the thesis is Hurst et al. (2017). They report that a trend rule on 67 markets made money in every decade from 1880 to 2016 after estimated costs. Their rule mixes past returns over 1, 3 and 12 months, takes long and short positions, and gives each market the same volatility. The rule here differs on each point: it compares two moving averages, holds only long positions, and gives each contract the same share of capital. The windows of 50 and 200 days come from the rule's earlier version, and we did not tune them. Moskowitz et al. (2012) report that the past 12 months' excess return predicts the next month's in each of 58 futures, and that the profit is significant in 52 of them. They also set each contract's rule against the same contract always held. The rule adds a return in 90% of the contracts, and 26% of those gains are significant. They name slow reaction to news among the explanations.

Huang et al. (2020) dispute that evidence. They compare the 12-month rule with a rule that holds the sign of each asset's mean return since the sample began, which needs no predictability. With equal weights, the two earn 0.39% and 0.25% a month, and the difference is not significant ($p = 0.19$). Other weights are kinder to the trend rule. The difference is 0.42% a month with volatility weights ($p = 0.07$) and 0.45% with zero-investment weights ($p = 0.03$). They conclude that the profit of the trend rule is likely to come from differences in mean returns. Our result agrees with theirs on a small set of contracts, and extends it in one direction. We run the long side of their benchmark on our contracts, and we measure how the choice of contracts, and not only of the rule, sets the result.

Bailey and López de Prado (2014) show that the best Sharpe ratio of many trials is too high, and give the deflated Sharpe ratio as a correction. The correction needs the number of trials, and that number depends on where one draws the line around a search. We give the ratio for four such lines. Carver (2023) proposes the buffer that the rule uses to avoid small trades. He also drops a rule whose costs exceed a third of its expected Sharpe ratio before costs.

## Method

**The rule.** At each daily close, the rule computes the mean of a contract's last 50 closes and of its last 200. If the first is above the second, the signal is on, and the rule holds the contract long at one sixth of the capital. A position is not traded back to one sixth while it drifts by 10% of its size or less. The harness makes one exception: when all six slots are full and their sum passes the capital, it trades each slot back to its size. The rest of the capital earns the three-month Treasury bill rate. The six contracts trade on the exchanges of CME Group: the S&P 500 (ES), the Nasdaq-100 (NQ), the 10-year Treasury note (ZN), the Treasury bond (ZB), the euro (6E) and gold (GC).

**The data.** Prices are Yahoo Finance's daily continuous front-month series, which start in 2000. A continuous series joins one delivery contract to the next at a *roll*, and the join can jump although no holder gained or lost. The project adjusts each series by a ratio at its rolls. The record runs from 20 June 2001 to 22 December 2026, which is 6,446 trading days. Yahoo reports a volume of 0 for some futures on days when they traded, and the harness reads such a bar as one with no known volume. An earlier version of the harness did not, and a later section gives the effect.

**The harness.** The project's evaluator, the *harness*, simulates a strategy day by day, and shows it only the prices known at each time. It charges a commission, half of a spread that it estimates from each contract's daily range, a market-impact cost, and two trades at each roll. A future posts no cash, so the harness pays the bill rate on all of the capital. The verdict uses returns after tax under the United Kingdom's rules. The returns in this paper are net of costs and before tax, unless the text says otherwise.

**The measures.** The *Sharpe ratio* is the mean daily return over bills, divided by the standard deviation of that return, times $\sqrt{252}$. The harness annualises by a factor that allows for the correlation between one day's return and the next (Lo, 2002), so it reports 0.74 for the rule where we report 0.72. The *maximum drawdown* is the largest fall from a peak, as a share of the peak. *Capital efficiency* is the return over bills a year for each unit of mean exposure. The *deflated Sharpe ratio* is the probability that the true Sharpe ratio is above the best that luck alone would give in the counted number of trials. The harness asks for at least 0.95. It also runs the stepwise test of Romano and Wolf (2005) on the family's trials, which must reject a mean of zero at a family-wise error of 10%.

**The books compared.** We compare the rule with four others on the same contracts, all net of costs and with the same buffer of 10%. The *held* book always has one sixth in each contract. The *past mean* book has one sixth in each contract whose mean return since the record began is above zero, as in the benchmark of Huang et al. (2020), but with no short positions. The *fixed share* book always holds each contract at the mean weight that the rule gave it. The *scaled* book puts 74% of its capital in the held book and the rest in bills, so that its volatility equals the rule's. The last two use the whole sample to set their weights, so nobody could have traded them. All four are yardsticks and not strategies.

**The tests.** For a difference of two Sharpe ratios we give the studentised p-value of Ledoit and Wolf (2008), two-sided, beside a 95% interval from a paired bootstrap on circular blocks (Politis & Romano, 1992). The blocks are 63 days long, and we repeat each interval with blocks of 252 days. We ran every experiment below after the record was known, so the p-values describe the record. They are not tests set in advance. No run is recorded in the project's registry, but we count the runs that change the rule as trials.

**Agreement with the records.** Each run uses the harness's own market, signal and simulation. Our runs of the rule and of its earlier version match their committed records on each day.

## What does the record show?

The rule earned 6.1% a year against 1.8% for bills, with 66% of the capital invested on average. Its drawdown was less than half of the held book's (Table 1, Figure 1). The mean excess over bills was 0.0171% a day after costs and 0.014% after costs and tax. The harness tests the monthly Sharpe ratio over bills, with a one-sided p-value of 0.0004. Capital efficiency was 6.6% a year. The profit did not end with the main source's sample. Before tax, the mean excess was 0.0155% a day to the end of 2016 and 0.0196% a day after it. So the claim that the rule beats bills is well supported.

| Book, net of costs | Return a year | Volatility | Sharpe ratio | Maximum drawdown | Sharpe 2001–2008 | 2009–2016 | 2017–2026 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| The rule | 6.1% | 6.0% | 0.72 | 9.7% | 0.72 | 0.67 | 0.76 |
| Held | 6.8% | 8.1% | 0.63 | 22.1% | 0.41 | 0.86 | 0.65 |
| Past mean | 6.4% | 7.3% | 0.64 | 21.9% | 0.49 | 0.78 | 0.64 |
| Fixed share | 5.5% | 5.9% | 0.63 | 15.8% | 0.32 | 0.90 | 0.69 |
| Scaled | 5.5% | 6.0% | 0.63 | 16.5% | 0.41 | 0.86 | 0.65 |

**Table 1.** The rule and four books of the same six contracts, June 2001 to December 2026. Sharpe ratios are over Treasury bills.

![Three rising lines from 2001 to late 2026 on a log scale: the contracts always held end highest, the rule a little lower, and the contracts scaled to the rule's volatility lowest](media/growth.svg)

**Figure 1.** The growth of 1 in the rule, in the same contracts always held, and in those contracts scaled to the rule's volatility. The animation adds one period at a time.

The rule's lead over the held book is not reliable. The difference in Sharpe ratio is 0.09, with a p-value of 0.55 and an interval from −0.21 to 0.39. The other yardsticks agree. The difference is 0.09 against the fixed share ($p = 0.53$), with an interval from −0.21 to 0.40, and 0.08 against the past mean ($p = 0.54$), with an interval from −0.18 to 0.34. The lead also changes sign. From 2009 to 2016 the rule's Sharpe ratio was below that of the held book by 0.19, below that of the past mean by 0.11 and below that of the fixed share by 0.23. None of the differences in a single period has a p-value under 0.31. The record is therefore consistent with a signal that adds nothing to the Sharpe ratio, and also with one that adds a useful amount.

Costs do not explain the lead. The rule turns over 0.58% of its capital a day and the held book 0.08%, but the held book costs more, 1.4% a year against 1.1%. It holds more contracts, and each one pays for its rolls. Before costs the rule's lead is 0.10. The rule's exception for full slots matters little: with a buffer that always works, its Sharpe ratio is still 0.72.

The factor loadings point the same way. On the five factors of Fama and French (2015) and momentum, the rule has a loading of 0.16 on the stock market and 0.13 on stock momentum. The part that the factors do not explain is 2.6% a year, with a standard error of 1.0%. The factors contain no bond or gold return, so that part includes what gold and Treasury bonds earned.

## How much is timing?

A rule on several contracts can gain from three things, and only the last is a trend signal. The first is *exposure*: it holds the contracts on some share of days, and they rise on average. The second is *tilt*: it holds some contracts more often than others. The third is *timing*: it holds each contract on better days than its other days. Let $f_{jt}$ be 1 when the signal for contract $j$ is on for day $t$ and 0 otherwise, let $r_{jt}$ be the contract's return on that day before costs, and let $s$ be the slot, one sixth. Bars are means over the $n$ days, and $\bar f$ is the mean of the six $\bar f_j$. The rule's mean excess return a day is then the sum of exposure $E$, tilt $L$ and timing $M$:

$$
E = s \bar f \sum_j \bar r_j, \qquad
L = s \sum_j (\bar f_j - \bar f) \bar r_j, \qquad
M = \frac{s}{n} \sum_j \sum_t (f_{jt} - \bar f_j) r_{jt}.
$$

Before costs the signal earns 5.4% a year over bills. Exposure gives 4.3 points of it, tilt gives 0.4 and timing gives 0.7. So about four fifths of the return needed no signal.

To test the timing, we move each contract's days held later by a random number of days, and wrap the end of the sample round to its start. A moved signal has the same number of days on and the same lengths of its spells as the real one, but it no longer follows the price. We draw 10,000 sets of moves, with a separate move for each contract, and repeat the test with one common move for all six. A common move keeps the links between the contracts. Some moves put the signal a few days ahead of the price, and those books see the future. They make the test harder to pass.

![Two histograms of random timing. The rule's Sharpe ratio of 0.92 is in the right tail of the first, and its drawdown of 9.6% is at the left edge of the second](media/timing.svg)

**Figure 2.** The rule's signal against the same days held at random times, before costs. Left: the Sharpe ratio. Right: the maximum drawdown.

Random timing earns as much as the rule in 10.3% of draws with separate moves, and in 6.9% with a common move. The rule does better on the ratio of return to risk. Its Sharpe ratio before costs is 0.92 against a mean of 0.73 for random timing. (The harness's run gives 0.90 before costs, because it has the buffer.) In all, 5.9% of draws with separate moves do as well, or 3.1% with a common move (Figure 2). These p-values suggest some timing, and do not establish it. They are also too favourable, because the six contracts were chosen with some knowledge of how the signal had done.

The evidence by contract is weak. Five of the six contracts earned more on the days with the signal on, but no difference is as large as one standard error (Table 2). Every contract also rose on average on the days with the signal off.

| Contract | Days on | Mean with the signal on | Mean with it off | Difference | t-statistic |
| --- | --- | --- | --- | --- | --- |
| S&P 500 (ES) | 74% | 4.50 | 2.13 | 2.37 | 0.54 |
| Nasdaq-100 (NQ) | 75% | 6.13 | 3.35 | 2.79 | 0.50 |
| 10-year note (ZN) | 60% | 0.99 | 0.51 | 0.47 | 0.51 |
| Treasury bond (ZB) | 58% | 0.85 | 1.16 | −0.31 | −0.19 |
| Euro (6E) | 53% | 0.65 | 0.06 | 0.60 | 0.42 |
| Gold (GC) | 70% | 5.09 | 2.29 | 2.79 | 0.88 |

**Table 2.** Each contract's mean daily return before costs, in basis points, on the days with its signal on and off. The t-statistic is Welch's.

The harness's own test of timing, which the thesis named, asks a different question. It takes the whole book's exposure on each day, cuts it into spells in the market, and lays the spells over a buy-and-hold book at random. This rule had some position on 98% of days, in only four spells, so the draws rearrange four long blocks within 143 idle days. The test also depends on its comparison book. Its buy-and-hold book never rebalances, so by the end it had 34% of its value in the Nasdaq-100 and 21% in gold. Against that book the p-value is 0.099 with the harness's 1,000 draws, and 0.111 with 10,000 draws and another seed. Against the held book, which keeps equal slots, it is 0.022 and 0.032. The second book does not confirm the thesis. The test on equal slots credits the rule with its tilt towards stocks and gold, and the thesis had named the test it would accept. On that test, the two sets of draws fall on either side of the limit of 0.10, so it does not decide. The two books do show that a book-level test is a poor instrument for a rule of several contracts, and that a test by contract is clearer.

## How much is the choice of contracts?

The thesis chose the six contracts after reading how the earlier version had done, and with the knowledge that stocks and gold had risen. To measure what this choice gave, we need contracts that could have been chosen. We take the 21 futures of another strategy in the registry, `futures-broad-trend-slow-daily`. They cover stocks, bonds, the euro, metals, energy, crops, soft commodities and livestock, and include the six. We run the unchanged rule on each contract alone, in a slot of one sixth, net of costs. A set's return over bills is the sum of the returns of its six slots. For the chosen six, this sum gives a Sharpe ratio of 0.74, and a joint run gives 0.73. All 21 contracts have enough history from 14 December 2001, so this experiment starts then.

![Two histograms over 54,264 sets of six futures. The chosen six are in the far right tail of the Sharpe ratio, both under the rule and always held, and near the middle of the difference between the two](media/sets.svg)

**Figure 3.** Every set of six of 21 futures, net of costs, December 2001 to December 2026. Left: the Sharpe ratio under the rule and always held. Right: the difference for each set.

The chosen six are close to the best set that hindsight could pick (Figure 3). Under the rule, their Sharpe ratio of 0.74 compares with a median of 0.31 over all 54,264 sets, and only 54 other sets do as well. Always held, they reach 0.66 against a median of 0.25, and 0.6% of sets do as well. The gain from the rule is another matter. The rule added 0.08 to the Sharpe ratio of the chosen six and 0.05 to that of the median set, and 42% of sets gained as much. The chosen contracts are therefore unusual in what they earned and ordinary in what the rule added to them.

This result also bears on the thesis's claim that the signal works in financial contracts and not in physical ones. For each contract we take the difference between its mean return with the signal on and off, in units of its own annual volatility, so that contracts can be averaged. The mean difference is 0.21 for the six financial contracts and 0.07 for the 15 physical ones. If all signals are moved together at random, a gap between the two groups at least as large occurs in 25% of cases. Over all 21 contracts the mean is 0.11, and random moves reach it in 16% of cases. The data do not show that the signal works better in one group than in the other.

The sets are not independent. They share contracts and one history, so the share of sets with a gain is not a p-value. The rule raised the Sharpe ratio of 70% of the sets, and that of all 21 contracts together from 0.28 to 0.42, but the second difference has a p-value of 0.31.

### The evidence that dropped three contracts

The thesis dropped wheat, soybeans and cattle because they had earned less with the signal on, by 2.7, 4.0 and 5.5 basis points a day. Those numbers came from the first test of the earlier version, on series that were not adjusted at the rolls. On unadjusted closes we find −2.8, −4.0 and −5.2, close to the thesis. On the adjusted series that the harness now uses, the differences are −2.9 for wheat, 0.1 for soybeans and −1.5 for cattle, and none is as large as one standard error. The reason to drop soybeans was an artefact of the rolls, and so was most of the reason to drop cattle. The new set did better mainly because its contracts rose more. Always held, the earlier five contracts have a Sharpe ratio of 0.27, against 0.63 for the chosen six. The evidence that the signal failed on the three dropped contracts is weak: their mean difference, in units of annual volatility, is −0.16, and 68% of random moves give one at least as large.

## Which of the two changes helped?

The revision changed the contracts and the sizes together. The earlier version gave each contract held a weight in inverse proportion to its volatility, up to 25%, and reset the weights each day. The revision uses fixed slots and a buffer. We run the two missing combinations (Table 3). For the earlier contracts in fixed slots, each of the five has a slot of one fifth.

| Contracts | Sizes | Sharpe ratio before costs | Sharpe ratio, net | Return a year, net | Maximum drawdown | Turnover a day |
| --- | --- | --- | --- | --- | --- | --- |
| Earlier five | Inverse volatility | 0.46 | 0.12 | 2.4% | 17.4% | 1.29% |
| Earlier five | Fixed slots | 0.38 | 0.16 | 2.7% | 19.5% | 0.70% |
| Chosen six | Inverse volatility | 0.82 | 0.52 | 5.0% | 13.7% | 1.54% |
| Chosen six | Fixed slots | 0.90 | 0.72 | 6.1% | 9.7% | 0.58% |

**Table 3.** The two changes, each alone and together, on the days of the rule's record.

The contracts gave most of the improvement. The net Sharpe ratio rose by 0.60 in all. The change of contracts added 0.41 with the old sizes and 0.56 with the new ones, an average of 0.48, which is four fifths of the total. The change of sizes added 0.05 on the old contracts and 0.20 on the new ones. Fixed slots cut the turnover by 45% on the old contracts and by 62% on the new ones, as intended, but on the old contracts the lower cost did little more than make up for a lower return before costs. On the new contracts, about three fifths of the gain from fixed slots is lower costs. The rest may come from less weight in bonds and the euro. Inverse-volatility weights hold 39% of the capital in them on average, and fixed slots hold 28%. The stock indices and gold have almost the same weight in both, 36% and 37%.

## How many trials should count?

The deflated Sharpe ratio depends on the trials that are counted, and there are several defensible counts (Table 4). The harness counts the two trials of the strategy's own family. This paper adds the two runs of the last section. The registry also has a family of 37 time-series momentum strategies, many of them on nearly the same futures. The results of 36 were known when this rule was written, and its thesis cites one of them. The last came three hours later.

| Trials counted | Number | Deflated Sharpe ratio |
| --- | --- | --- |
| The strategy's own family | 2 | 0.995 |
| With each change run alone | 4 | 0.983 |
| With the time-series momentum family | 39 | 0.817 |
| With both | 41 | 0.819 |

**Table 4.** The rule's deflated Sharpe ratio, by the trials counted. The evaluator's level is 0.95.

The last count is not lower than the one before it, because the formula also uses the variance of the trials' ratios, and the two added runs lower that variance. The verdict holds with the narrow counts and fails with the wide ones. The wide counts are too strict in one respect: the formula assumes independent trials, and trend rules on the same markets are correlated. Bailey and López de Prado (2014) count such trials as fewer independent ones. The narrow counts are too lenient in another respect, because no count includes the choice of the six contracts, and the last section but one shows that this choice gave most of the result. We conclude that the pass rests on where the family is drawn, and that a careful reader should not take 0.995 at face value.

## Is the smaller drawdown reliable?

The clearest difference between the rule and the held book is the drawdown, 9.7% against 22.1%. Part of it is lower risk. The scaled book, which has the rule's volatility, has a drawdown of 16.5%. This leaves 6.8 points for the signal to explain.

The random timings of Figure 2 have the same mean exposure to each contract as the rule, and 0.4% of them have a drawdown as small as the rule's (1.9% with a common move). The mean drawdown at random times is 17%. This is the strongest evidence for the signal in the paper. The bootstrap is less certain. Against the held book, the interval on the difference runs from −20.9 to −0.4 points. Against the scaled book it runs from −12.7 to 3.2 points, and the rule's drawdown is no smaller in 17% of replicates, or in 9% with blocks of a year. A maximum drawdown depends on a few episodes, so one history can say little more. The past mean book fell as far as the held book, so a slow estimate of each contract's mean return did not limit the loss. Over the sets of six futures, the rule had the smaller drawdown at equal volatility in 83% of cases, with a median gain of 7.6 points against 6.3 for the chosen six. The effect is therefore not special to these contracts.

| Fall of the held book | Held | Scaled | The rule |
| --- | --- | --- | --- |
| December 2001 to July 2002 | −9.7% | −7.0% | 4.6% |
| May to November 2008 | −21.3% | −16.0% | −1.9% |
| February to March 2020 | −9.9% | −7.3% | −9.7% |
| November 2021 to October 2022 | −22.1% | −16.5% | −4.5% |
| August to November 2026 | −9.8% | −7.1% | −4.0% |

**Table 5.** The five largest falls of the held book, and what each book returned from the peak to the trough.

The falls show when the signal helps (Table 5). In 2008 and 2022 the markets fell for months, and the rule sold as they fell. Its share of capital invested went from 66% to 35% over the fall of 2008, and from 68% to 0% over that of 2022. In March 2020 the fall took four weeks and a 50-day mean could not turn in time. The rule still had 83% invested at the trough, and lost almost as much as the held book. The rule also has losses of its own. From April 2015 to May 2016 prices moved sideways, and the rule fell by 8.5% while the held book gained 1.8%. On this history the signal looks like insurance against long falls. Its premium is paid in markets with no direction, and it does not cover a crash.

## Orders that an earlier harness did not fill

While we compared the first runs with the signal, we found that the rule did not hold the euro when it wanted to. Yahoo reports a volume of 0 for the euro future on 762 days of the record, almost all of them from 2001 to 2004. The harness then read such a bar as a day without trades, and filled nothing. The rule therefore wanted the euro on 645 days on which it was not held, in years when the euro rose. We changed how the harness reads such a bar (#4191), and every number in this paper comes from the new version.

The fault made the record slightly worse, and the comparison with the held book is much the same without it. With the old reading, the rule's Sharpe ratio is 0.70 and not 0.72, and its drawdown is the same. The held book had the euro throughout, and its Sharpe ratio is 0.63 with both readings. The difference between the two is 0.07 with the old reading and 0.09 with the new one, with p-values of 0.62 and 0.55. The fault had one effect that a reader should know. The thesis's own test of timing gave 0.104 with the old reading, and that number refuted the thesis. It gives 0.099 now, against a limit of 0.10, and 0.111 with more draws. So the test sits at its limit, and its result depends on the random draws. We read it as no decision, and do not count the thesis as confirmed.

## Discussion

The experiments agree on one account of the record. The six contracts rose, the rule held them about two thirds of the time, and this explains most of its return. Huang et al. (2020) say the same of time-series momentum in general: assets with high mean returns, and not predictability, earn most of its profit. Our sets of contracts add that the choice of assets can matter far more than the choice of rule. A researcher who changes the contracts after a failed test, and keeps the signal, can move the Sharpe ratio by 0.5 without learning anything about the signal.

The verdict "paper trade" follows from the evaluator's rule, and it says less than a reader may take from it. It says that the book beat bills by more than luck would allow in two trials. A book of six risky assets that rose would often pass such a test. The harness does report a test of timing, but does not use it in the verdict. For a rule that is invested most of the time, a reader should look at that test first.

The mechanism of the thesis has weak support. If investors react slowly to news on policy and growth, trends should last, and those who rebalance into a falling market should pay the rule. The rule's results in 2008 and 2022 fit this account, and the tests on the drawdown support it. The account does not explain why the signal should help only in financial contracts, and we find no evidence that it does. An alternative explanation is that volatility may rise in long falls, so that any rule that leaves a falling market also leaves a volatile one. Moreira and Muir (2017) show that a book which takes less risk after volatile months has a higher Sharpe ratio, for the stock market and several other factors. Such an effect would lower the drawdown and raise the Sharpe ratio without a higher return, which is the pattern that we see. We did not test the two explanations against each other.

**What would make it fail.** The return depends on stocks and gold. Without gold the Sharpe ratio before costs falls from 0.92 to 0.79, and without the Nasdaq-100 to 0.81. A decade in which stocks and gold do not rise would remove most of the profit, whatever the signal does. A market that falls fast and recovers fast would cost the rule twice. We did not measure the rule's capacity. If many trend rules sell at once, falls could be faster, which is the case in which this signal does not help.

**What a paper trade must show.** The project's paper on [the length of a paper trade](../paper-trading-length/README.md) gives a first-order length of $6.2/S^2$ years to confirm a live Sharpe ratio $S$, at a one-sided level of 5% with a power of 80%. The rule's Sharpe ratio over bills of 0.72 would need 12 years. Even then, the trade would confirm only that the contracts rose. The claim that matters is the lead over the same contracts at a fixed share. The Sharpe ratio of that difference is 0.13, which would need more than 300 years. No practical paper trade can confirm the timing. A paper trade can refute the claim on losses, if the held book falls by 15% or more over several months and the rule falls as much. We suggest this as its criterion, and suggest that the unit does not go live on its Sharpe ratio alone.

## Limitations

- **Tests after the fact.** We designed the experiments after the record was known. They explain a result, and they do not test a hypothesis set in advance. We report several p-values, with no correction for their number.
- **One history.** The sample has few long falls. The evidence on the drawdown rests mostly on 2008 and 2022.
- **The pool of 21 futures.** It is the list of another strategy in this project, chosen for the coverage of its data. It has only one currency, and no foreign stock index or bond. Another pool would give the chosen six another rank.
- **Front-month data.** The day on which Yahoo changes contracts is not published, and the project infers it from the exchange's rules. The harness flags 137 bars of the six series as suspect. With all of them flattened, its verdict does not change. The spreads are estimates.
- **Yardsticks with hindsight.** The fixed share and the scaled book set their weights from the whole sample. The scaled book also pays no cost to keep its share constant.
- **Dependence and tails.** The lower tail of the rule's returns is heavy, with an estimated exponent of 2.88. Errors that rest on the fourth moment, such as that of the deflated Sharpe ratio, may be too small.

## Conclusion

A daily trend rule on six financial futures beat Treasury bills from 2001 to 2026, and most of its profit came from the futures and not from the trend. The same contracts, always held, had a Sharpe ratio of 0.63 against the rule's 0.72, and the difference is within its error. The contracts were chosen with hindsight, and almost no other set of six did as well with or without the rule. The change of contracts, and not the change of sizes, gave most of the improvement over the version that failed. The signal's own contribution appears to be a smaller loss in long falls. Random timing rarely matches it, although the record is too short to measure its size well. The thesis that the signal works in financial futures and not in physical ones is not settled by its own test, which gives 0.099 or 0.111 against a limit of 0.10, and our wider comparison finds no support for it.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Carver, R. (2023). *Advanced futures trading strategies: 30 fully tested strategies for multiple trading styles and time frames*. Harriman House. [harriman.house](https://harriman.house/books/advanced-futures-trading-strategies/).
- Fama, E. F., & French, K. R. (2015). *A five-factor asset pricing model*. Journal of Financial Economics, 116(1), 1–22. [doi.org/10.1016/j.jfineco.2014.10.010](https://doi.org/10.1016/j.jfineco.2014.10.010).
- Huang, D., Li, J., Wang, L., & Zhou, G. (2020). *Time series momentum: Is it there?* Journal of Financial Economics, 135(3), 774–794. [doi.org/10.1016/j.jfineco.2019.08.004](https://doi.org/10.1016/j.jfineco.2019.08.004).
- Hurst, B., Ooi, Y. H., & Pedersen, L. H. (2017). *A century of evidence on trend-following investing*. Journal of Portfolio Management, 44(1), 15–29. [doi.org/10.3905/jpm.2017.44.1.015](https://doi.org/10.3905/jpm.2017.44.1.015).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). *Time series momentum*. Journal of Financial Economics, 104(2), 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), *Exploring the limits of bootstrap* (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The two backtests, then the study and its figures. The study reads the bars that the backtests pull, as of the committed record's run, and uses seed 0:

```bash
uv run python scripts/backtest.py futures-dual-ma-trend-financial-slots --family
uv run python scripts/backtest.py futures-broad-trend-slow-daily
uv run python scripts/financial_slots_study.py
uv run python scripts/paper_figures.py
```

The study stops if its run of either version differs from its record on any day by more than $10^{-6}$. It writes `papers/futures-dual-ma-trend-financial-slots/results.jsonl`, and its docstring names each `kind` of line. Every number in the text comes from that file, from the two records in `backtests/`, or from the strategy's page.

### Appendix B: The rule on each of the 21 futures

| Contract | Days on | Sharpe, the rule | Sharpe, held | Difference on less off | p-value |
| --- | --- | --- | --- | --- | --- |
| S&P 500 (ES) | 76% | 0.56 | 0.47 | 1.4 | 0.24 |
| Nasdaq-100 (NQ) | 77% | 0.60 | 0.54 | 2.1 | 0.26 |
| 10-year note (ZN) | 60% | 0.21 | 0.24 | 0.4 | 0.33 |
| Treasury bond (ZB) | 57% | 0.07 | 0.13 | −0.2 | 0.53 |
| Euro (6E) | 53% | 0.06 | −0.02 | 1.0 | 0.24 |
| Gold (GC) | 70% | 0.48 | 0.45 | 2.9 | 0.11 |
| Silver (SI) | 58% | 0.33 | 0.32 | 5.1 | 0.15 |
| Copper (HG) | 62% | 0.22 | 0.29 | 0.5 | 0.43 |
| Platinum (PL) | 56% | 0.15 | 0.24 | −0.6 | 0.52 |
| Crude oil (CL) | 57% | 0.13 | 0.02 | 4.7 | 0.19 |
| Heating oil (HO) | 63% | 0.24 | 0.12 | 7.3 | 0.13 |
| Natural gas (NG) | 32% | −0.02 | −0.38 | 12.7 | 0.12 |
| Corn (ZC) | 40% | −0.23 | −0.06 | −5.0 | 0.78 |
| Soybeans (ZS) | 56% | 0.28 | 0.38 | 1.0 | 0.42 |
| Wheat (ZW) | 39% | −0.21 | −0.19 | −2.5 | 0.69 |
| Cocoa (CC) | 57% | 0.29 | 0.27 | 3.9 | 0.20 |
| Cotton (CT) | 44% | −0.02 | −0.07 | 1.1 | 0.33 |
| Coffee (KC) | 48% | −0.08 | 0.11 | −4.1 | 0.80 |
| Sugar (SB) | 43% | 0.12 | 0.06 | 3.2 | 0.29 |
| Lean hogs (HE) | 59% | 0.06 | 0.09 | −0.1 | 0.47 |
| Live cattle (LE) | 68% | 0.39 | 0.60 | −2.4 | 0.78 |

**Table 6.** The rule in a slot of one sixth in each future alone, December 2001 to December 2026. The Sharpe ratios are net of costs. The difference is the mean return with the signal on less that with it off, before costs, in basis points a day. The p-value is the share of random moves of the signal with a difference at least as large. The first six are the chosen contracts.

### Appendix C: Models

Claude, a model by Anthropic, wrote the thesis, ran the study, drew the figures and wrote this paper. The maintainer set the rule that each unit with the verdict "paper trade" gets a paper.

## Addenda

### 2026-12-26

**The family now has a third trial, and the verdict holds (`draw-1225194653`).** [`futures-dual-ma-trend-calm-downtrends`](../../registry/strategies/futures-dual-ma-trend-calm-downtrends.md) keeps the earlier version's five contracts, in fixed slots, and sells a downtrend only while the 63-day volatility is at or above the 252-day volatility. The evaluator rejects it, with a Sharpe ratio of 0.23. The same contracts always held did as well, so it gives no new support to the timing.

The record of this paper's rule was made again with 3 trials and one more day of data. Its verdict is the same. Its deflated Sharpe ratio goes from 0.995 to 0.989, and the harness's test of timing goes from 0.099 to 0.101, against the limit of 0.10. That test is still at its limit. The text, the tables and `results.jsonl` keep the 2 trials and the 6,446 days that the study used.
