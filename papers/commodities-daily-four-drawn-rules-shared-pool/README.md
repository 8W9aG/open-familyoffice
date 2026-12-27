# Idle Capital and One Engine: A Shared Pool of Four Strategies That Is One Football Rule

A portfolio of trading strategies can fail because its weights must sum to one. A strategy that is seldom in the market then holds a full share of the money while it waits. We study a pool that removes this rule. Four strategies share one pool of capital, each asks only for the capital that it uses, and none can ask for more than a quarter. They trade commodity futures, high-yield bonds, metal funds and football bets. From October 2000 to December 2026, net of costs, the pool earned 9.5% a year with a Sharpe ratio over bills of 0.83 and a largest fall of 17.8%. The same four strategies under minimum-variance weights had a ratio of 0.24 and were rejected. The change fixed the weights, but it did not make a diversified portfolio. Football bets give 94% of the return over bills and 84% of the risk, and each of the other three strategies is rejected on its own. The pool does not beat the football rule alone: from July 2005 the difference in Sharpe ratio is −0.02, with a 95% interval of −0.19 to 0.14. When each football bet is cut to the market's maximum price in the same data, the pool's ratio falls to 0.49. Keeping only the bets at or under the maximum drops the verdict to rejected, and at the average price the ratio is 0.10. The verdict "paper trade" is thus a verdict on one strategy, and on prices that may not have been on offer.

**Status:** Preprint. Work left: #1554 (a family trial count for portfolios, which would deflate the second weighting tried).

## Introduction

Most rules for the weights of a portfolio assume that each part of it is always invested. The weights then sum to one, and a larger weight for one part means a smaller weight for another. This suits stocks and bonds. It suits trading strategies less well, because many of them hold a position on only a few days. A rule that bets on football matches may risk 1% of its bankroll on a match day and nothing on the days between. If it receives a third of the portfolio, then a third of the capital is idle on most days, and each bet is a third of its natural size.

A shared pool of capital is one answer. Each strategy asks for capital only when it has a use for it, and the rest earns the bill rate. The strategies no longer compete for a fixed sum, unless they all ask at once. The question for the field is what such a pool really adds. It can improve a portfolio in two ways, which look the same in its record. It can combine sources of return that move apart, which is diversification. Or it can give more room to the one source that works, which is a choice of size.

This paper separates the two for one recorded portfolio of this repository, `commodities-daily-four-drawn-rules-shared-pool`, whose page is [portfolios/commodities-daily-four-drawn-rules-shared-pool.html](https://open-familyoffice.com/portfolios/commodities-daily-four-drawn-rules-shared-pool.html). It revises `commodities-daily-four-drawn-rules-minvar`, which we call the *parent*. The four strategies are the same in both, and the repository's random draw suggested them. The parent was rejected, and the pool has the verdict "paper trade", which lets it run forward on live data with no money at risk. By the project's rule (#1846), each strategy or portfolio with that verdict gets a paper. The thesis, written before the one test, claimed that the pool would raise the parent's Sharpe ratio above 0.60. It did, and the claim holds.

Our contributions are:

- A split of the gain over the parent into the size of the football rule, the weights of the other three strategies, and the cost of moving money between them.
- A test of the pool against its best member, on six spans and at other sizes of the other three members.
- The pool's results when its football bets are settled at worse prices, each judged by the same harness.
- The effect of the cap, the trials that the result can stand, and the length and content of a useful paper trade.

The paper bears on question 13 of [the research questions](../../docs/research-questions.md): what the units with the verdict "paper trade" show.

## Related work

The parent's weights are minimum-variance weights, which need no forecast of returns. Clarke et al. (2006, [review](../../docs/literature/minimum-variance-us-equity.md)) build such portfolios from large US stocks. They find about three-quarters of the market's risk with no lower return. Their parts are all stocks, which share a common reward for risk. Strategies share no such reward. When one part earns much and another earns nothing, a rule that reads only risk can give the second as much as the first. The parent also shrinks its covariance matrix toward a constant correlation, after Ledoit and Wolf (2004, [review](../../docs/literature/honey-shrunk-covariance.md)). Those authors warn that this target is not appropriate for assets from different asset classes, which is what the four strategies are.

DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) find that equal weights usually match or beat optimised weights out of sample, because the error in the inputs costs more than the optimisation gains. The thesis cites them for its cap of a quarter, one over the number of members. The analogy is loose. Their equal weights are equal amounts of money that is always invested. The cap here limits the money of three members and never reaches the fourth, so the pool is far from equal weights in risk. We also run equal weights in their sense, and they do worse than the pool.

The football rule follows Kaunitz et al. (2017, [review](../../docs/literature/beating-the-bookies.md)). It bets when a bookmaker's price is above the consensus of many bookmakers by a margin. They report profits in a backtest, on paper and with real money, until the bookmakers limited their stakes. [The paper on this member](../football-odds-dispersion-named-books/README.md) found a doubt that comes before all others. Of its 856 bets, 553 are at a price above the market's maximum price for the same outcome in the same file. The two prices were then probably not taken at one moment. This paper carries that doubt through to the pool.

The deflated Sharpe ratio is that of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), and the block bootstrap is that of Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)). Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) shows how serial correlation changes the annual Sharpe ratio. Two earlier papers of this project study shared pools. [Eight Sources of Return at Equal Risk](../eight-sources-equal-risk/README.md) pools eight strategies at an equal share of the risk, and from 2016 its best member is close behind it. [Four Sources in One Pool](../futures-monthly-commodity-trend-relegation-pool/README.md) found that two of four members earned nothing between them. The pool here goes further in the same direction, because it sets no target for the share of the risk.

## Method

**Terms.** A period's *excess return* is the net return less the return of three-month US Treasury bills (FRED series `DTB3`) in that period. The *Sharpe ratio* is the mean excess return over its sample standard deviation, annualised by the square root of the periods in a year. The *largest fall*, or maximum drawdown, is the largest fall of the compounded wealth from its earlier peak. A *point* is 1% of the pool's capital at the time. *Closing line value* is how far a bet's price beats the fair price at kick-off. *Look-ahead bias* is the use of data that were not yet public at the time of a trade. *In-sample* data are data that a rule's author could see when the rule was chosen.

A *paper trade* runs a portfolio forward on live data with no money at risk. The evaluator gives one of three verdicts: rejected, candidate or paper trade. For "paper trade" of this pool, the harness must catch a planted *look-ahead oracle*, a rule that reads data before they were public. The *deflated Sharpe ratio* (DSR) must be at least 0.95. It lowers the Sharpe ratio for the number of trials, which guards against *data snooping*, the choice of the best of many tests. The StepM test must reject zero alpha at a family-wise error of 10%. The monthly Sharpe ratio must beat the benchmark's, with a one-sided test at 10%, and the largest fall must be at most 50%. The benchmark is cash.

**The members.** Each strategy trades by its own rules, and each has its own page:

- **Football bets** (`football-odds-dispersion-named-books`, daily): 1% of the bankroll at a named bookmaker's price that is above the consensus of bookmakers, in twelve European divisions. Bookmakers with slow or independent prices lose to it.
- **Commodity futures** (`commodity-futures-restrictive-policy`, quarterly): eight CME futures in equal shares while the federal funds rate is above its level of a year before. It should earn the premium that producers pay to hedge, which is high when demand is strong and inventories are low, as they are late in an expansion.
- **High-yield bonds** (`hyg-equity-stale-exit`, weekly): the fund HYG at all times, except in a week after stocks fell and the fund had not yet followed. It earns the credit premium, and holders who sell only after the fund has fallen lose to it.
- **Metal funds** (`metals-etf-weekly-shock-uptrend`, weekly): the gold, silver or base-metals fund with the largest fall of the week, when its price is in an uptrend. It should earn from sellers who need to trade at once.

The last three hold prices and not bets, and we call them the *price members*.

**The two rules of capital.** The parent gives the four members weights that sum to one on each date. They are the long-only minimum-variance weights on a shrunk covariance matrix of the last 252 dates. The pool has no such sum. In each of its own periods, member $i$ has an exposure $e_i$, the share of its bankroll that is in positions or bets. It asks for

$$
a_i = \min(e_i, c), \qquad c = 0.25,
$$

of the pool's capital. When the requests sum to at most 1, each one is granted, and the member runs at the multiple

$$
m_i = \frac{a_i}{e_i}
$$

of the size that it has alone. Capital that no member asks for earns the bill rate. A price member has an exposure near 1 when it holds a position, so its multiple is about a quarter. The football rule has a small exposure even on a busy day, so its multiple is 1. Four requests of at most a quarter can never sum to more than 1, so no request is ever cut. The record agrees: the harness scaled the pool down in none of its periods.

**Data, venue and costs.** The recorded backtest (`backtests/portfolios/commodities-daily-four-drawn-rules-shared-pool.json`) has 11,677 periods from 3 October 2000 to 18 December 2026. The futures and the funds use Yahoo Finance's daily prices, and the bets use the match files of football-data.co.uk. The *cost model* charges each price member the commission and the spread of its own market. A bet pays the bookmaker's margin through its price. Returns are before tax. Only the verdict's check against cash is after tax, under the *tax regime* of a UK investor, who pays no tax on bets (#3970). The members start at different times: futures in October 2000, football bets in July 2005, metal funds in September 2005 and high-yield bonds in April 2007.

**One set of runs.** The harness ran each member once, at the time of the record, and we hold those same runs under every rule with the harness's own code. The replay gives the pool's recorded return in each of its 11,677 periods to within the rounding of the record. The parent's weights on the same runs give the parent's record in each of the 11,676 periods that the two share. Every other pool and price in this paper is a diagnostic on known data. None is a new trial, and none can be chosen from it.

**The calendar and the spans.** Football is played at weekends, so the days in a year rise from 252 before July 2005 to about 345 after it. We compound the periods to 8,586 days and 315 months, and annualise each daily ratio by the days that its span holds in a year. The pool's daily ratio on that basis is 0.85. The record annualises by its own periods and gives 0.83. We use the *full run*, the span *from July 2005*, when football starts, and two halves of it: 2005 to 2015 and 2016 to 2026. The span *with all four* starts in April 2007. The span *from 2019/20* starts in August 2019, when the source of football-data's average and maximum prices changed.

**The tests.** Each comparison of two books on the same days uses a paired circular block bootstrap with 5,000 draws and seed 0, in blocks of 63 days or 6 months. It gives a 95% percentile interval for the difference of the Sharpe ratios. The studentised bootstrap of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) gives a two-sided p-value for the same difference, with 4,999 draws in the same blocks. The factor loadings come from the harness's regression of the excess return on the five Fama–French factors and momentum, with Newey–West errors.

**Figures.** Figure 1 moves, because its argument is about how the return built up over the years.

## What fixed the parent?

The pool passes each gate of the verdict that the parent failed. Its DSR is 1.000 over one trial, against the parent's 0.886 and the level of 0.95. StepM rejects zero alpha. The monthly Sharpe ratio beats cash with a one-sided p-value of 0.0002, and the largest fall of 17.8% is far under the cap. The only failed checks are the football rule's log and Brier scores against the closing prices. They do not decide a portfolio's verdict, and they fail in that member's own record too. Table 1 compares the rules by span. The pool's lead over the parent is 0.62 over the full run, with a 95% interval of 0.33 to 0.90, and the interval is above zero on every span from July 2005. The studentised test agrees on days, with a p-value below 0.001 over the full run and at most 0.03 on the other spans. On months it agrees except from 2019/20, where the interval excludes zero but the p-value is 0.09.

**Table 1.** Net results by span, on daily returns. "Quarters" holds the same members at a fixed quarter of the money each, rebalanced each day.

| Span | A year, pool | Largest fall, pool | Sharpe ratio, pool | Sharpe ratio, parent | Sharpe ratio, quarters | Sharpe ratio, football alone |
| --- | --- | --- | --- | --- | --- | --- |
| Full run | 9.5% | 17.8% | 0.85 | 0.23 | 0.48 | 0.87 |
| Before July 2005 | 1.9% | 2.0% | −0.17 | 0.14 | −0.22 | — |
| From July 2005 | 11.3% | 17.8% | 0.95 | 0.25 | 0.56 | 0.97 |
| With all four | 8.9% | 17.8% | 0.84 | 0.22 | 0.44 | 0.89 |
| 2005 to 2015 | 16.0% | 16.2% | 1.18 | 0.50 | 0.82 | 1.17 |
| 2016 to 2026 | 7.0% | 10.4% | 0.65 | −0.16 | 0.26 | 0.74 |
| From 2019/20 | 5.8% | 10.4% | 0.42 | −0.49 | 0.11 | 0.52 |

The gain has three sources, and none of them is new diversification, because the members are the same. Figure 2 and Table 2 split it. The largest is the size of the football rule. The parent held it at a mean weight of 0.34, and the pool runs it at its full size, which adds 0.35 of Sharpe ratio. The second is the weights of the price members, which add 0.17. While they held a position, high-yield bonds had a mean weight of 0.33 in the parent and metal funds 0.36, against a quarter in the pool. Size is only part of it. Bonds lost 7.5 points in the parent and earned 8.7 in the pool, so the parent also held more of them at the wrong times. Commodity futures went the other way, from 0.16 to a quarter, and their change moves the ratio by less than 0.01. The third is the cost of moving money. The parent rebalances on each date, and those moves cost 16.1% of its capital in sum over 26 years. The pool's cost 0.2%. This adds 0.11. Fixed quarters are a useful middle case. They have no estimation error at all, yet their ratio is only 0.48, because they too hold football at a quarter of its size.

![Figure 2: the parent's Sharpe ratio, the three parts of the gain and the pool's ratio](media/steps.svg)

**Figure 2.** The daily Sharpe ratio over the full run, from the parent's to the pool's. The two parts from the weights are each the mean of the two orders in which the weights can change.

**Table 2.** The gain in the daily Sharpe ratio over the parent, and its three parts.

| Span | Gain, net | Football's size | Price members' weights | Cost of moving money |
| --- | --- | --- | --- | --- |
| Full run | 0.62 | 0.35 | 0.17 | 0.11 |
| From July 2005 | 0.70 | 0.38 | 0.19 | 0.13 |
| 2005 to 2015 | 0.68 | 0.40 | 0.18 | 0.11 |
| 2016 to 2026 | 0.82 | 0.39 | 0.25 | 0.18 |
| From 2019/20 | 0.92 | 0.41 | 0.39 | 0.12 |

The first two parts point the same way: the pool holds more of the member that earned, and less of the bonds and the metal funds that did not. Minimum variance could not do this, because it reads no returns. The members' volatilities are close, from 7.7% to 10.3% a year, so to such a rule a strategy with a ratio of 0.97 looks much like one with a ratio of −0.11. The pool does not read returns either. It favours football for another reason, which is that football uses little capital. That this member is also the best one is a fact about these four strategies and not a property of the rule.

## Is the pool more than its football rule?

The football rule supplies almost all of the return. Figure 1 sums each member's excess return in the pool month by month. By December 2026, football had given 191 of 202 points, or 95%. High-yield bonds had given 9, commodity futures 7, and metal funds had lost 5. The portfolio's write-up states a share of 82% for football. That number counts each member's bill return as its own contribution, whereas ours counts only the return over bills. Football also carries 84% of the pool's risk over the full run. The pool earned nothing over bills before football started: its ratio from 2000 to July 2005 was −0.17.

![Figure 1: each member's return over bills in the pool, summed by month, 2000 to 2026](media/parts.svg)

**Figure 1.** Each member's return over bills in the pool, summed month by month, in points. The figure builds up from the first years to the end of the record.

Table 3 shows why. The evaluator rejected each of the price members in its own backtest, and none has a mean excess return that differs from zero by even one standard error. Together, the three have a ratio of 0.15 from July 2005, against 0.97 for football. The members do move apart: the largest daily correlation between two of them is 0.07, and the largest monthly one in size is −0.18, between football and high-yield bonds. Low correlation is necessary for diversification but not sufficient. A member that earns nothing over bills adds risk to a pool, however independent it is.

**Table 3.** Each member alone, from its first day, and its share of the pool from April 2007, when all four trade. "In the market" is the share of the member's own periods with a position or a bet. The last column is the pool's daily ratio without the member, against 0.84 with all four.

| Member | Verdict alone | In the market | Volatility | Sharpe ratio alone | t | Multiple in the pool | Share of risk | Share of return | Pool without it |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Football bets | paper trade | 12% | 9.1% | 0.97 | 4.48 | 1.00 | 81% | 95% | 0.10 |
| High-yield bonds | rejected | 93% | 10.3% | 0.17 | 0.75 | 0.25 | 9% | 6% | 0.83 |
| Commodity futures | rejected | 36% | 7.7% | 0.15 | 0.78 | 0.25 | 4% | 2% | 0.85 |
| Metal funds | rejected | 7% | 7.9% | −0.11 | −0.52 | 0.25 | 6% | −3% | 0.90 |

The pool does not beat football alone. From July 2005 the difference in the daily ratio is −0.02, with a 95% interval of −0.19 to 0.14. On months it is +0.04, with an interval of −0.08 to 0.16. The sign depends on the calendar. On the six spans of Table 4, no interval leaves out zero, and no studentised p-value is below 0.33. The pool also has the deeper fall, 17.8% against 13.7%, because the price members lost during football's worst years. That fall ran from September 2012 to February 2016. Football gave 14.3 points of it, metal funds 2.8 and high-yield bonds 2.0.

**Table 4.** The pool's Sharpe ratio less that of football alone, with the 95% paired bootstrap interval and the two-sided p-value of the studentised test.

| Span | Daily | Daily $p$ | Monthly | Monthly $p$ |
| --- | --- | --- | --- | --- |
| Full run | −0.03 (−0.18 to 0.11) | 0.73 | 0.02 (−0.08 to 0.13) | 0.69 |
| From July 2005 | −0.02 (−0.19 to 0.14) | 0.81 | 0.04 (−0.08 to 0.16) | 0.56 |
| With all four | −0.05 (−0.24 to 0.14) | 0.64 | 0.03 (−0.10 to 0.17) | 0.71 |
| 2005 to 2015 | 0.01 (−0.21 to 0.22) | 0.91 | 0.08 (−0.05 to 0.23) | 0.33 |
| 2016 to 2026 | −0.08 (−0.33 to 0.19) | 0.63 | −0.02 (−0.20 to 0.23) | 0.89 |
| From 2019/20 | −0.10 (−0.41 to 0.32) | 0.63 | −0.04 (−0.27 to 0.41) | 0.77 |

Could another size of the price members have helped? Figure 3 multiplies their size in the pool by a number from 0 to 4. From July 2005 the best multiple on known data is 0.4. It gives a ratio of 0.98, against 0.97 with football alone and 0.95 for the pool as recorded. From 2016 the best multiple is 0.1, and from 2019/20 it is 0. Even with hindsight, the price members could have added 0.01. At four times their size, where they would each hold as much money as the pool itself, the ratio falls to 0.61.

![Figure 3: the pool's Sharpe ratio when its price members are held at other sizes](media/scale.svg)

**Figure 3.** The pool's daily Sharpe ratio when its three price members are held at a multiple of their size. At 0 the pool is football alone, and at 1 it is the pool as recorded. The curves leave out the cost of a change of size.

The two crises agree with this reading. From September 2008 to March 2009, the pool returned +15.7% and football alone +23.6%, and high-yield bonds cost the pool 6.4 points. From 17 February to 23 March 2020, the pool returned −3.8%, and football alone earned only the bill rate. High-yield bonds cost 6.1 points and metal funds added 2.2. Together, the price members did not protect the pool when stocks fell. High-yield bonds were the part of it that was exposed to stocks. The pool's loading on the stock market is only 0.07 ($t = 10.6$), because the price members are held at a quarter. All six factors explain 2.8% of the variance, and the alpha after them is 7.0% a year ($t = 3.9$).

## What does the cap do?

The cap acts on the price members alone. On its busiest date the football rule asked for 13% of the pool, so a cap of 25% never touched it on any of its 612 betting dates. For the price members the cap is the multiple itself. A cap of a quarter is thus a weight of a quarter for three members and no limit at all for the fourth. This is the reason that the pool looks balanced in its specification, which gives four equal caps, and is concentrated in its record.

**Table 5.** The pool with other caps on each member, on daily returns. "Scaled down" is the share of periods in which the pool had to cut a request.

| Cap | Sharpe ratio, full run | Sharpe ratio from 2016 | Largest fall | Scaled down |
| --- | --- | --- | --- | --- |
| 5% | 0.87 | 0.74 | 14.5% | 0% |
| 10% | 0.88 | 0.73 | 15.4% | 0% |
| 25%, as recorded | 0.85 | 0.65 | 17.8% | 0% |
| 50% | 0.67 | 0.30 | 20.8% | 3% |
| 100% | 0.28 | 0.05 | 33.7% | 21% |

Table 5 shows what the cap protects the pool from. With no effective cap, high-yield bonds hold almost all of the money, and football finds no free capital on the days on which it bets. The pool then scales requests down in 21% of its periods, and its ratio falls to 0.28, close to the parent's. The cap thus does useful work, but its work is to keep the weak members small. A smaller cap would have been slightly better on every measure in the table, which is one more sign that the pool gains little from them.

## What is left at worse prices?

A pool that rests on one rule carries the doubts of that rule. The football member's own paper could not say whether its prices were on offer when the consensus was formed. We therefore settle the same bets at three other prices, run the pool on each, and let the harness judge it. The first cuts each price to the market's maximum, where that is lower. The second keeps only the 303 bets at or under the maximum. The third pays the average price of the market. Table 6 and Figure 4 give the results.

**Table 6.** The pool with its football bets settled at four prices. Ratios are daily. The profit is per unit staked, with the bets taken as independent.

| Price of the bets | Bets | Profit a unit | t | DSR | Verdict | Ratio, full run | Ratio from 2016 | Ratio, from 2019/20 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| As recorded | 856 | +22.0% | 4.32 | 1.000 | paper trade | 0.85 | 0.65 | 0.42 |
| Cut to the maximum | 856 | +10.5% | 2.42 | 0.993 | paper trade | 0.49 | 0.45 | 0.11 |
| Only at or under the maximum | 303 | +11.6% | 1.70 | 0.948 | rejected | 0.32 | 0.51 | 0.02 |
| At the average price | 856 | +0.9% | 0.22 | 0.684 | rejected | 0.10 | 0.17 | −0.05 |

![Figure 4: the Sharpe ratio of the pool and of football alone with the bets at four prices](media/prices.svg)

**Figure 4.** The daily Sharpe ratio over the full run of the pool and of football alone, with the football bets settled at four prices. The label gives the pool's verdict from the harness.

The pool keeps its verdict only when prices are cut to the maximum, and with much less room. At the maximum its ratio falls to 0.49, so more than two-fifths of it is gone. With only the bets at or under the maximum, the harness rejects the pool. Its DSR falls to 0.948 against the level of 0.95 on one trial. Its after-tax check against cash also fails, with a monthly Sharpe gap of 0.066 and a one-sided p-value of 0.12 against 10%. At the average price nothing is left, as the football paper found for the bets themselves. The recent years are weaker still. From 2019/20 the ratio is 0.11 at the maximum, and 0.02 on the bets at or under it. The price members do nothing to soften this. At each of the four prices, the pool is within 0.06 of football alone over the full run.

## How many trials can the result stand?

The recorded DSR counts one trial, and the true count is higher. The pool is the second weighting tried on these four members, and its thesis was written with the parent's result known. The harness cannot count this yet, because a portfolio cannot name its family (#1554). To see the effect, we compute the DSR at higher counts, with the variance of the six recorded ratios: the four members', the parent's and the pool's. It is 0.9994 at two trials, 0.995 at three, 0.966 at five and 0.834 at ten. The four members alone have 18 recorded trials in their own families, and at a count of 20 the DSR is 0.58.

The count of 20 is severe, for two reasons. The six ratios are far apart, so their variance is large, and the pool's own success is part of it. The trials are also not trials of this pool. The number still makes a point: the result is safe against the second weighting, and not against the whole search that produced its members.

## Discussion

The pool did what its thesis said, and for the reason that the thesis gave. It removed a rule that starved a strategy with little use for capital, and the Sharpe ratio rose from 0.24 to 0.83. For a portfolio of strategies that are seldom in the market, this is a real lesson. Weights that sum to one charge a strategy for capital that it does not use, and daily rebalancing adds a cost of its own. A shared pool avoids both. The argument does not need football, but more than half of the measured gain comes from it, and one set of four members cannot show how large the effect is elsewhere.

The second reading is less favourable. A cap on capital is not a cap on risk. Maillard et al. (2010, [review](../../docs/literature/equal-risk-contribution.md)) build portfolios in which each asset gives the same share of the risk. This pool caps capital only, and one member carries 84% of its risk. The pool gives the same quarter to each member, and so gives the member that stakes 1% at a time all the room that it can use. The betting rule loses its whole stake on a losing bet, so a small use of capital can carry a large risk. The outcome is a portfolio with four names and one engine. An investor who reads "four strategies, mean correlation near zero" would expect more protection than 84% of the risk in one member can give. A pool that sizes its members by risk, as the two eight-source portfolios do, avoids this. It would also have held less football here, and so would have earned less on these years.

The verdict itself deserves a comment. The evaluator tests a mixed pool against cash. One strong member is enough to beat cash, whatever the others do, so three rejected strategies can sit inside a pool with the verdict "paper trade". The verdict is right for the question that it asks. It does not ask whether the pool is better than its best member, and here it is not.

Other explanations deserve weight. The price members have short active histories: futures were held in 36% of their periods and metal funds in 7%. Their true returns could be higher than their records, and the intervals would allow a small gain from them. High-yield bonds have a negative monthly correlation with football, which is why the pool looks slightly better on months than on days. Neither fact is strong enough to change the reading.

**What could make it fail.** The pool fails if the football rule fails, and that can happen in at least three ways. The named prices may not have been on offer, which would leave a ratio between 0.10 and 0.49, depending on the price that was. The bookmakers may limit a winning account, as they did to Kaunitz et al. (2017), and the capacity of the pool is then the size of their limits. And the supply of bets has almost ended in these files. The rule had a bet on 33 dates in 2022, 10 in 2023, 6 in 2024 and 2 in 2025. Its last bet was on 7 November 2025, although the matches run to 31 May 2026. The files hold fewer named bookmakers in recent seasons. From 2023 to 2026, football gave the pool −6.2 points in sum. For the price members, the risk is a fall in credit such as 2008 or 2020. A rise in the cap or a fifth member that is always invested would bring back the crowding of Table 5. Crowding by other investors is less of a concern for the price members, since they have no clear edge to lose.

**What paper trading must show.** [How Long Must a Paper Trade Run?](../paper-trading-length/README.md) finds that a test of a positive annual Sharpe ratio $S$, at a one-sided 5% level with 80% power, needs about $6.18/S^2$ years. At the pool's monthly ratio from July 2005, 0.90, that is 7.6 years. With Lo's correction for serial correlation the ratio is 0.75 and the length 11.0 years. At the monthly ratio from 2016, 0.59, it is 18 years, and at half the ratio from July 2005 it is 30 years. These lengths assume that bets come as often as they did in the record, and they no longer do. The football paper counts in bets instead. At 17.7 bets a season, it finds 16 years at the recorded profit and 57 at the profit of the bets at or under the maximum. A paper trade of the pool's profit is thus slow. It is also mostly a paper trade of the football rule, which is already paper traded on its own.

The useful test is the narrow one. That paper trade must show that each named price was on offer at the time of the consensus. It must also find bets, which needs prices from more bookmakers than the files now name. If the prices hold, the pool has an engine. If they do not, the results at or under the maximum are the ones to plan with. Beyond that, the pool must show that its price members earn enough to be worth their risk. At their joint monthly ratio of 0.18, that would need about 200 years, so no paper trade can show it. We would not take this pool live on its present evidence. The football rule alone gives the same reward for risk with one source of doubt fewer. Two results would refute the pool as an idea: a joint ratio of the price members at or below zero over the next years, or a ratio of the football rule at offered prices near that at the average price.

## Limitations

- **One set of members.** The split of the gain rests on four strategies, one of which is much better than the rest. The bootstrap resamples days, not members, so it does not show how a shared pool would do with other strategies.
- **The choice of members.** The four were not picked for their records. The repository's draw tool suggested them for the parent, and the thesis took all four, with their summaries read. The football rule had nevertheless passed its own test on the same years. The football rule's own parameter was chosen by its source on data from 2005 to 2015, so half of the span from July 2005 is in-sample for it.
- **The prices.** The files give no time for any price. The three other prices of Table 6 bound the doubt but do not settle it. The maximum is itself a price that a bettor may not have been able to take.
- **The futures' prices.** Yahoo's continuous front months carry jumps at each roll (#464), which affect the commodity member.
- **Before tax.** The returns in this paper are before UK tax on the price members. The verdict's check is after it (#3970). The tax lowers the pool's monthly Sharpe ratio over bills from 0.23 to 0.22, which is 0.80 to 0.75 a year. The cost is small because most of the return comes from bets, which are exempt. The record is of 24 December 2026, after two corrections to the harness's tax on futures (#4000, #4033).
- **The order of the split.** The mean of two orders is a convention. Over the full run, football's part is 0.39 when it changes first and 0.30 when it changes last.
- **The block length.** The interval and the studentised test both use one block length for each frequency. We did not calibrate it with the algorithm of Ledoit and Wolf (2008), and another length would move the p-values.
- **Free movement of money.** The harness moves capital between a broker and a bookmaker at once and without cost. A real pool would need a balance at each of them, so more of its capital would be idle than the record shows.

## Conclusion

A shared pool of capital fixed a rejected portfolio of four strategies. Its Sharpe ratio over bills rose from 0.24 to 0.83, because a football rule that uses little capital ran at its full size, two of the weaker strategies became smaller, and the daily moves of money stopped. The result is not a diversified portfolio. The football rule gives 94% of the return over bills, the other three strategies are each rejected alone, and the pool's ratio is no better than that of football by itself. When the football bets are cut to the market's maximum price, the ratio is 0.49. Keeping only the bets at or under the maximum leads the harness to reject the pool, and at the average price the ratio is 0.10. The way of sharing capital is worth keeping. The evidence for this pool is the evidence for one football rule, and only a record of the prices on offer can add to it. That rule has placed almost no bets since 2024, so the pool's engine is close to idle too.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Clarke, R., de Silva, H., & Thorley, S. (2006). *Minimum-variance portfolios in the U.S. equity market*. The Journal of Portfolio Management, 33(1), 10–24. [doi.org/10.3905/jpm.2006.661366](https://doi.org/10.3905/jpm.2006.661366).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Kaunitz, L., Zhong, S., & Kreiner, J. (2017). *Beating the bookies with their own numbers - and how the online sports betting market is rigged*. arXiv preprint. [arXiv:1710.02824](https://arxiv.org/abs/1710.02824).
- Ledoit, O., & Wolf, M. (2004). *Honey, I shrunk the sample covariance matrix*. Journal of Portfolio Management, 30(4), 110–119. [doi.org/10.3905/jpm.2004.110](https://doi.org/10.3905/jpm.2004.110).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Maillard, S., Roncalli, T., & Teïletche, J. (2010). *The properties of equally weighted risk contribution portfolios*. The Journal of Portfolio Management, 36(4), 60–70. [Working paper](http://www.thierry-roncalli.com/download/erc.pdf).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).

## Appendices

### Reproduce

The backtest had one run. The study replays its members at the time of the record, from a local store that holds each member's series and the match tables, and stops if the replay does not give the record:

```bash
uv run python scripts/backtest_portfolios.py --betting commodities-daily-four-drawn-rules-shared-pool --as-of record
uv run python scripts/idle_capital_study.py --store <the store>
uv run python scripts/paper_figures.py
uv run pytest tests/test_papers.py tests/test_unit_papers.py tests/test_paper_figures.py -q
```

The study writes `papers/commodities-daily-four-drawn-rules-shared-pool/results.jsonl` in about a minute, with seed 0 for each bootstrap. The other rules of capital and the repriced bets are in `scripts/idle_capital_pool.py`. The rows with `kind` set to `split`, `swap`, `scale`, `cap` and `price` hold the diagnostics, and the `year` rows each member's part by calendar year. Claude (Anthropic) wrote the portfolio's thesis, ran its backtest, and wrote this paper and its study.

## Addenda

### 2026-12-27

**DBB now pays its quoted spread from 2024 (#4485).** The backtest charged DBB, which the metals rule holds, a spread estimated from its daily ranges, which is mostly volatility. From 2024-01-01 it now pays 5 basis points, Invesco's 30-day median on 2026-12-24. Before 2024 the estimate stays. In the pool's rerun as of the same time, the net Sharpe ratio is 0.836, not 0.834, and the verdict is still "paper trade". The run behind this paper is older than the harness's price impact (#3492), so the rerun also holds that and other later changes. The other figures in this paper keep the runs that they came from.
