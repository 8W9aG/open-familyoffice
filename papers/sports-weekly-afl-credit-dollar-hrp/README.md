# Two AFL Betting Rules, Credit and the Dollar Under HRP: A Pass That Belongs to One Sleeve

A portfolio of unrelated strategies can pass a statistical test although only one of them earns anything. We study such a case. The portfolio holds two rules that bet on Australian Football League (AFL) matches, a rule for the US dollar and a rule for high-yield bonds. Hierarchical risk parity (HRP) sets the weights each week from 600 past returns. The project's evaluator gave the portfolio its highest verdict, *paper trade*. The portfolio's own thesis still failed: it claimed a higher Sharpe ratio than its best member. On monthly returns from 1990 to 2026, the portfolio has a Sharpe ratio over bills of 0.58, and the credit rule alone has 0.68. The credit rule gives 84% of the portfolio's excess return, and without it the ratio falls to 0.17. The verdict passes because a mixed portfolio is judged against cash, whereas the credit rule alone is judged against its own fund and does not pass. We also replay the weekly weights from the recorded returns and find a fault in the weighting. When a sleeve waits in bills, its variance falls, so HRP first gives it almost all of the bankroll and then none. In 2023 this left two betting rules that had failed alone with 51% of the bankroll for 48 weeks. A sleeve that starts gets too much for the same reason: one betting rule held about 30% in its first two weeks. The bets won both times, and those 50 weeks give 60% of the portfolio's excess return since March 2013. A paper trade cannot settle the case. It would need about 18 years at the ratio of the backtest and about 70 years after tax, and the terms of the AFL odds file allow no live bet to rest on it.

**Status:** Preprint. Work left: #1554 (the portfolio's family in its DSR), #4014 (how a windowed weighting treats an idle sleeve).

## Introduction

Diversification needs sources of return that do not move together, and that each earn something (Markowitz, 1952). The first condition is easy to meet. A football match in Melbourne does not depend on bank lending in the United States. The second is hard to check, because most strategies have too short a record to show a small premium. A portfolio can therefore look well diversified while one member earns the return and the others add only noise.

Rules that weight by risk alone cannot see this. HRP (López de Prado, 2016) reads the variances and correlations of the holdings, and not their mean returns. It avoids the large errors of estimated means, but it gives capital to a sleeve whether or not the sleeve earns. It also assumes that a holding's recent variance describes its risk. That assumption is natural for an asset that is always held. It is not natural for a strategy that spends years in cash, and the paper that proposed HRP does not discuss that case.

This paper studies one portfolio where both problems appear, `sports-weekly-afl-credit-dollar-hrp` ([portfolio page](https://open-familyoffice.com/portfolios/sports-weekly-afl-credit-dollar-hrp.html)). The project writes a paper on each unit with the verdict *paper trade*. The paper bears on the project's thirteenth research question, what the units with that verdict found, and on the first, how to evaluate strategies and portfolios ([`docs/research-questions.md`](../../docs/research-questions.md), RQ13 and RQ1). Its contributions are these:

- A replay of the portfolio's weekly weights from its recorded returns, with the evaluator's own weighting code. It matches the recorded mean weights to 0.00002.
- A measure of how much of the verdict is the credit sleeve's: the portfolio against that sleeve on six spans, and HRP with each sleeve left out.
- A description of how HRP treats a sleeve that stops, starts or comes back, with the weeks in which it happened and what they earned.
- The deflated Sharpe ratio over wider counts of trials, which the recorded verdict does not use.
- A statement of what a paper trade of this portfolio could show, and what it could not.

## Related work

López de Prado (2016) builds HRP in three stages ([review](../../docs/literature/hierarchical-risk-parity.md)). It clusters the holdings by correlation, orders the covariance matrix by cluster, and splits the capital down the tree in inverse proportion to each half's variance. His evidence is a simulation of ten series with random shocks, scored on out-of-sample variance. Every series in it is always at risk. This paper applies the method to sleeves that are often in cash, which is outside that design. The fault that we describe is therefore not a claim about his simulation. It is a limit on where the method carries over.

DeMiguel et al. (2009) find that estimated weights often fail to beat equal weights out of sample ([review](../../docs/literature/optimal-versus-naive-diversification.md)). Kritzman et al. (2010) reply that the failure comes from means estimated on short samples, and that minimum-variance weights, which need no means, beat equal weights ([review](../../docs/literature/fallacy-of-1-over-n.md)). Both papers weight assets, not strategies that switch off. Our result adds a different source of error to their debate: a variance that is estimated correctly on the window, but that describes a period in which the sleeve held nothing. Maillard et al. (2009) show that weights with equal risk contributions reduce to inverse volatility for two assets ([review](../../docs/literature/equal-risk-contribution.md)), so an idle sleeve would mislead that rule too.

Stale prices are a second way to look safe. In the study of Kritzman et al., minimum-variance weights load on hedge fund indices, whose returns are smoothed. A high-yield fund also uses stale bond prices, and these can lower its measured variance. So a part of the credit sleeve's 79% weight may come from its prices and not from its risk. We do not measure that part.

Each member rests on its own source. Lown and Morgan (2006) report that the lending standards of US banks explain business loans and output better than loan rates do. The project read only their abstract, and #1628 holds the review. The step from loans to bond returns is the project's own. Adrian et al. (2015) show that growth in short-term dollar funding of banks forecasts a rise of the dollar, in and out of sample, and #2245 holds the review. They also report a structural shift in their forecasting variables in the crisis of 2007 to 2009, which falls inside the dollar rule's sample. Their forecast uses the size of the deviation from a linear trend. The project's rule trades only on large deviations from a trailing mean, which they do not test. The two AFL rules have no source of their own. Angelini and De Angelis (2019) find that eleven European football leagues are efficient at mean odds, but that three of them show a bias large enough to profit from at the best odds of 41 bookmakers ([review](../../docs/literature/football-betting-efficiency.md)). Our AFL sleeves take one bookmaker's price, which is nearer to the first case. Wunderlich and Memmert (2020) show that a bettor can profit with a forecast that is less accurate than the bookmaker's ([review](../../docs/literature/betting-returns-accuracy.md)). So a poor forecast score alone does not refute a betting rule.

Two earlier papers of the project asked whether a portfolio beats its best sleeve. [Four Futures Sleeves Under Hierarchical Risk Parity](../futures-monthly-earning-families-hrp/README.md) found that HRP held the best sleeve at three quarters of the capital and did not beat it. [Three Favourite–Longshot Sleeves With Equal Weights](../football-flb-margin-free-equal/README.md) found the same for a betting portfolio with equal weights. The credit rule has its own paper, [Do Bank Lending Standards Time High-Yield Bonds Over Five Credit Cycles?](../vwehx-lending-standards/README.md), and we do not repeat its tests.

## Method

**Terms.** A *sleeve* is one strategy's share of the portfolio's bankroll. A sleeve is *idle* when its strategy holds only Treasury bills. The *excess return* is the return less the bill rate over the same time. The *Sharpe ratio* is the mean excess return over its standard deviation, annualised. The *maximum drawdown* is the largest fall of wealth from its running peak. A *trial* is one rule tested among related rules. A *paper trade* runs a unit forward on new data with no money at risk.

**The sleeves.** The portfolio holds four strategies, each with the parameters of its registered specification.

- The *credit* sleeve, `vwehx-lending-standards`, acts each quarter. It holds the Vanguard High-Yield Corporate Fund (VWEHX) when the Federal Reserve's loan officer survey shows less net tightening than the survey before, and bills otherwise.
- The *dollar* sleeve, `fx-dollar-funding-band`, acts each quarter. It is short the euro, the pound, the Australian dollar and the New Zealand dollar after US financial commercial paper is 5% above its three-year mean. It is long all four after the paper is 5% below, and closes when the paper crosses its mean.
- The *AFL luck* sleeve, `afl-conversion-luck`, sets its records each month. It bets on the team with the worse luck in front of goal over its last five matches.
- The *AFL rating* sleeve, `afl-weekly-rating-value`, rates the teams each week. It bets on a side when a mean of its rating's probability and the opening price's makes the side worth at least 2% more than its odds.

Each AFL bet stakes 1% of its sleeve at the opening price. The credit rule should earn because holders sell high-yield bonds late in a squeeze. The dollar rule should earn because banks with scarce funding pay others to hold currency risk. The AFL rules should earn if opening prices leave out ratings and luck. If all four mechanisms held, their premiums would be independent.

**The weighting.** At the first time of each ISO week, HRP is fitted on each sleeve's last 600 excess returns. A sleeve with no excess return in the window gets a weight of 0. Until 600 returns are known, the weights are equal. HRP clusters the sleeves on the distance

$$
d_{ij} = \sqrt{\tfrac{1}{2}\left(1 - \rho_{ij}\right)},
$$

where $\rho_{ij}$ is the correlation of sleeves $i$ and $j$. It then splits the capital by the inverse variance of each half of the tree. When the correlations are near 0, the weight of sleeve $i$ is close to

$$
w_i = \frac{1/\sigma_i^2}{\sum_j 1/\sigma_j^2},
$$

where $\sigma_i^2$ is the variance of its excess returns in the window.

**The data and costs.** The record runs from 2 October 1990 to 22 December 2026. Its calendar has 15,847 rows, because the fund, the currencies and the matches close at different times and each has its own rows. A year has about 252 rows to 2003, 512 from 2004 to 2012, and 565 from 2014. So 600 rows cover about 2.4 years, then 1.2 years, and now 1.1 years. The fund and currency prices are from Yahoo Finance, and the bill rate is FRED's three-month rate (`DTB3`). The AFL results are from AFL Tables, and the odds are from aussportsbetting.com, from 22 March 2013. The odds are Pinnacle's opening prices until 2 April 2018 and bet365's after it. These data are in the project's private store and are not published with this paper. Each sleeve pays its own trading costs, and the portfolio pays the cost of money that it moves in or out of the credit and dollar sleeves.

**The verdict.** The evaluator gives one of three verdicts: *rejected*, *candidate* or *paper trade*. A paper trade needs a deflated Sharpe ratio (DSR) of at least 0.95 over the unit's trials (Bailey & López de Prado, 2014) ([review](../../docs/literature/deflated-sharpe-ratio.md)). It needs the StepM test to reject a zero alpha at a 10% family-wise error (Romano & Wolf, 2005) ([review](../../docs/literature/stepwise-multiple-testing.md)). It also needs a monthly Sharpe ratio above the benchmark's after costs and UK tax, in a one-sided test at the 10% level. The drawdown must be at most 50%, and the evaluator must catch a planted rule that reads the future. The benchmark of a portfolio of mixed kinds of strategy is cash. With one trial, the DSR is the probabilistic Sharpe ratio (PSR) against zero.

**Two Sharpe ratios.** We report the ratio on the calendar's rows, because the evaluator does, with the correction of Lo (2002) for autocorrelation ([review](../../docs/literature/statistics-of-sharpe-ratios.md)). But the net asset value of a high-yield fund uses stale bond prices, which inflates a ratio from short periods. The correction covers only one lag, so our main measure is the ratio on monthly returns.

**The replay.** The record keeps each sleeve's return on every row, but only the mean of each weight. We rebuild the weights by running the evaluator's own HRP code on the recorded returns, week by week. A row's excess return counts as 0 when it is below $2 \times 10^{-5}$, because the record rounds to seven decimals. The replay gives the recorded mean weights to 0.00002, and its returns correlate with the record's at 0.9998. What is left is the cost of moving money, 0.09% a year, which the replay does not charge. So the weights in this paper are the portfolio's own to within rounding, and are not an estimate.

**Diagnostics.** Three replays change the weighting: HRP with one sleeve left out, inverse variance with no clustering, and a rule that we call *at work*. The at-work rule reads a sleeve's variance only on the dates when the sleeve held a position. For the credit sleeve, these are the fund's dates in the quarters that it held the fund. For the others, they are the dates with a return over bills. It uses the last 250 of them, and gives no weight to a sleeve with fewer than 100. It scales the variance to a year of work: 252 dates for the fund, 260 for the currencies, and the mean count of dates a year for each AFL sleeve. An idle sleeve then keeps its share, which waits in bills. We set 250 and 100 before the run and tried no others. A review of the first draft found errors in the dates and the scale, and this version removes them. The AFL counts come from the whole record, so the rule could not have been traded. All the diagnostics come after the portfolio's test. They describe the portfolio, and are not trials or proposals. Figure 2 is animated, because its argument is the order in which the weights changed.

## Does the portfolio pass, and against what?

The portfolio passes every check that sets the verdict. Table 1 gives the recorded run. The portfolio earned 5.1% a year against 2.7% for bills, with a largest fall of 9.3%. Its DSR over one trial is above 0.999. The monthly Sharpe ratio over cash, after costs and tax, passes with a one-sided p-value of 0.034.

**Table 1.** The recorded run and each sleeve alone on the portfolio's calendar, from 2 October 1990 to 22 December 2026, net of costs and before tax. A sleeve holds bills before its first date. The shares are of the replay's summed return over bills and of its variance.

| Run | A year | Volatility | Sharpe ratio, monthly | Sharpe ratio, rows | Max drawdown | Mean weight | Share of excess return | Share of risk |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| The portfolio | 5.1% | 3.1% | 0.58 | 0.71 | 9.3% | | | |
| Credit | 5.5% | 2.9% | 0.68 | 0.88 | 9.3% | 79.1% | 84% | 61% |
| Dollar | 3.4% | 6.0% | 0.14 | 0.15 | 17.5% | 13.8% | 7% | 17% |
| AFL luck | 2.8% | 7.7% | 0.05 | 0.05 | 27.0% | 4.5% | 10% | 18% |
| AFL rating | 1.7% | 9.6% | −0.07 | −0.05 | 40.7% | 2.7% | −1% | 5% |

The pass answers a weak question. The evaluator asks whether the portfolio beats cash, and before tax the credit sleeve alone answers that. In the same monthly test before tax, the credit sleeve has a p-value of 0.0002, and so does the portfolio. No other sleeve is below 0.19. The credit sleeve is nevertheless only a *candidate* in its own record. There, its benchmark is its own fund held throughout, and its lead over that fund after costs and tax is not significant (p = 0.39). Inside this portfolio, the same returns are measured against bills, so the test becomes easier to pass. We cannot show the credit sleeve's own test against cash after tax, because its record keeps only the test against the fund. The verdict therefore moved up without any new evidence about credit.

Tax takes about half of the lead. Before tax, the portfolio's monthly Sharpe ratio is 0.58 a year. After tax it is 0.30, although the dollar sleeve stays before tax because it held short positions, which the evaluator's tax rules do not cover. The UK does not tax a private bettor's winnings, so the tax falls on the credit sleeve. Its fund is not a reporting fund, and each gain on a sale counts as income. Two simplifications pull in opposite directions. The tax on bill interest is left out, both for the portfolio and for cash. The cost of moving money is not deducted from the gains, which makes the tax a little too high.

## Does the mix beat its best sleeve?

The mix does not beat the credit sleeve on the whole record, which is the test that the thesis set. Table 2 gives the monthly ratios by span. The portfolio has 0.58 and the credit sleeve 0.68. A part of that gap comes from the start of the record. Until 16 February 1993 the weights were equal, so three quarters of the bankroll sat in sleeves that held bills, while the credit sleeve returned 18.0% in 1991 and 12.6% in 1992. After the first fitted weights, the gap narrows to 0.57 against 0.59.

**Table 2.** The monthly Sharpe ratio over bills of the portfolio and of the credit sleeve alone, a year, by span.

| Span | Sleeves that could trade | The portfolio | Credit alone |
| --- | --- | --- | --- |
| October 1990 to December 2026 | 1 to 4 | 0.58 | 0.68 |
| From 16 February 1993, the first fitted weights | 1 to 4 | 0.57 | 0.59 |
| October 1990 to December 2003 | credit | 0.51 | 0.72 |
| January 2004 to 21 March 2013 | credit, dollar | 0.90 | 1.00 |
| From 22 March 2013 | all four | 0.34 | 0.29 |
| From 22 March 2013, without 2023 | all four | 0.28 | 0.30 |
| From 22 March 2013, without 2023 and 6 to 19 May 2013 | all four | 0.17 | 0.30 |

From 22 March 2013, when all four sleeves could trade, the order turns: 0.34 for the portfolio and 0.29 for credit. The turn depends on one year and two weeks. Without 2023, the ratios are 0.28 and 0.30. Without the first two weeks of the AFL luck sleeve as well, they are 0.17 and 0.30. The next two sections explain both dates. The test of Ledoit and Wolf (2008) for the difference of two Sharpe ratios supports no claim in either direction ([review](../../docs/literature/sharpe-ratio-difference-test.md)). With their studentised block bootstrap on monthly returns, blocks of 3 months and 4,999 draws, the p-value is 0.16 on the whole record and 0.80 from 2013. So the data do not show that the mix is worse than its best sleeve. They show that the claim of a better ratio has no support.

![Without the credit sleeve, the Sharpe ratio falls from 0.60 to 0.17. Credit alone has 0.68. No other sleeve matters as much.](media/ratios.svg)

**Figure 1.** The monthly Sharpe ratio over bills of the credit sleeve alone, of HRP on all four sleeves, and of HRP on each set of three. Squares give the whole record and circles the span from 22 March 2013. The HRP rows are replays, which do not pay the cost of moving money. That is why the four sleeves have 0.60 here and 0.58 in Table 1.

Leaving out one sleeve at a time shows where the pass comes from (Figure 1). Without credit, the ratio falls from 0.60 to 0.17 and the PSR is 0.853, which is below the level of 0.95. The whole record includes 13 years in which none of the other three could trade. From 2004 the fall is from 0.64 to 0.21, which is as large. The dollar sleeve makes no difference: from 2004 the ratio is 0.64 with and without it. The portfolio is a little better without the AFL rating sleeve, at 0.67 from 2004.

Only the AFL luck sleeve adds anything, and it adds a lot since 2013. From that March, the ratio is 0.22 without it and 0.36 with it. The sleeve gives 57% of the excess return of those years, credit gives 55%, and the other two lose. So the pass over the whole record belongs to credit, but the recent return belongs to two sleeves. The next sections show that all of the AFL luck sleeve's gain came from 50 weeks in which the weighting gave it far more than its usual share.

The evidence for the AFL sleeves outside this portfolio is weak. AFL luck returned +1.8% per unit staked over 858 bets, and AFL rating −1.4% over 1,303 bets. Both were rejected alone, with DSRs of 0.63 and 0.38. *Closing line value* compares the price that a bet took with the last price before the match. Its mean is −7.6% for AFL luck and −0.2% for AFL rating. A bettor who found mispriced teams would expect the closing price to move toward the bets, which gives a positive value. AFL luck did beat random bets at matched prices (p = 0.028), which is one test at a modest level.

## What does HRP do with a sleeve that stops?

HRP gives an idle sleeve almost all of the bankroll, and then none. The cause is the window. The credit sleeve held bills from January 2022 to the start of January 2024, while banks tightened. Each week, a few of its last returns in the fund left the window and zeros took their place. Its measured variance fell, and by the inverse-variance formula its weight rose. In the last week of January 2023, HRP gave it 99.98% of the bankroll, when it had been idle for a year. In the next week the window held only zeros. The rule gives a sleeve with no variance a weight of 0, and the other three sleeves got all of the bankroll (Figure 2).

![HRP gave the idle credit sleeve nearly all of the bankroll, then nothing. For 48 weeks the AFL rules held 51% of it.](media/spell.svg)

**Figure 2.** Each sleeve's weight at the start of each week, from October 2021 to March 2024: credit at the bottom, then the dollar, AFL luck and AFL rating. The figure first shows the weeks up to the end of January 2023, in which the idle credit sleeve's weight climbs. It then shows the 48 weeks in which that weight is 0, and last the weeks after the sleeve holds its fund again.

For 48 weeks from 6 February 2023, the dollar sleeve held 49% of the bankroll on average, AFL luck 33% and AFL rating 17%. AFL luck held more than half from February to April. A risk-parity rule should lower the risk of the book when its safest member steps aside, or leave it as it is. This one moved the bankroll to the most volatile members. When the credit sleeve bought its fund again in January 2024, it had a few returns in a window of zeros. Its variance looked tiny, and it got 99% of the bankroll at once.

The spell of 2023 was the longest of three (Figure 3). Table 3 lists every week after the warm-up in which HRP gave the credit sleeve no weight. All three came at the end of a long wait in bills. In December 2008, with the credit sleeve idle since October 2007, the whole bankroll went to the dollar sleeve for 17 weeks. That sleeve was then the only other one with a history. In 2015 the spell lasted 10 weeks, and the dollar sleeve held 80%.

**Table 3.** The spells in which HRP gave the credit sleeve a weight of 0. The excess return is over bills, summed over the spell and before the cost of moving money.

| Spell | Weeks | Credit's weight before / after | Mean weight: dollar / AFL luck / AFL rating | The portfolio's excess return |
| --- | --- | --- | --- | --- |
| 8 December 2008 to 3 April 2009 | 17 | 99.7% / 99.2% | 100% / 0% / 0% | +2.3% |
| 27 July to 4 October 2015 | 10 | 99.8% / 99.7% | 80% / 12% / 7% | −0.2% |
| 6 February 2023 to 7 January 2024 | 48 | 100.0% / 99.2% | 49% / 33% / 17% | +5.2% |

The spells paid, and one of them paid a large share of the recent return. The three together give 8% of the portfolio's summed excess return since 1990. The spell of 2023 alone gives 32% of the excess return since March 2013. In that spell AFL luck gave 5.0 points of the 5.2, AFL rating 0.3, and the dollar −0.1. The portfolio returned 9.9% in 2023, its best year since 2009, against 5.2% for the credit sleeve, which held bills. Nothing in the rule chose AFL because it expected AFL to win. The weight went there because the window of another sleeve was empty. We therefore read the gain as luck and not as skill in the weighting.

![Credit held 79% of the bankroll on average, and nothing in three spells. Each spell came near the end of a long wait in bills.](media/path.svg)

**Figure 3.** Each sleeve's weight in the first week of each month from 1990 to 2026, in the order of Figure 2. The weights are equal until February 1993. The bars below the panel mark the 69 quarters in which the credit sleeve held bills.

## What does HRP do with a sleeve that starts?

A new sleeve gets too much weight for the same reason as one that comes back. The dollar sleeve's first returns are from the first days of January 2004. In its first weekly fit, HRP gave it 99.9% of the bankroll. Its weight fell to 71% by the end of January and to 23% by the end of June, as its window filled with returns. In 2004 the sleeve lost 7.2%, and the portfolio earned 2.7% against 4.9% for credit. The AFL rating sleeve placed its first bets in March 2013, and in the next week it got 76% of the bankroll. AFL luck needs five matches of a season before it bets. It got 33% in the week of 6 May 2013 and 29% in the next one, and then 1%.

Those two weeks matter as much as the spell of 2023. AFL luck gave 4.2 points of excess return in them, and the portfolio earned 4.6. The four weeks in which the AFL rating sleeve held more than 10% cost 0.3 points. AFL luck gave 9.3 points in all since March 2013, and its two jumps, in May 2013 and in 2023, gave all of them. Together the two jumps are 9.8 of the portfolio's 16.3 points since then, or 60%. In every other week the sleeve added nothing.

These jumps are the least like risk parity at the moments when the least is known about a sleeve. A window that is mostly zeros has a variance of about $f\sigma^2$, where $\sigma^2$ is the variance of the sleeve's returns at work and $f$ is the share of the window that they fill. With inverse-variance weights, the sleeve's weight before scaling is too large by its usual share of the window over its share now. A credit sleeve at work fills about 45% of the rows since 2014. When it fills 1%, it gets about 45 times the weight that its risk supports. This is our own arithmetic, and it holds for any rule that divides by a variance over a fixed window.

A weighting that knows when a sleeve is at work avoids the jumps. The at-work rule lowers the portfolio's volatility from 2004 from 3.4% to 2.6% a year, and its largest fall from 6.6% to 6.2%. It does not raise the monthly Sharpe ratio, which is 0.62 against 0.64 for HRP from 2004, and 0.26 against 0.36 from March 2013. Without 2023, the last two ratios are 0.26 and 0.31. So the fault did not cost this portfolio return. It gave the portfolio most of its return since 2013, by chance. It cost the property that a risk-based weighting promises, which is a stable level of risk. Issue #4014 asks how the evaluator's weightings should treat such a sleeve.

The clustering of HRP plays almost no part. The two AFL sleeves correlate at 0.20 from 2013, and every other pair is between −0.01 and 0.00. The other pairs are near 0 in part because the sleeves have separate rows, so a shared move on one day cannot show. Inverse-variance weights on the same windows differ from HRP's by 1.1% of the bankroll in a mean week from 2013, and the two series of returns correlate at 0.999 over the whole record. So the results of this paper hold for inverse variance as much as for HRP.

## How many trials does the verdict count?

The recorded DSR counts one trial, and the pass depends on it. A portfolio has no family in the project's records yet (#1554), although the project has tested many. The DSR lowers the chance that a Sharpe ratio is real by the number of trials and by the spread of their ratios. Table 4 counts wider sets of the project's recorded portfolios. We leave out hourly portfolios, because their costs put them on another scale. The worst has a ratio of −22, which would swamp the spread. This also leaves out five hourly portfolios with HRP weights.

**Table 4.** The portfolio's DSR at four counts of trials. The spread is the standard deviation of the trials' yearly Sharpe ratios on their own rows and dates.

| Trials | Count | Spread | DSR |
| --- | --- | --- | --- |
| Recorded: this portfolio alone | 1 | | 1.000 |
| Every portfolio with HRP weights, not hourly | 12 | 0.34 | 0.850 |
| Every portfolio of betting rules, not hourly, without the worst | 13 | 0.41 | 0.622 |
| Every portfolio, not hourly, without the worst | 68 | 0.45 | 0.033 |

At each wider count the DSR is below 0.95. The last two rows leave out one football portfolio with a ratio of −3.39, whose record alone more than doubles the spread of the betting set. With it, both DSRs are below 0.001. These counts are rough. They treat every portfolio as an independent trial of one idea, although many share sleeves and others test different ideas, and this makes them too strict. The recorded count is too lenient, because the members were chosen after their verdicts were known, and the credit rule was known to be the best of its family of five. The true figure lies between the two, and we do not estimate it.

## What could make it fail?

**The credit sleeve.** The portfolio's return over bills is mostly that of one rule on one fund. The rule's own paper finds that its lead over the fund comes from July 2007 to December 2009, and that outside those months the two have the same Sharpe ratio. If banks' standards stop leading high-yield returns, the portfolio is left with a ratio near 0.17. The factors of stock returns do not explain the credit rule. In its record, six equity factors explain 3% of its variance, and the largest loading is 0.02.

**The next long wait.** All three waits emptied the window 13 or 14 months after the fund's last return, so another long tightening would do it again. The bankroll then moves to the other three sleeves, whatever they earn. The spell of 2023 shows that this can put half of the bankroll on two rejected betting rules.

**The odds.** The AFL bets take one bookmaker's opening price, and the file gives no time for it. If some prices opened before the last round's results were known, the AFL rating rule read results that the price could not. Its write-up finds that ratings one week older lower its closing line value from −0.2% to −3.3%, which fits that worry. Bookmakers also limit the stakes of bettors who win (Kaunitz et al., 2017) ([review](../../docs/literature/beating-the-bookies.md)), and the file gives no limits, so the capacity of both AFL sleeves is unknown and is likely small.

**The dollar rule.** It holds four pairs on one signal, so it has few independent bets. It failed its own test with a DSR of 0.80 over two trials, and its 5% line was chosen after the first trial's results were seen.

**What would refute it.** The thesis is already refuted, because the mix does not beat its best sleeve. The verdict would be refuted by a forward excess return over bills at or below zero, over the length that the next section gives.

## What could a paper trade show?

A paper trade cannot settle the case for this portfolio in a useful time. [How long must a paper trade run?](../paper-trading-length/README.md) shows that a fixed test at the 5% level with 80% power needs about $6.2/S^2$ years at a live annual Sharpe ratio $S$. Table 5 gives the lengths. At the monthly ratio of the whole backtest, the test needs 18 years. At the ratio since all four sleeves could trade, it needs 55 years, and after tax 70 years. Published stock predictors earned 58% less after publication (McLean & Pontiff, 2016) ([review](../../docs/literature/post-publication-decay.md)), so a plan at half of the backtest's ratio is prudent. It needs four times as long.

**Table 5.** The years that a fixed paper trade needs, at the monthly Sharpe ratio of the backtest and at half of it.

| Run | Sharpe ratio | Years | Years at half |
| --- | --- | --- | --- |
| The portfolio, 1990 to 2026 | 0.58 | 18 | 74 |
| The portfolio, from March 2013 | 0.34 | 55 | 219 |
| The portfolio, 1990 to 2026, after tax | 0.30 | 70 | 280 |
| Credit alone, 1990 to 2026 | 0.68 | 14 | 54 |

There is a second limit, and it is not statistical. The terms of the AFL odds file say that its user must not rely on it "when making wagering decisions". So no live bet may rest on the two AFL sleeves, and the portfolio cannot go live as it stands. A paper trade with no money at risk could still record prices from another source at a known time, which would answer the doubt about the opening prices. The registry lists the credit rule as live, so it already has a paper trade of its own. The rule's own paper says that its present verdict, *candidate*, would not start one. A paper trade of the portfolio would therefore repeat that record with smaller weights, and add bets that cannot be placed.

The useful part of a forward test is the weighting. One long wait of the credit sleeve would show whether the bankroll again moves to the sleeves that are left. The replay already shows it three times on past data. A change to the rule (#4014) is better tested there than by waiting for the next tightening.

## Discussion

The verdict and the thesis disagree because they ask different questions. The verdict asks whether the portfolio beats cash, and one good sleeve at 79% of the weight is enough for that. The thesis asks whether four sleeves beat the best one, and they do not. The same credit rule is a candidate when its benchmark is the fund that it holds. It becomes most of a paper trade when its benchmark is cash. This suggests that a mixed portfolio should be read beside its best member as well as beside cash. The project's two earlier papers on portfolios reached a similar reading from other data.

The correlations gave the thesis its appeal, and they are as low as it expected. But a low correlation helps only when the added sleeve earns something. The dollar sleeve and the two AFL sleeves have monthly ratios of 0.14, 0.05 and −0.07 over the whole record, and none can be told from zero. HRP cannot see that, because it reads no means. It limits the damage by giving volatile sleeves little weight, and in an ordinary week it did so: from March 2013 the two AFL sleeves together had 11% on average, including the spell of 2023.

The second finding is about the weighting, and it reaches beyond this portfolio. Risk-based rules assume that the past variance of a holding describes the risk of holding it next. A strategy that switches between a risky asset and bills breaks the assumption in both directions. When it is idle, the rule calls it safe and gives it capital that earns the bill rate. When it returns, the rule still calls it safe and gives it almost everything. In April 2009 the second error was a gift: the credit sleeve came back at 99% of the bankroll, and the portfolio earned 31.7% in that year. In January 2004 the same error put the bankroll on the dollar rule in a year in which it lost 7.2%. An error that sometimes pays is still an error, because its size and sign depend on what happens to start or stop.

Other readings remain. The AFL luck sleeve may hold a small edge that 858 bets cannot show, and then a part of 2023 and of May 2013 was not luck. The low variance of an idle sleeve is also right in one sense, since bills carry almost no risk. An investor who wants a constant level of risk could accept a large weight on an idle sleeve, if the rule also cut that weight when the sleeve went back to work. HRP on a trailing window does not.

## Limitations

- **One portfolio.** We measure the fault of the window on four sleeves. The size of its effect elsewhere depends on how long the sleeves wait and on what else the portfolio holds.
- **Diagnostics after the test.** The replays with a sleeve left out, the at-work rule and the spans of Table 2 come after the result was known. They explain the portfolio and do not support a new one.
- **Hindsight in the members.** The members' verdicts were known when the portfolio was drawn up. The DSR does not count that choice.
- **A summed return.** The shares of the excess return add up weekly weights times returns over bills, before the cost of moving money. They do not compound.
- **Tax by sleeve.** Only the check after costs and tax is after tax. The dollar sleeve stays before tax even there, and all other returns in this paper are before tax.
- **Separate rows.** The calendar gives each market its own rows, so the correlations between sleeves of different kinds are close to 0 by construction. A calendar with one row a day could show a link that this one hides.
- **No factor fit of the portfolio.** The evaluator does not fit factors to a portfolio on a mixed calendar. We quote the credit rule's fit in its place.
- **Free data.** The fund's prices are net asset values with stale components, the currency series hold some suspect bars, and one bookmaker at a time gives the AFL prices.

## Conclusion

The portfolio of two AFL rules, a dollar rule and a credit rule earns its verdict of *paper trade* from the credit rule. That rule gives 84% of the excess return, has a higher monthly Sharpe ratio alone than the portfolio has (0.68 against 0.58), and passes the test against cash before tax without help. Without it, the other three sleeves have a ratio of 0.17. HRP did not find a better mix. It gave an idle sleeve 99.98% of the bankroll and then nothing, and it gave new sleeves up to 99.9%, because a window of zeros looks like safety. Two jumps of this kind, 48 weeks in 2023 and two in May 2013, put a third to a half of the bankroll on two rejected betting rules. They give 60% of the portfolio's excess return since March 2013, and without them its ratio since then is below that of credit alone. A paper trade would need about 18 years at best, and the terms of the odds file rule out live bets. The credit rule's own paper trade is the forward test that matters here, and the weighting is the part of the portfolio to change.

## References

- Adrian, T., Etula, E., & Shin, H. S. (2015). *Risk appetite and exchange rates*. Federal Reserve Bank of New York Staff Report No. 361. [newyorkfed.org/research/staff_reports/sr361.html](https://www.newyorkfed.org/research/staff_reports/sr361.html).
- Angelini, G., & De Angelis, L. (2019). *Efficiency of online football betting markets*. International Journal of Forecasting, 35(2), 712–721. [doi.org/10.1016/j.ijforecast.2018.07.008](https://doi.org/10.1016/j.ijforecast.2018.07.008).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5). [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* The Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Kaunitz, L., Zhong, S., & Kreiner, J. (2017). *Beating the bookies with their own numbers — and how the online sports betting market is rigged*. arXiv. [arxiv.org/abs/1710.02824](https://arxiv.org/abs/1710.02824).
- Kritzman, M., Page, S., & Turkington, D. (2010). *In defense of optimization: The fallacy of 1/N*. Financial Analysts Journal, 66(2), 31–39. [doi.org/10.2469/faj.v66.n2.6](https://doi.org/10.2469/faj.v66.n2.6).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- López de Prado, M. (2016). *Building diversified portfolios that outperform out of sample*. The Journal of Portfolio Management, 42(4), 59–69. [doi.org/10.3905/jpm.2016.42.4.059](https://doi.org/10.3905/jpm.2016.42.4.059).
- Lown, C., & Morgan, D. P. (2006). *The credit cycle and the business cycle: New findings using the loan officer opinion survey*. Journal of Money, Credit and Banking, 38(6), 1575–1597. [doi.org/10.1353/mcb.2006.0086](https://doi.org/10.1353/mcb.2006.0086).
- Maillard, S., Roncalli, T., & Teïletche, J. (2009). *On the properties of equally-weighted risk contributions portfolios*. Working paper. [thierry-roncalli.com/download/erc.pdf](http://www.thierry-roncalli.com/download/erc.pdf).
- Markowitz, H. (1952). *Portfolio selection*. The Journal of Finance, 7(1), 77–91. [jstor.org/stable/2975974](https://www.jstor.org/stable/2975974).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* The Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Wunderlich, F., & Memmert, D. (2020). *Are betting returns a useful measure of accuracy in (sports) forecasting?* International Journal of Forecasting, 36(2), 713–722. [doi.org/10.1016/j.ijforecast.2019.08.009](https://doi.org/10.1016/j.ijforecast.2019.08.009).

## Appendices

### Reproduce

The recorded backtest is `backtests/portfolios/sports-weekly-afl-credit-dollar-hrp.json`, run on 23 December 2026 under protocol version 15. The members' records are in `backtests/`, and the other portfolios' in `backtests/portfolios/`. The study and the figures run with:

```bash
uv run python scripts/backtest_portfolios.py --betting sports-weekly-afl-credit-dollar-hrp
uv run python scripts/afl_credit_dollar_study.py
uv run python scripts/paper_figures.py
```

The first command needs the project's private store, and the paper does not need it again. The study reads only the recorded backtests. It stops unless the series rebuilds the record's summary and DSR, before it writes `results.jsonl`. The block bootstrap of the Sharpe ratios' difference uses the seed 3997, and the monthly test against cash uses the evaluator's seed 0. The measures are in `scripts/afl_credit_dollar_measures.py` and `scripts/flb_margin_free_equal_measures.py`, and `tests/test_afl_credit_dollar_measures.py` tests the new ones. Agents of the project proposed the portfolio, ran the study and wrote this paper, with Anthropic's Claude models.

### Weightings

**Table 6.** Each replay's monthly Sharpe ratio, volatility and largest fall from January 2004, and its monthly ratio from 22 March 2013. No replay pays the cost of moving money, and the recorded portfolio does.

| Weighting | Sharpe ratio from 2004 | Volatility | Max drawdown | Sharpe ratio from March 2013 |
| --- | --- | --- | --- | --- |
| The recorded portfolio | 0.61 | 3.4% | 6.7% | 0.34 |
| HRP, the replay | 0.64 | 3.4% | 6.6% | 0.36 |
| Inverse variance | 0.65 | 3.4% | 6.6% | 0.38 |
| At work | 0.62 | 2.6% | 6.2% | 0.26 |
| HRP without credit | 0.21 | 7.4% | 17.5% | 0.12 |
| HRP without the dollar | 0.64 | 4.2% | 7.3% | 0.36 |
| HRP without AFL luck | 0.59 | 3.1% | 6.6% | 0.22 |
| HRP without AFL rating | 0.67 | 3.4% | 6.6% | 0.42 |

### Years

**Table 7.** The return of the portfolio, of each sleeve alone and of bills from 2004, and the portfolio's mean weights in each year. A sleeve that could not trade yet shows the bill rate. 2026 ends on 22 December.

| Year | Portfolio | Credit | Dollar | AFL luck | AFL rating | Bills | Mean weights: credit / dollar / AFL luck / AFL rating |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2004 | +2.7% | +4.9% | −7.2% | +1.4% | +1.4% | +1.4% | 68% / 32% / 0% / 0% |
| 2005 | +2.2% | +1.4% | +11.8% | +3.2% | +3.2% | +3.2% | 91% / 9% / 0% / 0% |
| 2006 | +4.0% | +4.7% | −4.6% | +4.9% | +4.9% | +4.9% | 94% / 6% / 0% / 0% |
| 2007 | +3.1% | +4.2% | −4.2% | +4.6% | +4.6% | +4.6% | 92% / 8% / 0% / 0% |
| 2008 | +1.6% | +1.5% | +6.6% | +1.5% | +1.5% | +1.5% | 87% / 13% / 0% / 0% |
| 2009 | +31.7% | +31.6% | +20.4% | +0.2% | +0.2% | +0.2% | 66% / 34% / 0% / 0% |
| 2010 | +9.5% | +10.6% | +3.9% | +0.1% | +0.1% | +0.1% | 87% / 13% / 0% / 0% |
| 2011 | +5.0% | +4.8% | +9.1% | +0.1% | +0.1% | +0.1% | 84% / 16% / 0% / 0% |
| 2012 | +6.7% | +6.9% | +6.2% | +0.1% | +0.1% | +0.1% | 81% / 19% / 0% / 0% |
| 2013 | +4.7% | +1.4% | +0.0% | +9.3% | −6.2% | +0.1% | 79% / 16% / 2% / 4% |
| 2014 | +0.9% | +1.8% | −4.6% | −11.7% | −11.3% | +0.0% | 88% / 11% / 0% / 0% |
| 2015 | −0.3% | −0.7% | +3.0% | +5.9% | −3.2% | +0.1% | 76% / 20% / 3% / 2% |
| 2016 | −0.6% | +0.2% | −2.6% | +1.6% | −9.8% | +0.3% | 79% / 17% / 3% / 2% |
| 2017 | +6.5% | +6.2% | +9.2% | −1.0% | +8.6% | +0.9% | 80% / 15% / 4% / 2% |
| 2018 | −0.8% | −3.8% | +9.4% | +18.8% | −6.3% | +2.0% | 75% / 18% / 4% / 3% |
| 2019 | +2.6% | +3.0% | +2.4% | −1.4% | −1.2% | +2.1% | 77% / 16% / 5% / 3% |
| 2020 | +6.4% | +9.4% | +2.5% | −0.6% | −10.5% | +0.4% | 60% / 15% / 19% / 6% |
| 2021 | +2.0% | +3.0% | +5.4% | +13.6% | +14.2% | +0.0% | 70% / 12% / 15% / 3% |
| 2022 | +2.2% | +1.9% | −0.1% | −2.1% | +7.4% | +2.0% | 89% / 8% / 2% / 1% |
| 2023 | +9.9% | +5.2% | +2.5% | +13.8% | +11.8% | +5.3% | 9% / 45% / 31% / 16% |
| 2024 | +3.5% | +2.6% | +2.9% | +8.4% | +4.5% | +5.2% | 83% / 12% / 3% / 2% |
| 2025 | +3.4% | +4.8% | +1.3% | −16.5% | −9.6% | +4.2% | 85% / 8% / 5% / 3% |
| 2026 | +1.1% | +2.1% | −2.0% | −1.3% | +7.9% | +3.8% | 79% / 13% / 5% / 3% |

## Addenda

### 2026-12-27

**The currency pairs now pay a spread in every month from 2010-09 (#1358).** Yahoo's daily bars of a currency pair give no spread estimate after 2010-08-03, and the project's quoted spreads held only from 2024. So the runs behind this paper charged no spread on the dollar rule's pairs from 2010-09 to 2023-12. The quoted spreads, 1 to 3 basis points, now hold from 2010-09-01. In the portfolio's rerun as of the same time, the net Sharpe ratio is 0.711, not 0.712, and the verdict does not change. The other figures in this paper keep the runs that they came from.
