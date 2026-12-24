# High-Yield Bonds While Banks Ease Their Lending Standards: A Rule That Missed Three Sell-Offs

A quarterly rule holds HYG, a high-yield corporate bond fund, when the Federal Reserve's survey of bank loan officers shows less net tightening of business-loan standards than the survey before, and holds Treasury bills otherwise. We test it from July 2007 to December 2026, net of trading costs and before UK tax, as the first of four trials of its family. The rule earned 4.93% a year with a maximum drawdown of 10.3%, against 3.83% and 35.2% for HYG bought and held, and its Sharpe ratio over bills was 0.58 against 0.26. Its deflated Sharpe ratio was 0.964 over two trials, so the evaluator gave it the verdict "paper trade". A third trial of the family, in December 2026, lowered it to 0.907, under the level of 0.95, so the verdict is now "rejected". A fourth trial lowered it to 0.894, and a fifth to 0.893. The edge is narrower than these numbers suggest. The rule held bills through each of HYG's three largest falls, in 2007–2008, 2020 and 2022, where HYG lost 35%, 22% and 16%. From 2010 on, its Sharpe ratio equals HYG's (0.35 against 0.35). Random timing with the same number of quarters in HYG matched the rule in 1.1% of draws over the whole sample, but in 32% of draws from 2010. A block-bootstrap interval on the Sharpe-ratio difference runs from −0.12 to 0.72. So the excess over HYG comes from 2007–2009 alone. Avoiding the falls of 2020 and 2022 did not lift the rule's Sharpe ratio above HYG's after 2009, because other quarters offset it. The rule appears to be a crash filter whose record rests on one crisis. A paper trade cannot detect a Sharpe ratio of 0.35 in less than about 50 years, so it should check that the rule acts as specified, not that it has an edge.

**Status:** Preprint. Work left: #1919 (credit and term factors), #2781 (this rule's numbers after tax under the UK offshore-fund rules).

## Note of 10 December 2026

The family has a third trial, `vwehx-lending-standards-level` (`draw-1210235313`). It holds VWEHX while the survey's net tightening is zero or less, and it was rejected, with a Sharpe ratio of 0.45 against the fund's 0.59. With three trials, this rule's deflated Sharpe ratio falls from 0.964 to 0.907, under the level of 0.95, so the evaluator's verdict changed from "paper trade" to "rejected". The rule and the data are unchanged. The rerun added five days to the record, and no other number in the text changed when rounded as the text gives it. The text keeps its reading of the rule as a filter whose record rests on one crisis. The section on what a paper trade must show now applies only if a later test promotes the rule again.

## Note of 11 December 2026

The family has a fourth trial, `vwehx-lending-standards-level-or-easing` (`draw-1211160735`). It holds VWEHX while the survey's net tightening is zero or less, or fell from the survey before. Its verdict is "paper trade", with a Sharpe ratio of 0.85 against the fund's 0.67, below the 0.94 of `vwehx-lending-standards`. With four trials, this rule's deflated Sharpe ratio falls from 0.907 to 0.894, and its verdict stays "rejected". The rule and the data are unchanged. The text gives the record to 2 December 2026. In the record to 10 December 2026, the rule earned 4.90% a year against HYG's 3.80%. From 2010 on, the two Sharpe ratios are 0.34 and 0.34, in place of 0.35 and 0.35. Of the random paths, 1.2% reach the rule over the whole sample and 33% from 2010, in place of 1.1% and 32%. The reading of the text does not change.

## Note of 12 December 2026

The harness now taxes a gain on a US-listed fund that is not an HMRC reporting fund as income (#2746). VWEHX is not one, so the family's second and fourth trials, `vwehx-lending-standards` and `vwehx-lending-standards-level-or-easing`, now get the verdict "candidate". After tax, each one's mean return over the fund falls below zero. HYG is not a reporting fund either. This rule's record predates the change, so its mean excesses over HYG and AGG, which are after tax, treat HYG's gains as capital gains. Its verdict stays "rejected" under either model. The deflated Sharpe ratio over four trials, 0.894, is under 0.95, and the excess test, the one check that reads tax, cannot raise a verdict that fails it. #2781 reruns the rule under the new tax.

## Note of 20 December 2026

The family has a fifth trial, `vwehx-lending-standards-trend` (`draw-1220011022`). It holds VWEHX unless the survey's net tightening rose and the fund's total return over the last 12 months is below zero. Its verdict is "candidate", with a Sharpe ratio of 0.61 against the fund's 0.49 on the harness's scale. With the bars from July 2007 to December 2009 left out, its Sharpe ratio over bills is below the fund's, as for each earlier trial. With five trials, this rule's deflated Sharpe ratio is 0.893, and its verdict stays "rejected". The rule and the data are unchanged. The text gives the record to 2 December 2026. In the record to 18 December 2026, the exposure-matched null earned 2.83% a year in place of 2.82%. The bootstrap interval on the Sharpe-ratio difference runs from −0.13 to 0.73, in place of −0.12 to 0.72. Of the random paths, 1.15% reach the rule over the whole sample, in place of 1.1%. The reading of the text does not change.

## Note of 23 December 2026

Protocol version 15 (#3492) charges square-root price impact on each price fill. On the rerun at the record's time, the rule earns 4.92% a year, against 4.93% before. Its Sharpe ratio stays 0.58, against 0.26 for HYG. Its deflated Sharpe ratio falls from 0.893 to 0.891, and its verdict stays "rejected". The figures show the rerun. The text below gives the record before impact.

## Introduction

High-yield corporate bonds pay a spread over Treasury bonds as compensation for default risk. That compensation is uneven over time. Ilmanen (2011) describes the credit premium as one that is earned in good times and partly lost in bad times. An investor who could tell in advance when credit is about to tighten would hold high-yield bonds in easy times and avoid them in hard times.

Banks report how hard credit is to find. Each quarter, the Federal Reserve's Senior Loan Officer Opinion Survey asks banks whether they tightened or eased their standards for commercial and industrial loans. The net share that tightened is a public measure of the supply of bank credit. Lown and Morgan (2006) find that "shocks to lending standards are significantly correlated with innovations in commercial loans at banks and in real output". They also find that standards explain business loans and output better than loan rates do. Their paper is about loans and output. It does not test whether the survey predicts the returns of high-yield bonds. Among the works that this project has reviewed, we found no test of a rule that trades on the survey with costs, taxes and an adjustment for the number of trials.

This paper tests that rule on HYG, the iShares iBoxx high-yield corporate bond fund. The rule is the strategy `hyg-lending-standards`, whose page is at [strategies/hyg-lending-standards.html](https://open-familyoffice.com/strategies/hyg-lending-standards.html). Its thesis was written before any test, and its recorded backtest gives it the verdict "paper trade". The project's rule is that each strategy with that verdict gets a paper, which states the claim, the test, the results, what could make the rule fail, and what a paper trade must show.

Our contributions are:

- A test of the rule from 2007 to 2026, net of costs and before UK tax, against HYG bought and held and against HYG held at the rule's own mean exposure.
- A split of the result by period and by sell-off, which shows that the rule's whole excess Sharpe ratio comes from 2007–2009.
- A random-timing null that holds HYG in as many quarters as the rule. It separates the value of the rule's timing from the value of being out of HYG half the time.
- The length of paper trade that the measured Sharpe ratios imply, and what a paper trade can check in a shorter time.

The paper bears on question 13 in [`docs/research-questions.md`](../../docs/research-questions.md): what the strategies with the verdict "paper trade" have found, and how far each result can be trusted.

## Related work

Lown and Morgan (2006) study the loan officer survey in a vector autoregression. Their result is the basis of the mechanism here: shocks to standards go with changes in lending and output. The step from their result to the returns of high-yield bonds is ours, and their paper does not test it. Our test differs from theirs in three ways. It uses the change in the survey from one quarter to the next, not its level. It reads each survey as it was public at the time. It measures a trading result, not a correlation.

Ilmanen (2011) describes the credit premium as a premium for losses in bad times. Credit, carry and volatility selling earn their returns between crashes and give part of them back in each crash. On that view, a rule that avoids crashes can improve the Sharpe ratio of credit without any skill between crashes, which is the pattern found here. Ilmanen also warns that a Sharpe ratio measured over a sample with few crashes overstates a crash-risk premium. The same warning applies in reverse to a rule that avoids crashes: its advantage rests on the crashes that the sample holds.

Welch and Goyal (2008) set the bar for any signal that times a market. They find that none of the popular predictors of the equity premium would have helped an investor beat the historical mean out of sample. The rule here times credit, not equities, but the same test applies: a signal that fits one sample well can fail on the next. The split of our sample by period is a weak form of that test.

The evaluation follows the project's protocol. The deflated Sharpe ratio of Bailey and López de Prado (2014) adjusts the Sharpe ratio for the number of trials and for skewness and kurtosis. The StepM procedure of Romano and Wolf (2005) controls the family-wise error of the alpha test across the trials of a family. The interval on the Sharpe-ratio difference uses the circular block bootstrap of Politis and Romano (1992), which keeps the dependence of returns within each block. Lo (2002) shows that serial correlation changes how a Sharpe ratio scales with time, so the annual figures here, which assume independent daily returns, may be biased for a bond fund. The paper on paper-trading length in this repository ([How long must a paper trade run?](../paper-trading-length/README.md)) gives the length of a forward test that can detect a given Sharpe ratio.

## Method

**The rule.** At the start of each calendar quarter, the rule reads the newest survey value that was public on that day. The value is the net percentage of domestic banks that tightened standards for commercial and industrial loans to large and middle-market firms, FRED series `DRTSCILM`. Let $D_q$ be that value at quarter $q$. The rule holds HYG with the whole book when

$$D_q < D_{q-1},$$

that is, when the newest survey shows less net tightening than the survey before it. Otherwise it holds three-month Treasury bills. Each survey value is read from FRED's vintages as it was published, so no revision that came later enters the decision. The rule has one parameter, the lag of one survey, which was set before the test as the shortest change that the survey gives.

**Data and venue.** HYG's daily prices come from Yahoo Finance, from 3 July 2007 to 2 December 2026, which gives 4,886 daily returns. HYG trades on NYSE Arca, a regulated venue. Idle cash earns the three-month Treasury bill rate, FRED series `DTB3`. The costs are those of Interactive Brokers' fixed plan for US stocks and ETFs, with a quoted spread of 1 basis point for HYG. The tax is the UK regime for the tax year 2026/27, with the harness's 15% US tax withheld on the fund's distributions, and with open positions not sold at the end. The harness applies the UK tax on gains and dividends only to the mean excess over a benchmark, as in the verdict's test. The returns in the tables and the figures are before that tax and net of the US tax withheld.

**The measures.** The Sharpe ratio is the mean daily return over bills divided by its standard deviation, times $\sqrt{252}$. The return a year compounds the total return over the calendar span. The maximum drawdown is the largest fall of compounded wealth from a peak, as a share of the peak. Turnover is the mean absolute change of weight a day. Capital efficiency is the mean profit over the mean capital held. The beta is the slope of the rule's daily returns on HYG's.

**The verdict.** The project's evaluator gives one of three verdicts: rejected, candidate, or paper trade. A paper trade is a forward test with no money at risk, on data that the rule has not seen, before any capital is committed. The verdict "paper trade" needs three things. The deflated Sharpe ratio over the trials of the family must be at least 0.95. StepM must reject a zero alpha at a family-wise error of 10%. The mean excess return over the benchmark, after costs and tax, must be above zero. The harness also checks the rule against a planted look-ahead oracle. Look-ahead bias is the use of information that was not public at the time of the trade. Data snooping is the search of many rules on one sample. The trial count and the deflated Sharpe ratio adjust for it.

**The trials.** The family has five trials. The first is this rule on HYG. The second, `vwehx-lending-standards`, is the same rule on the Vanguard High-Yield Corporate Fund from October 1990, which was run after this one to test the rule over a longer span. No parameter was changed between them. The third, `vwehx-lending-standards-level`, holds the same fund while the level of net tightening is zero or less, in place of its change. The fourth, `vwehx-lending-standards-level-or-easing`, holds the same fund while either the level is zero or less or this rule holds. The fifth, `vwehx-lending-standards-trend`, holds the same fund unless this rule is out and the fund's 12-month total return is below zero. Each record now counts all five trials.

**The comparisons.** HYG bought and held is the benchmark. The exposure-matched null holds HYG at the rule's mean gross exposure, 49.8%, and bills for the rest, every day. Its excess returns are those of HYG times a constant, so its Sharpe ratio equals HYG's, but its return and its drawdown show what half the exposure gives without any timing. The random-timing null holds HYG in as many whole quarters as the rule did, chosen at random, and bills in the other quarters, before costs. We draw 10,000 such paths with seed 0. A quarter counts as in HYG when, on most of its days, the rule's return is nearer HYG's than the bills'. The bootstrap interval on the Sharpe-ratio difference resamples the paired daily returns in circular blocks of 63 days, about one quarter, with 5,000 replicates and seed 0.

**What this paper does not run.** Every number here comes from the recorded backtest, `backtests/hyg-lending-standards.json`, and from the record of the family's second trial. The study reruns no backtest, so it adds no trial to the family. The figures show measured values only. Figure 1 animates the order of the argument: HYG first, then the quarters that the rule spent in bills, then the rule, then the exposure-matched null.

## Does the rule beat HYG over the whole sample?

Over the whole sample, the rule beat HYG on every measure in Table 1. It earned 4.93% a year against HYG's 3.83%, with 5.95% volatility against 10.83%, so its Sharpe ratio over bills was 0.58 against 0.26. Its maximum drawdown was 10.3%, less than a third of HYG's 35.2%. The rule held HYG in 39 of 78 quarters, with a beta of 0.30 to HYG, and its costs took 5.4% of its Sharpe ratio before costs. The exposure-matched null earned only 2.82% a year, with a drawdown of 18.2%. So half the exposure alone does not explain the result: the rule earned more than HYG with about half of HYG's exposure.

**Table 1.** The rule net of costs and before UK tax, HYG bought and held, and HYG held at the rule's mean exposure of 49.8% with bills for the rest, from 3 July 2007 to 2 December 2026 (4,886 daily returns). The Sharpe ratio is over bills, a year.

| | The rule, net | HYG bought and held | HYG at the rule's exposure |
| --- | --- | --- | --- |
| Total return | +154.8% | +107.7% | +71.7% |
| Return a year | 4.93% | 3.83% | 2.82% |
| Volatility a year | 5.95% | 10.83% | 5.39% |
| Sharpe ratio | 0.58 | 0.26 | 0.26 |
| Maximum drawdown | 10.3% | 35.2% | 18.2% |

Over the family's first two trials, the evaluator's checks all passed. The deflated Sharpe ratio was 0.964 over two trials, above the level of 0.95. Over three trials it was 0.907, over four 0.894, and over five it is 0.893, under that level, and that check alone now fails (see the notes of 10, 11 and 20 December 2026 above). StepM rejects a zero alpha, and the mean excess over HYG after costs and tax is above zero. The rule also beat AGG, the broad US bond fund, with a mean excess of 0.0085% a day. Three checks warn without changing the verdict. The data-quality check flags 37 of HYG's daily moves as suspect ticks, because each is more than four standard deviations. They are spread over 18 calendar years, and they include days of known stress in the autumn of 2008, in August 2011 and in March 2020. We read them as real market moves, not bad prints, but we did not check each one against a second source. The lower tail exponent is 1.67, which means that the tails are heavy and that errors based on kurtosis may not hold. The split at the source's publication, at the end of 2006, falls before HYG's first price, so every return is after the source, and the check adds nothing to the full-sample result.

Figure 1 shows where the gap opens. The rule and HYG start together in mid-2007. The rule moved to bills in the fourth quarter of 2007, and it held bills until the first quarter of 2009 ended. Over those quarters, HYG reached its largest fall, 35% from its peak to its trough, and the rule did not lose. The rule's largest fall came later, from 22 July to 4 October 2011, when it held HYG through the sell-off of August 2011 and lost 10.3%.

![Figure 1: the growth of 1 in the rule, HYG and the exposure-matched null, with the quarters out of HYG shaded](media/growth.svg)

**Figure 1.** The growth of 1 at each month end, from July 2007 to December 2026. The rule is net of costs and before UK tax. The shaded bands are the quarters in which the rule held bills. The animation adds HYG, then the shaded quarters, then the rule, then the exposure-matched null, and the last frame shows all four.

## Where does the excess come from?

The excess comes from the crisis years. Table 2 splits the sample at the end of 2009. Over 2007–2009, the rule earned 16.4% a year with a Sharpe ratio of 1.60, while HYG earned 1.9% a year with a Sharpe ratio of 0.13. From 2010 to 2026, the rule earned 3.34% a year against HYG's 4.13%, and the two Sharpe ratios were the same: 0.35 for the rule and 0.35 for HYG. After the financial crisis, the rule therefore earned HYG's return per unit of risk at about two-thirds of HYG's volatility, and no more. Its drawdown stayed smaller, at 10.3% against HYG's 22.1%.

**Table 2.** The three series in two periods: 3 July 2007 to 31 December 2009 (631 daily returns), and 4 January 2010 to 2 December 2026 (4,255 daily returns). The Sharpe ratio is over bills, a year.

| Period | Series | Return a year | Volatility a year | Sharpe ratio | Maximum drawdown |
| --- | --- | --- | --- | --- | --- |
| 2007–2009 | The rule, net | 16.4% | 8.8% | 1.60 | 6.0% |
| 2007–2009 | HYG | 1.9% | 21.5% | 0.13 | 35.2% |
| 2007–2009 | HYG at the rule's exposure | 2.2% | 10.7% | 0.13 | 18.2% |
| 2010–2026 | The rule, net | 3.34% | 5.40% | 0.35 | 10.3% |
| 2010–2026 | HYG | 4.13% | 8.15% | 0.35 | 22.1% |
| 2010–2026 | HYG at the rule's exposure | 2.91% | 4.06% | 0.35 | 11.5% |

The sell-offs tell the same story at a finer scale. Figure 2 takes HYG's three largest falls from a peak to a trough. From September 2007 to November 2008, HYG fell 35.2%, the exposure-matched null fell 17.8%, and the rule gained 0.3%, because it held HYG on only 2.7% of those days. From February to March 2020, HYG fell 22.1% and the rule gained 0.1%, out of HYG on every day. From December 2021 to September 2022, HYG fell 16.2% and the rule gained 0.6%. In each fall, the rule was already in bills, or moved to bills at the first start of a quarter within it. Over 2010–2026, avoiding two of these falls still left the rule's Sharpe ratio equal to HYG's, so its quarters in and out of HYG between the falls cost it as much as the falls saved.

![Figure 2: the return of each series from HYG's peak to its trough, in HYG's three largest falls](media/selloffs.svg)

**Figure 2.** The return from HYG's peak to its trough in each of HYG's three largest falls that do not overlap: 20 September 2007 to 20 November 2008, 14 February to 23 March 2020, and 28 December 2021 to 27 September 2022. The rule is net of costs and before UK tax.

The 2020 sell-off needs care. It came from a pandemic, not from a credit cycle. The rule held bills in the first quarter of 2020 because the newest survey that was public on 1 January 2020 showed more net tightening than the survey before it. That survey came before the pandemic, so the decision was right for a reason that the mechanism does not explain. The rule then held HYG in the second quarter of 2020, and held bills in the third and fourth quarters, when HYG recovered.

## Is the timing better than chance?

Over the whole sample, the timing is better than chance. Figure 3 sets the rule against 10,000 paths that hold HYG in 39 of the 78 quarters, chosen at random. Before costs, the rule's own quarters give a Sharpe ratio of 0.57. The random paths give a mean of 0.19, with a standard deviation of 0.15 and a 95th percentile of 0.46. Only 1.1% of them reach the rule's Sharpe ratio. So holding HYG half the time does not explain the full-sample result. But the test measures one path, and the quarters of 2008 dominate it.

From 2010 on, the test finds no evidence that the timing is better than chance. Over the 68 quarters from 2010, the rule held HYG in 35, with a Sharpe ratio before costs of 0.33. The random paths with 35 quarters in HYG give a mean of 0.26, with a 95th percentile of 0.54, and 32% of them reach the rule. A result like the rule's would come from random timing about one time in three.

![Figure 3: the rule's Sharpe ratio against random quarters, over 2007–2026 and over 2010–2026](media/timing.svg)

**Figure 3.** Histograms of the Sharpe ratio over bills, before costs, of 10,000 paths that each hold HYG in as many quarters as the rule, chosen at random, and bills in the other quarters. The vertical line is the rule's own quarters before costs. Left: 2007–2026, 39 of 78 quarters. Right: 2010–2026, 35 of 68 quarters.

The bootstrap gives the same answer from another side. Resampled in blocks of a quarter, the rule's Sharpe ratio less HYG's is 0.32, with a 95% interval from −0.12 to 0.72. In 8.5% of the replicates, the difference is zero or below. The interval probably includes zero because a resample can leave out most of 2008, which is the source of the difference. We did not test this explanation.

## What does the longer trial add?

The family's second trial runs the same rule on the Vanguard High-Yield Corporate Fund from October 1990, so it adds the end of the 1990–1991 credit cycle and the whole of the 2001–2002 cycle. Its Sharpe ratio over bills was 0.94 against the fund's 0.66, and its maximum drawdown was 9.3% against 31.4%. Its verdict is now "candidate", because UK tax on its exits takes its mean return over the fund below zero (see the note of 12 December 2026). This agrees with the HYG result in direction. Its split at the source's date, at the end of 2006, gives a mixed answer for the years before it. Over 1990–2006, the rule's Sharpe ratio was 2.17 against the fund's 1.92, but its mean daily excess over the fund was below zero, at −0.0035% a day. After 2006, its mean excess was above zero. So before 2007 the rule cut risk more than it cut return, but it did not earn more than the fund. The fund's own paper, [Do Bank Lending Standards Time High-Yield Bonds Over Five Credit Cycles?](../vwehx-lending-standards/README.md), studies that trial in full.

## What must a paper trade show?

A paper trade cannot detect the rule's edge in a useful time. By the first-order length of the paper on paper-trading length, a one-sided test at 5% with 80% power needs about $6.2/S^2$ years, where $S$ is the live annual Sharpe ratio. At the full-sample Sharpe ratio of 0.58, that is 18 years. At the Sharpe ratio from 2010 on, 0.35, it is 50 years. A test of the excess over HYG would need longer still, because the difference between the two Sharpe ratios is smaller than either.

The paper trade should therefore check the parts that can be checked in months. First, the rule must read each survey on its publication day and act at the next quarter. Second, its fills and costs must match the backtest's within the spread. Third, its position each quarter must match the backtest's decision on the same data. It should run for at least four quarters, so that it makes the decision of each calendar quarter once. The rule should go live only as a sleeve whose purpose is to cut drawdowns in credit, sized so that a quarter with HYG's worst loss is acceptable. It should not go live as a source of excess return. Two results would refute the thesis. The first is a future credit sell-off in which HYG falls by more than 10% while the rule holds it. The second is a Sharpe ratio over a full credit cycle below HYG's.

## What do the Fama–French factors explain?

We fit the rule's daily excess return over bills on the Fama–French five factors plus momentum (#1842). Over 4,841 days, the factors explain 19% of the variance. The rule loads 0.12 ($\pm$ 0.01) on the stock market and 0.06 ($\pm$ 0.01) on size. Its alpha after the factors is +2.4% a year ($\pm$ 1.2%, t 1.9). Carhart's four factors give +2.3% (t 1.9). So the equity factors explain little of the rule's return, and the alpha after them is below the usual level of t 2. That agrees with the finding above that the excess over HYG comes from one crisis.

## Discussion

The results fit one reading. The rule is a crash filter for credit. In each of the three sell-offs of the sample, the rule was in bills on most of the days. From 2010 on, the test finds no evidence that its choice of quarters was better than chance, and it earned HYG's Sharpe ratio with less exposure. It is our own inference, not Ilmanen's, that a filter on a credit premium earned in good times would show this pattern. Ilmanen (2011) himself declines to put a number on the gains from timing, because overfitting and trading costs make such estimates uncertain.

Two other readings must be weighed. The first is luck. The sample holds about three credit crashes, and the rule avoided all three. The random-timing test measures how rarely random quarters do as well over this one path. It does not count how few independent events carry the result. A rule that avoided the crashes by chance would pass it with three events, as easily as a rule with skill. The second reading is a mechanism that works only in large cycles. If the survey is a strong signal only when banks tighten sharply, then in the small moves between cycles the change from one survey to the next is noise, and the rule switches on it. The thesis expected the rule to hold HYG through the easing of 2010–2014, but it held bills in 7 of the 12 quarters from 2012 to 2014. The rule switched 28 times in 78 quarters, and 15 of those switches came in the quieter years from 2011 to 2019. This reading predicts that a threshold on the change would keep the crisis result and trade less. That rule is a new trial and has not been run.

What the rule can lose to is clear from the same data. It holds HYG only after a published survey eases, and it acts only at the start of the next quarter. So the rule enters late after a crash. In 2009 it re-entered HYG in the second quarter, after HYG's trough, and in 2020 it held bills through most of the recovery. A sharp crash that recovers within one quarter, such as March 2020, can leave the rule out for the recovery and in for nothing. A crash that the survey does not foresee, with standards that loosen into it, would catch the rule fully invested.

The investors who lose to the rule, if it has an edge, are holders of high-yield bonds who stay invested through tightening cycles. The rule trades one exchange-traded fund at most once a quarter, so its capacity is limited by HYG's own liquidity, not by its turnover. Crowding would show as a market that sells high-yield bonds on the day the survey is published, which would move the gain to the publication day and away from the start of the next quarter. A change in the survey itself could also break the rule: a change in its questions or in its panel of banks could move the net share with no change in credit.

## Limitations

- **Few independent events.** HYG starts in 2007, so the test has 78 quarterly decisions and about three credit crashes. The whole excess Sharpe ratio rests on them. No statistic computed on this sample can show that the rule will avoid the next crash.
- **The source read only in its abstract.** The full text of Lown and Morgan (2006) is behind a paywall. Their sample period, their measure of standards, and any result on bond markets are not known to us. The step from loans and output to bond returns is ours.
- **Equity factors, not credit and term factors.** The factor fit uses the Fama–French equity factors (#1842). Loadings on credit and term factors would show better how much of the return is a lower beta to credit risk (#1919).
- **One question of the survey.** The rule reads only the net tightening for large and middle-market firms. The survey also asks about small firms, about loan demand and about the spreads that banks charge. Each is a possible trial, and each would count against the family's deflated Sharpe ratio.
- **No gain from a regime model.** The split at the end of 2009 is a choice made after seeing the record, to separate the financial crisis from the years after it. [The regime study](../../docs/analyses/regimes-for-strategies.md) (#1532) tests a regime model set in advance. It doesn't help: a gate on the two calmest conditions cuts the Sharpe ratio from 0.58 to −0.12 over 2007–2026, and the regime gate in place of the lending-standards gate cuts it to −0.08.
- **The quarter assignment.** The random-timing null and the quarter counts assign each calendar quarter to HYG or to bills from the rule's daily returns. The rule's own quarters before costs give a Sharpe ratio of 0.57, below the rule's 0.58 after costs. So the assignment is close to the rule's decisions but not identical, probably because the rule's trading days do not fall exactly on the calendar quarters. In the second quarter of 2020, for example, the rule's return differs from HYG's although the study counts the quarter as in HYG.
- **Serial correlation.** The Sharpe ratios scale daily ratios by $\sqrt{252}$, which assumes independent returns. High-yield bond funds can have autocorrelated returns, and Lo (2002) shows that this can bias the scaled ratio.

## Conclusion

The rule held HYG while banks eased their lending standards, and held bills otherwise, and it earned a Sharpe ratio of 0.58 against HYG's 0.26 from 2007 to 2026, with a drawdown of 10.3% against 35.2%. It held bills in each of HYG's three largest falls, but its excess Sharpe ratio comes from 2007–2009 alone. From 2010 on, it matched HYG's Sharpe ratio and no more, and the test finds no evidence that its timing was better than chance. The rule is best read as a filter whose record rests on one credit crisis, not as a source of return. A paper trade can show that it runs as specified, but only the next credit crash can show whether the filter works.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5). [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Ilmanen, A. (2011). *Expected returns: An investor's guide to harvesting market rewards*. Wiley. [Wiley, ISBN 978-1-119-99072-7](https://www.wiley.com/en-us/Expected+Returns%3A+An+Investor%27s+Guide+to+Harvesting+Market+Rewards-p-9781119990727).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Lown, C., & Morgan, D. P. (2006). *The credit cycle and the business cycle: New findings using the loan officer opinion survey*. Journal of Money, Credit and Banking, 38(6), 1575–1597. [doi.org/10.1353/mcb.2006.0086](https://doi.org/10.1353/mcb.2006.0086).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Welch, I., & Goyal, A. (2008). *A comprehensive look at the empirical performance of equity premium prediction*. Review of Financial Studies, 21(4), 1455–1508. [doi.org/10.1093/rfs/hhm014](https://doi.org/10.1093/rfs/hhm014).

## Appendices

### Appendix A: Reproduce

The backtest and its record:

```bash
uv run python scripts/backtest.py hyg-lending-standards
```

The paper's results and figures, from the record, with seed 0 for the bootstrap and the random-timing null:

```bash
uv run python scripts/hyg_lending_study.py
uv run python scripts/paper_figures.py
```

The study writes `papers/hyg-lending-standards/results.jsonl`. Its lines with `kind` set to `full`, `period`, `selloff`, `timing`, `bootstrap`, `family`, `drawdown`, `switches` and `paper trade` hold every number in the text.

### Appendix B: The quarters

The rule held HYG (+) or bills (−) in each calendar quarter, as the study assigns them.

| Year | Q1 | Q2 | Q3 | Q4 |
| --- | --- | --- | --- | --- |
| 2007 | | | + | − |
| 2008 | − | − | − | − |
| 2009 | − | + | + | + |
| 2010 | + | + | + | + |
| 2011 | + | − | + | + |
| 2012 | − | − | + | + |
| 2013 | − | − | + | − |
| 2014 | − | + | − | − |
| 2015 | − | − | − | + |
| 2016 | − | − | − | + |
| 2017 | + | + | + | + |
| 2018 | + | + | + | + |
| 2019 | − | − | + | − |
| 2020 | − | + | − | − |
| 2021 | + | + | + | + |
| 2022 | − | − | − | − |
| 2023 | − | − | − | − |
| 2024 | + | + | − | + |
| 2025 | + | − | − | + |
| 2026 | + | + | − | + |

**Table 3.** The rule's position in each quarter, from the third quarter of 2007 to the fourth quarter of 2026: 39 quarters in HYG and 39 in bills. Table 3 is the source of the shaded bands in Figure 1.
