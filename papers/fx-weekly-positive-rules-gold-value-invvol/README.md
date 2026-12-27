# The Fourth Family: A Portfolio Verdict That Rests on a Slip in the Choice of Members

A backtest can count its trials correctly and still mislead, when the parts of the strategy were chosen by their results before the count began. We study a portfolio of three weekly currency rules and one gold rule that earned the verdict "paper trade" over one counted trial. Its own thesis asked for every currency family with a positive record, and by a slip it missed one. We run the evaluator on the best one to ten of the ten currency families, beside the gold rule. With three families the Sharpe ratio over bills is 0.54 and the verdict is "paper trade". With the fourth, which the thesis asked for, the ratio is 0.33 and the verdict is "candidate". From five families on, it is "rejected", and with all ten the ratio is −0.35. When no rule has an edge, choosing families by their results still earns a mean ratio of 0.22, and 24% of such samples match the thesis's rule. When the families are chosen each year from past returns only, the ratio is 0.16 and the verdict is "rejected". The portfolio does not beat its best member, although its largest fall is 8.5% against 43.5%. The verdict is therefore evidence about a choice, and not about four sources of return. The portfolio should not be promoted on it.

**Status:** Preprint. Work left: #1554 (a family trial count for portfolios).

## Introduction

A portfolio of strategies is often built from the strategies that worked. The step looks harmless, because each part has a mechanism and a test of its own. It is a search, however, and the count of trials that a significance test reads seldom includes it. A test of the finished portfolio then sees one trial, where the author saw the results of many.

This paper studies such a case. The portfolio `fx-weekly-positive-rules-gold-value-invvol`, whose page is [portfolios/fx-weekly-positive-rules-gold-value-invvol.html](https://open-familyoffice.com/portfolios/fx-weekly-positive-rules-gold-value-invvol.html), holds three currency rules and one gold rule in inverse proportion to their volatility. Its thesis was written before its one test. It claimed that the four together have a higher Sharpe ratio than each of them alone. The evaluator gave the verdict "paper trade", which lets a portfolio run forward on live data with no money at risk. By the project's rule (#1846), each strategy or portfolio with that verdict gets a paper.

Two facts make the verdict doubtful from the start. The thesis chose the currency rules because their records were positive over the same years that the test then used. It also applied its own rule wrongly. The rule asks for four currency families, and the portfolio holds three, because the author read an out-of-date summary. The slip was found after the test, and the portfolio's page reports it. The page does not say how typical the result is, or how much of the ratio the choice alone would give.

Our contributions are:

- The verdict at each cut-off, from the best one to all ten of the currency families, on the evaluator's own simulator.
- An account of why the fourth family changes the verdict: whether through the portfolio, its benchmark or its worst fall.
- Three measures of hindsight: every subset of the families, a bootstrap in which no rule has an edge, and a choice made each year from past returns only.
- A test of the portfolio against its best member and against equal weights.
- An account of what a paper trade could show, and of how long it would take.

The paper bears on question 13 of [the research questions](../../docs/research-questions.md): what the units with the verdict "paper trade" show.

## Related work

**Choosing and then combining.** Novy-Marx (2015, [review](../../docs/literature/novy-marx-multiple-signals.md)) shows that a strategy built from the best $k$ of $n$ signals has a bias almost as large as that of the best single one of $n^k$ signals. In his model, the best three of ten signals at equal weights need a t-statistic of about 3.6 for a 5% test, and count as the best of 164 single signals. His signals are independent, and he may also flip the sign of each. We ask the same question of real rules, which are correlated, and whose signs are fixed. We also measure what his paper does not: how far one member near the threshold moves a verdict.

**Adjusting for a search.** White (2000, [review](../../docs/literature/reality-check-and-spa.md)) bootstraps the best of many models under the hypothesis that none beats the benchmark, so that the p-value covers the whole search. Our bootstrap follows that idea, but the statistic is the ratio of a mix of the chosen rules, and not that of the single best. Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) deflate a Sharpe ratio by the best that the counted trials would show by luck. The adjustment is only as good as the count. Harvey and Liu (2015, [review](../../docs/literature/backtesting-haircut-sharpe.md)) find that such adjustments are nonlinear: a high ratio loses little, and a ratio below 0.4 a year almost always loses more than half.

**The weights.** Maillard et al. (2010, [review](../../docs/literature/equal-risk-contribution.md)) show that inverse-volatility weights give each asset the same share of the risk when all correlations are equal. DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) find that equal weights are hard to beat out of sample. Both results concern the weights, and neither says how the assets should be chosen.

**The members' sources.** Moskowitz et al. (2012, [review](../../docs/literature/time-series-momentum.md)) find that a contract's return over the past twelve months predicts its next month's return. The gold and dollar rule and the fourth currency family both rest on that result. Huang et al. (2020, [review](../../docs/literature/time-series-momentum-is-it-there.md)) find the evidence for it weak, asset by asset. Menkhoff et al. (2012, [review](../../docs/literature/currency-momentum.md)) rank currencies against each other by past return. In 15 developed currencies the net gain is 0.79% a year, with a t-statistic of 0.44. Mancini et al. (2013, [review](../../docs/literature/fx-liquidity.md)) build the factor that the illiquid-currency rule copies, from one-second data of 2007 to 2009, and report no Sharpe ratio for it. The rule replaces their measure of liquidity with the volatility of daily closes. The other two members rest on work about speculators' positions in currency futures and about the real price of gold. The project has not yet reviewed those sources (#1800, #1075), so we make no claim about what they show.

## Method

**Terms.** A period's *excess return* is the net return less the return of three-month US Treasury bills (FRED series `DTB3`). The *Sharpe ratio* is the mean excess return over its sample standard deviation, annualised by $\sqrt{P}$, where $P$ is the number of periods in a year. The *maximum drawdown* is the largest fall of compounded wealth from its earlier peak. The *cost model* charges each fill half of the spread, a commission and a price impact. A currency pair also earns or pays the gap between its two short rates. The *tax regime* is that of a UK investor, but its rules here do not cover short positions, so every number is before tax.

**The verdict.** A *paper trade* runs a portfolio forward on live data that it never saw, with no money at risk. The evaluator gives one of three verdicts: rejected, candidate or paper trade. Its main checks are these:

- The *deflated Sharpe ratio* (DSR) is at least 0.95 (Bailey & López de Prado, 2014). It is the probability that the true ratio is above what the best of the counted trials would show by luck. With one trial, it is the probability that the true ratio is above zero. A portfolio that fails is rejected.
- The *alpha* against the benchmark is above zero in the StepM test (Romano & Wolf, 2005, [review](../../docs/literature/stepwise-multiple-testing.md)) at a 10% error rate.
- The *excess check*: the monthly Sharpe ratio is above the benchmark's, with a one-sided p-value of at most 0.10. The benchmark is the portfolio's own tickers, bought and held. The check also tests two rebalanced versions of it, and reads the largest p-value.
- The maximum drawdown is at most 50%.

A portfolio that passes the first check and fails one of the others is a candidate.

**The portfolio.** It acts weekly and holds four rules:

- **The gold and dollar rule** (`gold-dollar-trend-long-dollar`). It holds a gold fund, `GLD`. When the dollar index is at or above its 126-day mean and gold is at or below its own, it is short the euro against the dollar. Investors who adjust late to a rising dollar lose to it.
- **The speculator rule** (`euro-futures-speculator-extremes-weekly`). It holds the euro future in the direction of large speculators when their net position is more than one standard deviation from its three-year mean, and bills otherwise. Hedgers who pay to pass on their risk lose to it.
- **The illiquid-currency rule** (`fx-illiquid-minus-liquid`). It holds the two most volatile of seven currencies long and the two calmest short. Holders who leave volatile currencies in a crisis lose to it.
- **The gold value rule** (`gold-real-value-zscore`). Each quarter it holds gold while its price over US consumer prices is below its five-year mean, and bills otherwise. Sellers of gold after years of decline lose to it.

At each decision the weight of member $i$ is

$$
w_i = \frac{1/\sigma_i}{\sum_{j \in A} 1/\sigma_j}
$$

where $\sigma_i$ is the volatility, over the last 252 daily bars, of the positions that the member holds now, and $A$ is the set of members that hold something. A member in bills has a weight of zero, and the others share its capital. The weights sum to one, with no leverage.

**The candidates.** The registry has ten families of weekly rules that trade a dollar pair or its future. A *family* is a rule and its revisions. The thesis takes from each family the member with the highest Sharpe ratio in its own record, if that ratio is above zero. It adds the gold value rule, which came with the random draw that started the experiment. Four families pass (Table 1). The author read the ratios from summaries on the rules' pages. The summary of the fourth family, trend-following in seven major currency pairs (`fx-majors-tsmom`), was out of date and gave −0.08, where the record gives +0.03. So the registered portfolio holds three families.

**Data and spans.** The record has 8,681 daily periods from 1 November 1996 to 24 December 2026. Prices are Yahoo Finance's, short rates are from FRED, and speculators' positions are from the US Commodity Futures Trading Commission. No member holds anything until March 2002, so the portfolio is bills for its first five years. The gold and dollar rule first holds something on 17 May 2005. We call the span from that day the *late span*.

**The books.** We rank the ten families by recorded ratio and run the evaluator on the best one, two, and so on up to ten, each time with the gold value rule. The book with three is the registered portfolio. Its replay gives the recorded return on every day, to the rounding of the record, with the recorded verdict and p-value. Our ratio of 0.54 is the record's 0.55, because we annualise by the sample's own number of days a year. We also leave out each member in turn, add each other family in turn, and hold the four members at equal weights. Every book has the evaluator's own checks, with its own tickers as the benchmark and one trial counted. All of them were run after the result was known. They are diagnostics, and none is evidence for another portfolio.

**The estimate.** Three questions need thousands of mixes, too many for the evaluator. For these we mix the members' own net daily returns, each member's weight in inverse proportion to the volatility of its last 252 days in the market. No cost is charged for changing the weights, and trades of two members do not cancel. Over the 20 books that we also ran on the evaluator, the estimate and the evaluator correlate at 0.99 on the full record, with a mean error of 0.04. From May 2005 the estimate is too high by 0.10 on average, so we use it to rank mixes and not to state what a book earned.

**The bootstrap with no edge.** We set each rule's mean excess return over its days in the market to zero, and draw blocks of 63 days for all rules at once, which keeps their correlations (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)). In each of 4,000 samples we apply the thesis's rule: take each family whose mean in the sample is above zero, add the gold value rule, and mix. The Sharpe ratios of these mixes show what the choice earns when no rule has an edge. The same samples with the portfolio's three families fixed in advance show the noise without the choice.

**The yearly choice.** On the first trading day of each year we take each family whose mean excess return so far is above zero, if it has at least 252 days in the market. This choice uses no later return. We run it on the evaluator as one book whose members change each year. The rules themselves were still written in 2026.

**Tests.** Two books are compared by a paired block bootstrap with 5,000 draws, in blocks of 63 days or 6 months, which gives a 95% percentile interval. The studentised bootstrap of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) gives a two-sided p-value for the same difference in the same blocks. Figure 1 moves, because its argument is about what changes as families join.

**Table 1.** The ten currency families and the gold value rule. *Recorded ratio* is the Sharpe ratio in the rule's own record, and *in market* is the share of days with a position, from the first one. Each verdict is that of the rule alone.

| Rank | Rule | First position | Recorded ratio | In market | Verdict alone |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | `gold-dollar-trend-long-dollar` | 2005-05 | 0.58 | 100% | candidate |
| 2 | `euro-futures-speculator-extremes-weekly` | 2002-03 | 0.31 | 37% | rejected |
| 3 | `fx-illiquid-minus-liquid` | 2003-12 | 0.12 | 100% | rejected |
| 4 | `fx-majors-tsmom` | 1997-11 | 0.03 | 100% | rejected |
| 5 | `jpy-follows-gold-weekly` | 2012-05 | −0.05 | 100% | rejected |
| 6 | `fx-havens-fed-holdings-growth` | 2003-03 | −0.08 | 63% | rejected |
| 7 | `fomc-week-dollar-short` | 2004-01 | −0.15 | 15% | rejected |
| 8 | `fx-majors-weekly-reversal` | 1996-11 | −0.24 | 100% | rejected |
| 9 | `eurusd-asset-manager-flow` | 2010-12 | −0.49 | 100% | rejected |
| 10 | `haven-fx-weekly-continuation` | 1996-11 | −0.73 | 100% | rejected |
| | `gold-real-value-zscore` | 2013-07 | 0.28 | 48% | rejected |

## Does the verdict survive the rule as written?

It does not. The question is whether a reader who applied the thesis's rule correctly would have reached the same verdict. Figure 1 and Table 2 give the evaluator's result for each number of families.

![Two dot charts over the number of currency families, from 1 to 10. The Sharpe ratio is 0.58, 0.65 and 0.54 with one to three families, 0.33 with four, and falls to −0.35 with ten. The p-value of the check is below 0.10 with one to three families, 0.32 with four, and rises to 0.99 with ten.](media/ladder.svg)

**Figure 1.** The verdict as families join. *Left:* the Sharpe ratio over bills, 1996 to 2026, after costs. *Right:* the one-sided p-value of the excess check, which passes at 0.10 or below. The vertical line marks the registered portfolio. The families join one at a time, in the order of Table 1.

**Table 2.** The book with the best $k$ currency families and the gold value rule. *Late* is the span from May 2005. *Fall* is the maximum drawdown, and *p* belongs to the excess check.

| $k$ | Verdict | Sharpe ratio | Late | Fall | DSR | p |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 0 | rejected | 0.24 | 0.24 | −26.5% | 0.879 | 0.904 |
| 1 | paper trade | 0.58 | 0.60 | −41.1% | 0.998 | 0.095 |
| 2 | paper trade | 0.65 | 0.65 | −32.9% | 1.000 | 0.066 |
| **3, the portfolio** | **paper trade** | **0.54** | **0.53** | **−8.5%** | **0.999** | **0.048** |
| 4, the thesis's rule | candidate | 0.33 | 0.34 | −24.0% | 0.965 | 0.317 |
| 5 | rejected | 0.30 | 0.27 | −24.0% | 0.949 | 0.361 |
| 6 | rejected | 0.29 | 0.20 | −24.0% | 0.942 | 0.374 |
| 7 | rejected | 0.29 | 0.21 | −24.0% | 0.942 | 0.376 |
| 8 | rejected | 0.09 | 0.02 | −19.0% | 0.688 | 0.669 |
| 9 | rejected | 0.05 | −0.07 | −19.0% | 0.604 | 0.728 |
| 10 | rejected | −0.35 | −0.39 | −14.9% | 0.024 | 0.988 |

The verdict changes at the exact place of the slip. A family with a recorded ratio of 0.03 lowers the ratio of the book from 0.54 to 0.33, and the check's p-value rises from 0.048 to 0.317. The change is not an effect of the random draws: over four other seeds the two p-values stay within 0.046–0.049 and 0.317–0.323. From May 2005, when every member has data, the p-values are 0.041 and 0.215, so the two books still fall on opposite sides of the level.

Not every fifth member would have changed the label. When each of the seven families left out joins the portfolio on its own, three keep the verdict "paper trade", two give "candidate" and two give "rejected" (Table 3). The three that keep it have recorded ratios below zero. The recorded ratio of a rule is thus a poor guide to what it does to the book, although the thesis used it as the only test for entry.

**Table 3.** The portfolio with one change. Each row is a run on the evaluator.

| Change | Verdict | Sharpe ratio | Late | Fall | p |
| --- | --- | ---: | ---: | ---: | ---: |
| None | paper trade | 0.54 | 0.53 | −8.5% | 0.048 |
| Without the gold and dollar rule | candidate | 0.31 | 0.22 | −7.3% | 0.258 |
| Without the speculator rule | paper trade | 0.36 | 0.44 | −10.3% | 0.084 |
| Without the illiquid-currency rule | paper trade | 0.65 | 0.65 | −32.9% | 0.066 |
| Without the gold value rule | paper trade | 0.53 | 0.52 | −8.5% | 0.057 |
| Equal weights | paper trade | 0.50 | 0.55 | −14.6% | 0.039 |
| With `fx-majors-tsmom` | candidate | 0.33 | 0.34 | −24.0% | 0.317 |
| With `jpy-follows-gold-weekly` | paper trade | 0.47 | 0.44 | −8.5% | 0.086 |
| With `fx-havens-fed-holdings-growth` | paper trade | 0.47 | 0.40 | −13.3% | 0.054 |
| With `fomc-week-dollar-short` | paper trade | 0.51 | 0.50 | −8.5% | 0.063 |
| With `fx-majors-weekly-reversal` | rejected | 0.02 | 0.18 | −21.8% | 0.774 |
| With `eurusd-asset-manager-flow` | candidate | 0.40 | 0.34 | −12.2% | 0.137 |
| With `haven-fx-weekly-continuation` | rejected | −0.29 | 0.01 | −43.9% | 0.974 |

## Why does the fourth family change the verdict?

The excess check compares a book with its own tickers, so a new member moves both sides. We separate them by testing each book against the other's benchmark. The portfolio still passes against the benchmark of the book with four families, with a p-value of 0.078. That book fails against the portfolio's benchmark, at 0.258. The change therefore comes from the book, and the harder benchmark only adds to it.

The size of the largest fall misleads, however. The portfolio's page sets a fall of 24.0% beside one of 8.5%, which suggests that the fourth family makes the portfolio almost three times as risky. The fall of 24.0% ran from August 1998 to May 1999. In those months the trend rule was the only member that held anything, because the others had no data, so it held all the capital. The portfolio itself was in bills. From May 2005 the largest falls are 9.3% and 8.5%, and the two books differ in return and not in risk. In that span the book with four families earned 3.2% a year against 4.5%.

The trend rule had a mean weight of 0.42 in that book, because its volatility is low. Inverse-volatility weights read only the risk of a member, so a calm member with no return takes capital from the members that have one. The illiquid-currency rule has the same effect in the portfolio itself. It held 54% of the capital, and the book without it has a higher ratio, 0.65, with a fall of 32.9%.

## How much of the ratio is hindsight?

**Every subset.** The ten families give 120 sets of three. By the estimate, only three of these sets beat the three that the portfolio holds, and the mean over all sets is −0.09. The choice by recorded ratio therefore found nearly the best set, as a choice made with the results known should. A set drawn with no knowledge would have lost to bills.

**No edge at all.** Figure 2 shows what the same choice earns from noise. In samples in which no rule has an edge, the thesis's rule takes 5.0 of the ten families on average, and the resulting mix has a mean ratio of 0.22. One sample in twenty exceeds 0.49. The mix that the thesis's rule gives on the real data has an estimated ratio of 0.34, and 24% of the samples match or beat it. By this test, the thesis's rule as written found nothing that its choice alone would not explain.

![Two histograms of the Sharpe ratio in 4,000 samples in which no rule has an edge. With families chosen by result, the mean is 0.22, and 3% of the samples reach the portfolio's 0.52. With the three families fixed in advance, the mean is 0.05, and 0.3% reach it.](media/noise.svg)

**Figure 2.** The Sharpe ratio that the choice earns from noise. Each of 4,000 bootstrap samples sets the mean return of every rule to that of bills. *Top:* each family with a positive mean in the sample is taken. *Bottom:* the portfolio's three families, fixed in advance. The line marks the portfolio's estimated ratio, 0.52.

The registered portfolio stands higher in the same samples, with a p-value of 0.034. If its families had been fixed in advance, the p-value would be 0.003, so the choice makes the evidence about ten times weaker. Even 0.034 is too generous. The portfolio is not what the thesis's rule gives on these data, and the slip that produced it happened to leave out a member that hurts. The samples also take the best member of each family as given, although that member was itself chosen by result.

**A choice without later returns.** An investor who applied the thesis's rule on the first trading day of each year, on past returns only, would have been rejected by the evaluator. The ratio is 0.16 on the full record and 0.21 from May 2005, with a DSR of 0.804, a p-value of 0.575 and a fall of 21.8%. This investor would have held the missing family in every year from 2000 to 2026. The illiquid-currency rule, which the portfolio holds at the largest weight, would have entered only in 2013. Choosing by past results still beat holding every family: by the estimate, from May 2005, the ratios are 0.29 and −0.03, with a p-value of 0.015. Past results therefore carried some information, mostly about which rules to avoid.

**No choice at all.** With all ten families the evaluator gives −0.35 on the full record and −0.39 from May 2005. The portfolio's page estimated +0.25 for that mix from May 2005, and concluded that about half of the ratio is left without the choice. We could not reproduce that figure. Our estimate is −0.03, and the evaluator, which charges each change of weight, gives less. None of the ratio is left without the choice.

**Counting the search.** The record counts one trial, and the DSR is 0.999. If the eleven rules and the portfolio count as 12 trials, the DSR is 0.33, and with every trial of their families, 25, it is 0.24. In the model of Novy-Marx (2015), the best three of ten count as 164 single trials, which gives 0.005. His critical t-statistic is about 3.6, and the portfolio's is 2.95. These counts are severe, because they treat a mix as if it were the best of single rules with the same spread of ratios. They agree in direction, and each is far below the level of 0.95.

## Does the portfolio beat its best member?

The thesis claimed a higher Sharpe ratio than each member alone. By its letter the claim holds on the full record, where the portfolio has 0.54 and the gold and dollar rule has 0.48. The difference of 0.06 has a 95% interval from −0.25 to 0.37 and a studentised p-value of 0.68, so the data do not separate the two. The gold and dollar rule was also in bills until May 2005. From that day it has the higher ratio, 0.56 against 0.53, with a difference of −0.04 (−0.35 to 0.28, p = 0.82). On monthly returns the two differences are 0.02 (p = 0.92) and −0.07 (p = 0.66).

![Growth of 1 on a log scale from 1996 to 2026. The gold and dollar rule alone ends at 10.88 after falls of up to 44%, the portfolio at 4.14, the book with the fourth family at 3.59, bills at 2.00, and the book with all ten families at 1.35.](media/wealth.svg)

**Figure 3.** Month-end growth of 1 on a log scale, November 1996 to December 2026, after costs and before UK tax. The gold and dollar rule holds bills until May 2005.

What the portfolio adds is a smaller fall (Figure 3). Its largest fall was 8.5%, whereas the gold and dollar rule fell 43.5%. Most of that gap is a difference in size, because the rule alone is about three times as volatile. We therefore hold the rule at 34% of the capital and bills for the rest, which gives the portfolio's volatility over the full record. Its largest fall is then 16.8%, and 15.4% on the same basis from May 2005. So about half of the fall that is left at equal risk disappears in the mix.

The inverse-volatility weights are not the reason for the ratio. The same members at equal weights have 0.50 on the full record and 0.55 from May 2005, and neither difference is significant (p = 0.71 and p = 0.80). The weights did lower the largest fall, from 14.6% to 8.5%. This agrees with DeMiguel et al. (2009), in whose tests no weighting was reliably better than equal weights.

## Why do the members combine well?

The four members earn at different times. From May 2005 the largest correlation between two of them is 0.26, between the two gold rules. The next is 0.14, between the gold and dollar rule and the speculator rule, and the other four are at most 0.06. Table 4 shows that three members gave between a quarter and two fifths of the excess return each.

**Table 4.** Each member's part in the portfolio, 1996 to 2026. *Ratio alone* is the member's Sharpe ratio on the portfolio's calendar, where its years in bills count.

| Member | Mean weight | Share of excess return | Ratio alone, full | Ratio alone, late | Fall alone |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gold and dollar rule | 20% | 38% | 0.48 | 0.56 | −43.5% |
| Speculator rule | 17% | 28% | 0.29 | 0.20 | −13.6% |
| Illiquid-currency rule | 54% | 24% | 0.12 | 0.16 | −7.2% |
| Gold value rule | 9% | 9% | 0.20 | 0.23 | −26.5% |

The portfolio earned 4.8% a year with a volatility of 4.7%, against 3.3% and 9.4% for its benchmark. Costs took 0.9% a year. Stock factors do not explain the return. On the five Fama–French factors and momentum, the alpha is 2.2% a year with a standard error of 0.8%, and the factors explain 0.8% of the variance. Low correlation with stocks says nothing, however, about whether the members were chosen by luck.

The result holds in each part of the record, but less so in the last one (Table 5). The speculator and illiquid-currency rules both lost to bills from 2021 to 2026. The two gold rules earned all of the excess in those years, when the price of gold rose strongly. The benchmark did best before 2008, while the portfolio was still acquiring its members.

**Table 5.** Sharpe ratio over bills by period.

| Book | 2002–2007 | 2008–2014 | 2015–2020 | 2021–2026 |
| --- | ---: | ---: | ---: | ---: |
| Portfolio | 0.58 | 0.62 | 0.73 | 0.44 |
| With the fourth family | 0.23 | 0.38 | 0.46 | 0.37 |
| Gold and dollar rule | 0.77 | 0.41 | 0.34 | 0.65 |
| Speculator rule | 0.80 | 0.31 | 0.24 | −0.31 |
| Illiquid-currency rule | −0.59 | 0.44 | 0.45 | −0.10 |
| Gold value rule | 0.00 | −0.09 | 0.30 | 0.73 |
| Benchmark | 1.03 | 0.06 | 0.08 | −0.15 |

## Discussion

The verdict does not mean what it seems to mean. It says that one portfolio, taken as given, earned a return that its tickers do not explain. The portfolio was not given. It was the output of a rule that read the results first, and of a slip in that rule. The evaluator cannot see either step, because its count starts with the first run of the finished portfolio.

The slip and the hindsight are two separate faults, and the second is the larger. Had the slip not happened, the verdict would have been "candidate", and no paper would have followed. Yet a faithful application would still have mixed rules that were kept because they had earned money. The bootstrap shows that this step earns a ratio of 0.22 from nothing. Novy-Marx (2015) derives such a bias for independent signals. Our result shows that it remains large for real rules that are correlated and hold bills for part of the time.

The case also shows how sharp a line the verdict draws. The books with three and four families differ by 0.21 in ratio, which is well within what chance can produce over 30 years, yet they fall on two sides of the line. A verdict near a level should be read with its neighbours. A useful habit would be to run the books on both sides of each cut-off in a thesis, and to report them with the result. The cost is one or two runs. The count of trials should also include the rules that the thesis read (#4253).

Another reading deserves weight. The three chosen rules may be real sources of return. The portfolio has a p-value of 0.034 even against noise that is chosen in the same way, its members rest on different data, and it did well in each period. Those facts are why it is worth watching. They do not amount to a test, because the same years chose the members.

**What could make it fail.** The gold and dollar rule gave the largest share of the return, and without it the verdict is "candidate". That rule holds gold most of the time, so a long fall in gold with a stable dollar would remove most of the excess. The speculator rule needs positions of speculators to lead prices, and it has lost to bills since 2021. The illiquid-currency rule is exposed to a crisis in which volatile currencies fall together. Capacity is not a concern at the size tested, USD 100,000. A live fall beyond 16.8%, which the best member alone took at the same risk, would refute the one gain that the mix has shown.

**Promotion.** The project promotes the portfolio that leads its ranking, and the ranking reads the verdict first and the ratio second (#1708). This portfolio does not lead it today. It should not be promoted if it comes to lead, because the ranking would read a label that the thesis's own rule does not give. We do not propose a change to the ranking. A count of the rules behind the members (#4253) would fix the label at its source.

**What paper trading must show.** [How Long Must a Paper Trade Run?](../paper-trading-length/README.md) finds that a test of a positive annual ratio $S$, at a one-sided 5% level with 80% power, needs about $6.18/S^2$ years. The portfolio's monthly ratio from May 2005 is 0.53, which gives 22 years. If the 0.22 that the choice earns from noise is taken off, the ratio is 0.30 and the length is 67 years. With no choice by result the ratio is negative, and no length is enough. A paper trade can therefore not prove this portfolio within a practical time.

A paper trade can still refute it, and it uses the only returns that did not choose the members. We recommend that it run beside two others from the same day: the book with the fourth family, and the gold and dollar rule at 34% of the capital. The portfolio should go live only if its count of trials is fixed and it still passes. That is not the case at any count that we tried above one.

## Limitations

- **The rules were written in 2026.** The yearly choice uses no later return to choose a family, but each family's rule and its best member were set with the whole record known. Every measure of hindsight here is therefore a lower bound.
- **The families are the registry's.** Ten families of weekly currency rules are not a sample of all such rules. A registry with other families would give another ladder.
- **The estimate is not the evaluator.** The subsets and the bootstrap mix recorded returns, with no charge for changes of weight. From May 2005 the estimate is too high by 0.10 on average.
- **One block length.** The bootstrap draws blocks of 63 days, and another length would move the p-values.
- **Diagnostics and not trials.** Every book but the registered one was run after the result was known. The book with two families has the highest ratio in Table 2, and that is no reason to hold it.
- **Rates of 2026.** The short rates for the euro and sterling end in January 2026, so the carry of those pairs in the last year uses an old rate.
- **Early years.** No member held anything until March 2002, so the full record compares five years of bills with a benchmark that was invested.
- **Tax.** All returns are before UK tax, because the tax rules here do not cover short positions.

## Conclusion

The verdict "paper trade" does not survive the portfolio's own rule. With the fourth family that the thesis asked for, the verdict is "candidate". With more families it is "rejected", and with a choice made on past returns only it is "rejected" too. A choice by result earns a ratio of 0.22 where no rule has an edge, and the thesis's rule as written does no better than chance would allow. The portfolio matches its best member's ratio and does not beat it, with a much smaller fall. It should stay on paper, and its label should not promote it. The wider lesson is that a count of trials must start where the search starts, which is with the first result that the author read.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Harvey, C. R., & Liu, Y. (2015). *Backtesting*. Journal of Portfolio Management, 42(1), 13–28. [doi.org/10.3905/jpm.2015.42.1.013](https://doi.org/10.3905/jpm.2015.42.1.013).
- Huang, D., Li, J., Wang, L., & Zhou, G. (2020). *Time series momentum: Is it there?* Journal of Financial Economics, 135(3), 774–794. [doi.org/10.1016/j.jfineco.2019.08.004](https://doi.org/10.1016/j.jfineco.2019.08.004).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Maillard, S., Roncalli, T., & Teïletche, J. (2010). *The properties of equally weighted risk contribution portfolios*. The Journal of Portfolio Management, 36(4), 60–70. [Working paper](http://www.thierry-roncalli.com/download/erc.pdf).
- Mancini, L., Ranaldo, A., & Wrampelmeyer, J. (2013). *Liquidity in the foreign exchange market: Measurement, commonality, and risk premiums*. The Journal of Finance, 68(5), 1805–1841. [doi.org/10.1111/jofi.12053](https://doi.org/10.1111/jofi.12053).
- Menkhoff, L., Sarno, L., Schmeling, M., & Schrimpf, A. (2012). *Currency momentum strategies*. Journal of Financial Economics, 106(3), 660–684. [doi.org/10.1016/j.jfineco.2012.06.009](https://doi.org/10.1016/j.jfineco.2012.06.009).
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). *Time series momentum*. Journal of Financial Economics, 104(2), 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003).
- Novy-Marx, R. (2015). *Backtesting strategies based on multiple signals*. NBER Working Paper 21329. [nber.org/papers/w21329](https://www.nber.org/papers/w21329).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- White, H. (2000). *A reality check for data snooping*. Econometrica, 68(5), 1097–1126. [doi.org/10.1111/1468-0262.00152](https://doi.org/10.1111/1468-0262.00152).

## Appendices

### Reproduce

The backtest had one run. The study replays it at the time of the record from the local store that `scripts/backtest_portfolios.py` fills, and it stops if a day differs from the record:

```bash
uv run python scripts/fx_positive_rules_study.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_fx_positive_rules_study.py tests/test_papers.py tests/test_unit_papers.py tests/test_paper_figures.py -q
```

The study writes `papers/fx-weekly-positive-rules-gold-value-invvol/results.jsonl`, with seed 0 for each bootstrap unless a row names another. The books are in `scripts/fx_positive_rules_lab.py`, and the measures in `scripts/fx_positive_rules_measures.py`. The rows with `kind` set to `family`, `book`, `member` and `span` hold Tables 1 to 5. The `cross` rows hold each book against the other's benchmark, the `null` rows the bootstrap with no edge, and the `yearly run` rows the yearly choice on the evaluator. The `trials` rows hold the deflated ratios. The three-family portfolio's slip came from an out-of-date summary on a rule's page, and #4252 tracks such summaries. Claude (Anthropic) wrote the portfolio's thesis, ran its backtest, and wrote this paper and its study. Gemini (Google) audited the paper and finished landing it after #4253.

## Addenda

### 2026-12-25

**The verdict is now *candidate* under protocol version 16 (#4253).** The evaluator now adds a `member selection` check for any portfolio whose members were chosen by their own records (`chosen_by_results: 2026-12-25`). Because 0 periods end after 2026-12-25, the check fails and caps the verdict at `candidate` until post-choice returns pass the paper-trade checks on their own. The portfolio's days, returns, DSR, and excess check do not change, and neither do the findings above.

### 2026-12-27

**The currency pairs now pay a spread in every month from 2010-09 (#1358).** Yahoo's daily bars of a currency pair give no spread estimate after 2010-08-03, and the project's quoted spreads held only from 2024. So the runs behind this paper charged no spread on the daily fills of its pairs from 2010-09 to 2023-12. The quoted spreads, 1 to 3 basis points, now hold from 2010-09-01. In the portfolio's rerun as of the same time, the net Sharpe ratio is 0.544, not 0.551, the deflated Sharpe ratio is 0.99859, not 0.99875, and the verdict does not change. The other figures in this paper keep the runs that they came from.
