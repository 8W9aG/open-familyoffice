# Does the Pre-FOMC Drift Still Pay as an Overlay on the S&P 500?

US stocks have risen on average in the day before scheduled statements of the Federal Open Market Committee (FOMC). A strategy that holds only on those days gives up the equity premium on all the other days. We test an overlay instead. It holds SPY at all times, and on each statement day it holds a second unit of the S&P 500, the fund IVV, bought with borrowed cash. From 1994 to 2026, net of costs, the overlay earns 11.40% a year with a Sharpe ratio over bills of 0.52 $\pm$ 0.17. SPY bought and held earns 9.50% with 0.48, and the repository's harness gives the overlay the verdict "paper trade" (deflated Sharpe ratio 0.988 over four trials). Only about half of its excess over SPY held comes from the statement days, however: 1.05 percentage points a year of 2.22. The rest arises because the harness's buy and hold leaves its dividends in cash, so its exposure falls. Placebo tests show that the statement days add more than other days do: only 1.5% of random sets of days and 1.9% of shifted calendars match their Sharpe ratio. But the gain has gone. The statement days added 1.99% a year to April 2011 and 0.82% after, and nothing from 2016 on. Most of the gain before 2011 came from 24 statement days in 2008 to 2010, when the window held the crisis's policy news. A paper trade could test the edge of the recent years only over decades, so it can only check that the overlay costs no more than its financing and its trades.

**Status:** Published 2026-12-10. Changes since are in the addenda at the end.

## Introduction

Lucca and Moench (2015, [review](../../docs/literature/pre-fomc-drift.md)) find that the S&P 500 rose by about 49 basis points on average in the 24 hours before scheduled FOMC announcements from September 1994 to March 2011. In their sample that window accounts for about 80% of the realised excess return on US stocks. They also find that the rise does not reverse, that measured volatility is lower in the hours before the announcement, and that the rise is not present before other macroeconomic news. They find the drift hard to explain with standard asset pricing theory. Their own trading rule holds the index for those 24 hours and cash otherwise. They do not ask how the drift should combine with the equity premium of the other days, or whether it lasted after their sample.

The FOMC has met eight times a year since the early 1980s (Lucca & Moench, 2015). So a strategy that holds the index only on those days cannot match a buy and hold on mean return. This repository's first trial of the idea, `pre-fomc-drift`, held SPY on the statement days and bills otherwise, and its harness rejected it for that reason. A levered version, which held five times its capital on those days, lost its gain to costs and to the margin on the borrowed four-fifths. The overlay of this paper keeps the equity premium of every day and adds the drift on top. On a statement day it holds a second unit of the index. If the drift is a few tenths of a percent a day, it pays the cost of the borrowed unit, a few hundredths of a percent a day, many times over.

This paper reports the evidence on that strategy, [`pre-fomc-drift-overlay`](https://open-familyoffice.com/strategies/pre-fomc-drift-overlay.html). Its recorded backtest gives it the verdict "paper trade", the verdict that the evaluation protocol gives to a strategy that may run forward on live data with no money at risk. The project's rule is that each strategy with that verdict gets a paper, which states the claim, the test, and what paper trading must show before any capital goes in. This paper is that record. Its question is whether the verdict rests on the drift, and whether the drift still exists.

The contributions are these:

- A replication of the recorded backtest from the harness's own functions, to within $10^{-6}$ on each of 8,261 days, so that every other run in the paper is of the same rule on the same days.
- A decomposition of the excess return over the benchmark into the part that the statement days add and the part that the benchmark's falling exposure gives away.
- Two placebo tests, which move the second unit to random days and to shifted calendars of statement days.
- The drift by period, from 2000 to 2026, which shows when it stopped and where its gain before 2011 came from.
- The length of paper trade that the result needs, from this project's paper on that question.

The paper bears on research question 1 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks how strategies should be evaluated.

## Related work

Lucca and Moench (2015) measure the drift from 14:00 on the day before an announcement to 14:00 on its day, which ends before the decision. They report that the close-to-close return on the announcement day, the window that this paper's daily data allow, earned about 33 basis points with an annual Sharpe ratio of 0.84 in their sample. Their sample ends in March 2011, and the overlay's harness splits its test on 31 March 2011. The numbers of theirs that this paper quotes come from the Staff Report of August 2013, which the repository's review read. The journal version of 2015 may differ in its sample. The review of their paper in this repository also ran a rough check of the close-to-close return after the sample. It found that the return fell from 32 basis points in 2011 to 2015 to about 2 basis points in 2021 to 2026. This paper measures the same decline inside the strategy, net of its costs.

McLean and Pontiff (2016, [review](../../docs/literature/post-publication-decay.md)) find that the returns of 97 published predictors in the cross-section of stocks are 26% lower out of sample and 58% lower after publication. The drift is a time-series pattern in one index, not a cross-sectional predictor, so their estimate does not apply to it directly. But it gives a reason to expect a decline after 2011, when the working paper appeared. Falck et al. (2022, [review](../../docs/literature/strategy-decay.md)) find that published US equity anomalies lose about half of their Sharpe ratio after publication, and that the decay starts about a year and a half before it, as preprints circulate. MacKinlay (1997, [review](../../docs/literature/event-studies.md)) sets out the event study, whose constant-mean model is the comparison of statement days with other days in this paper.

The repository's evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) and the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)). [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of forward test that a Sharpe ratio needs. [Do Bank Lending Standards Time High-Yield Bonds Over Five Credit Cycles?](../vwehx-lending-standards/README.md) uses timing nulls of the same kind as the placebo tests here.

## Method

**Terms.** A day's *excess return* is a run's net return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. A year has 251.7 daily periods, the number of trading days over the calendar years that the test spans, as the harness counts them. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times the root of 251.7. Its standard error is Lo's (2002) error for independent, normal returns, $\sqrt{(1 + SR^2/2)/T}$ for a daily ratio $SR$ over $T$ days, scaled the same way. The *Sortino ratio* uses a target return of zero. The *maximum drawdown* is the largest fall of wealth from a past peak. Its standard error comes from a circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)) with 30-day blocks, 300 draws and seed 0, which is a heuristic for a path statistic. *Gross exposure* is the summed weight in the funds on a day. *Turnover* is the mean of each rebalance's summed absolute weight changes. A *basis point* (bp) is 0.01%.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict *paper trade* needs, among other checks, a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). It also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, and a positive mean excess return over the benchmark after costs and UK tax. *Look-ahead bias* is the use of data that was not public at the time of the trade. The harness plants an oracle that reads the future, and it fails the run if it does not catch the oracle. *Survivorship bias* is a sample that keeps only assets that survived. *Data snooping* is the choice of a rule after tests of many rules on the same data. The DSR allows for it by counting the trials of the strategy's family. *In-sample* data is the data that the rule's source could have seen. *Out-of-sample* data came later.

**The rule.** Let $e_t$ be 1 when day $t$ ends at the close of a scheduled FOMC statement day, and 0 otherwise. The macro calendar of this repository knows each scheduled meeting from 1 January of its year, so $e_t$ is known at the close of day $t-1$ with no look-ahead. The strategy holds weights

$$
w^{\text{SPY}}_t = 1, \qquad w^{\text{IVV}}_t = e_t,
$$

over day $t$. So on a statement day it holds a gross exposure of 2, and borrows the second unit. On every other day it holds SPY alone. We call the statement days the *eves*, as the strategy does, because the position is set at the close of the eve. SPY and IVV are two exchange-traded funds that track the S&P 500. The second unit is IVV and not more SPY because the repository's grammar gives each ticker one weight. Before IVV's first return in the run, on 22 May 2000, the rule holds SPY alone. The strategy's thesis set the rule before its test. It is the fourth trial of the family `pre-fomc-drift`, after `pre-fomc-drift` (rejected), `pre-fomc-drift-levered` (rejected) and `fomc-cycle-even-weeks` (candidate). The strategy's notes report two corrections to the rule during its test: the test that tells SPY from IVV, and a quoted spread for IVV. Both runs before the fixes were rejected, and both count in the family's trials.

**Data, venue and costs.** The prices are Yahoo Finance's daily closes of SPY from 1993 and IVV from May 2000, with their dividends. The backtest runs from 7 February 1994 to 3 December 2026, 8,261 days. Idle cash earns the bill rate. Borrowed cash pays the bill rate plus a margin spread of 1.5% a year, which accrues on each calendar day over 360. Each fill pays the fixed fee for US stocks of Interactive Brokers and half the fund's spread. The venue's rates are those of the repository's cost model, which records their source. The spread of each fund is the issuer's quoted spread of 1 bp from 9 April 2001, as the registry records it, and an estimate from its daily range before. The tax regime is the United Kingdom's, with open positions not sold at the end. The window is close to close on the statement day. It holds the statement itself, which Lucca and Moench (2015) leave out of their window.

**The replication.** The script `scripts/fomc_overlay_experiments.py` rebuilds the strategy's market, its policy and its simulation with the harness's own functions. Its net daily returns match the recorded backtest to within $10^{-6}$ on every one of the 8,261 days. The gross run takes the fees and the spreads away from the same market.

**The runs.** Each one holds the same funds on the same days.

- *SPY held:* SPY bought on the first day and then held, the strategy's benchmark. Its dividends go to cash, where they earn the bill rate, so its weight in SPY falls over the run. Its mean gross exposure is 90.1%.
- *SPY at 1:* SPY at a weight of 1, reset each day, net of costs. It is the rule without the second unit.

The rule less SPY at 1 is what the eves add. SPY at 1 less SPY held is what full exposure adds against the benchmark. The two parts sum to the rule's excess over the benchmark. Each part is given as a yearly rate: the mean daily difference times 251.7.

**The placebo nulls.** Before costs, the rule's daily return is exactly that of SPY at 1 plus, on each eve, IVV's return less the bill rate and the margin spread. The rebuilt returns match the gross run to within $10^{-7}$ on each day. A placebo moves the second unit to other days, from 22 May 2000 on.

- *Random days:* 10,000 draws of 211 days that are not eves, the number of eves in the span, with seed 0.
- *Shifted calendars:* the calendar of eves moved later by $k$ trading days, with the days at the end moved to the start, for each $k$ from 2 to 6,672. A shift keeps the gaps between eves.
- *Neighbours:* the calendar moved by one day earlier and by one day later. These are the days before each statement day and after it.

The test of the eves against SPY held is a regression of the rule's daily excess return on the benchmark's,

$$
r^{\text{rule}}_t - r^f_t = \alpha + \beta\,(r^{\text{base}}_t - r^f_t) + \varepsilon_t,
$$

with Newey–West standard errors (Newey & West, 1987, [review](../../docs/literature/newey-west-hac.md)) at 9 lags. The lag count is the rule $\lfloor 4(T/100)^{2/9} \rfloor$ at $T$ = 8,261, which comes from later work and not from Newey and West. The same regression on SPY at 1 asks what the eves add after the exposure gap is taken out.

**Figures.** Figure 1 moves: it builds the eves' summed gain up one year at a time, because the argument is about when the gain arose and when it stopped.

## Does the rule pass the harness?

The recorded backtest of 3 December 2026 gives the verdict *paper trade*. The DSR is 0.988 over the family's four trials, above the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%. The mean excess return over SPY held, after costs and tax, is 0.0073% a day. The look-ahead oracle was caught. The universe is two named funds, so no asset can leave it, and the survivorship check does not apply.

Three warnings do not change the verdict. The lower tail exponent of the returns is 2.68 $\pm$ 0.13. An exponent below 4 means that the standard errors that assume a finite kurtosis may be too small. The data-quality check finds 310 missing days in SPY's history and 250 in IVV's, in runs of at most 4 days, and one suspect move in each. The harness also gives 70 warnings of a day's move above four standard deviations. The trading-speed check reports that costs take 9% of the Sharpe ratio before costs, within its limit of a third.

The harness splits the test at the end of Lucca and Moench's (2015) sample, 31 March 2011. Before the split (4,319 days), the rule's Sharpe ratio is 0.52 against the benchmark's 0.50, with a mean excess of 0.0066% a day. After it (3,942 days), the two Sharpe ratios are both 0.82, with a mean excess of 0.0113% a day. So the rule's excess over the benchmark is larger after the source's sample than before it. The next section shows that the eves do not cause this.

## Where does the excess over SPY come from?

Table 1 sets the rule beside its benchmark and beside SPY at 1. The rule earns 1.90 percentage points a year more than SPY held, with a Sharpe ratio of 0.52 against 0.48. The standard errors are 0.17 each, so the difference is far less than one standalone standard error. The rule's drawdown, 52.4%, is a little deeper than the benchmark's 49.4%, because the rule holds more SPY. SPY at 1 earns 0.89 percentage points a year more than SPY held, with no signal at all.

**Table 1.** The rule and two comparisons, net of costs, 7 February 1994 to 3 December 2026 (8,261 days). The Sharpe ratio is over bills, $\pm$ one standard error. The drawdown's standard error is from the block bootstrap.

| | The rule | SPY at 1 | SPY held |
| --- | --- | --- | --- |
| Return a year | 11.40% | 10.39% | 9.50% |
| Volatility | 19.5% | 18.8% | 16.7% |
| Sharpe ratio over bills | 0.52 $\pm$ 0.17 | 0.49 $\pm$ 0.17 | 0.48 $\pm$ 0.17 |
| Sortino ratio | 0.94 | 0.88 | 0.89 |
| Maximum drawdown | 52.4% $\pm$ 8.0% | 55.4% $\pm$ 8.2% | 49.4% $\pm$ 7.6% |
| Mean gross exposure | 102.5% | 100.0% | 90.1% |

SPY at 1 beats SPY held because the two treat dividends differently. SPY at 1 is reset to a weight of 1 each day, so it reinvests each dividend. SPY held keeps its first shares, and its dividends earn the bill rate in cash. So its exposure to SPY falls over the run, to a mean of 90.1%. Any strategy that holds SPY at a constant weight gains this gap. It is a property of the benchmark, not of the rule, and #1903 proposes to remove it.

**Table 2.** The rule's excess over SPY held, split into what the eves add (the rule less SPY at 1) and what full exposure adds (SPY at 1 less SPY held), net of costs, as yearly rates. The last three columns are the Sharpe ratios over bills.

| Span | Days | Eves | Excess | From the eves | From exposure | The rule | SPY at 1 | SPY held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1994 to May 2000 | 1,587 | 0 | 0.01% | 0.00% | 0.01% | 0.89 | 0.89 | 0.90 |
| May 2000 to March 2011 | 2,732 | 87 | 2.62% | 1.99% | 0.63% | 0.13 | 0.04 | 0.02 |
| April 2011 to 2026 | 3,942 | 124 | 2.85% | 0.82% | 2.03% | 0.73 | 0.72 | 0.71 |
| April 2011 to 2015 | 1,196 | 38 | 4.45% | 2.49% | 1.96% | 0.86 | 0.77 | 0.77 |
| 2016 to 2020 | 1,259 | 39 | 2.72% | 0.23% | 2.49% | 0.76 | 0.76 | 0.76 |
| 2021 to 2026 | 1,487 | 47 | 1.65% | $-0.03\%$ | 1.68% | 0.59 | 0.63 | 0.62 |
| All | 8,261 | 211 | 2.22% | 1.05% | 1.18% | 0.52 | 0.49 | 0.48 |

Table 2 shows that over the whole span the two parts are about equal: 1.05 percentage points a year from the eves and 1.18 from exposure. The yearly rates here are means of daily differences, so they do not equal the differences of compound returns in Table 1. Before IVV starts, the rule is SPY at 1, and its excess over SPY held is about zero, because the benchmark has not yet drifted far. After the source's sample, the exposure gap is two and a half times as large as the eves' gain. So the larger mean excess after 2011, which the harness reports, comes from the benchmark and not from the drift. From 2016 on, the eves add nothing, and the rule's Sharpe ratio is that of SPY at 1 or lower.

The regressions say the same. On SPY held, the rule's yearly alpha is 1.04% $\pm$ 0.58%, with a t-statistic of 1.80 and a beta of 1.15. On SPY at 1, the alpha falls to 0.80% $\pm$ 0.53%, with a t-statistic of 1.50 and a beta of 1.03. A beta above 1 on SPY held is the sign of the exposure gap: the rule holds more SPY than its benchmark on almost every day.

## Is the gain the eves, or any day with a second unit?

A second unit of the index earns the equity premium on any day it is held, less its financing. So the rule could beat SPY at 1 with no drift at all, if the premium were larger than the margin. The placebo nulls ask whether the eves add more than other days. They run before costs from 22 May 2000, where the rule's Sharpe ratio over bills is 0.46 and that of SPY at 1 is 0.40.

Figure 2 gives the answer. With the second unit on 211 random days that are not eves, the Sharpe ratio has a mean of 0.39, below that of SPY at 1, and a 95th percentile of 0.44. Only 1.5% of the 10,000 draws reach the rule's 0.46. Of the 6,671 shifted calendars, 1.9% reach it, with a mean of 0.39. So a second unit on an ordinary day costs more in financing and in variance than it earns, and the eves are unusual. The neighbours agree. On the day before each statement day the Sharpe ratio is 0.40, the same as SPY at 1. On the day after it is 0.34, near the 5th percentile of the random draws, 0.34. The day after a statement day had a low mean return in this sample, which this paper does not explain.

![Figure 2](media/placebo.svg)

**Figure 2.** The Sharpe ratio over bills, before costs, from 22 May 2000 to 3 December 2026, of SPY at 1 with the second unit on 211 random days that are not eves, in 10,000 draws. Vertical lines mark the rule, SPY at 1 alone, and the second unit on the day before and on the day after each statement day.

These p-values come from one test of the whole span. The next section shows that the span's gain is not spread over it, so they do not show that the drift exists today.

## Has the drift survived its publication?

Table 3 compares SPY's close-to-close return on the eves with its return on other days. From May 2000 to March 2011, SPY rose a mean of 32.5 bp on the 87 eves, against 0.3 bp on other days, with a t-statistic of 2.36 for the eves' mean. That is close to the 33 bp that Lucca and Moench (2015) report for the same window in their sample. From April 2011 to 2015, the eves' mean was still 32.2 bp, on 38 eves. From 2016 to 2020 it was 4.9 bp, and from 2021 to 2026 it was 2.1 bp, below the mean of other days in both spans. Figure 3 shows the four periods.

**Table 3.** SPY's mean daily return, close to close, on the eves and on other days, with the t-statistic of the eves' mean against zero and the share of eves on which SPY rose. *Second unit* is IVV's mean return on an eve over the bill rate and the margin spread, before costs. *Net* is the mean that the eves add to SPY at 1 after costs, and *summed* is its sum over the span's eves.

| Span | Eves | Eves' mean | t | Rose | Other days | Second unit | Net | Summed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| May 2000 to March 2011 | 87 | 32.5 bp | 2.36 | 61% | 0.3 bp | 30.3 bp | 27.6 bp | 24.0% |
| May 2000 to 2007 | 61 | 10.9 bp | 0.78 | 57% | 1.0 bp | 9.8 bp | 6.4 bp | 3.9% |
| 2008 to 2010 | 24 | 93.3 bp | 2.93 | 71% | $-2.5$ bp | 87.7 bp | 86.7 bp | 20.8% |
| April 2011 to 2026 | 124 | 12.2 bp | 1.18 | 50% | 5.3 bp | 11.7 bp | 11.1 bp | 13.7% |
| April 2011 to 2015 | 38 | 32.2 bp | 1.56 | 58% | 3.9 bp | 32.8 bp | 32.0 bp | 12.2% |
| 2016 to 2020 | 39 | 4.9 bp | 0.38 | 46% | 6.2 bp | 4.4 bp | 3.7 bp | 1.4% |
| 2021 to 2026 | 47 | 2.1 bp | 0.11 | 47% | 5.7 bp | 0.9 bp | 0.3 bp | 0.1% |
| 2016 to 2026 | 86 | 3.4 bp | 0.29 | 47% | 5.9 bp | 2.4 bp | 1.8 bp | 1.6% |
| May 2000 to 2026 | 211 | 20.6 bp | 2.47 | 55% | 3.3 bp | 19.4 bp | 17.9 bp | 37.7% |

![Figure 3](media/periods.svg)

**Figure 3.** SPY's mean daily return, close to close, in basis points, on the eves and on other days, in four periods from May 2000 to December 2026.

Figure 1 shows the path. The eves' summed gain was near zero from 2000 to 2007, rose by about 21 percentage points from 2008 to 2010, kept rising to 2015, and has been flat since. Of the 24 percentage points that the eves added before April 2011, 20.8 came from 24 eves in 2008 to 2010. On those days SPY rose a mean of 93.3 bp. Five of the six largest eves of the whole span fell in the crisis of 2007 to 2009 or in August 2011 (Table 4, Appendix B). The close-to-close window holds each statement's own reaction, so these gains may be as much the market's response to the statements of a crisis as the drift before them. From 2000 to 2007, the eves' mean was 10.9 bp, with a t-statistic of 0.78.

![Figure 1](media/eves.svg)

**Figure 1.** The summed net return that the second unit adds on each eve, after costs and financing, in percent, for the 211 eves from 2000 to 2026. A vertical line marks the end of Lucca and Moench's sample, 31 March 2011. The figure builds up one year at a time.

So the answer is that the drift in this window survived its sample end by about five years and then stopped. The span from 2011 to 2015 still added 2.49% a year, and from 2016 on the eves added 1.6 percentage points in all, over 86 eves. With a standard deviation of about 1.2% a day, the 86 eves since 2016 can only rule out a mean above about 29 bp a day at 95% confidence, so they do not prove that the drift is zero. They do show that it is far smaller than in the source's sample.

## What do costs and financing take?

Costs take little of the result. Before costs, the rule's Sharpe ratio over bills is 0.53, and after costs it is 0.52. The fees and spreads sum to 0.20% a year of the capital, or 1.6% of the summed returns before costs. The harness's trading-speed check gives a larger share, 9%, because it sets the costs in currency against the summed returns. The rule made 3,867 fills, mostly the daily resets of SPY to a weight of 1. Financing the second unit cost 8.7% of the starting capital over the whole run: the bill rate plus a margin spread of about 0.42 bp for each calendar day held.

The spread decides the result after 2011, however. Each eve buys and sells IVV once, so it pays one full spread. After April 2011, the second unit earns 11.7 bp over its financing on a mean eve before costs. So a spread above about 11.7 bp would remove the whole gain of that span. The strategy's notes report that with the harness's estimate of IVV's spread from daily ranges, about 17 bp a trade, the run was rejected. The quoted spread of 1 bp that the recorded run uses is a median of the issuer's quotes, and a fill at the close may cost more. From 2021 on, the second unit earns 0.9 bp on a mean eve before costs, less than that one quoted spread.

## What do the Fama–French factors explain?

We fit the rule's daily excess return over bills on the Fama–French five factors plus momentum (#1842). Over 8,215 days, the factors explain 94% of the variance. The rule loads 1.03 ($\pm$ 0.01) on the stock market, −0.14 ($\pm$ 0.01) on size, 0.09 ($\pm$ 0.01) on profitability and 0.06 ($\pm$ 0.01) on investment. Its alpha after the factors is −0.0% a year ($\pm$ 0.6%, t −0.0). Carhart's four factors give +0.5% (t 0.8). So, after the factors, the rule's return is the market's. A daily regression gives each day one weight, and the eves are about eight days a year. So the fit can't show a drift on those days alone. It does show that the rule as a whole adds no return that the factors don't explain (#1941).

## Discussion

The results fit together. The rule passes the harness, but half of its excess over the benchmark comes from a benchmark that holds less SPY than the rule does. The other half comes from the eves, and the placebo tests show that the eves did add more than other days over 2000 to 2026. But that gain sits in two spans: the crisis years of 2008 to 2010, and 2011 to 2015. Since 2016 the eves add nothing that this test can see. The rule's verdict thus rests on three things: the benchmark's falling exposure, a drift that ended about ten years ago, and the crisis's announcements.

Other explanations remain. The first is that the close-to-close window measures something other than the drift. Lucca and Moench (2015) end their window before the statement, and report a larger Sharpe ratio for the window from the close to 14:00 than for the whole day. A daily overlay cannot hold that window, and the strategy lists intraday futures prices as the data it would need. The second is chance in the other direction. The eves since 2016 are too few to rule out a drift of 10 or 20 bp a day, so the drift may persist at a size that this record cannot see. The third is a change in how the Federal Reserve communicates. A drift that came from uncertainty resolved at the statement would shrink if more of that uncertainty were resolved before it. This paper does not test that account.

The decline fits the pattern that McLean and Pontiff (2016) find for published predictors, although their estimate is for cross-sectional anomalies and not for one calendar pattern. The working paper of Lucca and Moench appeared in September 2011. The eves still paid to 2015, which is consistent with a slow arbitrage of a pattern that needs index exposure on eight days a year. It is also consistent with a pattern that lasted as long as the conditions after the crisis did. This test cannot tell those two apart.

The finding on the benchmark matters beyond this strategy. The harness's buy and hold gives up the dividends' reinvestment, so a strategy that holds the same fund at a constant weight beats it by about 1.2 percentage points a year on SPY with no signal. The verdict's check of excess return over the benchmark and its StepM test on alpha both read that benchmark. Issue #1903 asks the maintainer how to change it.

## Limitations

- **The window holds the statement.** The test holds the index from close to close on the statement day, not from 14:00 to 14:00 as the source does. It measures the drift together with the statement's reaction.
- **The benchmark drifts.** The harness's buy and hold leaves its dividends in cash, which gives the rule about 1.2 percentage points a year of excess with no signal (#1903). The verdict does not allow for it.
- **The spread is a lower bound.** The recorded run pays IVV's quoted median spread of 1 bp. A fill at the close can cost more, and at the harness's range estimate the run was rejected.
- **Few eves after the source.** The 124 eves after March 2011, and 86 since 2016, are too few to measure a drift of a few basis points.
- **No eves before IVV.** The rule holds no second unit before May 2000, so the test has no eves from 1994 to 2000, which are in the source's sample.
- **A past-only regime model doesn't help.** The results by period are not a model of regimes. So the strategy ran later in [the regime study](../../docs/analyses/regimes-for-strategies.md) (#2345), with its variants, settings and test, although it is rejected. The Sharpe ratio, from 1994 to 2026, is +0.52 as it is and +0.50 with a 10% volatility target (D). Held only in the two calmest conditions of the Markov model, it is +0.35 (p = 0.84 against D), with a largest loss of 21.9% in place of 52.4%. Sized by the calmest condition's probability, it is +0.20. With the regime gate in place of its FOMC gate, it is +0.28. So no regime variant beats D, and the verdict stays "rejected".
- **Four trials, two of them fixes.** The DSR deflates over the family's four trials. The two corrections during the test changed the rule after a run, and the second one changed the verdict.
- **The tail is heavy.** The lower tail exponent of 2.68 means that the standard errors that assume a finite kurtosis may be too small.

## Conclusion

The pre-FOMC drift paid as an overlay on the S&P 500 from 2008 to 2015, and not since. Over 2000 to 2026 the eves added more than random days would, with placebo p-values of 1.5% and 1.9%. But their gain came mostly from the crisis's statement days and the years from 2011 to 2015, and from 2016 to 2026 the eves added 1.6 percentage points in all. Half of the rule's excess over its benchmark comes from the benchmark's falling exposure. The verdict "paper trade" is therefore stronger than the evidence for a live drift. The rule's paper trade should expect to earn what SPY at a weight of 1 earns, less its financing and its spreads.

**What could make it fail.** Capacity is not a concern: the rule trades two large S&P 500 funds, and the second one on only eight days a year. Crowding may already explain the decline, since the pattern is public and simple to trade. A change of the market's rules would matter if the Federal Reserve changed when or how it announces decisions. The result that would refute the claim is a paper trade in which the eves add less than their spreads and financing, which they have done since 2021. A second refutation would come from #1903: if the benchmark reinvested its dividends, the rule's excess over it would be only the eves' part.

**What paper trading must show.** The paper-trading-length paper of this project gives the set length of a forward test as $6.18/S^2$ years, for a one-sided 5% test with 80% power, where $S$ is the live yearly Sharpe ratio. At the rule's own 0.52, that is 22.7 years, but that ratio is mostly SPY's. The claim is about the edge over SPY at 1, the eves' net addition. Its information ratio, the yearly mean of the daily difference over its standard deviation, is 0.53 from 2000 to March 2011 and 0.25 after. These give 21.9 and 99.5 years. So no paper trade can test the edge in a useful time. A paper trade can check two things. First, the rule's daily return should match SPY at 1 on every day but the eves, which tests the implementation. Second, the eves' mean net addition, after the spread and the margin, should stay above zero. It was 0.3 bp an eve from 2021 to 2026. If it is below zero over three years of the paper trade, the overlay is a cost and not an edge, and it should be stopped.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Falck, A., Rej, A., & Thesmar, D. (2022). *When do systematic strategies decay?* Quantitative Finance, 22(11), 1955–1969. [doi.org/10.1080/14697688.2022.2098810](https://doi.org/10.1080/14697688.2022.2098810).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Lucca, D. O., & Moench, E. (2015). *The pre-FOMC announcement drift*. Journal of Finance, 70(1), 329–371. [doi.org/10.1111/jofi.12196](https://doi.org/10.1111/jofi.12196).
- MacKinlay, A. C. (1997). *Event studies in economics and finance*. Journal of Economic Literature, 35(1), 13–39. [jstor.org/stable/2729691](https://www.jstor.org/stable/2729691).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The backtest pulls Yahoo Finance's `SPY` and `IVV` bars, the macro calendar's FOMC dates and FRED's `DTB3` into the local store, and records the run. The experiments then rebuild the run from the same store, check it against the record, and write the results. The figures read only the results.

```bash
uv run python scripts/backtest.py pre-fomc-drift-overlay
uv run python scripts/fomc_overlay_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_fomc_overlay.py tests/test_paper_figures.py tests/test_unit_papers.py
```

The experiments stop if the rebuilt net run differs from `backtests/pre-fomc-drift-overlay.json` by more than $10^{-6}$ on any day, or if the placebos' rebuilt returns differ from the gross run. The random placebos and the bootstrap use seed 0. The code is in [`scripts/fomc_overlay_model.py`](../../scripts/fomc_overlay_model.py), [`scripts/fomc_overlay_experiments.py`](../../scripts/fomc_overlay_experiments.py) and [`scripts/fomc_overlay_figures.py`](../../scripts/fomc_overlay_figures.py), and the results are in [`results.jsonl`](results.jsonl).

### Appendix B: The largest eves

**Table 4.** The six eves on which the second unit added the most, net of costs.

| Statement day | SPY's return | Net addition |
| --- | --- | --- |
| 9 August 2011 | 4.65% | 5.14% |
| 16 December 2008 | 4.71% | 4.92% |
| 18 March 2008 | 4.15% | 4.24% |
| 28 January 2009 | 3.38% | 3.31% |
| 4 May 2022 | 3.05% | 3.00% |
| 18 September 2007 | 2.94% | 2.81% |

### Appendix C: Who did the work

A draw of the repository's experiment loop proposed the strategy. Claude Opus 5.5, a model of Anthropic, wrote the strategy's thesis before its test, ran the backtest and the experiments, and wrote this paper. The maintainer set the evaluation protocol and the rule that each strategy with the verdict "paper trade" gets a paper.

## Addenda

### 2026-12-12

**The verdict is now "candidate" (#2745).** The family `pre-fomc-drift` now counts seven trials. The companion paper, [Does the Pre-FOMC Drift Still Pay Before the Statement on Hourly Bars?](../pre-fomc-drift-hourly/README.md), first demoted the overlay to *candidate*. With seven trials, the recorded run before protocol version 9 was *rejected*, with a DSR of 0.944 against the level of 0.95. StepM did not reject a zero alpha, and the mean excess over SPY after costs and tax was below zero.

From protocol version 9 (#2745, 12 December 2026), the probabilistic and deflated Sharpe ratios allow for the serial correlation of the returns. The harness now uses the variance of López de Prado et al. (2026, [SSRN 5520741](https://ssrn.com/abstract=5520741)), with the lag-1 autocorrelation $\hat\rho_1$ of the excess over bills, at the threshold and not at the estimate. Each Sharpe ratio a year is now scaled by Lo's (2002) $\eta(q)$ for AR(1) returns, not $\sqrt{q}$. The overlay's daily excess over bills has a $\hat\rho_1$ of −0.087, and the Ljung–Box test at 10 lags rejects no autocorrelation with $p < 10^{-14}$. A negative $\hat\rho_1$ makes the Sharpe ratio more certain. So the DSR over the seven trials rises to 0.958, and **the verdict changes from *rejected* to *candidate***. The old formula on the same returns gives 0.944, so the formula moves the verdict. StepM and the excess over SPY still fail, so the overlay is not a paper trade. At $\hat\rho_1 = -0.087$, $\eta(252)$ is 17.3, not 15.9, so each daily Sharpe ratio is 9% larger a year than the sections above say. The findings above stand. The eves added nothing from 2016 on, and the verdict tests the overlay against bills, not against SPY.

### 2026-12-22

**The verdict is now *rejected* under price impact (#3492).** Protocol version 15 charges square-root price impact (`Y = 0.5`) on each price fill. On the rerun at the record's time, the overlay's Sharpe ratio over bills falls from 0.556 to 0.541, and its deflated Sharpe ratio falls from 0.957 to 0.945 (below the 0.95 level). So **the verdict changes from *candidate* to *rejected***.

### 2026-12-26

**The verdict is now *rejected*, with an eleventh trial in the family (`draw-1225172533`).** Since the last addendum, the ninth and tenth trials took the DSR above the level of 0.95, and the verdict was *candidate* again, with a DSR of 0.957 over 10 trials. The eleventh trial, [`buy-write-fomc-week-high-vix`](../../registry/strategies/buy-write-fomc-week-high-vix.md), has a Sharpe ratio close to 0. So the trials differ more from one another, and the overlay's DSR falls to 0.905. **The verdict changes from *candidate* to *rejected*.** The overlay's returns and the findings above are the same.
