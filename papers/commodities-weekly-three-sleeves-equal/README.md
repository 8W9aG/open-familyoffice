# Gold, Broad Commodities and Base Metals in Equal Thirds: Less Risk Than Gold Alone, but No Better Return for the Risk

A portfolio of three commodity strategies holds each one at a third of its capital. One strategy holds gold unless real yields jump, one holds five commodity funds while US financial conditions loosen, and one holds base metals unless Danish money-market rates rise. From November 2004 to December 2026, net of costs and before UK tax, the portfolio earned 8.5% a year with 11.7% volatility, a Sharpe ratio over bills of 0.60 and a largest fall of 31.3%. Buy and hold of its five funds had a Sharpe ratio of 0.31 and a largest fall of 55.7%, and the evaluator gives the portfolio the verdict "paper trade". We ask whether the mix adds value over its gold strategy alone, which had a Sharpe ratio of 0.58 and a largest fall of 37.8%. Three findings say that it does not, or not that a test can show. First, the Sharpe gain over gold is 0.02, with a paired block-bootstrap 95% interval of −0.22 to +0.25, and every span and frequency that we test gives an interval that contains zero. Second, the portfolio's smaller fall comes from its lower risk. With gold scaled down to the portfolio's volatility, the largest fall of gold is 25.5%, against 31.3% for the portfolio, because all three parts of the market fell together from 2013 to 2015. Third, the broad sleeve takes away value: the mix of gold and base metals alone had a Sharpe ratio of 0.58 from 2008, against 0.52 for the three. Its largest gain is after 2020, the span that the base-metals rule did not see, where its Sharpe ratio is 0.85 against gold's 0.64, but that interval also contains zero. A paper trade can test whether the portfolio's Sharpe ratio is above zero in about 18 years, but it cannot test its lead over gold in a useful time.

**Status:** Preprint. Work left: #1554 (a family trial count for portfolios, which would deflate the choice of sleeves).

## Note of 20 December 2026

From protocol version 14 (#3583), the check "excess after costs and tax" tests the gap of the Sharpe ratios on returns compounded by calendar month. It passes only when a one-sided test finds the gap above 0 at the 10% level. Before, any gap per period above 0 passed. On the rerun at the record's time, the portfolio's monthly Sharpe ratio over the bills, after costs and tax, beats its benchmark's by 0.011, with a one-sided p-value of 0.41 over 266 months. So its verdict is now *candidate*. Its other checks still pass. The text below gives the record of the earlier protocol.

## Note of 19 December 2026

From 19 December 2026 (#3552), each sleeve of a portfolio decides at its own horizon. Before, the portfolio asked its monthly sleeve for new targets each week. On a rerun with the same data, the Sharpe ratio over bills stays at 0.63, and the maximum drawdown goes from 31.3% to 34.2%. The verdict stays "paper trade". The text below gives the results of the earlier clock.

## Introduction

An equal-weight mix of a few strategies is a common way to combine signals, because it needs no estimate of returns or covariances. DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) show that, out of sample, such a mix is hard to beat with optimised weights, because the estimation error of the optimiser is larger than its gain. A portfolio of commodity strategies is a good case for this rule. Gorton and Rouwenhorst (2006, [review](../../docs/literature/commodity-futures-facts.md)) report that an equal-weight index of commodity futures earned about the same Sharpe ratio as US stocks from 1959 to 2004, with a low correlation with stocks. Gold, base metals and a broad basket of commodities respond in part to different shocks. A mix of strategies that hold different parts of the market and leave it on different signals should thus have lower risk than each strategy alone.

Lower risk is not the same as more return for the risk, however. When one member of a mix has a much higher Sharpe ratio than the others, an equal-weight mix can lower the volatility and also lower the Sharpe ratio. The question for such a mix is thus whether its other members add to the best member, not whether the mix beats a passive benchmark. Earlier work leaves this question open for this portfolio, because each of its strategies was tested alone.

This paper evaluates one recorded portfolio of this repository, `commodities-weekly-three-sleeves-equal`, whose page is [portfolios/commodities-weekly-three-sleeves-equal.html](https://open-familyoffice.com/portfolios/commodities-weekly-three-sleeves-equal.html). Its recorded backtest has the verdict "paper trade", the verdict that lets a unit run forward on live data with no money at risk. By the project's rule (#1846), each strategy or portfolio with that verdict gets a paper that states the claim, the mechanism, the sources, the test, the results, the ways that it can fail, and what a paper trade must show. The thesis of the portfolio expected the mix to lose to its gold strategy on the Sharpe ratio and to beat it on the largest fall. The result showed the reverse on both counts, but by small margins. The portfolio's issue (#3235) asks the paper to say whether the mix adds value over its gold strategy.

Our contributions are:

- A paired test of the portfolio against its gold strategy, on daily and monthly returns, over the full run, the span on which all three strategies trade, and the span after the base-metals rule's data end.
- Comparisons at matched risk in both directions: gold scaled down to the portfolio's volatility, and the portfolio scaled up to gold's.
- A regression that asks whether the two other strategies earn a return that gold does not explain, and the weight on gold that would have given the highest Sharpe ratio.
- Each strategy's share of the return and of the risk, and the Sharpe ratio of each mix that leaves one strategy out.
- The length of paper trade that would test the portfolio's Sharpe ratio, and its lead over gold.

The paper bears on question 13 of [the research questions](../../docs/research-questions.md): what the units with the verdict "paper trade" show.

## Related work

The equal weights follow DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)). Their tests use rolling windows of 120 months, and the optimised portfolios rarely beat 1/N out of sample. Kritzman et al. (2010, [review](../../docs/literature/fallacy-of-1-over-n.md)) reply that optimised weights do beat 1/N when the expected returns come from long samples or are set equal. Their test on 21 commodities is the closest to ours: there, 1/N had a Sharpe ratio of about 0.06, against about 0.16 for the market and about 0.27 for minimum variance. Our setting has three strategies, not 21 assets, so we report the in-sample weight that gives the highest Sharpe ratio only as a description of the sample, not as a rule.

The gold strategy rests on Barsky et al. (2021), who find that a rise in the long-term real interest rate lowers the real price of gold. Their regressions relate the two in the same period, the relation appears from 2001, and they warn that it does not by itself show cause. The paper on that strategy, [Gold Out Only After a Real-Yield Shock](../gold-real-yield-shock-exit/README.md), shows that its gain over gold held comes mostly from two episodes: one exit in October 2008 and three in 2013. The base-metals strategy has its own paper, [Base Metals Unless Danish Money-Market Rates Have Risen](../dbb-danish-rate-easing/README.md). That paper shows that the gate adds value at matched exposure, but that four sibling rules were rejected. The broad strategy rests on no reviewed source. Gorton and Rouwenhorst (2006, [review](../../docs/literature/commodity-futures-facts.md)) describe the returns of commodity futures in general. Their index is fully collateralised, as each sleeve here holds bills when it is out, but it holds futures, not funds. The authors' follow-up for 2005 to 2014, the period of this portfolio, finds a Sharpe ratio of only 0.24 and a monthly correlation with stocks of 0.52.

The statistical tests follow the repository's standard sources. The deflated Sharpe ratio is that of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), and StepM is that of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)). The circular block bootstrap is that of Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)). Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) show that a test of two Sharpe ratios needs a method that allows for fat tails and serial correlation, and they propose a studentised bootstrap. We report its p-value beside a simpler percentile interval, as the [bonds portfolio paper](../bonds-hourly-events-credit-equal/README.md) does. Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)) give the standard errors of our regressions. The comparison at matched volatility follows Asness et al. (2012, [review](../../docs/literature/leverage-aversion-risk-parity.md)). They scale a portfolio to a target volatility over the whole sample, and finance it at the bill rate. The regression of one return on another is a spanning regression, as Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)) use it. A positive alpha means that adding the asset raises the highest Sharpe ratio, but it is not by itself a tradable edge. Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) shows that the sampling error of a Sharpe ratio is large over spans of this length. [How Long Must a Paper Trade Run?](../paper-trading-length/README.md) gives the length of a paper trade.

## Method

**Terms.** A period's *excess return* is the net return less the return of three-month US Treasury bills (FRED series `DTB3`) in that period. The *Sharpe ratio* is the mean excess return divided by its sample standard deviation, times $\sqrt{P}$, where $P$ is the number of periods in a year ($P = 252$ for daily returns and $P = 12$ for monthly returns). The *largest fall*, or maximum drawdown, is the largest fall of the compounded wealth from its earlier peak, in percent. *Turnover* is the mean of the summed absolute changes of the weights in a period. The *cost model* charges each trade the fund's quoted spread and the venue's fees. The *tax regime* is that of a UK investor, who pays capital gains tax on each gain that a sale realises. The harness applies it only to the gap between a run and its benchmark, as in the verdict's check. Every return, ratio and fall in this paper is before that tax.

A *paper trade* runs a unit forward on live data that it never saw, with no money at risk. The evaluator gives a unit one of three verdicts: rejected, candidate or paper trade. For "paper trade", the harness must catch a planted *look-ahead oracle*, a rule that reads data before they were public, which tests for *look-ahead bias*. The *deflated Sharpe ratio* (DSR) must be at least 0.95. The DSR corrects the Sharpe ratio for the number of trials, which guards against *data snooping*, the choice of the best of many tests. StepM must reject zero alpha at a family-wise error of 10%, and the unit's Sharpe ratio over bills must beat its benchmark's after costs and tax. *In-sample* data are data that a rule's author could see when the rule was chosen, and *out-of-sample* data are data that the author could not see. *Survivorship bias* is the bias from a sample that drops the assets that failed.

**The portfolio.** The portfolio holds three strategies, called sleeves, each at a third of the capital at all times. Each sleeve holds bills when its signal is off:

- **The gold sleeve** (`gold-real-yield-shock-exit`, weekly) holds `GLD` (SPDR Gold Shares). It holds bills while FRED's 10-year TIPS yield (`DFII10`) is more than 0.5 percentage point above its level 20 daily bars before.
- **The broad sleeve** (`commodity-etfs-financial-conditions`, weekly) holds `DBA`, `DBB`, `DBE`, `GLD` and `SLV` (agriculture, base metals, energy, gold and silver funds), a fifth each. It holds them while the Chicago Fed's National Financial Conditions Index (`NFCI`) fell over its last 4 weekly values, and bills otherwise.
- **The base-metals sleeve** (`dbb-danish-rate-easing`, monthly) holds `DBB` (Invesco DB Base Metals Fund). It holds bills while Denmark's three-month interbank rate (`IR3TIB01DKM156N`) is higher than three monthly values before.

With $r_{g,t}$, $r_{c,t}$ and $r_{m,t}$ the returns of the gold, broad and base-metals sleeves in period $t$, the portfolio's return is, to first order,

$$
r_{p,t} = \tfrac{1}{3} r_{g,t} + \tfrac{1}{3} r_{c,t} + \tfrac{1}{3} r_{m,t}.
$$

The harness runs the portfolio as one book. It nets the trades of the three sleeves, and it lets the weights drift between the sleeves' rebalances. So the book's return is close to, but not equal to, the mean of the three sleeves' returns alone. On daily returns, the two have a correlation of 0.982 and a mean absolute gap of 0.034% a day.

**Data, venue and costs.** The recorded backtest (`backtests/portfolios/commodities-weekly-three-sleeves-equal.json`) runs from 19 November 2004 to 15 December 2026, over 5,552 trading days. Its data are Yahoo Finance daily bars of the five funds, and FRED's `DFII10`, `NFCI`, `IR3TIB01DKM156N` and `DTB3`, each as known at the time. The funds trade on US exchanges, and the harness charges each fund's quoted spread and its default fees. The returns are net of costs and before UK tax on gains and dividends. Each dividend is net of the tax withheld at source, which is 15% on a US dividend for a UK holder. The benchmark is buy and hold of the five funds, reset each week.

**Three spans.** The base-metals sleeve first trades on 4 March 2008. Before that day its third is in bills with no spread, so the harness gives it no weight, and the gold and broad sleeves each hold half of the capital. Before April 2006, `SLV` and the three Invesco funds did not trade, so the broad sleeve held `GLD` alone: its daily returns in 2005 have a correlation of 0.98 with the gold sleeve's. We thus report three spans. The *full run* is 2004 to 2026. The span of *all three* is from 4 March 2008. The *out-of-sample span* is from 1 January 2020. The base-metals sleeve rests on an edge of the dependency graph that was built on data to 31 December 2019, so the years from 2020 are out of sample for that sleeve, but not for the other two.

**The tests against gold.** `scripts/commodities_three_sleeves_study.py` reads the record, which holds the daily net returns of the portfolio, of the benchmark, of the bills and of each sleeve alone on the same days. It compounds them to daily and to monthly returns. On each span we make four tests. The first is a paired circular block bootstrap of the difference of Sharpe ratios, the portfolio's less the gold sleeve's, with 5,000 draws and seed 0, in blocks of 63 days or 6 months. It gives a 95% percentile interval and the share of draws in which the difference is at most zero. The studentised bootstrap of Ledoit and Wolf (2008) gives a two-sided p-value for the same difference, with 4,999 draws in the same blocks.

The second test matches the risk. Let $k = \hat\sigma(r_g - r_f) / \hat\sigma(r_p - r_f)$ be the ratio of the two volatilities of excess return. Gold scaled down holds $1/k$ in the gold sleeve and the rest in bills, and the portfolio scaled up borrows at the bill rate with no cost:

$$
r_{g,\text{down},t} = r_{f,t} + \frac{1}{k}\left(r_{g,t} - r_{f,t}\right), \qquad r_{p,\text{up},t} = r_{f,t} + k\left(r_{p,t} - r_{f,t}\right).
$$

Both use the volatility of the whole span, so they are yardsticks, not strategies that could trade. We test the mean of $r_{p,\text{up},t} - r_{g,t}$ with Newey–West errors. The number of lags is $\lfloor 4(T/100)^{2/9} \rfloor$ for $T$ periods, a common rule of thumb from later work, not from Newey and West.

The third test asks whether the other two sleeves earn a return that gold does not explain. Let $r_{o,t} = (r_{c,t} + r_{m,t})/2$ be the equal mix of the broad and base-metals sleeves. We fit

$$
r_{o,t} - r_{f,t} = \alpha + \beta\,(r_{g,t} - r_{f,t}) + \varepsilon_t
$$

with Newey–West errors. A positive $\alpha$ means that the other sleeves add to gold for an investor who can choose the weights. This is the spanning regression of Moreira and Muir (2017), applied here to sleeves, not to a volatility-managed factor. The fourth result is the in-sample weight on gold, in a mix of gold and $r_o$, that gives the highest Sharpe ratio. It uses the sample means and covariances, so it describes the sample and is not a rule.

**Contributions.** On the span of all three, let $x_i$ be a sleeve's excess return and $x_p$ that of the equal mix. The sleeve's share of the mean excess return is $\bar x_i / (3\bar x_p)$, and its share of the variance is $\mathrm{cov}(x_i/3, x_p)/\mathrm{var}(x_p)$. We also compute each two-sleeve mix, in equal halves, and each sleeve alone.

**Figures.** Figure 1 moves, because its argument is about how the wealth and the falls of the portfolio and gold build up through four eras. The eras are 2008 to 2012, the slump of 2013 to 2015, 2016 to 2019, and the out-of-sample years from 2020.

## Does the portfolio pass the harness?

The portfolio passes each gate of the verdict "paper trade". The harness caught its planted look-ahead oracle. Its DSR is 0.998 over one trial, against the level of 0.95. StepM rejects zero alpha at a family-wise error of 10%. Its Sharpe ratio over bills beats the benchmark's by 0.0020 a day, although its mean excess over the benchmark is −0.000054 a day: it earns less than buy and hold, with much less risk. Its largest fall, 31.3%, is under the cap of 50%. Its mean gross exposure is 69.2%, it is in the market on 98.6% of days, and its turnover is 0.017 a day. Its costs take 11% of its Sharpe ratio before costs.

Table 1 gives the net results. On our estimator, the portfolio's Sharpe ratio over bills is 0.60 over the full run, against 0.31 for buy and hold. The record's own estimate, from the harness, is 0.63. The portfolio's volatility, 11.7%, is lower than that of each sleeve, and its largest fall, 31.3%, is smaller than each sleeve's. The gold sleeve earns the most, 11.1% a year against the portfolio's 8.5%, with a Sharpe ratio of 0.58.

**Table 1.** Net results on daily returns, after costs and before UK tax. Sharpe ratios are over bills and annualised with $\sqrt{252}$.

| Net | A year | Volatility | Sharpe ratio | Largest fall |
| --- | --- | --- | --- | --- |
| **Full run, 19 Nov 2004 to 15 Dec 2026** | | | | |
| **Portfolio** | **+8.5%** | **11.7%** | **0.60** | **31.3%** |
| Gold sleeve | +11.1% | 17.9% | 0.58 | 37.8% |
| Broad sleeve | +5.7% | 12.8% | 0.35 | 44.9% |
| Base-metals sleeve | +6.7% | 15.0% | 0.39 | 31.6% |
| Buy and hold | +5.9% | 17.4% | 0.31 | 55.7% |
| **All three, 4 Mar 2008 to 15 Dec 2026** | | | | |
| **Portfolio** | **+7.1%** | **11.9%** | **0.52** | **31.3%** |
| Gold sleeve | +8.6% | 17.7% | 0.47 | 37.8% |
| Broad sleeve | +4.0% | 12.4% | 0.26 | 44.9% |
| Base-metals sleeve | +7.2% | 16.3% | 0.42 | 31.6% |
| Buy and hold | +2.8% | 16.8% | 0.16 | 55.7% |

The record also regresses the portfolio on six equity factors: the Fama–French five factors and momentum, from Kenneth French's data library. The alpha is 5.8% a year (standard error 2.3%), with a market loading of 0.13 and an $R^2$ of 0.06. The portfolio is thus mostly not an equity bet. Its lower tail is fat: the harness estimates a tail exponent of 2.73 (standard error 0.16), so errors that rely on kurtosis may not hold. That is one reason that we use a bootstrap for the tests below.

## Does the mix add value over its gold sleeve?

The portfolio's Sharpe ratio is higher than the gold sleeve's in each span, but by too little to tell from chance (Figure 2, left). Over the full run on daily returns, the difference is +0.02, with a 95% bootstrap interval of −0.22 to +0.25, and 44% of the draws give a difference of zero or less. From 2008, the difference is +0.04 (−0.23 to +0.32). On monthly returns, which are less affected by the fat daily tails, it is +0.06 over the full run (−0.21 to +0.32) and +0.09 from 2008 (−0.22 to +0.39). The studentised test agrees: its p-values on these four comparisons run from 0.58 to 0.88. The differences are a tenth of the width of their intervals. The thesis expected the portfolio to lose to gold on the Sharpe ratio. It did not lose, but it did not win by a margin that a test can see.

![Figure 2](media/versus_gold.svg)

**Figure 2.** Left: the portfolio's Sharpe ratio less the gold sleeve's, with paired circular block-bootstrap 95% intervals (5,000 draws, blocks of 63 days or 6 months), for three spans on daily and monthly returns. Every interval contains zero. Right: the largest daily fall from 2004 to 2026, as run, with gold scaled down to the portfolio's volatility (0.65×), and with the portfolio scaled up to gold's volatility (1.53×).

The portfolio's smaller fall comes from its lower risk, not from a better mix (Figure 2, right). As run, the portfolio's largest fall is 31.3%, against 37.8% for gold. But the gold sleeve at the portfolio's volatility, which holds 65% gold and the rest in bills, falls only 25.5% and earns 8.2% a year, against the portfolio's 8.5%. In the other direction, the portfolio scaled up to gold's volatility, at 1.53 times, earns 11.5% a year against gold's 11.1%. Its largest fall is then 44.8%, against gold's 37.8%. The gap in return, 0.4% a year, has a Newey–West $t$ of 0.16. The thesis expected the portfolio's fall to be smaller than gold's. That holds as run, but it reverses at matched risk.

The cause of the reversal is the slump of 2013 to 2015 (Figure 1). All three parts of the market fell together then. The portfolio's worst fall ran from a peak on 28 February 2012 to a trough on 17 December 2015, and it recovered only on 5 January 2021. The gold sleeve's worst fall had the same trough, and it recovered in July 2020. The gold sleeve, which gives most of the return, held gold on 97% of the days from 2013 to 2015, because its signal fired only briefly. The broad and base-metals sleeves held bills on 50% and 38% of those days, but they still lost 11.0% and 6.9% a year. So the diversification of the three sleeves did not work when it was most needed, and gold at a lower weight, with the rest in bills, did better.

![Figure 1](media/wealth.svg)

**Figure 1.** Month-end growth of 1 (top) and fall from peak (bottom), net, from March 2008 to December 2026, for the portfolio, the gold sleeve, the gold sleeve at the portfolio's monthly volatility, and buy and hold. The figure builds up era by era.

The regression of the two other sleeves on gold gives the same answer (Table 2). Over the full run on daily returns, the equal mix of the broad and base-metals sleeves has an alpha over gold of 2.4% a year, with a $t$ of 1.10, and a beta of 0.27. From 2008, the alpha is 2.8% a year ($t = 1.13$), and on monthly returns it is 2.5% ($t = 1.33$) and 2.9% ($t = 1.31$). The point estimates are positive, which suggests that the two sleeves may add to gold. But none is near the conventional level of 1.96. The in-sample weight on gold that gives the highest Sharpe ratio is 0.55 over the full run and 0.48 from 2008. That mix's Sharpe ratio, 0.62 and 0.53, is little above the portfolio's 0.60 and 0.52. So equal thirds, with a third on gold, lose little against the best constant weights in hindsight.

**Table 2.** Tests of the portfolio against the gold sleeve, on daily and monthly returns. $\Delta\text{SR}$ is the portfolio's Sharpe ratio less gold's, with its bootstrap 95% interval, the share of draws at or below zero, and the two-sided studentised p-value. $\alpha$ is the annual alpha of the equal mix of the broad and base-metals sleeves over gold, with its Newey–West $t$. $w_g$ is the in-sample weight on gold that gives the highest Sharpe ratio.

| Span, frequency | $\Delta\text{SR}$ | 95% interval | Share $\le 0$ | Studentised $p$ | $\alpha$ a year | $t$ | $w_g$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2004–2026, daily | +0.02 | −0.22 to +0.25 | 0.44 | 0.88 | +2.4% | 1.10 | 0.55 |
| 2008–2026, daily | +0.04 | −0.23 to +0.32 | 0.38 | 0.78 | +2.8% | 1.13 | 0.48 |
| 2020–2026, daily | +0.21 | −0.22 to +0.60 | 0.17 | 0.35 | +5.3% | 1.53 | 0.20 |
| 2004–2026, monthly | +0.06 | −0.21 to +0.32 | 0.35 | 0.66 | +2.5% | 1.33 | 0.49 |
| 2008–2026, monthly | +0.09 | −0.22 to +0.39 | 0.29 | 0.58 | +2.9% | 1.31 | 0.41 |
| 2020–2026, monthly | +0.24 | −0.27 to +0.65 | 0.16 | 0.30 | +5.2% | 1.68 | 0.18 |

The out-of-sample span is where the mix did best against gold. From 2020 to 2026, the portfolio's Sharpe ratio is 0.85 on daily returns, against 0.64 for gold, and its largest fall is 13.2%, against 35.1%. At gold's risk, the portfolio earns 18.4% a year against gold's 13.9%, with a largest fall of 23.4% against 35.1%. The two other sleeves' alpha over gold is 5.3% a year ($t = 1.53$). Even here, the bootstrap interval of the Sharpe gain, −0.22 to +0.60, contains zero, and the studentised p-value is 0.35. Seven years are too few to tell a lead of 0.2 from chance. Gold fell 14.7% in 2026 to 15 December, after a gain of 63.7% in 2025, and part of the lead comes from that one fall.

## Why do the sleeves combine, and what does each one add?

The three sleeves combine because they are in the market on different days and hold assets that are not closely correlated. From 2008, the daily excess returns of the gold and base-metals sleeves have a correlation of +0.18, those of the broad and base-metals sleeves +0.42, and those of the gold and broad sleeves +0.54. The last is high because the broad sleeve holds `GLD` and `SLV` for two fifths of its book. The broad sleeve is in bills on 36% of days, and the base-metals sleeve on 41%, but both are in bills together on only 16%. The gold sleeve is in bills on 2.4% of days.

The gold sleeve gives most of the return, and the broad sleeve gives less return than risk. From 2008, the gold sleeve gives 45% of the mean excess return of the equal mix, and 39% of its variance. The base-metals sleeve gives 37% of the return and 32% of the variance. The broad sleeve gives 18% of the return but 29% of the variance. Over the full run, with the weights that the harness held, the record gives the gold sleeve 46% of the return, the broad sleeve 24% and the base-metals sleeve 29%.

The mix that leaves out the broad sleeve has the best Sharpe ratio (Figure 3). From 2008, gold and base metals in equal halves have a Sharpe ratio of 0.58 and a largest fall of 30.0%, against 0.52 and 31.3% for the three. Leaving out base metals lowers the Sharpe ratio to 0.44, and leaving out gold lowers it to 0.41. Over the full run, gold and base metals have a Sharpe ratio of 0.64, against the portfolio's 0.60. The broad sleeve thus takes away value from the mix, which fits its own record. It is the only sleeve with the verdict "candidate", not "paper trade", and its Sharpe ratio was −0.25 from 2016 to 2019. We did not test the mix without the broad sleeve as a unit. It is a result of hindsight, and a new unit would be a new trial.

![Figure 3](media/sleeves.svg)

**Figure 3.** Daily Sharpe ratio over bills, net, from 4 March 2008 to 15 December 2026, of the portfolio, of each mix in equal halves that leaves one sleeve out, and of each sleeve alone. The label right of each bar gives the largest fall.

## How did the portfolio fare in each era?

The portfolio's gain over gold comes from two eras out of four (Table 3). From 2008 to 2012 its Sharpe ratio was 0.81 against gold's 0.72, with a largest fall of 13.5% against 26.3%. In the slump of 2013 to 2015, it was −0.88 against gold's −0.61, and in 2016 to 2019 it was 0.42 against gold's 0.66. In those two eras, gold did better, and the base-metals sleeve also did better than the portfolio in the slump. From 2020, the portfolio's 0.85 beat each sleeve. So the mix's lead over gold is the sum of a gain in two eras and a loss in two. That is a sign of diversification, but it is not a stable lead.

**Table 3.** Daily Sharpe ratio over bills, net, by era. The span "two sleeves" is before the base-metals sleeve trades, when the broad sleeve held mostly gold.

| Era | Portfolio | Gold | Broad | Base metals | Buy and hold |
| --- | --- | --- | --- | --- | --- |
| Two sleeves, Nov 2004 to Mar 2008 | 1.13 | 1.14 | 0.77 | — | 0.99 |
| 2008–2012 | 0.81 | 0.72 | 0.65 | 0.52 | 0.13 |
| 2013–2015 | −0.88 | −0.61 | −1.20 | −0.51 | −1.41 |
| 2016–2019 | 0.42 | 0.66 | −0.25 | 0.43 | 0.44 |
| 2020–2026 | 0.85 | 0.64 | 0.58 | 0.75 | 0.64 |

Before 2008 the portfolio was almost all gold, and its Sharpe ratio, 1.13, was the same as gold's, 1.14. Those 3.3 years of the full run thus add nothing to the test against gold, which is why we also report the span from 2008.

## Discussion

The portfolio is a lower-risk version of its gold sleeve, with a Sharpe ratio that is the same within the error of the test. It holds a third in gold, which gives close to half of its return. Its other two sleeves lower the volatility from 17.9% to 11.7%. They add a return that is positive in the point estimate, but not significant. That answers the question of #3235: on the evidence of 22 years, the mix does not add value over its gold sleeve that a test can show. Its value to an investor who wants less risk than gold is real. But the same investor could hold the gold sleeve at 65% with the rest in bills, and that book had a smaller fall over the same years.

The verdict "paper trade" is thus a verdict against buy and hold of the five funds, not against gold. Buy and hold of the funds is a weak benchmark here, because it holds energy and agriculture through the slumps of 2008 and 2014 to 2015, and its Sharpe ratio is 0.31. The portfolio's Sharpe ratio is 0.29 above that of buy and hold, and the gold sleeve's alone is 0.27 above it. The project's rule compares a unit with buy and hold of its own tickers, and by that rule the verdict is correct. But the portfolio does not show that the mix is better than its best part.

There are two other ways to read the results. First, the lead after 2020 could be the start of a real gain, as the base-metals sleeve's out-of-sample record suggests. Its alpha over gold then is twice that of the full run. Second, the lead could come from the fall of gold in 2026, after its rally of 2025. A paper trade cannot tell these apart in a few years.

**What could make it fail.** The capacity of the portfolio is large: its funds are liquid, and it trades weekly at a turnover of 0.017 a day. Crowding is a small risk, because the signals are public macro series with no clear crowd of traders. The main risks are three. The first is a long, slow fall of all commodities, as in 2013 to 2015, in which none of the three signals fires. The second is a change in the link between real yields and gold. The gold sleeve's paper reports that its gain comes from two episodes, and that the author who set the level of 0.5 point knew of the shocks of 2013 and 2022. The third is a change in how the funds are taxed for a UK investor. The gold sleeve's paper reports that the UK tax on each exit takes that sleeve's daily gap over gold held. It takes all of it because `GLD` became an HMRC reporting fund only in October 2011, so earlier gains are taxed as income. A result that would refute the claim of the thesis is a live Sharpe ratio, over a paper trade of several years, below that of the gold sleeve run on the same days, with a larger fall at matched risk.

**What paper trading must show.** [How Long Must a Paper Trade Run?](../paper-trading-length/README.md) finds that a test of a positive annual Sharpe ratio $S$, at a one-sided 5% level with 80% power, needs about $6.18/S^2$ years. At the record's Sharpe ratio of 0.63 that is 15.7 years, and at the monthly ratio from 2008, 0.58, it is 18.4 years. If the live ratio is half the monthly ratio from 2008, it is 73.4 years. A test of the lead over gold needs much more. The bootstrap error of the monthly difference from 2008, scaled to one year, is 0.67. At a lead of 0.09, a test with the same level and power needs about 383 years. A paper trade thus cannot test either the Sharpe ratio or the lead over gold in a useful time. It should instead check three things for two to three years. First, the costs and the tax of the live trades must stay near the model's. Second, each sleeve must leave the market on its own signal as the rule says. Third, the portfolio must track the gold sleeve at the same risk, or do better. Unless the third holds, a live book of gold and bills is the simpler choice.

## Limitations

- **Selection on known results.** The author of the thesis chose each sleeve from 43 weekly and monthly commodity strategies, by its recorded verdict on the same sample. So the DSR of 0.998 over one trial understates the search. A portfolio cannot yet name a family that would count these trials (#1554). The base-metals sleeve's own paper reports that four sibling rules were rejected, which lowers its DSR after 2020 from 0.981 to 0.871.
- **Short spans.** The span of all three sleeves is 18.8 years, and the out-of-sample span is 7 years. The first 3.3 years are almost all gold.
- **Shared tickers.** `GLD` is in the gold and broad sleeves, and `DBB` in the broad and base-metals sleeves. The mix is thus less diverse than three parts of the market suggest.
- **The yardsticks at matched risk.** Gold scaled down and the portfolio scaled up use the volatility of the whole span, which no one knew in advance. The portfolio scaled up borrows at the bill rate with no cost.
- **The block length.** The interval and the studentised test both use one block length for each frequency. We did not calibrate it with the algorithm of Ledoit and Wolf (2008), and another length would move the p-values. No p-value is below 0.30, so another length is unlikely to change the conclusion.
- **The equal-half mixes.** The two-sleeve mixes are means of the sleeves' returns alone, with no costs of rebalance between the sleeves. The same mean of the three sleeves tracks the portfolio with a correlation of 0.982.

## Conclusion

Three commodity strategies in equal thirds had a Sharpe ratio over bills of 0.60 from 2004 to 2026, against 0.31 for buy and hold of their funds, and a largest fall of 31.3% against 55.7%. That earns the verdict "paper trade". But the mix does not show value over its gold sleeve, which had a Sharpe ratio of 0.58. The gain over gold is 0.02, with a 95% interval of −0.22 to +0.25. At the portfolio's risk, gold alone had the smaller fall, because all three parts of the market fell together from 2013 to 2015. The broad sleeve takes away value, and the mix of gold and base metals alone did better. Its largest gain over gold is after 2020, in seven years that the base-metals rule did not see, and that gain also is within the error of the test. A paper trade should run for two to three years as a check of costs, signals and the tracking of gold at the same risk. The portfolio should not go live unless it does better than gold at the same risk.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2012). *Leverage aversion and risk parity*. Financial Analysts Journal, 68(1), 47–59. [doi.org/10.2469/faj.v68.n1.1](https://doi.org/10.2469/faj.v68.n1.1).
- Barsky, R., Epstein, C., Lafont-Mueller, A., & Yoo, Y. (2021). *What drives gold prices?* Chicago Fed Letter, No. 464. [doi.org/10.21033/cfl-2021-464](https://doi.org/10.21033/cfl-2021-464).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Gorton, G., & Rouwenhorst, K. G. (2006). *Facts and fantasies about commodity futures*. Financial Analysts Journal, 62(2), 47–68. [doi.org/10.2469/faj.v62.n2.4083](https://doi.org/10.2469/faj.v62.n2.4083).
- Kritzman, M., Page, S., & Turkington, D. (2010). *In defense of optimization: The fallacy of 1/N*. Financial Analysts Journal, 66(2), 31–39. [doi.org/10.2469/faj.v66.n2.6](https://doi.org/10.2469/faj.v66.n2.6).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Reproduce

The backtest and its record come from one run, so the ledger counts one trial:

```bash
uv run python scripts/backtest_portfolios.py --only commodities-weekly-three-sleeves-equal
```

The results and the figures come from the record alone, with seed 0 for the bootstrap:

```bash
uv run python scripts/commodities_three_sleeves_study.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_papers.py tests/test_unit_papers.py tests/test_paper_figures.py -q
```

The study writes `papers/commodities-weekly-three-sleeves-equal/results.jsonl`. Its rows with `kind` set to `record`, `span`, `versus gold`, `contributions`, `episode`, `year` and `paper trade` hold every number in the text. The `path` rows hold the monthly wealth of Figure 1. Claude (Anthropic) chose the portfolio's sleeves, wrote its thesis, ran its backtest, and wrote this paper and its study from the record.

### Calendar years

**Table 4.** Net return by calendar year. The base-metals sleeve holds bills until 4 March 2008, so before 2008 its column is the bill rate.

| Year | Portfolio | Gold | Broad | Base metals | Buy and hold | Bills |
| --- | --- | --- | --- | --- | --- | --- |
| 2004, from 11-19 | −1.6% | −2.5% | −2.5% | +0.3% | −1.3% | +0.3% |
| 2005 | +10.8% | +17.8% | +11.4% | +3.2% | +17.8% | +3.2% |
| 2006 | +20.6% | +22.5% | +34.1% | +4.9% | +20.2% | +4.9% |
| 2007 | +12.5% | +30.5% | +3.4% | +4.6% | +20.0% | +4.6% |
| 2008 | +8.8% | +18.9% | +4.0% | −13.7% | −25.6% | +1.5% |
| 2009 | +42.9% | +24.0% | +23.1% | +92.4% | +38.2% | +0.2% |
| 2010 | +18.2% | +29.6% | +24.2% | −1.4% | +27.6% | +0.1% |
| 2011 | +2.4% | +9.6% | +0.3% | −4.2% | −5.7% | +0.1% |
| 2012 | +5.2% | +6.6% | +5.1% | +3.4% | +3.7% | +0.1% |
| 2013 | −11.7% | −18.1% | −9.2% | −9.2% | −17.9% | +0.1% |
| 2014 | −4.9% | −2.2% | −10.9% | +1.4% | −14.1% | +0.0% |
| 2015 | −9.5% | −10.7% | −12.8% | −12.4% | −20.0% | +0.1% |
| 2016 | +13.1% | +8.0% | +5.3% | +21.4% | +14.5% | +0.3% |
| 2017 | +8.1% | +12.8% | −0.6% | +7.2% | +9.4% | +0.9% |
| 2018 | −6.0% | −1.9% | −7.9% | −1.8% | −10.4% | +2.0% |
| 2019 | +3.4% | +17.9% | +0.3% | −0.4% | +10.3% | +2.1% |
| 2020 | +17.8% | +19.2% | +18.1% | +11.5% | +11.7% | +0.4% |
| 2021 | +9.9% | −4.1% | +9.5% | +16.6% | +16.9% | +0.0% |
| 2022 | +4.2% | +8.5% | −7.0% | +18.7% | +5.5% | +2.0% |
| 2023 | +3.9% | +12.7% | −6.0% | +5.2% | +1.6% | +5.2% |
| 2024 | +16.2% | +26.7% | +9.1% | +13.2% | +18.4% | +5.2% |
| 2025 | +36.1% | +63.7% | +35.1% | +16.1% | +38.5% | +4.2% |
| 2026, to 12-15 | +2.1% | −14.7% | +17.3% | +3.7% | +1.6% | +3.7% |

### The worst falls

**Table 5.** The worst daily fall of each series from 4 March 2008: its depth, its peak, its trough and the day that it recovered.

| Series | Depth | Peak | Trough | Recovered |
| --- | --- | --- | --- | --- |
| Portfolio | 31.3% | 2012-02-28 | 2015-12-17 | 2021-01-05 |
| Gold sleeve | 37.8% | 2011-08-22 | 2015-12-17 | 2020-07-08 |
| Broad sleeve | 44.9% | 2012-09-14 | 2020-03-10 | 2025-12-11 |
| Base-metals sleeve | 31.6% | 2012-03-01 | 2016-01-12 | 2018-10-02 |
| Buy and hold | 55.7% | 2011-04-29 | 2020-03-18 | 2024-10-22 |

## Addenda

### 2026-12-27

**The three Invesco funds now pay a quoted spread from 2024 (#4485).** The backtest charged DBA, DBB and DBE a spread estimated from their daily ranges, which is mostly volatility. From 2024-01-01 they now pay 4, 5 and 24 basis points, Invesco's 30-day medians on 2026-12-24. Before 2024 the estimate stays. In the portfolio's rerun as of the same time, the net Sharpe ratio is 0.617, not 0.613, the deflated Sharpe ratio stays 0.998, and the verdict is still "candidate". The run behind this paper is older than the harness's price impact (#3492), so the rerun also holds that and other later changes. The other figures in this paper keep the runs that they came from.
