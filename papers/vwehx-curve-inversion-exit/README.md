# Leaving High-Yield Bonds for a Year After the Yield Curve Inverts: Seven Exits in 44 Years

The slope of the Treasury yield curve is a well-known leading indicator of US recessions, and high-yield bonds tend to lose in recessions, which suggests a timing rule for them. We test one such rule. At the start of each quarter, it holds the Vanguard High-Yield Corporate Fund (VWEHX) unless the 10-year less three-month Treasury spread was at or below zero on any of its last 252 daily values, and Treasury bills otherwise. From 1983 to 2026, net of costs, it earns 6.44% a year with a Sharpe ratio over bills of 0.77 $\pm$ 0.15 and a 21.7% maximum drawdown. The fund held earns 5.80% with 0.48 and 31.4%. The repository's harness gives the rule the verdict "paper trade" (deflated Sharpe ratio 1.000 over one trial), and its alpha over the fund is 1.41% a year (t = 2.62). But the whole edge comes from seven exits, and two of them, in 1989 to 1991 and 2006 to 2008, carry most of it. Five exits beat the fund, a count that a fair coin gives 23% of the time. The two exits since 2019 lost. On HYG, an exchange-traded fund whose price is not stale, the rule's Sharpe ratio from 2007 is 0.30 against HYG's 0.26, much less of a lead than on VWEHX over the same years (0.78 against 0.58). A paper trade at the monthly Sharpe ratio needs 23.5 years. So it can check only whether the rule leaves before the next recession, not its Sharpe ratio.

**Status:** Preprint. Work left: #1802 (a review of the source).

## Introduction

The slope of the Treasury yield curve is among the best-known leading indicators of US recessions. Estrella and Mishkin (1998) evaluate financial variables as predictors of recessions from one to eight quarters ahead. In the 1996 staff report of their work, the version that we read, they conclude that "beyond 1 quarter, however, the slope of the yield curve emerges as the clear individual choice". Their work predicts recessions. It does not test a trade, and it says nothing about the returns of any asset after an inversion.

A high-yield bond pays a spread over Treasuries for the risk that its issuer defaults. The rule's premise, which this paper does not test directly, is that defaults rise in recessions and that the spread widens before and during them. So if an inversion warns of a recession a year or more ahead, a holder of high-yield bonds might leave when the curve inverts and come back a year after the last inverted day. That step, from a forecast of recessions to a rule for high-yield bonds, is this paper's own and not Estrella and Mishkin's. If it holds, the investors who stay in high yield for its coupon through an inversion lose to the investor who leaves.

This paper reports the evidence on one strategy of this repository, [`vwehx-curve-inversion-exit`](https://open-familyoffice.com/strategies/vwehx-curve-inversion-exit.html). Its recorded backtest gives it the verdict "paper trade", the verdict that the evaluation protocol gives to a strategy that may run forward on live data with no money at risk. The project's rule is that each strategy with that verdict gets a paper. The paper states the claim, the test and what paper trading must show before any capital goes in. This paper is that record.

The question that matters is how much evidence the backtest holds. The test spans 44 years and 11,009 trading days, but the rule changes its holding only 13 times. The protocol's deflated Sharpe ratio counts days, so it sees far more evidence than seven decisions to leave can give. This paper therefore studies the rule exit by exit.

The contributions are these:

- A replication of the recorded backtest from the harness's own functions, to within $10^{-6}$ on each of 11,009 days, so that every other run in the paper is of the same rule on the same days.
- A decomposition of the rule's whole gain over the fund into its seven exits, with a sign test over them and the rule's Sharpe ratio with each exit filled in.
- Three tests of the timing: a regression on the fund held, the circular shifts of the rule's quarters, and random orders of them.
- Two checks of named weaknesses: the rule with a spread of exactly zero counted as not inverted, and the same rule on HYG, whose market price is not stale.
- The length of paper trade that the result needs, from this project's paper on that question.

The paper bears on research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks what the strategies with the verdict "paper trade" have found.

## Related work

Estrella and Mishkin (1998) fit probit models of an NBER recession $k$ quarters ahead on one financial or macroeconomic series at a time. Their measure of the slope is the "10 year-3 month Treasury spread", averaged over each quarter, and their sample runs from the first quarter of 1959 to the first quarter of 1995. In Table 2 of the staff report, the spread's in-sample pseudo $R^2$ is 0.071 one quarter ahead, rises to 0.296 four quarters ahead, and falls to 0.078 seven quarters ahead. In their words, the slope "seems to be an accurate predictor of real activity, especially between two and six quarters ahead". They report that "stock prices are useful with 1-3 quarter horizons", and that the spread "typically performs better by itself out of sample than in conjunction with other variables". We read the 1996 staff report of the Federal Reserve Bank of New York, a scan from which we took the text by optical character recognition. We did not read the 1998 journal version, so its wording and its table numbers may differ from the quotes here. A full review of the source is open as #1802.

The rule's window of one year matches the horizon at which the spread fits best in sample in that table, about four quarters. We did not check their out-of-sample results by horizon. The rule's form, a binary exit on any inverted day, is not theirs. In the parts that we read, they fit a probability of recession to the spread's level and set no threshold at zero. The spread series also differs. The rule reads FRED's daily `T10Y3M`, the 10-year constant-maturity yield less the three-month bill rate, and not a quarterly average.

The repository's evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) and the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)). Lo (2002) also shows that serial correlation biases a Sharpe ratio that one scales up from short periods. Stale prices cause such correlation, so his result bears on this fund. Three earlier papers of this project bear on this one. [Do Bank Lending Standards Time High-Yield Bonds Over Five Credit Cycles?](../vwehx-lending-standards/README.md) times the same fund each quarter on the Federal Reserve's survey of lending standards. It found that the rule's lead over the fund came mostly from 2008, and that the rule cut the fund's drawdowns of 2008, 2020 and 2022. This paper uses its replication, its timing nulls and its measures of stale prices. [High-Yield Bonds While Banks Ease Their Lending Standards](../hyg-lending-standards/README.md) ran that rule on HYG. [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of forward test that a Sharpe ratio needs.

The strategy's thesis also names an earlier unit, `tlt-curve-inversion`, which held long Treasuries in the year after an inversion and was rejected. That unit needed a recession to start inside a fixed year, so that Treasuries rally. This one needs only that high yield does worse than bills in the year after an inversion. The two differ in their asset, their direction and their claim, so they are separate families, and the deflated Sharpe ratio of this one counts one trial.

## Method

**Terms.** A day's *excess return* is the strategy's net return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. A year has 252.0 daily periods, the number of trading days over the calendar years that the test spans, as the harness counts them. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times the root of 252.0. Its standard error is Lo's (2002) error for independent, normal returns, $\sqrt{(1 + SR^2/2)/T}$ for a daily ratio $SR$ over $T$ days, scaled the same way. The *Sortino ratio* uses a target return of zero. The *maximum drawdown* is the largest fall of wealth from a past peak. Its standard error comes from a circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)) with 30-day blocks, 300 draws and seed 0. The bootstrap's theorems cover the mean only, so this error for a path statistic is a heuristic. *Gross exposure* is the weight in the fund on a day, and the rest of the capital earns the bill rate.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict *paper trade* needs, among other checks, a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). It also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, and a positive mean excess return over the benchmark after costs and UK tax. *Look-ahead bias* is the use of data that was not public at the time of the trade. The harness plants an oracle that reads the future, and it fails the run if it does not catch the oracle.

**The rule.** Let $s_d$ be the 10-year less three-month Treasury spread on day $d$, in percentage points, as public at the start of quarter $q$ (FRED's `T10Y3M`). The strategy holds the fund in quarter $q$ when

$$
\min_{d \in W_q} s_d > 0,
$$

where $W_q$ is the set of the last 252 daily values before the quarter, about one year. Otherwise it holds bills. It is long only, holds the whole book in the fund or none of it, and acts on the first trading day of each quarter. Its two parameters, the window of 252 values and the level of zero, were set in the thesis before any test, as the same values as in `tlt-curve-inversion`. They were not searched.

An *exit* is a run of consecutive quarters in which the rule holds bills. In an exit, the rule earns the bills and the fund held earns the fund. So the exit's *gain* is

$$
g = \frac{1 + R_{\text{bills}}}{1 + R_{\text{fund}}} - 1,
$$

where $R_{\text{bills}}$ and $R_{\text{fund}}$ are the compound returns over the exit. The product of the exits' $1 + g$ is the rule's wealth over the fund's, before costs, because the rule holds the fund in every other quarter.

**Data, venue and costs.** The fund's prices are daily closes of VWEHX from Yahoo Finance, adjusted for distributions, from 1980. The spread starts in 1982, and the first year of it fills the rule's window, so the backtest runs from 5 April 1983 to 10 December 2026, 11,009 days. ALFRED's record of when FRED published each value of the spread starts in 2014. Each value from before then counts from an estimated first release. The spread is computed from market yields and is seldom revised, so this matters little. Each fill pays the fixed fee of Interactive Brokers for US stocks. The fund is an open-end mutual fund that trades once a day at its net asset value, so it has no bid-ask spread. The harness models no redemption fee and no limit on round trips. The tax regime is the United Kingdom's, with open positions not sold at the end.

**The replication.** The script `scripts/curve_exit_experiments.py` rebuilds the strategy's market, its policy and its simulation with the harness's own functions. Its net daily returns match the recorded backtest to within $10^{-6}$ on every one of the 11,009 days. The gross run takes the fee away from the same market. So the comparisons in this paper are of the same rule, on the same days, under the same costs.

**The nulls.** A null holds the same fund without some part of the rule.

- *VWEHX held:* the fund bought on the first day and held, the strategy's benchmark.
- *VWEHX at 67%:* the fund at a weight of 67.1%, the rule's mean exposure, reset each quarter, with the rest in bills. It asks whether the rule does better than holding less of the fund all the time.
- *Shifted timings:* the rule's sequence of 175 quarterly states, each in the fund or in bills, rotated by 1 to 174 quarters. A shift keeps the share of quarters in the fund and the length of each run, but puts each run at the wrong time.
- *Random timings:* 10,000 random orders of the same states, with seed 0. An order keeps the share of quarters in the fund but not the runs.

The shifted and random timings run before costs, so the rule's gross run is their comparison. The test of the timing against the fund held is a regression of the rule's daily excess return on the fund's,

$$
r^{\text{rule}}_t - r^f_t = \alpha + \beta\,(r^{\text{fund}}_t - r^f_t) + \varepsilon_t,
$$

with Newey–West standard errors (Newey & West, 1987, [review](../../docs/literature/newey-west-hac.md)) at 10 lags, as in the earlier paper on the fund. A positive $\alpha$ is return that the rule's exposure to the fund does not explain.

**Diagnostics.** Three more runs are not trials. They are not recorded, and the verdict does not read them. The *late rule* moves each decision one quarter later. The *rule at zero* sets the level to $-0.005$, so that a spread of exactly 0.00 counts as not inverted. The *rule on HYG* applies the same rule to the iShares iBoxx High Yield Corporate Bond ETF from July 2007, with HYG held as its benchmark.

**Figures.** Figure 2 moves. It builds the wealth and drawdown paths up one year at a time, because the argument is about which recessions the rule left before, in time order.

## Does the rule pass the harness?

The recorded backtest of 12 December 2026 gives the verdict *paper trade*. The DSR is 1.000 over one trial, above the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%. The mean excess return over the fund, after costs and tax, is above zero, at 0.0034% a day. It was 0.0039% before the harness taxed gains on funds that are not HMRC reporting funds as income (#2746). The rule held the fund 67.1% of the time. The look-ahead oracle was caught. The universe is one named fund, so no asset can leave it.

Four warnings do not change the verdict. The lower tail exponent of the returns is 1.52 $\pm$ 0.06. An exponent below 4 means that the standard errors that assume a finite kurtosis may be too small, and one below 2 suggests that even the variance may not be finite. The data-quality check counts 363 runs of five or more equal closes in the fund's history, the longest 42 days. The harness also gives 131 warnings of a day's move above four standard deviations, 21 of which fall before the test starts. The trading-speed check reports that costs take none of the Sharpe ratio, since the rule trades about once in three years.

The harness splits the test at the end of 1998, the year of the source's publication. Before the split (3,981 days), the rule's mean excess over the fund is $+0.0035\%$ a day. After it (7,028 days), it is $+0.0015\%$ a day. So the edge held after the source, at less than half its size before.

On the Fama–French five factors with momentum, the harness's regression gives the rule an alpha of 2.58% a year (standard error 0.73%), with a market beta of 0.04 and an $R^2$ of 0.04. Equity factors explain little of a high-yield fund, so this alpha is mostly the fund's own return over bills. The regression on the fund, below, is the test of the timing.

## Does the rule beat holding the fund?

Table 1 sets the rule beside the fund held, the fund at the rule's mean exposure and the late rule. The rule earns 0.64 percentage points a year more than the fund, with 79% of its volatility and about two thirds of its drawdown. Its Sharpe ratio over bills is 0.77, against 0.48 for the fund and 0.50 for the fund at 67%. The standard errors are 0.15 each, so the difference from either null is less than two standalone standard errors. The two runs share most of their days, however, so the regression below is the sharper test.

**Table 1.** The rule and three comparisons, net of costs, 5 April 1983 to 10 December 2026 (11,009 days). The Sharpe ratio is over bills, $\pm$ one standard error. The drawdown's standard error is from the block bootstrap.

| | The rule | VWEHX held | VWEHX at 67% | The late rule |
| --- | --- | --- | --- | --- |
| Return a year | 6.44% | 5.80% | 5.12% | 6.85% |
| Volatility | 3.62% | 4.61% | 3.07% | 3.43% |
| Sharpe ratio over bills | 0.77 $\pm$ 0.15 | 0.48 $\pm$ 0.15 | 0.50 $\pm$ 0.15 | 0.92 $\pm$ 0.15 |
| Sharpe ratio, monthly returns | 0.51 | 0.34 | 0.34 | 0.65 |
| Sortino ratio | 2.67 | 1.83 | 2.44 | 3.11 |
| Maximum drawdown | 21.7% $\pm$ 4.5% | 31.4% $\pm$ 6.2% | 20.9% $\pm$ 4.1% | 14.4% $\pm$ 2.5% |
| Mean exposure | 67.1% | 100% | 67.1% | 67.0% |

The daily ratios assume independent returns, and the fund's are not independent. The daily excess returns of the fund and of the rule both have a first-order autocorrelation of 0.26. We read this as a sign of stale prices in the fund's net asset value, since high-yield bonds trade seldom, but this paper does not test that cause. Lo (2002) shows that positive autocorrelation inflates a Sharpe ratio scaled up from short periods. On returns over blocks of 21 trading days, the autocorrelation falls to 0.13 and 0.14, and the Sharpe ratios fall to 0.51 for the rule and 0.34 for the fund. The levels in Table 1 are too high, but the rule's lead over the fund is about the same in proportion.

Holding the fund at 67% cuts its drawdown to 20.9%, about the rule's, but it keeps the fund's Sharpe ratio, because it cuts the return with the risk. Unlike the lending-standards rule on the same fund, which had a third of the fund's drawdown, this rule's drawdown is no smaller than that of a constant two thirds of the fund. The reason is one quarter. In the fourth quarter of 2008, the year after the last inverted day of 2007 had passed, and the rule held the fund through its worst fall.

![Figure 1](media/spread.svg)

**Figure 1.** The 10-year less three-month Treasury spread from 1982 to 2026, weekly, with the days at or below zero marked. The shaded spans are the rule's seven exits. The label over each one is its gain against the fund, before costs.

![Figure 2](media/wealth.svg)

**Figure 2.** Wealth of 1 (top, log scale) and the fall from its last peak (bottom), net of costs, for the rule, the fund held and the fund at 67%, from 1983 to 2026. The shaded spans are the exits. The figure builds up one year at a time.

Figures 1 and 2 show where the difference comes from. The rule leaves after each of the inversions of 1989, 1998, 2000, 2006 to 2007, 2019 and 2022 to 2025. It also leaves once in 2017, after one day on which the spread was exactly 0.00. In 1990 and in 2000 to 2001 it avoided the fund's falls. In 2008 it avoided the first nine months of losses but not the last three. In 2019 to 2020 and from 2023, it held bills while the fund gained.

## Which exits carry the edge?

Table 2 lists the exits. Five of the seven gained, and two lost. Under the null that each exit gains or loses with probability one half, five or more gains of seven come by chance with probability 0.23. So the count of exits that gained is no evidence on its own.

**Table 2.** The rule's exits, with the inverted days before each one, and each exit's returns before costs. The gain is bills' growth over the fund's, less 1. The last exit is still open at the end of the test.

| Exit | Quarters | Inverted days before it | Fund | Bills | Gain |
| --- | --- | --- | --- | --- | --- |
| April 1989 to March 1991 | 8 | 27 and 28 March 1989 | −0.4% | +16.4% | +16.9% |
| October 1998 to December 1999 | 5 | 10 to 22 September 1998 | +3.3% | +6.0% | +2.6% |
| July 2000 to March 2002 | 7 | 7 April to 3 July 2000 | +0.3% | +7.2% | +6.8% |
| April 2006 to September 2008 | 10 | 17 January to 20 March 2006 | −4.0% | +9.9% | +14.5% |
| July 2017 to June 2018 | 4 | 14 April 2017 (0.00) | −0.2% | +1.4% | +1.6% |
| April 2019 to March 2021 | 8 | 22 to 28 March 2019 | +11.6% | +1.9% | −8.6% |
| January 2023 to December 2026 | 16 | 18 October 2022 to 3 January 2023 | +24.0% | +19.6% | −3.6% |

The product of the seven exits' $1 + g$ is 1.314, and the rule's gross wealth over the fund's is 1.314. So the exits account for the whole gain, as the method requires, and the quarters in the fund add nothing. Most of it comes from two exits. The exit of 1989 to 1991 gained 16.9%, since bills grew 16.4% while the fund lost 0.4%, and the exit of 2006 to 2008 gained 14.5% before the fund's worst quarter.

![Figure 3](media/exits.svg)

**Figure 3.** Left: each exit's gain, %. Right: the rule's Sharpe ratio over bills, before costs, when it holds the fund through that one exit, against the rule's 0.78 and the fund's 0.48.

Figure 3 fills in one exit at a time. With the exit of 1989 to 1991 filled in, the rule's Sharpe ratio before costs falls from 0.78 to 0.65. With the exit of 2006 to 2008 filled in, it falls to 0.67, and with that of 2000 to 2002 to 0.70. Each of the others moves it by less than 0.03. Filling in the exit of 2019 to 2021, which lost 8.6%, lowers the Sharpe ratio a little, to 0.76. That exit missed the fund's gain, but it also missed the fund's fall of March 2020. So no single exit makes the rule, but three exits from before 2009 make most of it.

## Is the gain timing, or only less exposure?

The regression of the rule's daily excess return on the fund's gives a yearly alpha of 1.41% $\pm$ 0.54%, a t-statistic of 2.62, a beta of 0.62 and an $R^2$ of 0.62. So the rule earns more than its mean exposure to the fund explains. The regression counts days, however, and its errors allow for autocorrelation over 10 days only. The alpha comes from seven exits, as Table 2 shows, so its t-statistic overstates the evidence in the way that the DSR does.

The two timing nulls agree with the regression (Figure 4). Before costs, the rule's Sharpe ratio is 0.78. Of the 174 circular shifts of its quarters, 2.9% reach it. Their mean is 0.40, and their 95th percentile is 0.72. Of the 10,000 random orders, 0.6% reach it, with a mean of 0.40. The fund beat bills by a mean of 1.10% in the 117 quarters that the rule held it, and fell short of bills by 0.41% in the 58 quarters that it did not (Welch's t = 2.63). The shifts are the fairer null, because they keep the long runs in bills. With 174 shifts, their p-value can only be a multiple of 1/174, and five shifts reach the rule.

![Figure 4](media/timing.svg)

**Figure 4.** Left: the Sharpe ratio over bills, before costs, of each of the 174 circular shifts of the rule's quarters, with the rule's 0.78. Right: the fund's mean return over bills in a quarter in which the rule holds it, and in one in which it holds bills.

## Did the rule leave before each recession?

The test spans four recessions, by the peak and trough months of the NBER's business-cycle dates. Table 3 gives the return and the drawdown of the rule and the fund from each recession's peak month to its trough month.

**Table 3.** The rule, the late rule and the fund in the four recessions of the test, net of costs: the total return, and the maximum drawdown inside the window.

| Recession | Rule | Late rule | VWEHX held |
| --- | --- | --- | --- |
| July 1990 to March 1991 | +5.3%, 0.0% | +5.3%, 0.0% | 0.0%, 14.2% |
| March to November 2001 | +2.5%, 0.0% | +2.5%, 0.0% | −2.8%, 9.6% |
| December 2007 to June 2009 | +4.4%, 21.7% | +20.6%, 8.1% | −7.2%, 30.5% |
| February to April 2020 | +0.2%, 0.0% | +0.2%, 0.0% | −7.4%, 19.7% |

The rule held bills through the whole of three recessions. In the fourth, from 2007 to 2009, it held bills until the end of September 2008 and then held the fund through its fall of the last quarter of 2008. The late rule, which held bills one quarter longer, avoided that fall and then held the fund for its rebound in 2009. So the late rule's lead in Table 1 comes mostly from one quarter. It does not show that a longer window is better in general, since one quarter more in bills would also have cost more in 2019 to 2021 and from 2023.

In the `T10Y3M` data, the inversion of 2022 to 2025 was the longest since the series starts in 1982, and no recession followed it by the end of the test. The rule has held bills since January 2023, and the fund gained 24.0% while bills gained 19.6%. This is the case that the thesis named as the one that could refute it. The exit had cost 3.6% by December 2026, which is less than the cost of the exit of 2019 to 2021.

## Do the results hold apart from the fund's stale prices and one data point?

**The spread at exactly zero.** On 14 April 2017, Good Friday, `T10Y3M` is exactly 0.00. The rule needs a value above zero, so it held bills from July 2017 to June 2018 with no inversion. With the level set to $-0.005$, that exit goes away. The rule's Sharpe ratio becomes 0.75, against 0.77, and its return 6.40% a year, against 6.44%. So the artefact helped by chance, and only a little. The rule was not changed after the test.

**Before and after the source, and over recent years.** Table 4 gives the Sharpe ratio over bills on four spans. The rule leads the fund in each. Before 1999 it leads by 0.30. From 1999 it leads by 0.27, and from July 2009, after the last recession in the sample in which an exit gained, it leads by 0.12.

**Table 4.** The Sharpe ratio over bills, net of costs, on each span, from daily returns.

| Span | Days | Rule | VWEHX held | VWEHX at 67% | Late rule |
| --- | --- | --- | --- | --- | --- |
| April 1983 to December 1998 | 3,981 | 0.84 | 0.54 | 0.55 | 0.84 |
| January 1999 to December 2026 | 7,028 | 0.72 | 0.45 | 0.47 | 0.98 |
| July 2007 to December 2026 | 4,892 | 0.78 | 0.58 | 0.59 | 1.07 |
| July 2009 to December 2026 | 4,389 | 0.95 | 0.83 | 0.85 | 0.93 |

**On HYG.** VWEHX's net asset value is stale, and a stale price could flatter a rule that leaves when the market is calm and comes back after a fall. HYG trades on an exchange at market prices. Its daily excess returns have an autocorrelation of 0.00, and the rule's on HYG 0.03, against 0.26 on VWEHX. Table 5 sets the rule on HYG beside HYG held, from 3 July 2007 to 10 December 2026.

**Table 5.** The rule on HYG and HYG held, net of costs, July 2007 to December 2026. Neither run is a trial of the verdict.

| | Rule on HYG | HYG held |
| --- | --- | --- |
| Return a year | 3.87% | 3.80% |
| Volatility | 8.79% | 10.82% |
| Sharpe ratio over bills | 0.30 $\pm$ 0.23 | 0.26 $\pm$ 0.23 |
| Sharpe ratio, monthly returns | 0.30 | 0.28 |
| Maximum drawdown | 25.2% | 35.2% |

On HYG the rule cuts the drawdown by about 10 percentage points, as on VWEHX. But it leads HYG's Sharpe ratio by only 0.04, against a lead of 0.20 on VWEHX over nearly the same days (Table 4). Part of that difference may be the fund's smoothing, and part may be the fund's different holdings and fees. This test cannot tell the two apart. The years from July 2007 hold parts of four of the seven exits, and two of those lost. So the check on HYG is weak, but it does not support a large edge on a price that is not stale.

## What do costs take?

Costs take little. The rule changes its holding 13 times in 44 years. The fee takes 0.025% a year and 0.4% of the Sharpe ratio before costs. The fund pays the costs of its own bond trades inside its net asset value, so the rule pays them too, but so does the fund held.

UK tax takes a little more since #2746. VWEHX has never been an HMRC reporting fund, so the harness taxes each gain on a sale of the fund as income, not as a capital gain. The rule sells the fund on each of its seven exits, and the fund held sells nothing. The rule's mean excess over the fund after costs and tax fell from 0.0039% to 0.0034% a day, which is still above zero, so the verdict holds.

## Discussion

The results fit together, and they are thinner than the verdict suggests. The rule beats the fund held on its Sharpe ratio and its alpha, and few wrong timings match it. But the whole gain is seven exits, and three of them, all before 2009, make most of it. The DSR of 1.000 and the alpha's t-statistic of 2.62 count 11,009 days. The evidence is closer to seven events, of which five gained, a result that chance gives 23% of the time.

The mechanism fits the three exits that gained most. Each one followed an inversion that came before a recession, and each held bills while the fund fell or lagged bills. It fits the two exits that lost less well. The inversion of 2019 came before the recession of 2020, but that recession came from a pandemic, and the fund recovered within the year. The inversion of 2022 to 2025 has had no recession after it by the end of the test. One reading, which this paper does not test, is that the signal has weakened since 2019. Another is that a signal of this kind gives some false alarms, and that two in seven is not unusual. Estrella and Mishkin (1998), in the parts that we read, give no rate of false alarms, and seven events cannot separate the two readings.

Other explanations remain. The first is chance in the choice of the rule. The thesis set the window and the level before the test, and the DSR counts one trial. But the rule's form, a one-year exit after an inverted day, is a natural choice for anyone who knows the yield curve's record. So the true number of rules like it that someone has tried is probably larger than one. The second is the fund's stale prices. The test on HYG suggests that much of the lead on VWEHX may not survive on a market price, although its years hold the rule's two losing exits. The third is the timing of 2008. Most of the rule's largest drawdown comes from one quarter, which a window one quarter longer avoids. A rule whose result turns on one quarter in one recession should not be trusted on its drawdown.

The paper's step from recessions to bond returns is its own. Estrella and Mishkin (1998) find that the spread predicts recessions, in sample best about a year ahead. They say nothing about high-yield bonds. So this paper's evidence is not a test of their claim. It is a test of a trade that their claim suggests, and on seven events it neither supports nor refutes that trade.

## Limitations

- **We read one version of the source.** The text comes from the 1996 staff report, by optical character recognition of a scan. We did not read the 1998 journal version, and a full review is open (#1802).
- **Seven events.** The test holds seven exits and four recessions. The DSR, the regression and the Sharpe ratio's error count days, so each overstates the evidence. The sign test over exits has little power.
- **Stale prices and a heavy tail.** The fund's daily returns have an autocorrelation of 0.26, so the daily Sharpe ratios and their errors are too high. The lower tail exponent of 1.52 suggests that the variance may not be finite. The monthly ratios are the safer reading. This project's [review of the maximum drawdown](../../docs/literature/maximum-drawdown.md) notes that smoothed returns give observed drawdowns that are too small, so both drawdowns in Table 1 may understate the real ones.
- **No index.** The unit's `wanted` names the ICE BofA US High Yield Index. FRED serves only its last three years, and its long history is paid, so the rule was not tested on it. HYG, from 2007, is the only check on a price that is not stale.
- **The fund is a mutual fund.** It trades once a day at its net asset value. The fund's rules on frequent trading and any redemption fee are not modelled. The rule trades about once in three years, so these matter little.
- **The early prices are not clean.** The data-quality check finds 363 flat runs and 131 large moves, 21 of the moves before the test starts. A fund's adjusted closes from Yahoo Finance are not a total-return index.
- **Equity factors only.** The factor fit uses the Fama–French equity factors, not credit and term factors (#1919).
- **One quarter decides the drawdown.** The rule's largest drawdown comes from the fourth quarter of 2008, which the late rule avoids. The paper does not vary the window, because each change is a new trial.

## Conclusion

Leaving high-yield bonds for a year after the yield curve inverts beat holding them from 1983 to 2026. The rule's Sharpe ratio over bills is 0.77 against the fund's 0.48, or 0.51 against 0.34 on monthly returns, with an alpha over the fund that has a t-statistic of 2.62. But the evidence is seven exits, not 11,009 days. Five exits gained, and two exits from before 2009 carry most of the edge. The two exits since 2019 lost, and on HYG, whose price is not stale, the rule's lead was small. The rule is best read as an exit before recessions that worked in 1990, 2001 and most of 2008, and that has cost a little since.

**What could make it fail.** Capacity is a small concern: the rule trades a large public fund about once in three years. Crowding is possible, since the signal is public. If many investors sold high yield after an inversion, prices would move before the rule acts. A change of the market's rules would matter more. If the curve stays flat or inverted for long spans with no recession, the rule will hold bills for long spans and lose the coupon, as it did from 2023. The result that would refute the claim is a recession with a fall in high yield of more than 15% while the rule holds the fund. A second is a further inversion with no recession, in which the rule holds bills for two years or more while the fund gains.

**What paper trading must show.** The paper-trading-length paper of this project gives the set length of a forward test as $6.18/S^2$ years, for a one-sided test at 5% with 80% power, where $S$ is the live yearly Sharpe ratio. At the measured daily 0.77, that is 10.4 years, and at half of it, 41.8 years. At the monthly 0.51, which allows for the stale prices, it is 23.5 years. So a paper trade cannot settle the Sharpe ratio in a useful time. The paper trade starts with the rule in bills. The last inverted day was 16 October 2025, so, with no new inversion, the rule goes back into the fund at the start of 2027. A paper trade can check two things. First, outside exits, the rule must track the fund held, which it does by construction, so any gap shows an error in the live system. Second, it must run until the next recession, and the rule must hold bills through most of the fall in high yield that comes with it. That is the claim that the evidence supports.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Estrella, A., & Mishkin, F. S. (1998). *Predicting U.S. recessions: Financial variables as leading indicators*. The Review of Economics and Statistics, 80(1), 45–61. [doi.org/10.1162/003465398557320](https://doi.org/10.1162/003465398557320).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The backtests pull Yahoo Finance's `VWEHX` and `HYG` bars and FRED's `T10Y3M` and `DTB3` into the local stores, and record the runs. The experiments then rebuild the run from the same store, check it against the record, and write the results. The figures read only the results.

```bash
uv run python scripts/backtest.py vwehx-curve-inversion-exit
uv run python scripts/backtest.py hyg-lending-standards
uv run python scripts/curve_exit_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_curve_exit.py tests/test_paper_figures.py tests/test_unit_papers.py
```

The experiments stop if the rebuilt net run differs from `backtests/vwehx-curve-inversion-exit.json` by more than $10^{-6}$ on any day. The random timings and the bootstrap use seed 0. The code is in [`scripts/curve_exit_model.py`](../../scripts/curve_exit_model.py), [`scripts/curve_exit_experiments.py`](../../scripts/curve_exit_experiments.py) and [`scripts/curve_exit_figures.py`](../../scripts/curve_exit_figures.py). It uses the measures of [`scripts/lending_model.py`](../../scripts/lending_model.py) and [`scripts/lending_experiments.py`](../../scripts/lending_experiments.py). The results are in [`results.jsonl`](results.jsonl).

### Appendix B: Who did the work

An explore draw of the repository's experiment loop proposed the strategy. Claude Opus 5.5, a model of Anthropic, wrote the strategy's thesis before its test and ran its backtest. In a later session, the same model ran the experiments and wrote this paper. The maintainer set the evaluation protocol and the rule that each strategy with the verdict "paper trade" gets a paper.
