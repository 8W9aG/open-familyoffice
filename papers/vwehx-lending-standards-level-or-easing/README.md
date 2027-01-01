# Does the Level of Bank Tightening Add to Its Change? Two Survey Rules Joined on High-Yield Bonds

Two earlier rules time the Vanguard High-Yield Corporate Fund (VWEHX) with the Federal Reserve's survey of bank lending standards. The change rule holds the fund when the survey shows less net tightening than the survey before, and the level rule holds it when banks do not tighten on net. This paper tests a rule that holds the fund when either earlier rule holds it, and Treasury bills otherwise. From 1990 to 2026, net of costs, it earns 5.68% a year with a Sharpe ratio over bills of 0.85 $\pm$ 0.17 and a 14.4% maximum drawdown. The fund held earns 5.76% with 0.66 and 31.4%. The rule's deflated Sharpe ratio is 1.000 over four trials, but the repository's harness gives it the verdict "candidate". The fund is not an HMRC reporting fund, so UK tax treats each gain on a sale as income, and the rule's mean return over the fund after tax falls below zero. But the rule adds nothing measurable to the change rule, which earns 0.94 with a 9.3% drawdown. It differs from the change rule only in the 32 quarters that the level rule alone holds. In those quarters the fund earns 0.20% a quarter over bills (t = 0.39), and the rule's alpha over the change rule is 0.20% a year (t = 0.47). Three of those quarters fall in 2022, when the rule lost 12.5% and the change rule gained 1.9%. The rule is best read as the change rule with more exposure, and a paper trade, if the verdict returns, should expect that.

**Status:** Preprint. Work left: #1628 (a review of the source), #1919 (credit and term factors).

## Introduction

Banks report to the Federal Reserve, each quarter, whether they tightened or eased their standards for business loans. Lown and Morgan (2006) find that these standards explain loans and output better than loan rates do. An earlier paper of this project, [Do Bank Lending Standards Time High-Yield Bonds Over Five Credit Cycles?](../vwehx-lending-standards/README.md), asks whether the survey can also tell an investor when to hold high-yield bonds. Its rule holds VWEHX when the net share of banks that tighten falls from one survey to the next. It earned a higher Sharpe ratio than the fund over 36 years, but almost all of its edge came from 2008, 2020 and 2022.

That rule reads the change of the survey, not its level. A second trial of the family, `vwehx-lending-standards-level`, read the level: it held the fund while banks did not tighten on net. It was rejected. It cut the drawdowns of 1990 to 1992 and 1998 to 2002, which the change rule did not, but it stayed out of each recovery while banks still tightened on net after the peak. The question that this paper asks is whether the two signals can be joined so that each covers the other's failure. If the level carries news that the change does not, the joined rule should do better than the change rule alone.

This paper reports the evidence on one strategy of this repository, [`vwehx-lending-standards-level-or-easing`](https://open-familyoffice.com/strategies/vwehx-lending-standards-level-or-easing.html). It holds the fund when either earlier rule holds it. Its recorded backtest gave it the verdict "paper trade", the verdict that the evaluation protocol gives to a strategy that may run forward on live data with no money at risk. The project's rule is that each strategy with that verdict gets a paper, which states the claim, the test, and what paper trading must show before any capital goes in. A rerun under the UK tax rules for offshore funds (#2746) has since lowered the verdict to "candidate", and the paper reports that rerun. Because the rule is a union of two rules already tested, the paper's main question is narrower than the earlier paper's: what does the rule add to the change rule?

The contributions are these:

- A replication of the recorded backtest from the harness's own functions, to within $10^{-6}$ on each of 9,114 days. The change rule and the level rule run on the same market and days, and each matches its own record to the same tolerance.
- A split of the 145 quarters into four classes, by which earlier rule holds the fund. The rule differs from the change rule only in one class, so the fund's return in that class measures what the rule adds.
- A regression of the rule's excess return on the change rule's, beside the usual tests against the fund: a regression on the fund, the fund at the rule's mean exposure, and shifted and random timings.
- The result by credit cycle and by span, for the rule and both earlier rules, and the rule with its decision one quarter late.
- The length of paper trade that the result needs.

The paper bears on research question 8 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks which public series help to predict which others.

## Related work

Lown and Morgan (2006) use a vector autoregression on the loan officer survey's measure of standards. Their abstract reports that "credit standards strongly dominate loan rates in explaining variation in business loans and output". Their work is about the level of the survey's index, and about loans and output. As in the earlier papers of this family, we could read only the abstract, so we cite no other claim of theirs. A full review of the source is open as #1628. The step from loans and output to the returns of high-yield bonds is this project's own reasoning, and so is the choice to join the level with the change.

Gârleanu and Pedersen (2011, [review](../../docs/literature/margin-based-asset-pricing.md)) regress the gap between corporate bonds and their credit default swaps on the same survey of credit standards, monthly from 2005 to 2009, and find an $R^2$ of up to 67% for high yield. So the survey moves with stress in high-yield prices in the same months. That fits a reading in which the survey's change marks the turn of a crisis, while its level stays high long after prices have recovered. The level rule's failure in each recovery is an instance of that reading.

The repository's evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) and the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)). The comparison with the fund at the rule's mean exposure follows Cederburg et al. (2020, [review](../../docs/literature/volatility-managed-portfolios-reply.md)). They show that a spanning regression of the kind in Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)) can find a gain that a real-time investor does not get. This paper uses the same regression in a second way: on the change rule, to ask whether the joined rule spans anything that the change rule does not. [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of forward test that a Sharpe ratio needs.

## Method

**Terms.** A day's *excess return* is the strategy's net return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. A year has 251.8 daily periods, the number of trading days over the calendar years that the test spans. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times the root of 251.8. Its standard error is Lo's (2002) error for independent, normal returns. The *maximum drawdown* is the largest fall of wealth from a past peak. Its standard error comes from a circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)) with 30-day blocks, 300 draws and seed 0, which is a heuristic for a path statistic. *Gross exposure* is the weight in the fund on a day, and the rest of the capital earns the bill rate.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict *paper trade* needs, among other checks, a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). It also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, and a positive mean excess return over the benchmark after costs and UK tax. *Look-ahead bias* is the use of data that was not public at the time of the trade. *Data snooping* is the choice of a rule after tests of many rules on the same data. The DSR allows for it by counting the trials of the strategy's *family*, the set of rules that test one idea.

**The rule.** Let $D_q$ be the net percentage of banks that tightened their standards on commercial and industrial loans to large and middle-market firms, in the survey that was public at the start of quarter $q$ (FRED's `DRTSCILM`). The strategy holds the fund in quarter $q$ when

$$
D_q \le 0 \quad \text{or} \quad D_q < D_{q-1},
$$

and bills otherwise. The first condition is the level rule, and the second is the change rule. The rule is long only, holds the whole book in the fund or none of it, and acts on the first trading day of each quarter. Its two parameters, the level of zero and one survey back, are those of the earlier trials and were not tuned. The rule's thesis was written before its test, after the results of the three earlier trials were read. It is the fourth trial of the family `hyg-lending-standards`: the change rule on the iShares ETF HYG from 2007, the change rule on VWEHX, the level rule on VWEHX, and this rule.

**Data, venue and costs.** The fund's prices are daily closes of VWEHX from Yahoo Finance, adjusted for distributions. The rule needs two surveys, so its first decision is at the start of the fourth quarter of 1990. The backtest runs from 2 October 1990 to 10 December 2026, 9,114 days. The harness reads each survey as it was public at the time. ALFRED's record of when each value was published starts on 20 April 2010, so each survey before then counts from an estimated release: its own date plus the median lag of the surveys from 2010 on. Each fill pays the fixed fee of Interactive Brokers for US stocks. The fund is an open-end mutual fund that trades at its net asset value, so it has no bid-ask spread. The tax regime is the United Kingdom's, with open positions not sold at the end.

**The replication.** The script `scripts/level_or_easing_experiments.py` rebuilds the strategy's market, its policy and its simulation with the harness's own functions. Its net daily returns match the recorded backtest to within $10^{-6}$ on every one of the 9,114 days. It then builds the change rule's and the level rule's policies from their registered specs, and runs them on the same market. Each matches its own recorded backtest to within $10^{-6}$ on every day that both hold.

**The classes of quarter.** Each of the rule's 145 quarters falls in one of four classes, by which earlier rule holds the fund: *both*, the *change rule only*, the *level rule only*, or *neither*. The rule holds the fund in the first three classes and bills in the fourth. The change rule holds the fund in the first two. So the two rules differ only in the quarters of the level rule alone, and the rule's return less the change rule's is the fund's return less the bills' in those quarters. The class of each quarter agrees with the rule's state in all 145 quarters. For each class we give the fund's mean excess return over bills in a quarter, and the t-statistic of that mean.

**The nulls.** A null holds the same fund without some part of the rule.

- *VWEHX held:* the fund bought on the first day and held, the strategy's benchmark.
- *VWEHX at 75%:* the fund at a weight of 74.5%, the rule's mean exposure, reset each quarter, with the rest in bills.
- *Shifted timings:* the rule's sequence of 145 quarterly states rotated by 1 to 144 quarters, which keeps the share of quarters in the fund and the length of each run.
- *Random timings:* 10,000 random orders of the same states, with seed 0.

The shifted and random timings run before costs. The test of the timing against the fund held is a regression of the rule's daily excess return on the fund's,

$$
r^{\text{rule}}_t - r^f_t = \alpha + \beta\,(r^{\text{base}}_t - r^f_t) + \varepsilon_t,
$$

with Newey–West standard errors (Newey & West, 1987, [review](../../docs/literature/newey-west-hac.md)) at 10 lags. The same regression with the change rule as the base asks whether the rule earns any return that the change rule does not explain.

**The late rule.** The same rule, with each decision moved one quarter later. It is a diagnostic of the estimated release dates, not a trial, and the verdict does not read it.

**Figures.** Figure 1 moves: it builds the wealth and drawdown paths up one year at a time, because the argument is about the order in which the rule and the change rule part, in time.

## Does the rule pass the harness?

The recorded backtest of 12 December 2026 gives the verdict *candidate*. The DSR is 1.000 over the family's four trials, above the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%. But the mean excess return over the fund, after costs and tax, is below zero, at $-0.0010\%$ a day, so that check fails. Under the earlier tax model it was $+0.0004\%$, and the verdict was *paper trade*. The rule held the fund 74.5% of the time. The look-ahead oracle was caught, and the universe is one named fund, so the survivorship check does not apply.

Four warnings do not change the verdict. The lower tail exponent of the returns is 1.88 $\pm$ 0.09. An exponent below 4 means that errors which assume a finite kurtosis may be too small, and an exponent below 2 suggests that even the variance may not be finite. The data-quality check counts 363 runs of five or more equal closes in the fund's history, which may cause part of this estimate. The harness also gives 131 warnings of a day's move above four standard deviations. The split at the source's date says little. The thesis set the source's sample end at 1 October 2026, the date of the project's research report on `DRTSCILM`, so only 49 days follow it. On those days the rule's Sharpe ratio is $-0.34$ against the fund's $-0.17$, which is one quarter and one decision.

## Does the rule beat holding the fund?

Table 1 sets the rule beside the fund held, the fund at the rule's mean exposure, and the two earlier rules. The rule earns 0.08 percentage points a year less than the fund, with 75% of its volatility and less than half of its drawdown. Its Sharpe ratio over bills is 0.85, against 0.66 for the fund and 0.68 for the fund at 75%. The regression on the fund gives a yearly alpha of 1.19% $\pm$ 0.68%, a t-statistic of 1.76 and a beta of 0.57. So the rule beats the fund, but by less than the change rule, whose alpha over the fund has a t-statistic of 2.46 in the earlier paper.

These daily ratios assume independent returns, and the fund's are not independent. A high-yield fund's net asset value uses bond prices that are often stale, so the fund's daily excess returns have a first-order autocorrelation of 0.30, and the rule's have 0.23. Lo (2002) shows that positive autocorrelation inflates a Sharpe ratio scaled up from short periods. On returns over blocks of 21 trading days, the Sharpe ratios fall to 0.59 for the rule, 0.65 for the change rule and 0.44 for the fund. The order of the runs is the same.

**Table 1.** The rule, two nulls and the two earlier rules, net of costs, 2 October 1990 to 10 December 2026 (9,114 days). The Sharpe ratio is over bills, $\pm$ one standard error. The drawdown's standard error is from the block bootstrap.

| | The rule | VWEHX held | VWEHX at 75% | The change rule | The level rule |
| --- | --- | --- | --- | --- | --- |
| Return a year | 5.68% | 5.76% | 5.02% | 5.48% | 3.96% |
| Volatility | 3.42% | 4.54% | 3.36% | 2.88% | 2.78% |
| Sharpe ratio over bills | 0.85 $\pm$ 0.17 | 0.66 $\pm$ 0.17 | 0.68 $\pm$ 0.17 | 0.94 $\pm$ 0.17 | 0.45 $\pm$ 0.17 |
| Sharpe ratio, monthly | 0.59 | 0.44 | 0.44 | 0.65 | 0.31 |
| Sortino ratio | 2.46 | 1.80 | 2.13 | 2.90 | 2.10 |
| Maximum drawdown | 14.4% $\pm$ 2.7% | 31.4% $\pm$ 6.8% | 23.2% $\pm$ 5.1% | 9.3% $\pm$ 1.9% | 15.4% $\pm$ 2.6% |
| Mean exposure | 74.5% | 100% | 74.6% | 52.4% | 51.7% |

The rule sits between the fund and the change rule on almost every measure. It holds the fund 22 percentage points more of the time than the change rule. That extra exposure adds 0.20 percentage points a year of return, and 0.54 percentage points of volatility, and it raises the maximum drawdown by half.

![Figure 1](media/wealth.svg)

**Figure 1.** Wealth of 1 (top) and the fall from its last peak (bottom), net of costs, for the rule, the change rule and the fund held, from 1990 to 2026. The shaded quarters are those in which the rule holds bills. The figure builds up one year at a time.

Figure 1 shows where the rule and the change rule part. Through 2008 the two track each other, because both hold bills from October 2007 to March 2009. The rule then holds the fund in more of the quiet years, and its wealth moves above the change rule's from about 2012. In 2022 it holds the fund through a fall of 14.3%, while the change rule holds bills and does not fall at all. The rule ends with wealth of 7.4 against the change rule's 6.9 and the fund's 7.6.

## What does the rule add to the change rule?

The four classes of quarter answer this question directly (Figure 2). In the 43 quarters that both earlier rules hold the fund, it earns a mean of 0.99% a quarter over bills (t = 2.30). In the 33 quarters of the change rule alone, it earns 1.92% (t = 3.04). In the 32 quarters of the level rule alone, it earns 0.20% (t = 0.39). In the 37 quarters that neither holds, it earns 0.09% (t = 0.12). So the change rule's own quarters are the best of the four, and the quarters that only the level rule adds are hardly better than those in which the rule holds bills.

![Figure 2](media/classes.svg)

**Figure 2.** The fund's mean excess return over bills in a quarter, in each class of quarter, with one standard error. The rule holds the fund in the first three classes and bills in the last. It differs from the change rule only in the level rule's quarters.

The regression of the rule's daily excess return on the change rule's agrees. Its yearly alpha is 0.20% $\pm$ 0.43%, with a t-statistic of 0.47, a beta of 1.00 and an $R^2$ of 0.71. The rule's return less the change rule's is not zero on 22.3% of the days. On those days it adds 0.20% a year with a volatility of 1.86%, an information ratio of 0.11. So the level adds exposure to the fund, and with it the fund's risk, but almost none of the fund's premium over bills.

The level rule's quarters are not uniformly poor. Most of them fall in quiet years: 1994 to 1998, 2004 to 2007, 2011 to 2015 and 2019. Outside 2022, the 29 such quarters earn a mean of 0.73% over bills (t = 1.63), close to the fund's mean of 0.80% in all 145 quarters. The three quarters of 2022, in which banks still eased on net but less than before, lost 14.1% over bills together. Those quarters are the cost of the level rule's protection: the rule holds the fund whenever banks ease on net, even when the easing shrinks, and early 2022 was such a time.

The rebounds that the level rule missed do not count in the rule's favour either. The thesis expected the rule to be in the fund for the rebounds of 1991, 2003 and 2009, and it was: it earned 18.0%, 8.9% and 31.6%, against the level rule's 5.6%, 1.0% and 0.2%. But the change rule earned exactly the same in those years, because the change rule's own quarters cover each of those recoveries. The join fixes the level rule's failure only by adding the change rule. It does not add a better reading of the recovery.

## Is the gain over the fund timing, or only less exposure?

The rule's choice of quarters adds return that its share of time in the fund does not explain. Before costs, its Sharpe ratio is 0.87. Of the 144 circular shifts of its quarters, 3.5% reach it, with a mean of 0.58 and a 95th percentile of 0.83. Of the 10,000 random orders, 3.1% reach it, with a mean of 0.58 (Figure 4). The fund earns a mean of 1.04% over bills in the 108 quarters that the rule holds it, and 0.09% in the 37 quarters that it does not. Welch's t-statistic of that difference is 1.19, lower than the change rule's 2.12, because the rule's held quarters include the level rule's weak ones.

![Figure 4](media/timing.svg)

**Figure 4.** Left: the Sharpe ratio over bills, before costs, of each of the 144 circular shifts of the rule's quarters, with the rule's own ratio marked. Right: the fund's mean return over bills in a quarter, in the 108 quarters that the rule holds it and in the 37 that it holds bills.

So the rule passes the timing nulls against the fund, but the classes of quarter show where that pass comes from. The quarters that hold the timing's value are those of the change rule. A rule that held only the change rule's quarters would pass the same nulls with more room.

## Does the edge hold across the credit cycles?

The thesis set one test before the run: with the days from July 2007 to December 2009 left out, the rule's Sharpe ratio must be above the fund's. Table 2 gives the answer. It is 0.67 for the rule and 0.74 for the fund, so this result refutes that part of the thesis, as it refuted the same part for every earlier trial of the family.

**Table 2.** The Sharpe ratio over bills, net of costs, by span.

| Span | Days | The rule | VWEHX held | VWEHX at 75% | The change rule | The level rule | The late rule |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1990 to 2006 | 4,097 | 0.85 | 0.86 | 0.87 | 0.81 | 0.55 | 1.21 |
| 2007 to 2026 | 5,017 | 0.85 | 0.55 | 0.57 | 1.05 | 0.39 | 0.44 |
| 2010 to 2026 | 4,261 | 0.55 | 0.67 | 0.68 | 0.67 | 0.46 | 0.35 |
| All but July 2007 to December 2009 | 8,482 | 0.67 | 0.74 | 0.74 | 0.74 | 0.47 | 0.67 |

From 1990 to 2006, the rule matches the fund (0.85 against 0.86) and does a little better than the change rule (0.81). From 2010 on, it does worse than both (0.55 against 0.67), because 2022 falls in that span. Outside the crisis it trails the fund and the change rule by the same margin. So the join helped a little in the quiet years before 2007 and cost more in the years after 2009.

![Figure 3](media/cycles.svg)

**Figure 3.** The maximum drawdown in each of the five credit cycles, net of costs, of the rule, the change rule, the level rule and the fund held.

Figure 3 shows the drawdowns by cycle. A rule that holds the fund whenever either earlier rule holds it is exposed to each one's losses. So in each cycle, its drawdown is close to the larger of the two earlier rules' drawdowns. In 1990 to 1992 and 1998 to 2002 it falls 4.2% and 9.3%, as the change rule does, so the level rule's smaller drawdowns there (3.8% and 6.3%) are lost. In 2007 to 2009 it falls 7.0%, as the level rule does, against the change rule's 4.8%. In 2020 all three rules fall 2.8%. In 2022 to 2023 it falls 14.3%, as the fund and the level rule do, against the change rule's 0.1%. The five spans are those of the change rule's thesis, set before its test.

## Does the result rest on the estimated release dates?

Before 2010, the rule reads each survey from an estimated release date. If the estimate were too early, the rule would read some surveys before they were public. A decision one quarter late reads each survey at least three months after the estimate. The late rule's Sharpe ratio is 0.72 over the whole span, against the rule's 0.85, with a drawdown of 19.9%. Before 2007 it does better than the rule (1.21 against 0.85), as the late change rule did in the earlier paper. After 2007 it does worse (0.44 against 0.85), because a decision one quarter late holds the fund through the falls of early 2020 and of 2022, as its drawdowns of 19.7% and 14.3% in those cycles show. So the result before 2010 does not come from surveys read too early. The late rule is a single diagnostic, chosen after the earlier paper, and it is not a new trial.

## What do costs, tax and the factors take?

Costs take little. Before costs the rule's Sharpe ratio is 0.87, and after costs it is 0.85. The fees sum to 0.09% a year of the capital, or 1.5% of the summed returns before costs. The harness's trading-speed check reports that costs take 2% of the Sharpe ratio before costs, well within its limit of a third.

UK tax decides the verdict. VWEHX has never been on HMRC's list of reporting funds. So the harness taxes each gain on a sale of the fund as an offshore income gain, at the income rate, with no annual exempt amount and no offset from capital losses (#2746). The fund held realises no gain, because the harness does not sell open positions at the end, but the rule sells the fund each time it moves to bills. When the harness taxed those gains as capital gains, the rule's mean excess over the fund after costs and tax was $+0.0004\%$ a day. Under the offshore-fund rules it is $-0.0010\%$ a day, and the verdict is *candidate*. The change rule's verdict fell to *candidate* for the same reason.

The harness fits the rule's daily excess return over bills on the Fama–French five factors plus momentum, over 9,086 days. The factors explain 5.1% of the variance, with a loading of 0.04 on the market and 0.03 on size. The rule's alpha after the factors is 2.6% a year ($\pm$ 0.7%). As for the change rule, the equity factors do not explain a high-yield fund's return, which comes mostly from credit and term premia (#1919).

## Discussion

The results fit together. The rule beats the fund held on its Sharpe ratio, its drawdown and the timing nulls, and before the tax rule of #2746 the harness gave it the verdict *paper trade*. But each of those results is a property of the change rule that it contains. The quarters that the level rule adds earn about the fund's quiet-time premium outside 2022 and lose heavily in 2022, and the regression on the change rule finds no alpha. So the level of the survey does not carry news for high-yield bonds that its change does not already carry, in this sample.

The issue that opened this paper asked whether it adds anything to the change rule's paper, or should be a section of it. The answer is that it adds one negative result: the level does not help, joined or alone. The rule's high DSR is a consequence of the change rule's edge, which the family's trials barely deflate, and both rules now fail the same test after tax. A reader who wants to know whether the survey times high-yield bonds should read the change rule's paper. This paper's contribution is to show that one natural extension of that rule adds exposure and not timing.

Other explanations remain. The first is that the level rule's quarters are few and noisy. Their t-statistic of 0.39 could hide a small true premium, and outside 2022 it is 1.63. But that premium is about the fund's mean premium in all quarters, so it is a return for holding the fund and not for reading the survey. The second is that 2022 was a rise of interest rates more than a credit cycle. If so, the level rule's loss there says little about credit, and a rule with a guard against rate rises might keep the level's quiet-time exposure. This paper does not test such a guard, and it would be a fifth trial of the family. The third is that the change rule's own edge is mostly from 2008, 2020 and 2022, as its paper found. The join inherits that concentration and adds the loss of 2022, so its evidence is weaker than the change rule's, not stronger.

## Limitations

- **We read the source's abstract only.** The paper cites no claim of Lown and Morgan (2006) beyond their abstract (#1628).
- **The release dates before 2010 are estimates.** The late rule suggests that the result does not need them to be right, but each decision before 2010 rests on them.
- **The thesis carries hindsight.** The rule joins two rules whose results were read before its thesis was written. Almost no span is out of sample after its source, and its DSR over four trials does not allow for that choice.
- **The fund is a mutual fund.** It trades once a day at its net asset value. Its frequent-trading policy and any redemption fee are not modelled.
- **The prices are stale and the tail is heavy.** The daily returns have positive autocorrelation, so the daily Sharpe ratios and their errors are too high. The monthly ratios are the safer reading. The lower tail exponent of 1.88 suggests that the variance may not be finite.
- **Equity factors only.** The factor fit uses the Fama–French equity factors, not credit and term factors (#1919).
- **The classes are small.** Each class holds 32 to 43 quarters, so a mean premium of less than about 1% a quarter cannot be told from zero in any one class.

## Conclusion

Joining the level of bank tightening with its change does not improve on the change alone. The joined rule beats VWEHX held over 36 years, with a Sharpe ratio of 0.85 against 0.66 and a drawdown of 14.4% against 31.4%, but after UK tax its mean return is below the fund's, and its verdict is *candidate*. It also trails the change rule, at 0.94 with a 9.3% drawdown. The 32 quarters that only the level adds earn 0.20% a quarter over bills (t = 0.39), and the rule's alpha over the change rule is 0.20% a year (t = 0.47). The rule is the change rule with more time in the fund. That time earned the fund's quiet-time premium and lost 14.1% over bills in 2022.

**What could make it fail.** Capacity is a small concern, since the rule trades a large public fund at most four times a year. A change of the market's rules matters more: if Vanguard enforced its frequent-trading policy against the rule's round trips, or if the Federal Reserve changed the survey's questions or timing, the rule could not run as tested. The result that would refute the rule's claim over the fund is a credit crisis in which high-yield bonds fall more than 15% while the rule holds the fund. Two results would refute this paper's reading. One is a span of years in which the rule's extra quarters earn well above the fund's mean premium. The other is a fall that the rule avoids and the change rule does not.

**What paper trading must show.** The paper-trading-length paper of this project gives the set length of a forward test as $6.18/S^2$ years, for a one-sided test at 5% with 80% power, where $S$ is the live yearly Sharpe ratio. With the verdict *candidate*, the rule starts no paper trade, so this paragraph says what one would have to show. At the measured daily 0.85, that is 8.6 years, and at half of it, 34.4 years. At the monthly 0.59, which allows for the stale prices, it is 18.0 years. So a paper trade cannot settle the Sharpe ratio in a useful time. It should run beside a paper trade of the change rule, on the same days. In each quarter the two disagree, the rule holds the fund and the change rule holds bills, and the fund's return over bills in those quarters is the whole difference. Over the paper trade, that difference should be near zero, as here. A paper trade in which the extra quarters earn well above the fund's mean premium, over three years or more, would be evidence that the level adds something after all.

## Addendum: the rule on a market price

The limitations say that the fund's stale prices make its daily Sharpe ratios too high. This addendum runs the same rule on a market price. The long history of the ICE BofA US High Yield Index is paid, and FRED serves only its last three years. So the test uses HYG, the iShares ETF of high-yield bonds, which trades on an exchange (#2747). The rule and its dates do not change, and only the fund does. These runs are diagnostics, not trials, and the verdict does not read them. HYG starts in 2007, so they say nothing on the crises before it. Table 3 covers the days that both funds have, from 3 July 2007 to 18 December 2026. The run on VWEHX matches the recorded backtest to within $2 \times 10^{-6}$ on each day.

**Table 3.** The rule on each fund and each fund held, net of costs, over the same 4,898 days. The Sharpe ratios are over bills, and the autocorrelation is of the daily excess returns at a lag of one day.

| | Return a year | Sharpe ratio, daily | Sharpe ratio, monthly | Autocorrelation | Maximum drawdown |
| --- | --- | --- | --- | --- | --- |
| The rule on VWEHX | 4.66% | 0.89 $\pm$ 0.23 | 0.58 | 0.29 | 14.4% |
| VWEHX held | 4.45% | 0.58 $\pm$ 0.23 | 0.38 | 0.37 | 30.8% |
| The rule on HYG | 4.52% | 0.46 $\pm$ 0.23 | 0.45 | 0.00 | 16.2% |
| HYG held | 3.83% | 0.26 $\pm$ 0.23 | 0.27 | 0.00 | 35.2% |

On HYG the daily returns have no autocorrelation, and the rule's daily Sharpe ratio is about half of its ratio on VWEHX. On daily returns the rule leads its fund by 0.31 on VWEHX and by 0.20 on HYG. On monthly returns, where staleness matters less, it leads by 0.20 and 0.18. This suggests that stale prices inflate the level of the rule's Sharpe ratio, but make little of its monthly lead. The rule's alpha over the fund is 1.73% a year on VWEHX (t = 1.72) and 2.00% on HYG (t = 1.63). Neither lead is beyond chance: the studentised test of the two monthly Sharpe ratios gives p = 0.49 on VWEHX and 0.42 on HYG. The lead still rests on few events, as the paper says: HYG adds a better price for the same crises, and no new crisis.

Table 4 splits HYG's loss of 2022. The Treasury part is the excess return over bills of IEF, the iShares ETF of Treasury bonds of 7 to 10 years, times the ratio of HYG's duration to IEF's. The rest is the credit part. The ratio is an assumption, because we found no published durations for 2022. [This project's paper on the two funds](../hyg-ief-relative-momentum/README.md) takes about 4 and 7.5 years, a ratio of 0.53. So the table gives three ratios around 0.5.

**Table 4.** The sum of HYG's daily excess returns in 2022, in %, as a Treasury part and a credit part, by the ratio of the durations. The last three rows cover the 62 days on which the rule held bills.

| Days | Ratio | Excess return | Treasury part | Credit part |
| --- | --- | --- | --- | --- |
| All of 2022 | 0.4 | −13.6 | −7.3 | −6.3 |
| All of 2022 | 0.5 | −13.6 | −9.1 | −4.5 |
| All of 2022 | 0.6 | −13.6 | −10.9 | −2.7 |
| The rule in bills | 0.4 | 2.7 | −0.6 | 3.3 |
| The rule in bills | 0.5 | 2.7 | −0.8 | 3.4 |
| The rule in bills | 0.6 | 2.7 | −0.9 | 3.6 |

Rates were the larger part of the year's loss: 67% of it at a ratio of 0.5, and 54% to 80% over the range. The rule escaped none of it. It held bills only in the last quarter, when HYG earned 2.7% over bills, as its credit part gained more than its Treasury part lost. So 2022 is no evidence for this rule, on either fund.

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

The backtest pulls Yahoo Finance's `VWEHX` bars and FRED's `DRTSCILM` and `DTB3` into the local store, records the run, and reruns the other members of the family. The experiments then rebuild the run and both earlier rules from the same store, check each against its record, and write the results. The figures read only the results.

```bash
uv run python scripts/backtest.py vwehx-lending-standards-level-or-easing --family
uv run python scripts/level_or_easing_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_level_or_easing.py tests/test_paper_figures.py tests/test_unit_papers.py
```

The experiments stop if a rebuilt net run differs from its recorded backtest by more than $10^{-6}$ on any day. The random timings and the bootstrap use seed 0. The code is in [`scripts/level_or_easing_experiments.py`](../../scripts/level_or_easing_experiments.py) and [`scripts/level_or_easing_figures.py`](../../scripts/level_or_easing_figures.py), which reuse [`scripts/lending_experiments.py`](../../scripts/lending_experiments.py) and [`scripts/lending_figures.py`](../../scripts/lending_figures.py). The results are in [`results.jsonl`](results.jsonl).

### Appendix B: Who did the work

A draw of the repository's experiment loop proposed the revision. Claude Opus 5.5, a model of Anthropic, wrote the strategy's thesis before its test and ran the backtest. It also ran the experiments and wrote this paper. The maintainer set the evaluation protocol and the rule that each strategy with the verdict "paper trade" gets a paper.
