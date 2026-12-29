# Property Shares While Banks Lend, Treasuries While They Tighten: An Edge Made of Two Episodes

A quarterly rule holds US property shares, and moves to 7–10 year Treasuries while the Federal Reserve's survey shows that banks tighten their loan standards at least as widely as before. From October 2002 to December 2026, net of costs, it earned 13.4% a year with a Sharpe ratio over bills of 0.69 $\pm$ 0.20. The two funds in equal shares earned 5.8% with 0.38, and property shares held earned 7.5% with 0.34. Every deciding check of the project's evaluator passed, so the rule has the verdict "paper trade". This paper asks what that verdict rests on. The rule left property shares in eleven spells. Two of them, the financial crisis and the first quarter of 2020, gained 169 log points over property shares. The other nine lost 28 together. Without those two episodes the rule's Sharpe ratio is 0.59, against 0.58 for its benchmark and 0.63 for property shares held. In those calmer years, property shares earned 2.7% a quarter over bills while banks squeezed credit, and 2.9% while they did not. The exit of 2020 came from a survey taken before the pandemic, so it was luck. At least twelve other strategies here read the same survey, and the check against the benchmark, at $p = 0.094$, does not survive a count of two trials. The evidence supports one good exit, in 2007, and not a repeated edge.

**Status:** Preprint. Work left: #4897 (the same test on standards for building loans), #1628 (a review of Lown and Morgan), #2388 (a review of Chava, Gallmeyer and Park).

## Introduction

Property companies live on credit. They replace loans that fall due every year, and the buyers of their buildings borrow too. If banks cut credit before share prices show it, a public survey of banks could tell an investor when to leave property shares. The Federal Reserve runs such a survey each quarter. It asks senior loan officers whether their banks tightened or eased their standards, and it publishes the answers within weeks.

Earlier work leaves the investor's question open. Lown and Morgan (2006) show that shocks to these standards move with bank loans and with output. Chava et al. (2015) report that a tightening of standards predicts lower stock returns. Neither abstract says whether a rule on property shares would have earned anything after costs, nor how much of any gain would come from a few crises. That last point matters most for an investor. A survey that spikes once in a generation gives a backtest one large bet and many small ones, and a daily Sharpe ratio hides the difference.

This paper studies one strategy of this repository, [`iyr-ief-lending-standards`](https://open-familyoffice.com/strategies/iyr-ief-lending-standards.html). It holds the fund `IYR` of US property shares, or the fund `IEF` of 7–10 year Treasuries. Its recorded backtest has the verdict "paper trade", which the project's evaluation protocol gives to a strategy that may run forward on live data with no money at risk. Each such strategy gets a paper, and the paper's task is to find what the verdict rests on.

The contributions are these:

- A split of the rule's whole gain over property shares into its eleven spells in Treasuries, which shows that two spells earned more than all of it.
- A test of the mechanism itself: what property shares earned in the quarters of a squeeze, with and without the two episodes.
- Controls that separate the timing from the assets: the two funds at the rule's mean mix, shifted and random timings, bills in place of Treasuries, and a decision one quarter late.
- A count of the search. Thirteen strategies of the project read this survey, and the paper shows how each deciding statistic changes with that count.
- The length of paper trade that each claim needs.

The paper bears on research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks what the strategies with the verdict "paper trade" have found.

## Related work

**Bank standards and the economy.** Lown and Morgan (2006) study the same survey with a vector autoregression. Their abstract reports that "shocks to lending standards are significantly correlated with innovations in commercial loans at banks and in real output". Chava et al. (2015) build a measure of standards from the survey and test it on stock returns. Their abstract calls it "a strong predictor of stock returns at a business cycle frequency", and adds that it works mainly through news about cash flows. We could read only the abstracts of both, so we cite no other claim of theirs. Reviews are open as #1628 and #2388. The step from stocks in general to property shares, and the choice of Treasuries as the refuge, are this project's own.

**Property shares and interest rates.** Pierzak (2025, [review](../../docs/literature/reits-rising-falling-rates.md)) sorts four-quarter returns of US real estate investment trusts by the change of the Treasury yield. Returns were positive in 78% of the periods with rising yields and in 78% of those with falling yields. The worst group had falling yields and negative returns. It lost 20.0% on average while real output shrank by 0.1%. The post compares returns and yields of the same periods, and it comes from the industry's trade body, so it supports no forecast. It does suggest the refuge: if tight credit marks a recession, Treasuries should gain while property falls. Banati et al. (2015, [review](../../docs/literature/reit-interest-rate-risk.md)) regress these trusts on stock factors and a bond factor from 1994 to 2014. They find a bond beta of 0.32 beside a market beta of 0.81. These factors explain 58% of the variance. Property shares therefore carry much stock risk and some exposure to bonds, and a move to Treasuries swaps the first for more of the second.

**The same survey in this project.** Two earlier papers test the survey on a high-yield bond fund. The [first](../vwehx-lending-standards/README.md) holds the fund while net tightening falls, and finds that the evidence comes mostly from one episode, the financial crisis. The [second](../vwehx-lending-standards-level-or-easing/README.md) holds it when net tightening falls or is not above zero, which is the condition of the rule studied here. It finds no gain from the added condition. The present rule carries that condition to another asset, and swaps bills for Treasuries as the refuge.

**Inference.** The evaluator uses the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)), and the studentised bootstrap test of two Sharpe ratios of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)). Harvey and Liu (2015, [review](../../docs/literature/backtesting-haircut-sharpe.md)) argue that a backtest's Sharpe ratio should be cut for the number of strategies tried. The section on the search follows that argument with the project's own count.

## Method

**Terms.** An *excess return* is a day's net return less the day's return on three-month Treasury bills. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times the root of 251.6, the trading days in a year of the sample. Its standard error is that of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) for independent returns. The evaluator's own record scales the ratio for autocorrelation instead, so it shows 0.74 for the rule and 0.41 for its benchmark. *Maximum drawdown* is the largest fall of wealth from a past peak. The *Sortino ratio* divides the mean daily return by the root mean square of the losses, with a target of zero. A *log point* is 0.01 of log growth, so the log points of separate spells add up.

A strategy gets the verdict *paper trade* only when several checks pass. The *deflated Sharpe ratio* (DSR) must be at least 0.95. It is the probability that the true ratio is above the best that the count of trials would give by chance. StepM must reject a zero *alpha*, the return that common factors do not explain, at a family-wise error of 10%. The monthly Sharpe ratio must beat the benchmark's after costs and UK tax, at a one-sided $p$ of 10%. The maximum drawdown must be at most 50%. *Look-ahead bias* is the use of data that was not public at the time of a trade. *Data snooping* is the choice of a rule after many rules were tested on the same data.

**The rule.** Let $D_q$ be the net percentage of banks that tightened standards on business loans to large and middle-market firms, in the last survey that was public at the start of quarter $q$. The share that eased is subtracted from the share that tightened. Banks *squeeze* credit in quarter $q$ when

$$
D_q > 0 \quad \text{and} \quad D_q \ge D_{q-1}.
$$

The rule holds `IEF` in a squeeze and `IYR` otherwise, with the whole book in one fund. It decides on the first trading day of each quarter. It was tested once, with no other parameter value. Its form was not chosen blind, however: it copies the condition of the high-yield rule above, whose results to 2026 were known.

**Data.** Both funds trade on US exchanges, and their daily bars come from Yahoo Finance, adjusted for distributions. The survey is FRED's series `DRTSCILM`, and the bill rate is `DTB3`. The backtest runs from 2 October 2002, soon after `IEF` listed, to 28 December 2026. That is 6,098 days and 97 quarters, of which 24 are a squeeze.

**Release dates.** FRED's archive of past vintages starts for this series in April 2010. The evaluator therefore estimates each earlier release from the median lag of the later ones. The decisions leave room for error. Each one reads the survey dated one quarter earlier, which since 2024 the Fed has published four to six weeks after that date, so about seven weeks separate the release from the trade. Applied to the first value that the archive keeps for each survey, the condition above gives the rule's own state in all 97 quarters. For surveys before 2010 that first value is the one archived in April 2010, so this check says nothing about what an investor saw in the crisis.

**Costs and tax.** The run pays the fixed commission of Interactive Brokers for US stocks, an estimated bid-ask spread and a price impact. By the evaluator's measure, costs take 3% of the Sharpe ratio before costs. The rule turns over 0.75% of the book a day, or about 1.9 times a year. Dividends are net of the tax withheld at source. The evaluator applies the UK's tax rules for the check against the benchmark, with open positions not sold at the end. Every other figure is before UK tax.

**The runs.** The study rebuilds the rule with the evaluator's own functions, and its daily returns match the record to within $5 \times 10^{-8}$ on every day. It runs these beside it, on the same days and with the same costs:

- *Equal shares:* both funds at 50%, reset each quarter. This is the benchmark that the verdict reads.
- *`IYR` held* and *`IEF` held:* one fund, bought on the first day.
- *The mean mix:* `IYR` at 75% and `IEF` at 25%, the rule's own average, reset each quarter.
- *Bills refuge:* the rule with bills in place of `IEF`.
- *The late rule:* the rule with each decision one quarter later.

The last three are diagnostics. No verdict reads them and nothing was chosen by them.

**Tests.** The gap between the monthly Sharpe ratios of two runs is tested with the evaluator's own one-sided bootstrap, in the studentised form of Ledoit and Wolf (2008). It chose a block of one month in every span, so it treats the months as independent. A regression of the rule's daily excess return on another run's gives an alpha with Newey–West errors (Newey & West, 1987, [review](../../docs/literature/newey-west-hac.md)) at 10 lags. Two nulls keep the rule's 24 quarters in Treasuries and move them: all 96 circular shifts of the sequence, and 10,000 random orders with seed 0. Both run before costs.

**The two episodes.** The *crisis* is July 2007 to December 2009, and the *pandemic quarter* is January to March 2020. The strategy's write-up named both after its test, so leaving them out is a check on concentration. It is not a fair estimate of the rule's return, because it removes the two best episodes by design. Table 3 leaves out the calendar days of both windows. Table 2 and Figure 4 leave out the quarters whose first trading day falls in them.

**Figures.** Figure 1 moves: it adds one year at a time, because the argument is about when the rule and property shares part.

## Does the rule beat the funds it holds?

Over the whole sample the rule beats each of its two funds and both fixed mixes of them (Table 1). It earned 13.4% a year, against 7.5% for `IYR` held, with about two thirds of the volatility and less than half of the drawdown. The gap to the benchmark's monthly Sharpe ratio has a one-sided $p$ of 0.026 before tax. After UK tax the evaluator gives 0.094, just inside its limit of 0.10. So the check that compares the rule with its benchmark passed narrowly.

**Table 1.** The rule and its controls, net of costs and before UK tax, 2 October 2002 to 28 December 2026. The Sharpe ratio is over bills, $\pm$ one standard error. The $p$-value is one-sided, for the rule's monthly Sharpe ratio above the run's.

| Run | A year | Volatility | Sharpe ratio | Sortino ratio | Maximum drawdown | $p$ |
| --- | --- | --- | --- | --- | --- | --- |
| The rule | 13.4% | 17.9% | 0.69 $\pm$ 0.20 | 1.16 | 34.9% | |
| Equal shares | 5.8% | 12.5% | 0.38 $\pm$ 0.20 | 0.73 | 39.6% | 0.026 |
| The mean mix | 6.9% | 19.0% | 0.35 $\pm$ 0.20 | 0.63 | 60.0% | 0.035 |
| `IYR` held | 7.5% | 26.5% | 0.34 $\pm$ 0.20 | 0.58 | 74.5% | 0.038 |
| `IEF` held | 2.7% | 6.8% | 0.17 $\pm$ 0.20 | 0.62 | 24.5% | |
| Bills refuge | 11.7% | 17.5% | 0.62 $\pm$ 0.20 | 1.05 | 34.7% | |
| The late rule | 7.1% | 17.7% | 0.37 $\pm$ 0.20 | 0.66 | 49.2% | |

The assets alone do not explain the result. The mean mix holds the same average weights as the rule and earns half its Sharpe ratio. The rule's alpha over that mix is 8.3% a year, with a $t$-statistic of 3.5. None of the 96 shifted timings reaches the rule's ratio before costs of 0.72, and only 0.09% of the random orders do. If the 97 quarters were alike, that would be strong evidence of timing. They are not alike, as the next section shows.

![Figure 1](media/wealth.svg)

**Figure 1.** Wealth of 1 on a log scale (top) and the fall from its last peak (bottom), net of costs, for the rule, `IYR` held and both funds in equal shares, from 2002 to 2026. The shaded quarters are those in which the rule holds `IEF`. The figure builds up one year at a time.

The two diagnostics say where the return came from. With bills as the refuge, the Sharpe ratio is still 0.62, so the exit from property did most of the work. Treasuries raised the return from 11.7% to 13.4% a year. With each decision one quarter late, the ratio falls to 0.37, the same as the benchmark's. The result therefore depends on the exact quarter of a few switches.

## Which decisions earned the gain?

Two decisions earned more than the whole gain (Figure 2). The rule differs from `IYR` held only in its spells in Treasuries, so the log growth of `IEF` less that of `IYR` in each spell adds up to the rule's gain before costs. Over the eleven spells that gain is 141 log points. The spell from October 2007 to March 2009 gave 125 and the first quarter of 2020 gave 44. The other nine sum to a loss of 28, with four small gains and five losses.

![Figure 2](media/spells.svg)

**Figure 2.** The log growth of `IEF` less that of `IYR` over each spell in which the rule held `IEF`, before costs. The label gives the first month of the spell and its length in quarters. The two spells in colour are the crisis and the pandemic quarter.

**The crisis is the rule's real success.** The survey of July 2007 rose to $+7.5$ from $-3.7$, and the rule held `IEF` from October. The survey kept rising to its record of $+83.6$ in October 2008, and `IYR` lost 39% over bills in the last quarter of that year and 29% in the next. The return mattered too. The survey of January 2009 fell to $+64.2$, which ended the squeeze, and the rule bought `IYR` in April 2009. Banks still tightened on net through 2009, so a rule on the level alone would have stayed out. `IYR` then gained 68 log points on `IEF` in three quarters. The mechanism predicts both moves, although prices had started to fall before the survey turned (Discussion).

**The exit of 2020 was luck.** The survey of October 2019 rose to $+5.4$ from $-2.8$. The Fed received answers from [76 domestic banks](https://www.federalreserve.gov/data/sloos/sloos-201910.htm), so a few answers can explain that change. No bank could have known of the pandemic. `IYR` lost 29% over bills from that decision to the next, and `IEF` gained 10%. With `IYR` given back to the rule in that one quarter, its Sharpe ratio before costs falls from 0.72 to 0.59.

**The squeeze of 2022 and 2023 was a failure.** It is the longest spell of tightening after the crisis, and the closest to the mechanism, since banks and property both suffered as rates rose. The rule held `IYR` for the first three quarters of 2022, because banks still eased on net until the survey of that July. It lost 28% in the year, against 26% for `IYR` and 21% for the benchmark. It then held `IEF` for five quarters and missed a rise of 20% over bills in the last of them. From the start of 2022 to the end of the sample the rule has lost 18%. `IYR` held is flat, and the benchmark has lost 4%.

## Do property shares fall when banks squeeze?

The mechanism makes a claim about every squeeze: property shares should earn less in one than outside one. Over all 97 quarters they did. `IYR` earned a mean of 3.7% a quarter over bills outside a squeeze and lost 3.0% in one, a gap of 6.7 points with a $t$-statistic of 2.2 (Table 2). `IEF` beat `IYR` in a squeeze by 4.8 points, which is 1.5 standard errors.

**Table 2.** The mean return over bills in a quarter, before costs, $\pm$ one standard error, by the state that the rule read at the start of the quarter.

| Sample | State | Quarters | `IYR` | `IEF` | `IEF` less `IYR` |
| --- | --- | --- | --- | --- | --- |
| All | No squeeze | 73 | $+3.7\% \pm 1.1\%$ | $-0.2\% \pm 0.4\%$ | $-3.9\% \pm 1.1\%$ |
| All | Squeeze | 24 | $-3.0\% \pm 2.9\%$ | $+1.8\% \pm 0.9\%$ | $+4.8\% \pm 3.1\%$ |
| Without both episodes | No squeeze | 69 | $+2.9\% \pm 1.0\%$ | $-0.2\% \pm 0.4\%$ | $-3.0\% \pm 1.0\%$ |
| Without both episodes | Squeeze | 17 | $+2.7\% \pm 1.9\%$ | $+0.8\% \pm 0.9\%$ | $-1.9\% \pm 1.3\%$ |

Without the two episodes the claim fails. In the 17 remaining quarters of a squeeze, `IYR` earned 2.7% over bills, almost the 2.9% that it earned in the 69 other quarters. The gap is 0.1 points with a standard error of 2.1. In those quarters the move to `IEF` cost 1.9 points each. So outside a systemic crisis, the survey told an investor nothing about the next quarter of property shares that this sample can detect.

![Figure 3](media/states.svg)

**Figure 3.** The mean return over bills in a quarter of `IYR` and `IEF`, before costs, with one standard error, in the quarters outside and inside a squeeze. Left: all 97 quarters. Right: without the crisis and the pandemic quarter.

This does not prove that the mechanism is false. Seventeen quarters could hide a gap of four points. It means that the evidence for the mechanism is one crisis, in which the credit of the whole economy failed. A rule that acts on every squeeze pays for that one exit with many exits that were not needed.

## Does the rule work without the two episodes?

Without the two episodes the rule has no edge over its own assets (Table 3). Its Sharpe ratio is 0.59, against 0.58 for equal shares, 0.62 for the mean mix and 0.63 for `IYR` held. The $p$-values against them are 0.32, 0.63 and 0.76. Leaving out the crisis alone is almost enough: the lead over the benchmark falls from 0.32 to 0.09, and its $p$-value rises to 0.17.

**Table 3.** The Sharpe ratio over bills, net of costs, by span. The last two columns give the one-sided $p$-value of the monthly gap to equal shares and to `IYR` held.

| Span | The rule | Equal shares | The mean mix | `IYR` held | $p$, equal shares | $p$, `IYR` |
| --- | --- | --- | --- | --- | --- | --- |
| All | 0.69 | 0.38 | 0.35 | 0.34 | 0.026 | 0.038 |
| Without the pandemic quarter | 0.68 | 0.41 | 0.40 | 0.39 | 0.037 | 0.060 |
| Without the crisis | 0.61 | 0.52 | 0.53 | 0.53 | 0.174 | 0.316 |
| Without both | 0.59 | 0.58 | 0.62 | 0.63 | 0.320 | 0.764 |
| From 2010 | 0.51 | 0.42 | 0.42 | 0.41 | 0.226 | 0.286 |
| From 2010, without the pandemic quarter | 0.49 | 0.49 | 0.52 | 0.52 | 0.399 | 0.693 |

The timing nulls agree (Figure 4). Over the remaining quarters, 26% of the 85 shifted timings and 30% of the random orders reach the rule's ratio. The span from 2010 gives the same answer, although it is not an independent check: it starts the day after the crisis window ends, and the strategy's write-up reported it beside the two episodes. In those 17 years the rule leads the benchmark by 0.09, with a $p$-value of 0.23, and the pandemic quarter accounts for all of that lead.

![Figure 4](media/timing.svg)

**Figure 4.** The Sharpe ratio over bills, before costs, of each circular shift of the rule's quarters, with the rule's own ratio marked. Left: all 97 quarters. Right: the same rule and shifts without the crisis and the pandemic quarter.

It is fair to object that a crisis hedge should be judged on crises. A rule that breaks even in quiet years and avoids most of the loss in a crisis is worth having. But the sample then has one relevant event, not 97. One event cannot show that the next one will arrive in the same order, with bank tightening ahead of prices. In 2020 it did not, except by accident, and in 2022 it did not.

## How much does the search matter?

The evaluator counts one trial, because no other member of the strategy's family exists. The count understates the search. Thirteen is itself a lower bound, because it leaves out the search on the asset. The strategy's write-up says that every earlier exit rule on US property shares in the project was rejected, such as `vnq-baa-stress-exit` on credit spreads and `iyr-mortgage-lender-lead` on the shares of lenders. Thirteen registered strategies read this survey, twelve of them tested before this one (Table 4). They span high-yield bonds, coins, commodities, currencies, options and event markets. This rule's condition was taken from one of them after its results were known. It is the only one of the thirteen that now has the verdict "paper trade".

**Table 4.** The registered strategies that read the survey, with their recorded verdict and Sharpe ratio. These are the evaluator's ratios, which are scaled for autocorrelation. The two on event markets have no fund to hold as a benchmark.

| Strategy | Verdict | From | Sharpe ratio | Benchmark |
| --- | --- | --- | --- | --- |
| `crypto-lending-standards` | candidate | 2015 | 0.76 | 1.13 |
| `vwehx-lending-standards` | candidate | 1990 | 0.75 | 0.49 |
| `iyr-ief-lending-standards` | paper trade | 2002 | 0.74 | 0.41 |
| `vwehx-lending-standards-level-or-easing` | candidate | 1990 | 0.67 | 0.49 |
| `vwehx-lending-standards-trend` | candidate | 1990 | 0.61 | 0.49 |
| `covered-call-lending-standards` | candidate | 1990 | 0.60 | 0.60 |
| `hyg-lending-standards` | rejected | 2007 | 0.59 | 0.26 |
| `covered-call-lending-standards-trend` | candidate | 1990 | 0.58 | 0.57 |
| `industrial-commodities-lending-standards` | candidate | 2007 | 0.44 | 0.13 |
| `vwehx-lending-standards-level` | rejected | 1990 | 0.35 | 0.43 |
| `fx-carry-lending-standards` | rejected | 2004 | 0.25 | 0.13 |
| `kalshi-gdp-lending-standards` | rejected | 2021 | $-0.34$ | |
| `kalshi-gdp-lending-standards-maker` | rejected | 2021 | $-0.40$ | |

The two deciding statistics react differently to the count. The DSR asks whether the ratio is above the best of $N$ skill-less trials, and it depends on how widely the trials' ratios spread. With the spread of the eleven strategies that hold funds or coins, the DSR is 0.978 at nine trials and 0.966 at thirteen, so it passes, but at 25 trials it is 0.935 and fails. With the spread of all thirteen, it is 0.69 at nine and 0.55 at thirteen, so it fails. The choice is not clear, because the event-market strategies hold almost nothing and their ratios are of another kind. In either case the DSR compares the rule with zero, and `IYR` held had a positive ratio too.

The check against the benchmark is the one that matters, and it is weak. A Bonferroni correction multiplies its $p$-value of 0.094 by the count. At two trials that is 0.19, above the limit of 0.10, and at nine it is 0.85. Bonferroni is too strict for trials that are correlated, as these are. But the margin is so small that even one more independent trial takes the $p$-value above the limit.

## Discussion

The three results fit one reading. The rule's gain comes from two spells, its state predicts nothing outside them, and its lead over the benchmark is at the edge of significance before the search is counted. The backtest shows that this rule would have avoided the financial crisis. It does not show that a squeeze in the survey is, in general, a reason to leave property shares.

The crisis itself deserves some weight. In 2007 the banks were a source of the shock, which is the case that the mechanism describes, and the rule caught both the larger part of the fall and the return. Even then the survey did not lead the first fall. `IYR` peaked in February 2007 and was 26% lower by the middle of August, while the last three surveys that the rule had read stood at 0.0, 0.0 and $-3.7$. Gârleanu and Pedersen (2011, [review](../../docs/literature/margin-based-asset-pricing.md)) use the same survey to explain a gap in credit prices in the same months, from 2005 to 2009. Both facts suggest that the survey moves with market stress more than it precedes it. In 2020 the shock came from outside the banks, and in 2022 it came from interest rates. Chava et al. (2015) are harder to square with this result. Their abstract says that the predictor "performs well both in-sample and out-of-sample", whereas the state studied here predicts nothing about property shares outside two episodes. Their measure, their horizon and their asset differ from ours, and we have not read which of these matters. An investor who believes the mechanism should expect long periods in which the rule costs a little, and should not expect the Sharpe ratio of this backtest.

Other explanations remain. The survey asks about business loans, not loans on buildings, so the test may be weak because the series is wrong. The Fed asks about building loans as well, and #4897 tests that series. FRED carries those series only from October 2013, but the Board's own site has a combined series from 1990 ([chart data of the survey of January 2023](https://www.federalreserve.gov/data/sloos/sloos-202301-chart-data.htm)). It is a warning. The net share for building loans was already 26.3 in the first survey of 2007, then 30.2 and 25.0. The rule's condition on that series would not have seen a squeeze in October 2007, when this rule left `IYR`, because the share had just fallen. So the rule's one good exit may depend on the choice of series. The factor regression is a second caution. On the five Fama–French factors and momentum, the rule's alpha is 7.5% a year with a standard error of 3.1%. Those factors explain only 21% of the variance, and they include neither a property factor nor a term factor. The alpha may therefore include a premium for property that `IYR` held also earned.

The evidence matches the project's two papers on the high-yield fund. There too the edge came from the crises, and the rule had no lead without them. The three papers do not give three independent confirmations. They read one survey through one crisis, on assets that fell together.

## Limitations

- **One relevant event.** The sample has one banking crisis. No method applied to it can give the frequency of such events, or the chance that the survey leads the next one.
- **The form of the rule carries hindsight.** Its condition came from a rule whose results to 2026 were known. The evaluator's split after the source leaves 60 days and one decision, on which the rule trailed its benchmark.
- **The episodes were chosen after the test.** Leaving out the best episodes lowers any rule's ratio. The span from 2010 leaves out the crisis too, so it shares the problem. The split of the gain by spell does not depend on the choice.
- **Release dates before 2010 are estimates.** The crisis rests on them. The gap of about seven weeks between the usual release and the trade makes a wrong state unlikely, but it does not exclude one.
- **Revised survey values.** For surveys before 2010, the first value in the archive is that of April 2010, not the one first published.
- **Two sources read as abstracts only.** The paper cites no claim of Lown and Morgan (2006) or Chava et al. (2015) beyond their abstracts.
- **Estimated spreads.** No quoted spread is registered for either fund, so the evaluator estimates one. The costs are more likely too high than too low.
- **A heavy tail.** The lower tail exponent of the returns is 2.40 $\pm$ 0.14. Errors that assume a finite fourth moment, as the DSR's does, may be too small.

## Conclusion

The rule beats property shares and its benchmark from 2002 to 2026, and it passes the project's evaluator. The pass rests on two spells in Treasuries. One, in 2007 to 2009, fits the mechanism. The other, in early 2020, was luck. Outside them the rule matches its benchmark, and property shares earn as much while banks squeeze credit as while they do not. With the search counted, the lead over the benchmark is not significant. The verdict "paper trade" is stronger than this evidence.

**What could make it fail.** Capacity and crowding are small concerns, since the rule trades two large funds at most four times a year. The larger risks are in the signal. The Fed could change the survey's panel or questions. A shock could come from rates, as in 2022, so that property and Treasuries fall together. Banks could also tighten only after prices fall, as they did in part in 2007. The result that would refute the claim is a fall of `IYR` by more than 30% that starts with tighter bank credit, while the rule holds `IYR`.

**What paper trading must show.** The [paper on paper-trading length](../paper-trading-length/README.md) gives the length of a one-sided test at 5% with 80% power as $6.18/S^2$ years for a yearly ratio $S$. At the measured 0.69 over bills that is 12.8 years. At half of it, to allow for decay after the backtest, it is 51 years. To show a higher mean return than the benchmark, at the measured ratio of the daily difference, takes 17 years. Against the mean mix it takes 44 years, and against `IYR` held 235. So a paper trade cannot settle the rule's ratio in a useful time. It can show that the survey arrives and is read on time, and that the costs are as modelled. We recommend that the rule does not go live on its Sharpe ratio. The useful evidence is a test on building loans (#4897), and what the rule does in the next squeeze that starts in the banks.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Banati, G., van Hofwegen, L., Wander, S., & Tremblay, S. (2015). *Interest rate risk of real estate investment trusts*. NYU Stern School of Business. [stern.nyu.edu](https://www.stern.nyu.edu/sites/default/files/assets/documents/Interest%20Rate%20Risk%20of%20REITs_0.pdf).
- Chava, S., Gallmeyer, M., & Park, H. (2015). *Credit conditions and stock return predictability*. Journal of Monetary Economics, 74, 117–132. [doi.org/10.1016/j.jmoneco.2015.06.004](https://doi.org/10.1016/j.jmoneco.2015.06.004).
- Gârleanu, N., & Pedersen, L. H. (2011). *Margin-based asset pricing and deviations from the law of one price*. The Review of Financial Studies, 24(6), 1980–2022. [doi.org/10.1093/rfs/hhr027](https://doi.org/10.1093/rfs/hhr027).
- Harvey, C. R., & Liu, Y. (2015). *Backtesting*. Journal of Portfolio Management, 42(1), 13–28. [doi.org/10.3905/jpm.2015.42.1.013](https://doi.org/10.3905/jpm.2015.42.1.013).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Lown, C., & Morgan, D. P. (2006). *The credit cycle and the business cycle: New findings using the loan officer opinion survey*. Journal of Money, Credit and Banking, 38(6), 1575–1597. [doi.org/10.1353/mcb.2006.0086](https://doi.org/10.1353/mcb.2006.0086).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Pierzak, E. F. (2025). *REITs typically post positive returns in rising and falling interest rate environments*. Nareit. [reit.com](https://www.reit.com/news/blog/market-commentary/reits-typically-post-positive-returns-rising-and-falling-interest-rate).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The backtest pulls the bars and the survey into the local store and records the run. The study rebuilds the rule from that store, checks it against the record, runs the controls and writes the results. The figures read only the results.

```bash
uv run python scripts/backtest.py iyr-ief-lending-standards
uv run python scripts/iyr_lending_study.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_iyr_lending.py tests/test_paper_figures.py tests/test_unit_papers.py
```

The study stops if a day of the rule or of its benchmark differs from the record by more than $10^{-6}$. It also stops if the surveys do not give the rule's state in some quarter. The random orders use seed 0. The code is in [`scripts/iyr_lending_study.py`](../../scripts/iyr_lending_study.py), [`scripts/iyr_lending_measures.py`](../../scripts/iyr_lending_measures.py) and [`scripts/iyr_lending_figures.py`](../../scripts/iyr_lending_figures.py), and the results are in [`results.jsonl`](results.jsonl).

### Appendix B: Each calendar year

**Table 5.** The compound return of each calendar year, net of costs and before UK tax. The year 2002 starts on 2 October, and 2026 ends on 28 December.

| Year | The rule | Equal shares | `IYR` held | `IEF` held |
| --- | --- | --- | --- | --- |
| 2002 | +0.9% | +0.8% | +0.9% | +0.7% |
| 2003 | +23.8% | +18.6% | +34.3% | +4.2% |
| 2004 | +29.2% | +16.0% | +29.2% | +3.5% |
| 2005 | +8.2% | +5.2% | +8.2% | +2.1% |
| 2006 | +34.2% | +17.2% | +34.2% | +1.9% |
| 2007 | +0.5% | $-4.9\%$ | $-18.6\%$ | +9.6% |
| 2008 | +17.2% | $-12.8\%$ | $-40.4\%$ | +17.2% |
| 2009 | +81.6% | +13.3% | +29.4% | $-7.1\%$ |
| 2010 | +25.9% | +17.6% | +25.9% | +8.8% |
| 2011 | +4.9% | +12.0% | +4.9% | +15.2% |
| 2012 | +18.4% | +10.4% | +17.5% | +3.4% |
| 2013 | +0.6% | $-2.9\%$ | +0.6% | $-6.3\%$ |
| 2014 | +25.9% | +17.3% | +25.9% | +8.7% |
| 2015 | +1.0% | +1.3% | +1.0% | +1.2% |
| 2016 | +2.8% | +3.5% | +6.3% | +0.7% |
| 2017 | +8.7% | +5.5% | +8.7% | +2.3% |
| 2018 | $-4.8\%$ | $-1.9\%$ | $-4.8\%$ | +0.6% |
| 2019 | +30.8% | +17.7% | +27.6% | +7.7% |
| 2020 | +30.7% | +4.7% | $-5.7\%$ | +9.8% |
| 2021 | +42.7% | +16.2% | +38.3% | $-3.4\%$ |
| 2022 | $-28.4\%$ | $-20.6\%$ | $-25.8\%$ | $-15.4\%$ |
| 2023 | +3.2% | +7.5% | +11.4% | +3.2% |
| 2024 | $-7.3\%$ | +1.5% | +4.0% | $-1.2\%$ |
| 2025 | +2.8% | +5.2% | +3.0% | +7.4% |
| 2026 | +16.0% | +5.0% | +12.9% | $-2.6\%$ |

### Appendix C: Who did the work

A draw of the repository's experiment loop proposed the strategy. Claude, a model of Anthropic, wrote its thesis before the test and ran the backtest. Claude Opus 5.6 ran the experiments and wrote this paper. The maintainer set the evaluation protocol and the rule that each strategy with the verdict "paper trade" gets a paper.
