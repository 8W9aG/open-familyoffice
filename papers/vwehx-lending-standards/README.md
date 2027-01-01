# Do Bank Lending Standards Time High-Yield Bonds Over Five Credit Cycles?

When banks tighten their standards on business loans, firms that depend on credit find it harder to refinance, which suggests a signal for high-yield bonds. We test one such rule over five credit cycles. At the start of each quarter, it holds the Vanguard High-Yield Corporate Fund (VWEHX) when the Federal Reserve's survey shows less net tightening than the survey before, and Treasury bills otherwise. From 1990 to 2026, net of costs, it earns 5.48% a year with a Sharpe ratio over bills of 0.94 $\pm$ 0.17 and a 9.3% maximum drawdown. The fund held earns 5.76% with 0.66 and 31.4%. The fund's stale prices inflate both daily ratios: on monthly returns they are 0.65 and 0.44. The deflated Sharpe ratio is 1.000 over four trials, but the repository's harness gives the rule the verdict "candidate". The fund is not an HMRC reporting fund, so UK tax treats each gain on a sale as income, and the rule's mean return over the fund after tax falls below zero. The timing is real: the rule's alpha over the fund is 1.49% a year (t = 2.46), and only 3.5% of the circular shifts of its quarters, and 0.9% of random orders, beat its Sharpe ratio. The edge is not spread over the cycles, however. Outside July 2007 to December 2009, the rule's Sharpe ratio is 0.74, the same as the fund's. The rule cut the drawdowns of 2008, 2020 and 2022 deeply, but those of 1990 and 1998 to 2002 little or not at all. A decision one quarter late does better, not worse (1.15), so the result does not rest on the estimated release dates of the early surveys. A paper trade at the monthly Sharpe ratio would need 14.7 years, so its outcome will turn on whether a credit crisis falls inside it.

**Status:** Preprint. Work left: #1628 (a review of the source), #1919 (credit and term factors).

## Note of 20 December 2026

From protocol version 14 (#3583), the check "excess after costs and tax" tests the gap of the Sharpe ratios on returns compounded by calendar month. It passes only when a one-sided test finds the gap above 0 at the 10% level. Before, any gap per period above 0 passed. On the rerun at the record's time, the rule's monthly Sharpe ratio over the bills, after costs and tax, beats its benchmark's by 0.015, with a one-sided p-value of 0.39 over 435 months. So its verdict is now *candidate*. Its other checks still pass. The text below gives the record of the earlier protocol.

## Note of 10 December 2026

The family has a third trial, `vwehx-lending-standards-level` (`draw-1210235313`). It holds VWEHX while the survey's net tightening is zero or less, in place of its fall. It was rejected, with a Sharpe ratio of 0.45 against the fund's 0.59 and, outside July 2007 to December 2009, 0.47 against 0.65. It cut the drawdowns of 1990–1992 and 1998–2002 that this rule did not, but it missed most of each recovery. With three trials, this rule's deflated Sharpe ratio is still 1.000, so its verdict is still *paper trade*.

## Note of 11 December 2026

The family has a fourth trial, `vwehx-lending-standards-level-or-easing` (`draw-1211160735`). It holds VWEHX while the survey's net tightening is zero or less, or while this rule holds. So it is back in the fund for the rebounds that the third trial missed. Its verdict is *paper trade*, with a Sharpe ratio of 0.85 against the fund's 0.67 and, outside July 2007 to December 2009, 0.68 against 0.74. Its drawdowns by cycle are those of this rule in 1990–1992 and 1998–2002, and those of the fund in 2022. With four trials, this rule's deflated Sharpe ratio is still 1.000, so its verdict is still *paper trade*, and it stays the best member of the family. [Does the Level of Bank Tightening Add to Its Change?](../vwehx-lending-standards-level-or-easing/README.md) compares the two rules quarter by quarter, and finds that the level adds no timing.

## Note of 12 December 2026

The harness now taxes a gain on a US-listed fund that is not an HMRC reporting fund as income (#2746), and VWEHX has never been one. Under that rule, the rule's mean excess over the fund after costs and tax falls from $+0.0009\%$ to $-0.0010\%$ a day, so its verdict is now *candidate*. The text below gives the record of 12 December 2026, with four trials and data to 10 December 2026. The section on costs and tax gives the cause.

## Note of 14 December 2026

From protocol version 11 (#2948), the verdict's check of the excess after costs and tax reads the Sharpe ratio over the bills, not the mean return. The rule passes it when its Sharpe ratio after costs and tax beats the fund's. On the rerun of 14 December 2026, the rule's mean excess over the fund after tax is still $-0.0010\%$ a day, but its Sharpe ratio after tax beats the fund's by 0.0020 a day. So its verdict is *paper trade* again. The rule holds the fund about half the time, so a lower mean return with less risk is what its design gives.

## Introduction

The supply of bank credit moves with the business cycle. The Federal Reserve's Senior Loan Officer Opinion Survey asks banks, usually each quarter, whether they tightened or eased their standards for commercial and industrial loans. Lown and Morgan (2006) find that shocks to these standards are "significantly correlated with innovations in commercial loans at banks and in real output". Their measure is the survey's index of bank lending standards. They also find that standards explain business loans and output better than loan rates do. Their work is about loans and output. It does not test a trade.

A firm that issues high-yield bonds depends on credit that it can refinance. When banks tighten, such a firm finds new credit harder to get, and the risk that it defaults rises. So the change in the survey may tell an investor when to hold high-yield bonds. That mechanism, and the step from loans and output to bond returns, is this paper's own reasoning and not Lown and Morgan's. If the step holds, the holders of high-yield bonds who stay in through a tightening lose to an investor who leaves.

This paper reports the evidence on one strategy of this repository, [`vwehx-lending-standards`](https://open-familyoffice.com/strategies/vwehx-lending-standards.html). The strategy's recorded backtest gave it the verdict "paper trade", the verdict that the evaluation protocol gives to a strategy that may run forward on live data with no money at risk. The project's rule is that each strategy with that verdict gets a paper, which states the claim, the test and what paper trading must show before any capital goes in. This paper is that record. A rerun under the UK tax rules for offshore funds (#2746) has since lowered the verdict to "candidate", and the paper reports that rerun.

The strategy revises an earlier one, `hyg-lending-standards`, which applies the same rule to the iShares high-yield ETF (HYG) from 2007. That first trial also got the verdict "paper trade", with a Sharpe ratio of 0.58 against HYG's 0.26. Its write-up found that most of its excess came from 2008. HYG starts in 2007, so its test held about three credit cycles. The revision moves the rule to a mutual fund whose price history on Yahoo Finance starts in 1980. Its test from 1990 holds five cycles: 1990 to 1992, 1998 to 2002, 2007 to 2009, 2020, and 2022 to 2023. The question is whether the edge is a property of the credit cycle in general, or of 2008 alone.

The contributions are these:

- A replication of the recorded backtest from the harness's own functions, to within $10^{-6}$ on each of 9,114 days, so that every other run in the paper is of the same rule on the same days.
- Three tests of the timing: a regression on the fund held, the circular shifts of the rule's quarters, and random orders of them. Each one asks whether the rule's choice of quarters adds return over the same time in the fund.
- The result by credit cycle, and with the financial crisis left out. These show that the edge comes from three of the five cycles, and mostly from one.
- The rule with its decision one quarter late, to test the estimate of when each early survey became public.
- The length of paper trade that the result needs, from this project's paper on that question.

The paper bears on research question 8 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks which public series help to predict which others.

## Related work

Lown and Morgan (2006) use a vector autoregression on the loan officer survey's measure of standards. Their abstract reports that "credit standards strongly dominate loan rates in explaining variation in business loans and output". We could read only the abstract: the journal sells its full text, and the host of the open working paper did not answer. So this paper cites only the claims of the abstract. It does not know their sample's dates, the lags at which standards lead, or whether they study credit spreads. A full review of the source is open as #1628.

The repository's evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) and the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)). Two earlier papers of this project bear on this one. [Does quarterly volatility targeting of Bitcoin and Ether earn its paper trade?](../crypto-vol-managed/README.md) found a strategy with the same verdict and a smaller drawdown than its asset. But its Sharpe ratio was no higher than the asset's at the same mean exposure. This paper uses the same exposure-matched null, which follows Cederburg et al. (2020, [review](../../docs/literature/volatility-managed-portfolios-reply.md)). They show that the spanning regressions of Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)) can find a gain that a real-time investor does not get. Gârleanu and Pedersen (2011, [review](../../docs/literature/margin-based-asset-pricing.md)) regress the gap between corporate bonds and their credit default swaps on the same survey of credit standards, monthly from 2005 to 2009. They find an $R^2$ of up to 67% for high yield. So the survey moves with stress in high-yield prices in the same months, which bears on whether it can lead them. [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of forward test that a Sharpe ratio needs.

## Method

**Terms.** A day's *excess return* is the strategy's net return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. A year has 251.8 daily periods, the number of trading days over the calendar years that the test spans, as the harness counts them. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times the root of 251.8. Its standard error is Lo's (2002) error for independent, normal returns, $\sqrt{(1 + SR^2/2)/T}$ for a daily ratio $SR$ over $T$ days, scaled the same way. The *Sortino ratio* uses a target return of zero. The *maximum drawdown* is the largest fall of wealth from a past peak. Its standard error comes from a circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)) with 30-day blocks, 300 draws and seed 0. The bootstrap's theorems cover the mean only, so this error for a path statistic is a heuristic. *Gross exposure* is the weight in the fund on a day. The rest of the capital earns the bill rate. *Turnover* is the mean of each rebalance's summed absolute weight changes.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict *paper trade* needs, among other checks, a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). It also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, and a positive mean excess return over the benchmark after costs and UK tax. *Look-ahead bias* is the use of data that was not public at the time of the trade. The harness plants an oracle that reads the future, and it fails the run if it does not catch the oracle. *Survivorship bias* is a sample that keeps only assets that survived. *Data snooping* is the choice of a rule after tests of many rules on the same data. The DSR allows for it by counting the trials of the strategy's family. *In-sample* data is the data that the rule's source could have seen. *Out-of-sample* data came later.

**The rule.** Let $D_q$ be the net percentage of banks that tightened their standards on commercial and industrial loans to large and middle-market firms, in the survey that was public at the start of quarter $q$ (FRED's `DRTSCILM`). The strategy holds the fund in quarter $q$ when

$$
D_q < D_{q-1},
$$

that is, when the latest survey shows less net tightening than the survey before. Otherwise it holds bills. It is long only, holds the whole book in the fund or none of it, and acts on the first trading day of each quarter. Its one parameter, the number of surveys back, is 1. The thesis of `hyg-lending-standards` set the rule before any test, and the revision kept it unchanged. So the family `hyg-lending-standards` has two trials: the first on HYG and this one on VWEHX.

**Data, venue and costs.** The fund's prices are daily closes of VWEHX from Yahoo Finance, adjusted for distributions, from 1980. The series `DRTSCILM` starts in 1990, and the rule needs two surveys, so the first decision is at the start of the fourth quarter of 1990. The backtest runs from 2 October 1990 to 10 December 2026, 9,114 days. The harness reads each survey as it was public at the time. ALFRED's record of when the Federal Reserve published each value starts on 20 April 2010. Each survey from before then counts from an estimated release: its own date plus the median lag of the surveys from 2010 on. Each fill pays the fixed fee of Interactive Brokers for US stocks. The fund is an open-end mutual fund that trades once a day at its net asset value, so it has no bid-ask spread. The fund pays the costs of its own bond trades inside that value. The harness models no redemption fee and no limit on round trips. The tax regime is the United Kingdom's, with open positions not sold at the end.

**The replication.** The script `scripts/lending_experiments.py` rebuilds the strategy's market, its policy and its simulation with the harness's own functions. Its net daily returns match the recorded backtest to within $10^{-6}$ on every one of the 9,114 days. The gross run takes the fee away from the same market. So the comparisons in this paper are of the same rule, on the same days, under the same costs.

**The nulls.** A null holds the same fund without some part of the rule.

- *VWEHX held:* the fund bought on the first day and held, the strategy's benchmark.
- *VWEHX at 52%:* the fund at a weight of 52.4%, the rule's mean exposure, reset each quarter, with the rest in bills. Between resets the weight drifts, so its mean exposure is 52.5%. It asks whether the rule does better than holding less of the fund all the time.
- *Shifted timings:* the rule's sequence of 145 quarterly states, each in the fund or in bills, rotated by 1 to 144 quarters. A shift keeps the share of quarters in the fund and the length of each run of quarters, but puts each run at the wrong time.
- *Random timings:* 10,000 random orders of the same states, with seed 0. An order keeps the share of quarters in the fund but not the runs.

The shifted and random timings run before costs, so the rule's gross run is their comparison. The test of the timing against the fund held is a regression of the rule's daily excess return on the fund's,

$$
r^{\text{rule}}_t - r^f_t = \alpha + \beta\,(r^{\text{fund}}_t - r^f_t) + \varepsilon_t,
$$

with Newey–West standard errors (Newey & West, 1987, [review](../../docs/literature/newey-west-hac.md)) at 10 lags. The lag count is the rule $\lfloor 4(T/100)^{2/9} \rfloor$ at $T$ = 9,114, which comes from later work and not from Newey and West. A positive $\alpha$ is return that the rule's exposure to the fund does not explain.

**The late rule.** The same rule, with each decision moved one quarter later: the rule holds in quarter $q$ what it would have chosen for quarter $q-1$. It is a diagnostic of the estimated release dates. It is not a trial, it is not recorded, and the verdict does not read it.

**Figures.** Figure 1 moves: it builds the wealth and drawdown paths up one year at a time, because the argument is about which cycles the rule escaped, in time order.

## Does the rule pass the harness?

The recorded backtest of 12 December 2026 gives the verdict *candidate*. The DSR is 1.000 over the family's four trials, above the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%. But the mean excess return over the fund, after costs and tax, is below zero, at $-0.0010\%$ a day, so that check fails. Under the earlier tax model it was $+0.0009\%$, and the verdict was *paper trade*. The rule held the fund 52.4% of the time. The look-ahead oracle was caught. The universe is one named fund, so no asset can leave it, and the survivorship check does not apply.

Four warnings do not change the verdict. The lower tail exponent of the returns is 1.73 $\pm$ 0.08. An exponent below 4 means that the standard errors that assume a finite kurtosis may be too small. An exponent below 2 suggests that even the variance may not be finite, which makes any Sharpe ratio unstable. The flat runs of the fund's closes may cause part of this estimate. The data-quality check counts 363 runs of five or more equal closes in the fund's history. The harness also gives 131 warnings of a day's move above four standard deviations. Of these, 58 fall before the test starts. Some of the others are real, such as the fall of 4.9% on 17 September 2001. The harness's trading-speed check reports that costs take 8% of the Sharpe ratio before costs, within its limit of a third. Last, the release dates of the surveys before 2010 are estimates, which the section on the late rule tests.

The harness also splits the test at the end of 2006, the year of the source's publication. Before the split (4,097 days), the rule's mean excess over the fund is below zero, at $-0.0035\%$ a day. After it (5,017 days), it is above zero, at $+0.0006\%$ a day. So the rule's edge over the fund arose after the source, but the span after the source holds 2008.

## Does the rule beat holding the fund?

Table 1 sets the rule beside the fund held and the fund at the rule's mean exposure. The rule earns 0.27 percentage points a year less than the fund, with 63% of its volatility and less than a third of its drawdown. Its Sharpe ratio over bills is 0.94, against 0.66 for the fund and 0.69 for the fund at 52%. The standard errors are 0.17 each, so the difference from either null is less than two standalone standard errors. The two runs share most of their days, however, so the regression below is the sharper test.

These daily ratios assume independent returns, and the fund's are not independent. A high-yield fund's net asset value uses bond prices that are often stale, so its daily excess returns have a first-order autocorrelation of 0.30, and the rule's have 0.22. Lo (2002) shows that positive autocorrelation inflates a Sharpe ratio that one scales up from short periods. On returns over blocks of 21 trading days, the autocorrelation falls to 0.11 and 0.09. The Sharpe ratios fall to 0.65 for the rule, 0.44 for the fund, and 0.45 for the fund at 52%. So the levels in Table 1 are too high, but the rule's lead over both nulls is about the same.

**Table 1.** The rule and two nulls, net of costs, 2 October 1990 to 10 December 2026 (9,114 days). The Sharpe ratio is over bills, $\pm$ one standard error. The drawdown's standard error is from the block bootstrap.

| | The rule | VWEHX held | VWEHX at 52% | The late rule |
| --- | --- | --- | --- | --- |
| Return a year | 5.48% | 5.76% | 4.36% | 5.76% |
| Volatility | 2.88% | 4.54% | 2.36% | 2.57% |
| Sharpe ratio over bills | 0.94 $\pm$ 0.17 | 0.66 $\pm$ 0.17 | 0.69 $\pm$ 0.17 | 1.15 $\pm$ 0.17 |
| Sortino ratio | 2.90 | 1.80 | 2.67 | 3.56 |
| Maximum drawdown | 9.3% $\pm$ 1.9% | 31.4% $\pm$ 6.8% | 16.4% $\pm$ 3.5% | 6.8% $\pm$ 1.8% |
| Mean exposure | 52.4% | 100% | 52.5% | 51.8% |

Holding the fund at 52% halves its drawdown, to 16.4%, but it keeps the fund's Sharpe ratio, because it cuts the return with the risk. The rule's drawdown is about half again smaller, at 9.3%. So unlike the volatility-targeted crypto rule of the earlier paper, this rule does more than hold less of its asset.

![Figure 1](media/wealth.svg)

**Figure 1.** Wealth of 1 (top) and the fall from its last peak (bottom), net of costs, for the rule, the fund held and the fund at 52%, from 1990 to 2026. The shaded quarters are those in which the rule holds bills. The figure builds up one year at a time.

Figure 1 shows where the difference comes from. The rule and the fund track each other closely until 2007. The fund then falls 31.4% in 2007 and 2008, while the rule holds bills from October 2007 to March 2009 and falls 4.8%. The rule also holds bills through the first quarter of 2020 and through 2022 and 2023, when the fund falls 19.7% and 14.3%.

## Is the gain timing, or only less exposure?

The regression of the rule's daily excess return on the fund's gives a yearly alpha of 1.49% $\pm$ 0.61%, a t-statistic of 2.46, a beta of 0.40 and an $R^2$ of 0.40. So the rule earns more than its mean exposure to the fund explains, and the difference is about 2.5 standard errors from zero.

The two timing nulls agree (Figure 3). Before costs, the rule's Sharpe ratio is 0.98. Of the 144 circular shifts of its quarters, 5, or 3.5%, reach it. Their mean is 0.49, and their 95th percentile is 0.89. Of the 10,000 random orders, 0.9% reach it, with a mean of 0.49. The null timings earn less than the fund at 52%, because a book that moves between all in and all out has more variance than a book that holds a constant share. So the rule's choice of quarters adds return that neither its share of time in the fund nor the length of its runs explains.

![Figure 3](media/timing.svg)

**Figure 3.** Left: the Sharpe ratio over bills, before costs, of each of the 144 circular shifts of the rule's quarters, with the rule's own ratio marked. Right: the fund's mean return over bills in a quarter, in the 76 quarters that the rule holds it and in the 69 that it holds bills.

The quarters tell the same story. In the 76 quarters that the rule holds the fund, the fund earns a mean of 1.39% over bills, and it beats bills in 66% of them. In the 69 quarters that the rule holds bills, it earns 0.14%, and beats bills in 59%. Welch's t-statistic of the difference is 2.12. The fund's excess return is also less variable in the quarters that the rule holds it, with a standard deviation of 3.20% against 3.84%.

## Does the edge hold across the credit cycles?

The thesis set one more test before the run: with the days from July 2007 to December 2009 left out, the rule's Sharpe ratio must be above the fund's. Table 2 gives the answer. It is 0.74 for the rule and 0.74 for the fund, and 0.75 for the fund at 52%. So this result refutes that part of the thesis. Outside the financial crisis, the rule earns the fund's return per unit of risk with half the exposure, and no more.

**Table 2.** The Sharpe ratio over bills, net of costs, by span.

| Span | Days | The rule | VWEHX held | VWEHX at 52% | The late rule |
| --- | --- | --- | --- | --- | --- |
| 1990 to 2006 | 4,097 | 0.81 | 0.86 | 0.87 | 1.25 |
| 2007 to 2026 | 5,017 | 1.05 | 0.55 | 0.58 | 1.07 |
| 2010 to 2026 | 4,261 | 0.67 | 0.67 | 0.69 | 0.95 |
| All but July 2007 to December 2009 | 8,482 | 0.74 | 0.74 | 0.75 | 1.09 |

Before the source's publication, from 1990 to 2006, the rule's Sharpe ratio is a little below the fund's, at 0.81 against 0.86. From 2010 on, after the crisis, the two are equal at 0.67. The whole gap of Table 1 comes from the span from 2007 to 2009, which the rule's escape from 2008 fills.

![Figure 2](media/cycles.svg)

**Figure 2.** The maximum drawdown in each of the five credit cycles, net of costs, of the rule, the fund held and the fund at 52%.

Figure 2 shows the drawdowns by cycle. In 1990 to 1992, the rule fell 4.2%, the same as the fund, and it earned 33.6% against the fund's 43.8%. In 1998 to 2002 it fell 9.3% against 10.7%, and earned 14.6% against 5.0%. In the three later cycles, it fell 4.8% against 31.4%, 2.8% against 19.7%, and 0.1% against 14.3%. The five spans are those of the strategy's thesis, set before the test. The falls in high yield date them, not an outside record of credit cycles, and the span of 2022 to 2023 is as much a rise in rates as a credit cycle. The two early cycles differ from the later ones in two ways that this test cannot separate. Their falls in high yield were smaller, and the release dates of their surveys are estimates.

## Does the result rest on the estimated release dates?

Before 2010, the rule reads each survey from an estimated release date, not a recorded one. If the estimate were too early, the rule would read some surveys before they were public, and its result would hold look-ahead bias. A decision one quarter late reads each survey at least three months after the estimate, which is later than any plausible release.

The late rule does better, not worse (Tables 1 and 2). Its Sharpe ratio is 1.15 over the whole span, 1.25 from 1990 to 2006, and 1.09 with the crisis left out. Its drawdown is 6.8%. So the result does not come from surveys read too early. The late rule's gain also suggests that the survey's news reaches high-yield prices slowly, or that tightening comes in runs that a later reading still catches. This test cannot tell those two apart. The late rule is a single diagnostic, chosen after we knew the rule's result, so its Sharpe ratio is not evidence for a new strategy. A late variant would need its own thesis and would count as a third trial of the family.

## What do costs and tax take?

Costs take little. Before costs the rule's Sharpe ratio is 0.98, and after costs it is 0.94. The fees sum to 0.13% a year of the capital, or 2.4% of the summed returns before costs. The harness's trading-speed check reports a larger share, 8%, because it sets the costs in currency against the summed returns. Either way the share is well under the check's limit of a third. The rule changes its holding at most four times a year, and the fund has no spread.

UK tax decides the verdict. VWEHX has never been on HMRC's list of reporting funds. So the harness taxes each gain on a sale of the fund as an offshore income gain, at the income rate, with no annual exempt amount and no offset from capital losses (#2746). The fund held realises no gain, because the harness does not sell open positions at the end, but the rule sells the fund each time it moves to bills. When the harness taxed those gains as capital gains, the rule's mean excess over the fund after costs and tax was $+0.0009\%$ a day. Under the offshore-fund rules it is $-0.0010\%$ a day, and the verdict is *candidate*. Before tax, the rule earns 0.27 percentage points a year less than the fund. Its lead is in risk, not in return, and the excess test reads return.

## What do the Fama–French factors explain?

We fit the rule's daily excess return over bills on the Fama–French five factors plus momentum (#1842). Over 9,086 days, the factors explain 3% of the variance. Every loading is 0.02 or less. The rule's alpha after the factors is +2.5% a year ($\pm$ 0.6%, t 4.0). Carhart's four factors give +2.5% (t 3.9). So the equity factors don't explain the rule's return. A high-yield bond fund's return comes mostly from credit and term premia, which these factors don't hold (#1919).

## Discussion

The results fit together. The rule beats the fund held on its Sharpe ratio, its drawdown and its alpha. The timing nulls show that its choice of quarters matters, and the late rule shows that the choice does not rest on surveys read too early. But the evidence comes mostly from one episode. With the financial crisis left out, the rule's Sharpe ratio is the fund's, and in the two cycles before 2007 its drawdowns were the fund's or a little smaller. The result is best read as follows. The survey's change caught the large credit crises of 2008, 2020 and 2022, and in other times it cost little, since holding the fund half the time at the same Sharpe ratio is a fair trade.

Other explanations remain. The first is chance: three escapes out of five cycles is a small sample, and a rule that missed 2008 would not have its verdict. The timing nulls allow for this in part, since they ask how often a wrong timing does as well over the same 36 years. But they cannot know how many rules like this one others proposed and did not run. The second is that the survey itself responds to market stress. If banks tighten when credit markets are already falling, the rule may follow the market more than it leads it. The link that Gârleanu and Pedersen (2011) find between the survey and high-yield prices in the same months fits that reading, and so does the late rule's gain. This paper does not test it. The third is that the result reflects interest rates and not credit. Rates rose fast in 2022, and the rule held bills through that year. This paper does not measure how much of the fund's fall in 2022 came from rates.

The paper's step from loans to bonds is its own. Lown and Morgan (2006) find that standards move with loans and output, and that standards explain them better than loan rates. They say nothing, in their abstract, about bond returns. So this paper's evidence is not a test of their claim. It is a test of a trade that their claim suggests.

The first trial and this one agree. On HYG from 2007, the rule's Sharpe ratio was 0.58 against 0.26, with most of the gap from 2008. On VWEHX from 1990, it is 0.94 against 0.66, with the gap again from 2008. The longer history adds two cycles in which the rule did not help. So the answer to the revision's question is that the edge is not a property of every credit cycle. It is a property of the large ones in this sample.

## Limitations

- **We read the source's abstract only.** The paper cites no claim of Lown and Morgan (2006) beyond their abstract. Their sample, their lags and any link to credit spreads are unknown here (#1628).
- **The release dates before 2010 are estimates.** The late rule shows that the result does not need them to be right, but the rule's own decisions before 2010 rest on them.
- **The fund is a mutual fund.** It trades once a day at its net asset value. The fund's own rules on frequent trading and any redemption fee are not modelled. The rule changed its holding 60 times in 145 quarters. A fill on the day of the signal is not certain.
- **The early prices are not clean.** The data-quality check finds many flat runs and large moves, mostly before 1990. A fund's adjusted closes from Yahoo Finance are not a total-return index.
- **Equity factors only.** The factor fit uses the Fama–French equity factors (#1842), not credit and term factors (#1919).
- **A past-only regime model doesn't help.** In [the regime study](../../docs/analyses/regimes-for-strategies.md) (#1532), a gate on the two calmest market conditions cuts the Sharpe ratio from 0.97 to −0.03 over 1991–2026. Sizing by the probability of the calmest condition cuts it to −0.16, and putting the regime gate in place of the lending-standards gate cuts it to 0.04. A 10% volatility target gives 0.71. No regime variant passes the study's paired test against that target, so the strategy stays as it is.
- **The tail is heavy and the prices are stale.** The lower tail exponent of 1.73 suggests that the variance may not be finite. The daily returns have positive autocorrelation, so the daily Sharpe ratios and their errors are too high. The monthly ratios in the text are the safer reading.
- **Four trials, and little unseen data.** The DSR of 1.000 deflates over the family's four trials, so it removes little. The first trial already covered 2007 to 2026 on HYG, and its result shaped this one. Only 1990 to 2006 is new to the family, and there the rule trails the fund (0.81 against 0.86).
- **One parameter and few cycles.** The rule has one integer parameter, which the paper does not vary. The test holds five credit cycles, and the evidence comes from three.

## Conclusion

Bank lending standards timed high-yield bonds well in the large credit crises of 2008, 2020 and 2022, and not in the two cycles before 2007. Over 36 years, the rule has a higher Sharpe ratio than the fund (0.94 against 0.66, or 0.65 against 0.44 on monthly returns), a third of its drawdown, and an alpha with a t-statistic of 2.46. Few wrong timings match it. Outside the financial crisis, however, it earns the fund's Sharpe ratio and no more. After UK tax, which treats each gain on the fund as income, its mean return is below the fund's, so its verdict is *candidate*. A paper trade, if the verdict returns, should expect to look like the fund held half the time, until a credit crisis tests it.

**What could make it fail.** Capacity is a small concern: the rule trades a large public fund at most four times a year. Crowding is possible, since the survey is public and well known. A change of the market's rules would matter more. If Vanguard enforced its frequent-trading policy against the rule's round trips, or if the Federal Reserve changed the survey's questions or its timing, the rule could not run as tested. The result that would refute the claim is a credit crisis in which high-yield bonds fall more than 15% while the rule holds the fund. A second is a span of many years outside crises in which the rule's Sharpe ratio falls well below the fund's.

**What paper trading must show.** The paper-trading-length paper of this project gives the set length of a forward test as $6.18/S^2$ years, for a one-sided test at 5% with 80% power, where $S$ is the live yearly Sharpe ratio. With the verdict *candidate*, the rule starts no paper trade, so this paragraph says what one would have to show. At the measured daily 0.94, that is 7.0 years, and at half of it, 28.1 years. At the monthly 0.65, which allows for the stale prices, it is 14.7 years. So a paper trade cannot settle the Sharpe ratio in a useful time. It can check two things faster. First, outside crises, the rule should earn about the fund's Sharpe ratio, and its returns should track the fund at 52%. A paper trade that falls well short of that, over three years or more, would show that the rule costs more than it should in quiet times. Second, the paper trade must run until a fall in high yield of at least 10%, and the rule must hold bills through most of it. That is the claim that the evidence supports.

## Addendum: the rule on a market price

The limitations say that the fund's stale prices make its daily Sharpe ratios too high. This addendum runs the same rule on a market price. The long history of the ICE BofA US High Yield Index is paid, and FRED serves only its last three years. So the test uses HYG, the iShares ETF of high-yield bonds, which trades on an exchange (#2747). The rule and its dates do not change, and only the fund does. These runs are diagnostics, not trials, and the verdict does not read them. HYG starts in 2007, so they say nothing on the crises before it. Table 3 covers the days that both funds have, from 3 July 2007 to 18 December 2026. The run on VWEHX matches the recorded backtest to within $2 \times 10^{-6}$ on each day.

**Table 3.** The rule on each fund and each fund held, net of costs, over the same 4,898 days. The Sharpe ratios are over bills, and the autocorrelation is of the daily excess returns at a lag of one day.

| | Return a year | Sharpe ratio, daily | Sharpe ratio, monthly | Autocorrelation | Maximum drawdown |
| --- | --- | --- | --- | --- | --- |
| The rule on VWEHX | 4.62% | 1.06 $\pm$ 0.23 | 0.67 | 0.28 | 7.3% |
| VWEHX held | 4.45% | 0.58 $\pm$ 0.23 | 0.38 | 0.37 | 30.8% |
| The rule on HYG | 4.92% | 0.58 $\pm$ 0.23 | 0.55 | -0.02 | 10.3% |
| HYG held | 3.83% | 0.26 $\pm$ 0.23 | 0.27 | 0.00 | 35.2% |

On HYG the daily returns have no autocorrelation, and the rule's daily Sharpe ratio is about half of its ratio on VWEHX. On daily returns the rule leads its fund by 0.48 on VWEHX and by 0.32 on HYG. On monthly returns, where staleness matters less, it leads by 0.29 and 0.28. This suggests that stale prices inflate the level of the rule's Sharpe ratio, but do not make its lead. The rule's alpha over the fund is 2.12% a year on VWEHX (t = 2.50) and 2.60% on HYG (t = 2.33). Neither lead is beyond chance: the studentised test of the two monthly Sharpe ratios gives p = 0.35 on VWEHX and 0.22 on HYG. The rule also held bills through the last fall of the crisis, from January to 9 March 2009, in which HYG held lost 17.2% and VWEHX 2.1%. The lead still rests on few events, as the paper says: HYG adds a better price for the same crises, and no new crisis.

Table 4 splits HYG's loss of 2022. The Treasury part is the excess return over bills of IEF, the iShares ETF of Treasury bonds of 7 to 10 years, times the ratio of HYG's duration to IEF's. The rest is the credit part. The ratio is an assumption, because we found no published durations for 2022. [This project's paper on the two funds](../hyg-ief-relative-momentum/README.md) takes about 4 and 7.5 years, a ratio of 0.53. So the table gives three ratios around 0.5.

**Table 4.** The sum of HYG's daily excess returns in 2022, in %, as a Treasury part and a credit part, by the ratio of the durations. The last three rows cover the 250 days on which the rule held bills.

| Days | Ratio | Excess return | Treasury part | Credit part |
| --- | --- | --- | --- | --- |
| All of 2022 | 0.4 | −13.6 | −7.3 | −6.3 |
| All of 2022 | 0.5 | −13.6 | −9.1 | −4.5 |
| All of 2022 | 0.6 | −13.6 | −10.9 | −2.7 |
| The rule in bills | 0.4 | −13.6 | −6.9 | −6.6 |
| The rule in bills | 0.5 | −13.6 | −8.6 | −4.9 |
| The rule in bills | 0.6 | −13.6 | −10.4 | −3.2 |

Rates were the larger part of the year's loss: 67% of it at a ratio of 0.5, and 54% to 80% over the range. The rule held bills on all but one day of the year, so its escape has the same split. A signal from bank lending should warn of credit losses, not of a rise in rates. So at least half of what the rule escaped in 2022 was not the mechanism of its thesis.

The runs are in [`market_price.jsonl`](market_price.jsonl), and [`scripts/high_yield_market_price.py`](../../scripts/high_yield_market_price.py) makes them again from the shared local store.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics, 138(1), 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015).
- Gârleanu, N., & Pedersen, L. H. (2011). *Margin-based asset pricing and deviations from the law of one price*. The Review of Financial Studies, 24(6), 1980–2022. [doi.org/10.1093/rfs/hhr027](https://doi.org/10.1093/rfs/hhr027).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Lown, C., & Morgan, D. P. (2006). *The credit cycle and the business cycle: New findings using the loan officer opinion survey*. Journal of Money, Credit and Banking, 38(6), 1575–1597. [doi.org/10.1353/mcb.2006.0086](https://doi.org/10.1353/mcb.2006.0086).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The backtest pulls Yahoo Finance's `VWEHX` bars and FRED's `DRTSCILM` and `DTB3` into the local store, and records the run. The experiments then rebuild the run from the same store, check it against the record, and write the results. The figures read only the results.

```bash
uv run python scripts/backtest.py vwehx-lending-standards
uv run python scripts/lending_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_lending.py tests/test_paper_figures.py tests/test_unit_papers.py
```

The experiments stop if the rebuilt net run differs from `backtests/vwehx-lending-standards.json` by more than $10^{-6}$ on any day. The random timings and the bootstrap use seed 0. The code is in [`scripts/lending_model.py`](../../scripts/lending_model.py), [`scripts/lending_experiments.py`](../../scripts/lending_experiments.py) and [`scripts/lending_figures.py`](../../scripts/lending_figures.py), and the results are in [`results.jsonl`](results.jsonl).

### Appendix B: Who did the work

A draw of the repository's experiment loop proposed the revision. Claude Opus 5.5, a model of Anthropic, wrote the strategy's thesis before its test, ran the backtest and the experiments, and wrote this paper. The maintainer set the evaluation protocol and the rule that each strategy with the verdict "paper trade" gets a paper.
