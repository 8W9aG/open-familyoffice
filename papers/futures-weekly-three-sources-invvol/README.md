# Three Weekly Futures Sources Under Inverse-Volatility Weights: A Book That Is Mostly Its Risk-Parity Sleeve

A portfolio holds three weekly futures strategies, each with its own source of return, and weights them by the inverse of their recent volatility. One strategy is a levered risk-parity book of stock, bond, gold and copper futures. One holds S&P 500 futures while large speculators lean long, and one holds euro futures with the speculators at their extremes. From August 2000 to December 2026, net of costs and before UK tax, the portfolio earned 7.7% a year with 9.2% volatility, a Sharpe ratio over bills of 0.64 and a largest fall of 30.5%. Buy and hold of its seven futures had a Sharpe ratio of 0.42 and a largest fall of 51.7%, and the evaluator gives the portfolio the verdict "paper trade". The thesis claimed a Sharpe ratio at or above that of the same three sleeves in equal capital, and a largest fall at least 5 points smaller. The first half held by a margin within the error of the test, and the second half failed: equal capital fell 21.1% at worst. We ask whether the mix adds value over its risk-parity sleeve, which took 64% of the weight and gave 71% of the return. It does not. The portfolio's Sharpe ratio is 0.05 below the sleeve's, with a 95% interval of −0.25 to +0.15. At the portfolio's risk, the sleeve alone fell 28.7% at worst, against the portfolio's 30.5%. The largest fall of both came in 2022, when the levered sleeve lost 26%. We suggest that the rule held that sleeve at a large weight because the sleeve never sits in bills and its volatility target keeps it quiet. A paper trade can test the portfolio's Sharpe ratio in about 15 years, but it cannot test any lead over the sleeve in a useful time.

**Status:** Preprint. Work left: #1554 (a family trial count for portfolios, which would deflate the choice of sleeves).

## Note of 20 December 2026

From protocol version 14 (#3583), the check "excess after costs and tax" tests the gap of the Sharpe ratios on returns compounded by calendar month. It passes only when a one-sided test finds the gap above 0 at the 10% level. Before, any gap per period above 0 passed. On the rerun at the record's time, the portfolio's monthly Sharpe ratio over the bills, after costs and before tax, beats its benchmark's by 0.046, with a one-sided p-value of 0.16 over 317 months. So its verdict is now *candidate*. Its other checks still pass. The rerun reads futures prices that the provider has revised since the record, so its series differ a little from those in the text. The text below gives the record of the earlier protocol.

## Introduction

A portfolio of strategies must decide how much capital each strategy gets. Weights in inverse proportion to each strategy's volatility are a common answer, because they need no estimate of mean returns. Maillard et al. (2010, [review](../../docs/literature/equal-risk-contribution.md)) show that such weights give each holding an equal share of the risk when all pairs of holdings have the same correlation. Estimates of mean returns are noisy, and Kan and Zhou (2007, [review](../../docs/literature/parameter-uncertainty-kan-zhou.md)) show that their error can cost an optimised portfolio more than the optimiser gains. A rule that reads only volatilities avoids that error. It has its own weakness, however: a strategy that is quiet in the recent past takes a large weight, whether or not it is safe in a crash.

This paper studies one recorded portfolio of this repository, `futures-weekly-three-sources-invvol`, whose page is [portfolios/futures-weekly-three-sources-invvol.html](https://open-familyoffice.com/portfolios/futures-weekly-three-sources-invvol.html). Its recorded backtest has the verdict "paper trade", the verdict that lets a unit run forward on live data with no money at risk. By the project's rule (#1846), each strategy or portfolio with that verdict gets a paper. The paper states the claim, the mechanism, the sources, the test, the results, the ways that the unit can fail, and what a paper trade must show. The portfolio's thesis expected a Sharpe ratio above that of equal capital in the same three sleeves, and a smaller largest fall. The record shows the first by a small margin and the reverse of the second. Its own write-up thus marks the thesis as refuted, although the evaluator, which compares the portfolio with buy and hold, gives it the verdict "paper trade".

Our contributions are:

- A paired test of the portfolio against its risk-parity sleeve alone, and against equal capital in its three sleeves, on daily and monthly returns, over the full run and the years after the members' sources.
- Comparisons at matched risk, and regressions that ask whether the other two sleeves earn a return that the risk-parity sleeve does not explain.
- An account of the portfolio's largest fall, in 2022, sleeve by sleeve.
- Each sleeve's weight and share of the return, and the Sharpe ratio of each sleeve by era.
- The length of paper trade that would test the portfolio's Sharpe ratio, and its lead over each reference.

The paper bears on question 13 of [the research questions](../../docs/research-questions.md): what the units with the verdict "paper trade" show.

## Related work

The weighting rule follows the inverse-volatility form of risk parity. Maillard et al. (2010) define the equal-risk-contribution portfolio and show that its volatility lies between that of the minimum-variance portfolio and that of equal weights. Inverse-volatility weights are its special case when all correlations are equal. The three sleeves here do not have equal correlations: two of them share the S&P 500 future, and the third is close to uncorrelated with both. So the rule gives equal risk only in an approximate sense. DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) find that, out of sample, optimised weights rarely beat equal weights, because the error in the estimated inputs is larger than the gain. Their result motivates the reference of equal capital that this paper uses. Kan and Zhou (2007) give the theory of the same cost of estimation error.

The largest sleeve rests on Asness et al. (2012, [review](../../docs/literature/leverage-aversion-risk-parity.md)), who argue that investors who cannot borrow overprice risky assets, so a levered book of safer assets earns more for its risk. The paper on that sleeve, [Levered Futures Risk Parity](../futures-risk-parity-commodities-vol-target/README.md), shows that its lead over buy and hold comes from 2001 to 2010, inside the source's sample. It also shows that the verdict depends on how the harness adjusts the futures at each roll. The second sleeve rests on Wang (2003), who reports that large speculators' sentiment in S&P 500 futures predicts the next move, and that hedgers' sentiment predicts its reverse. The third rests on Tornell and Yuan (2012), who report that the peaks and troughs of speculators' net positions in currency futures predict the spot rate. Wang's abstract adds that extreme sentiment gives more reliable forecasts, whereas the sleeve here holds in every week above the mean. Only the abstracts of these two papers were read, and each has an open issue for its review (#1830 and #1800). Neither paper's sample end is known here. Both smaller sleeves were rejected on their own records: the ES sleeve trailed `ES` held long, and the euro sleeve's edge was gone after 2012. They enter the portfolio as sources of diversification, not as strategies that passed alone.

The statistical tests follow the repository's standard sources. The deflated Sharpe ratio is that of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), and StepM is that of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)). The circular block bootstrap is that of Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)). Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) show that a test of two Sharpe ratios must allow for fat tails and serial correlation, and they propose a studentised bootstrap. We report its p-value beside a simpler percentile interval, as the [commodities portfolio paper](../commodities-weekly-three-sleeves-equal/README.md) does. Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)) give the standard errors of our regressions. The regression of one return on another is a spanning regression, as Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)) use it. Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) shows that the sampling error of a Sharpe ratio can be large, and that the usual annualisation holds only for independent returns. We thus report daily and monthly ratios side by side. [How Long Must a Paper Trade Run?](../paper-trading-length/README.md) gives the length of a paper trade.

## Method

**Terms.** A period's *excess return* is the net return less the return of three-month US Treasury bills (FRED series `DTB3`) in that period. The *Sharpe ratio* is the mean excess return divided by its sample standard deviation, times $\sqrt{P}$, where $P$ is the number of periods in a year ($P = 252$ for daily returns and $P = 12$ for monthly returns). The *largest fall*, or maximum drawdown, is the largest fall of the compounded wealth from its earlier peak, in percent. *Turnover* is the mean of the summed absolute changes of the weights in a period. The *cost model* charges each futures trade the commission and the spread of the harness's default venue, and two fills at each roll. The *tax regime* is that of a UK investor, who pays capital gains tax on each gain that a sale realises. The harness's tax rules do not cover short positions, and the euro sleeve sells short. So the harness takes no tax off this portfolio, and every return, ratio and fall in this paper is before tax.

A *paper trade* runs a unit forward on live data that it never saw, with no money at risk. The evaluator gives a unit one of three verdicts: rejected, candidate or paper trade. For "paper trade", the harness must catch a planted *look-ahead oracle*, a rule that reads data before they were public, which tests for *look-ahead bias*. The *deflated Sharpe ratio* (DSR) must be at least 0.95. The DSR adjusts the Sharpe ratio for the number of trials, which guards against *data snooping*, the choice of the best of many tests. StepM must reject zero alpha at a family-wise error of 10%, and the unit's Sharpe ratio over bills must beat its benchmark's after costs and tax. For this portfolio, that check is before tax. *In-sample* data are data that a rule's author could see when the rule was chosen, and *out-of-sample* data are data that the author could not see.

**The portfolio.** The portfolio holds three weekly strategies, called sleeves. Each sleeve holds bills when its signal is off:

- **The risk-parity sleeve** (`futures-risk-parity-commodities-vol-target`) holds six futures: the E-mini S&P 500 (`ES`), the E-mini Nasdaq-100 (`NQ`), the 10-year and 30-year Treasury notes and bonds (`ZN`, `ZB`), gold (`GC`) and copper (`HG`). Each weight is the inverse of the future's volatility over 252 days. The book is scaled to a volatility of 10% a year, up to twice its capital, with a buffer of 10% that skips small trades.
- **The ES sentiment sleeve** (`es-speculator-sentiment`) holds `ES` long while the large speculators' net position, as a share of open interest, is above its mean over the last 156 weekly reports. The data are the CFTC's legacy Commitments of Traders reports, each read only from its release.
- **The euro extremes sleeve** (`euro-futures-speculator-extremes-weekly`) holds euro futures (`6E`) long when the same share's z-score over 156 reports is above 1, and short when it is below −1.

Let $\sigma_{i,t}$ be the standard deviation of sleeve $i$'s excess return over its last 60 bars, and let $I_{i,t}$ be 1 when the sleeve holds a position and 0 when it holds bills. The weight of sleeve $i$ is

$$
w_{i,t} = \frac{I_{i,t} / \sigma_{i,t}}{\sum_j I_{j,t} / \sigma_{j,t}}.
$$

When no sleeve holds a position, the weights are equal. The harness runs the portfolio as one book. It nets the trades of the sleeves, and it records the portfolio's net return, each sleeve's net return alone, the bills and the benchmark on the same days. The record does not keep the weights of each day. It keeps only their means.

**Data, venue and costs.** The recorded backtest (`backtests/portfolios/futures-weekly-three-sources-invvol.json`) runs from 31 August 2000 to 16 December 2026, over 6,645 trading days. Its prices are Yahoo Finance's continuous front-month futures, which the harness back-adjusts by ratio at each roll. Its other data are the CFTC's reports for `ES` and `6E`, and FRED's `DTB3`. All seven futures trade on exchanges of the CME Group. The returns are net of costs and before UK tax. The benchmark is buy and hold of the seven futures. The sleeves start on different days: the ES sleeve first trades on 31 October 2000, the risk-parity sleeve on 5 September 2001 and the euro sleeve on 10 August 2004.

**The references.** We compare the portfolio with two references. The first is the *risk-parity sleeve alone*, as its own record shows it on the same days. The second is *fixed thirds*: the mean of the three sleeves' returns alone, which holds a third of the capital in each sleeve at all times, rebalanced each day with no cost. Fixed thirds differs from the harness's own run of equal weights, which the portfolio's write-up reports. That run had a Sharpe ratio of 0.54 and a largest fall of 21.5%, where fixed thirds has 0.57 and 21.1%. We use fixed thirds because it comes from the same record and lets each test pair the same days.

**Spans.** We report the *full run*, from 2000 to 2026, and the span *after the sources*, from 1 January 2013. The latest source of a member, Tornell and Yuan (2012), was published in 2012, so the years from 2013 are out of sample for every member's source. They are not out of sample for the choice of sleeves, which read the sleeves' full records. We also report five eras: 2000 to 2007, 2008 to 2012, 2013 to 2021, 2022, and 2023 to 2026.

**The tests.** `scripts/futures_three_sources_study.py` reads the record and compounds its returns to daily and monthly returns. Against each reference and on each span, we make three tests. The first is a paired circular block bootstrap of the difference of Sharpe ratios, the portfolio's less the reference's, with 5,000 draws and seed 0, in blocks of 63 days or 6 months. It gives a 95% percentile interval and the share of draws in which the difference is at most zero. The studentised bootstrap of Ledoit and Wolf (2008) gives a two-sided p-value for the same difference, with 4,999 draws in the same blocks.

The second test matches the risk. Let $r_p$, $r_b$ and $r_f$ be the returns of the portfolio, of the reference and of bills, and let $k = \hat\sigma(r_b - r_f) / \hat\sigma(r_p - r_f)$ be the ratio of their volatilities of excess return. The reference at the portfolio's risk, and the portfolio at the reference's risk, are

$$
r_{b,\text{matched},t} = r_{f,t} + \frac{1}{k}\left(r_{b,t} - r_{f,t}\right), \qquad r_{p,\text{matched},t} = r_{f,t} + k\left(r_{p,t} - r_{f,t}\right).
$$

Both use the volatility of the whole span, so they are yardsticks, not strategies that could trade. We test the mean of $r_{p,\text{matched},t} - r_{b,t}$ with Newey–West errors. The number of lags is $\lfloor 4(T/100)^{2/9} \rfloor$ for $T$ periods, a common rule of thumb from later work, not from Newey and West.

The third test asks whether the two smaller sleeves earn a return that the risk-parity sleeve does not explain. Let $r_{o,t}$ be the mean of the ES and euro sleeves' returns. We fit

$$
r_{o,t} - r_{f,t} = \alpha + \beta\,(r_{\text{rp},t} - r_{f,t}) + \varepsilon_t
$$

with Newey–West errors, where $r_{\text{rp}}$ is the risk-parity sleeve's return. A positive $\alpha$ means that the smaller sleeves add to the risk-parity sleeve for an investor who can choose the weights. It is not by itself a tradable edge.

**Figures.** Figure 1 moves, because its argument is about how the wealth and the falls of the portfolio and its references build up through the five eras.

## Does the portfolio pass the harness?

The portfolio passes each gate of the verdict "paper trade". The harness caught its planted look-ahead oracle. Its DSR is 1.000 over one trial, against the level of 0.95. StepM rejects zero alpha at a family-wise error of 10%. Its Sharpe ratio over bills beats the benchmark's by 0.0092 a period, although its mean excess over the benchmark is −0.000082 a period: it earns less than buy and hold, with much less risk. Its largest fall, 30.5%, is under the cap of 50%. Its mean gross exposure is 133%, it is in the market on 97.5% of days, and its turnover is 0.042 a day. Its costs take 29% of its Sharpe ratio before costs.

Table 1 gives the net results. On our estimator, the portfolio's Sharpe ratio over bills is 0.64 over the full run, against 0.42 for buy and hold. The record's own estimate, from the harness, is also 0.64, and 0.44 for buy and hold. The risk-parity sleeve alone has the highest Sharpe ratio, 0.69, and a largest fall of 30.8%, about the same as the portfolio's. Fixed thirds has the smallest fall, 21.1%, at a lower volatility of 6.7%.

**Table 1.** Net results on daily returns, after costs and before UK tax. Sharpe ratios are over bills and annualised with $\sqrt{252}$.

| Net | A year | Volatility | Sharpe ratio | Largest fall |
| --- | --- | --- | --- | --- |
| **Full run, 31 Aug 2000 to 16 Dec 2026** | | | | |
| **Portfolio** | **+7.7%** | **9.2%** | **0.64** | **30.5%** |
| Risk-parity sleeve | +8.6% | 10.0% | 0.69 | 30.8% |
| ES sentiment sleeve | +4.1% | 13.8% | 0.22 | 55.3% |
| Euro extremes sleeve | +3.2% | 5.7% | 0.25 | 13.6% |
| Fixed thirds | +5.6% | 6.7% | 0.57 | 21.1% |
| Buy and hold | +8.3% | 19.2% | 0.42 | 51.7% |
| **After the sources, 2 Jan 2013 to 16 Dec 2026** | | | | |
| **Portfolio** | **+6.4%** | **9.6%** | **0.50** | **30.5%** |
| Risk-parity sleeve | +6.6% | 10.3% | 0.49 | 30.8% |
| ES sentiment sleeve | +7.7% | 11.0% | 0.56 | 20.9% |
| Euro extremes sleeve | +1.5% | 4.2% | −0.07 | 11.4% |
| Fixed thirds | +5.4% | 6.1% | 0.59 | 16.6% |
| Buy and hold | +4.0% | 17.0% | 0.21 | 44.9% |

The record also regresses the portfolio on six equity factors: the Fama–French five factors and momentum, from Kenneth French's data library. The alpha is 3.6% a year (standard error 1.4%), with a market loading of 0.29 and an $R^2$ of 0.37. The six factors thus explain 37% of the portfolio's variance, mostly through the market. Its lower tail is fat: the harness estimates a tail exponent of 2.98 (standard error 0.16), so errors that rely on kurtosis may not hold. That is one reason that we use a bootstrap for the tests below.

## Does the mix add value over its risk-parity sleeve?

The risk-parity sleeve dominates the portfolio. Its mean weight is 63.8%, against 17.0% for the ES sleeve and 19.2% for the euro sleeve, and it gives 70.6% of the portfolio's mean return a period. The question is thus whether the two smaller sleeves improve on the risk-parity sleeve alone. The answer is no, or not that a test can show.

Over the full run, the portfolio's Sharpe ratio is 0.05 below the risk-parity sleeve's, with a 95% interval of −0.25 to +0.15 (Figure 2, left). In 71% of the bootstrap draws the difference is at or below zero. The other spans and frequencies give differences between −0.03 and +0.02, and every interval contains zero (Table 2). No studentised p-value is below 0.67. The two series move together closely: a regression of the portfolio's excess return on the sleeve's gives a slope of 0.77 and an $R^2$ of 0.70.

![Figure 2: the portfolio's Sharpe ratio less its risk-parity sleeve's, and less fixed thirds', with bootstrap intervals](media/versus.svg)

**Figure 2.** The portfolio's Sharpe ratio over bills less that of a reference, with paired circular block-bootstrap 95% intervals (5,000 draws, blocks of 63 days or 6 months), on daily and monthly returns, over the full run and the years from 2013. Left: less the risk-parity sleeve alone. Right: less fixed thirds of the three sleeves. Every interval contains zero.

The comparison at matched risk agrees. The risk-parity sleeve is 1.08 times as volatile as the portfolio. Scaled down to the portfolio's volatility, with the rest in bills, the sleeve fell 28.7% at worst, against the portfolio's 30.5%. Scaled up to the sleeve's volatility, the portfolio fell 32.7%, against the sleeve's 30.8%. At the same risk, the portfolio earned 0.49% a year less than the sleeve ($t = -0.47$). So the two smaller sleeves lowered the risk a little, but they lowered the return in proportion, and they did not shrink the largest fall.

The spanning regression asks the question from the other side. The mean of the ES and euro sleeves has an alpha over the risk-parity sleeve of 0.62% a year ($t = 0.54$) over the full run, and 1.81% a year ($t = 1.29$) from 2013. Both point estimates are positive, which suggests that the smaller sleeves could add a little to a book that is free to weight them. Neither is significant, however, and the inverse-volatility rule gave them too little weight for a small gain to show in the portfolio.

**Table 2.** Tests of the portfolio against each reference. $\Delta\text{SR}$ is the portfolio's Sharpe ratio less the reference's, with its bootstrap 95% interval, the share of draws at or below zero, and the two-sided studentised p-value. The matched-risk columns give the largest fall of the reference at the portfolio's risk, and of the portfolio at the reference's risk. For the risk-parity sleeve, $\alpha$ is the annual alpha of the mean of the two smaller sleeves over it, with its Newey–West $t$.

| Reference, frequency, span | $\Delta\text{SR}$ (95% interval) | Share $\le 0$ | Studentised $p$ | Fall of reference at portfolio's risk | Fall of portfolio at reference's risk | $\alpha$ ($t$) |
| --- | --- | --- | --- | --- | --- | --- |
| Risk parity, daily, 2000–2026 | −0.05 (−0.25 to +0.15) | 0.71 | 0.68 | 28.7% | 32.7% | +0.62% (0.54) |
| Risk parity, daily, 2013–2026 | +0.02 (−0.23 to +0.28) | 0.45 | 0.91 | 28.8% | 32.6% | +1.81% (1.29) |
| Risk parity, monthly, 2000–2026 | −0.03 (−0.23 to +0.17) | 0.64 | 0.79 | 26.2% | 32.2% | +0.77% (0.80) |
| Risk parity, monthly, 2013–2026 | −0.00 (−0.23 to +0.26) | 0.51 | 1.00 | 28.1% | 30.1% | +1.66% (1.46) |
| Fixed thirds, daily, 2000–2026 | +0.07 (−0.14 to +0.26) | 0.28 | 0.48 | 29.1% | 22.7% | |
| Fixed thirds, daily, 2013–2026 | −0.09 (−0.32 to +0.14) | 0.78 | 0.45 | 25.4% | 20.3% | |
| Fixed thirds, monthly, 2000–2026 | +0.02 (−0.18 to +0.24) | 0.44 | 0.82 | 28.3% | 19.7% | |
| Fixed thirds, monthly, 2013–2026 | −0.11 (−0.32 to +0.14) | 0.81 | 0.42 | 25.3% | 18.6% | |

## Do inverse-volatility weights beat equal capital?

The thesis claimed that inverse-volatility weights would give a Sharpe ratio at or above that of equal capital in the same three sleeves, and a largest fall at least 5 points smaller. On the Sharpe ratio, the portfolio leads fixed thirds by 0.07 over the full run, with an interval of −0.14 to +0.26 (Figure 2, right). The harness's own run of equal weights gives a lead of 0.10. Neither is significant: the studentised p-value of the first is 0.48. From 2013 the sign reverses: fixed thirds leads by 0.09 on daily returns and by 0.11 on monthly returns. The largest fall goes the other way from the claim. The portfolio fell 30.5% at worst, and fixed thirds 21.1%.

Part of that gap is a difference in risk, not in the rule. Fixed thirds has a volatility of 6.7%, against the portfolio's 9.2%, because it keeps a third of its capital in each gated sleeve, and those sleeves hold bills about half the time. The ES sleeve holds bills on 49% of the days from 2004, and the euro sleeve on 57%. The portfolio gives a sleeve in bills no weight, so it keeps its capital at work, mostly in the risk-parity sleeve. At the portfolio's risk, fixed thirds fell 29.1% at worst, close to the portfolio's 30.5%. At equal risk, the two rules thus differ by little on both counts. The thesis's margin of 5 points was a claim about the weights, but the record shows mostly a difference in the exposure.

## What caused the largest fall?

The portfolio's largest fall ran from 27 December 2021 to 20 October 2022, and it recovered on 16 October 2025. Over the fall, the portfolio lost 30.5%, the risk-parity sleeve 30.3%, the ES sleeve 17.3% and the euro sleeve 0.7% (Figure 3). Fixed thirds lost 16.6%, and buy and hold 22.4%. In the calendar year 2022, the portfolio lost 26.3% and the risk-parity sleeve 26.2%.

![Figure 3: each series' return over the portfolio's largest fall, with the sleeves' mean weights](media/slump.svg)

**Figure 3.** Net return from the portfolio's peak on 27 December 2021 to its trough on 20 October 2022, in percent. The label right of each sleeve gives its mean weight in the portfolio over the whole record.

The record does not keep the daily weights, so the cause that we give here is a hypothesis that the record fits, not a measured result. That sleeve levers a book of stocks, bonds and metals to a volatility of 10%. Its volatility target holds the sleeve's own volatility near 10%, so the portfolio's rule sees a quiet sleeve and gives it a large weight. The sleeve is quiet because it is levered on assets whose falls offset each other, not because a loss is unlikely. Campbell et al. (2017, [review](../../docs/literature/campbell-sunderam-viceira-bonds.md)) show that the covariance of bond and stock returns changes over time and can turn positive, as it was in the early 1980s. Their sample ends in 2014. If both legs fell together in 2022, the sleeve's leverage would turn that into a large loss, and the sleeve lost 30.3% over the fall. The euro sleeve, which hardly lost, had too little weight to offset it. The weighting rule reads only the last 60 bars, so it could not see that the sleeve's quiet might come from a correlation between stocks and bonds that could change.

The same fall dominates the span after the sources. Without 2022, the portfolio's daily Sharpe ratio is 1.00 from 2013 to 2021 and 0.50 from 2023 to 2026 (Table 3). The eras also show where each sleeve earned. The risk-parity sleeve led from 2000 to 2012. The ES sleeve, which lost from 2000 to 2012, earned a Sharpe ratio of 0.89 from 2013 to 2021. The euro sleeve earned a Sharpe ratio of about 0.5 up to 2012, and close to zero or less after it.

**Table 3.** Daily Sharpe ratio over bills, net, by era.

| Era | Portfolio | Risk-parity sleeve | ES sentiment sleeve | Euro extremes sleeve | Fixed thirds | Buy and hold |
| --- | --- | --- | --- | --- | --- | --- |
| 2000–2007 | 0.77 | 1.08 | −0.17 | 0.52 | 0.72 | 0.80 |
| 2008–2012 | 0.87 | 0.76 | 0.05 | 0.51 | 0.48 | 0.39 |
| 2013–2021 | 1.00 | 0.87 | 0.89 | 0.02 | 1.02 | 0.16 |
| 2022 | −2.18 | −2.22 | −1.12 | −0.70 | −1.99 | −0.81 |
| 2023–2026 | 0.50 | 0.61 | 0.55 | −0.21 | 0.62 | 0.55 |

![Figure 1: growth of 1 and fall from peak for the portfolio, the risk-parity sleeve, fixed thirds and buy and hold](media/wealth.svg)

**Figure 1.** Month-end growth of 1 (top) and fall from peak (bottom), net, from August 2000 to December 2026, for the portfolio, the risk-parity sleeve alone, fixed thirds of the three sleeves and buy and hold. The figure builds up era by era. The portfolio and the risk-parity sleeve track each other closely, and both set their largest fall in 2022.

## Why the sleeves combine, and what each one adds

The three sleeves do have different sources of return. From August 2004, when all three trade, the euro sleeve's excess return has a correlation of −0.06 with the risk-parity sleeve's and −0.10 with the ES sleeve's. The ES sleeve and the risk-parity sleeve have a correlation of 0.38, because both hold `ES`. On the evidence of these correlations, the euro sleeve is the best diversifier of the three.

Diversification is not enough when one member's Sharpe ratio is much higher than the others'. With three sleeves at equal risk and correlations near zero, the portfolio's Sharpe ratio would be about the sum of the three Sharpe ratios divided by $\sqrt{3}$. With the full-run ratios of 0.69, 0.22 and 0.25, that is 0.67, below the risk-parity sleeve's 0.69. The thesis made the same calculation and expected the portfolio to fall below its best member. So the mix could only beat the sleeve if the smaller sleeves earned more than their records show, or if they cut the largest fall. They did neither: the ES sleeve lost with the risk-parity sleeve in 2022, and the euro sleeve's gains ended after 2012.

The sleeves' shares of the return follow their weights. The risk-parity sleeve gave 70.6% of the mean return a period, the ES sleeve 17.7% and the euro sleeve 11.7%. Each smaller sleeve thus earned a little less than its share of the capital.

## Discussion

The portfolio is a version of its risk-parity sleeve with a little less risk and a Sharpe ratio that is the same within the error of the test. Its other two sleeves have their own sources of return, and the euro sleeve is uncorrelated with the rest. But the inverse-volatility rule gave the largest weight to the sleeve with the highest Sharpe ratio and the most hidden risk. That answers the question of #3324: on the evidence of 26 years, the mix does not add value over its risk-parity sleeve that a test can show. An investor who wanted the portfolio's risk could have held the risk-parity sleeve at 93% of its capital, with the rest in bills, and that book had a smaller largest fall.

The verdict "paper trade" is thus a verdict against buy and hold of the seven futures, not against the best sleeve. Buy and hold is a weak benchmark here, because it holds the stock futures through 2008 and holds the bond futures unlevered. The project's rule compares a unit with buy and hold of its own tickers, and the verdict follows that rule. But the portfolio does not show that its weights or its smaller sleeves are better than its largest part.

There are two other ways to read the results. First, the smaller sleeves could add value that a longer record would show. The spanning alpha of 1.81% a year from 2013 points that way, and the ES sleeve's record since 2013 is close to the risk-parity sleeve's. Second, the risk-parity sleeve's lead could be a feature of the years before 2010, which its own paper shows. From 2013, the portfolio and the sleeve have Sharpe ratios of 0.50 and 0.49, and fixed thirds has 0.59. On that reading, equal capital was the better rule after the sources, because it gave less weight to the levered sleeve before 2022. A paper trade cannot tell these apart in a few years.

**What could make it fail.** The capacity of the portfolio is large: its futures are among the most liquid in the world, and it trades weekly at a turnover of 0.042 a day. Crowding may be a risk for the risk-parity sleeve, if other levered risk-parity books sell at the same time. We have no source that measures this, so it is a conjecture. The main risks are three. The first is another year like 2022, in which stocks and bonds fall together and the inverse-volatility rule holds the levered sleeve at a large weight. The second is a change in the CFTC's reports, which the two smaller sleeves read. A change of the report's form or of its release day would change both signals. The third is a change in how the futures are taxed or margined for a UK investor. A result that would refute the use of this portfolio over its largest sleeve is this: over a paper trade of several years, a live Sharpe ratio below that of the risk-parity sleeve on the same days. A larger fall at matched risk would add to that evidence.

**What paper trading must show.** [How Long Must a Paper Trade Run?](../paper-trading-length/README.md) finds that a test of a positive annual Sharpe ratio $S$, at a one-sided 5% level with 80% power, needs about $6.18/S^2$ years. At the record's Sharpe ratio of 0.64 that is 14.9 years, and at the monthly ratio of the full run, 0.67, it is 13.9 years. At the monthly ratio from 2013, 0.50, it is 24.8 years, and if the live ratio is half the full run's, it is 55.5 years. A test of a lead over either reference needs far more. The bootstrap error of the monthly difference over the risk-parity sleeve, scaled to one year, is 0.53. Even at a true lead of 0.03, the size of the full run's monthly difference, a test with the same level and power needs about 1,755 years. A paper trade thus cannot test the Sharpe ratio or a lead in a useful time. It should instead check three things for two to three years. First, the costs, the rolls and the tax of the live trades must stay near the model's. Second, each sleeve must trade on its own signal as the rule says, including the CFTC reports on their release days. Third, the portfolio must track the risk-parity sleeve at the same risk, or do better. Unless the third holds, a live book of the risk-parity sleeve and bills is the simpler choice.

## Limitations

- **No tax on gains.** The returns and the verdict are before UK tax, because the harness's tax rules do not cover the euro sleeve's shorts. Tax would lower the portfolio's return, and we did not measure by how much.
- **Selection on known results.** The author of the thesis chose each sleeve as the best weekly futures member of its family, with a recorded Sharpe ratio of at least 0.20, from 23 weekly futures strategies, on the same sample. The line of 0.20 was set with the results known. So the DSR of 1.000 over one trial understates the search. A portfolio cannot yet name a family that would count these trials (#1554).
- **The member sources are read only in part.** Only the abstracts of Wang (2003) and Tornell and Yuan (2012) were read, and their sample ends are not known (#1830, #1800). The span from 2013 is after their publication, not after their samples.
- **The record keeps no daily weights.** We report the mean weights from the record. We could not test how the weights moved before 2022, which is the mechanism that the paper proposes for the fall. A rebuild of the weights from the sleeves' returns tracks the portfolio with a correlation of 0.97 only, so we did not use it.
- **Fixed thirds is not the harness's run.** Fixed thirds has no costs of rebalance between the sleeves, and the harness's own run of equal weights gives a Sharpe ratio of 0.54 where fixed thirds gives 0.57.
- **The yardsticks at matched risk.** They use the volatility of the whole span, which no one knew in advance, and they borrow at the bill rate with no cost.
- **The block length.** The interval and the studentised test both use one block length for each frequency. We did not calibrate it with the algorithm of Ledoit and Wolf (2008), and another length would move the p-values. No p-value is below 0.42, so another length is unlikely to change the conclusion.
- **Futures data.** Every contract is Yahoo's continuous front month, back-adjusted by the harness. The risk-parity sleeve's paper shows that its verdict depends on the roll adjustment.

## Conclusion

Three weekly futures strategies under inverse-volatility weights had a Sharpe ratio over bills of 0.64 from 2000 to 2026, against 0.42 for buy and hold of their futures, and a largest fall of 30.5% against 51.7%. That earns the verdict "paper trade". But the mix does not show value over its risk-parity sleeve, which took 64% of the weight and had a Sharpe ratio of 0.69. The difference is −0.05, with a 95% interval of −0.25 to +0.15. At the portfolio's risk, the sleeve alone had the smaller fall. The thesis's claim against equal capital failed on the largest fall, because the rule held the levered sleeve at a large weight into 2022, when stocks and bonds fell together. A paper trade should run for two to three years as a check of costs, signals and the tracking of the risk-parity sleeve at the same risk. The portfolio should not go live unless it does better than that sleeve at the same risk.

## References

- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2012). *Leverage aversion and risk parity*. Financial Analysts Journal, 68(1), 47–59. [doi.org/10.2469/faj.v68.n1.1](https://doi.org/10.2469/faj.v68.n1.1).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Campbell, J. Y., Sunderam, A., & Viceira, L. M. (2017). *Inflation bets or deflation hedges? The changing risks of nominal bonds*. Critical Finance Review, 6(2), 263–301. [doi.org/10.1561/104.00000043](https://doi.org/10.1561/104.00000043).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Kan, R., & Zhou, G. (2007). *Optimal portfolio choice with parameter uncertainty*. Journal of Financial and Quantitative Analysis, 42(3), 621–656. [doi.org/10.1017/S0022109000004129](https://doi.org/10.1017/S0022109000004129).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Maillard, S., Roncalli, T., & Teïletche, J. (2010). *The properties of equally weighted risk contribution portfolios*. The Journal of Portfolio Management, 36(4), 60–70. [Working paper](http://www.thierry-roncalli.com/download/erc.pdf).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Tornell, A., & Yuan, C. (2012). *Speculation and hedging in the currency futures markets: Are they informative to the spot exchange rates*. Journal of Futures Markets, 32(2), 122–151. [RePEc](https://ideas.repec.org/a/wly/jfutmk/v32y2012i2p122-151.html).
- Wang, C. (2003). *Investor sentiment, market timing, and futures returns*. Applied Financial Economics, 13(12), 891–898. [doi.org/10.1080/0960310032000129653](https://doi.org/10.1080/0960310032000129653).

## Appendices

### Reproduce

The backtest and its record come from one run, so the ledger counts one trial:

```bash
uv run python scripts/backtest_portfolios.py --pull --only futures-weekly-three-sources-invvol
```

The results and the figures come from the record alone, with seed 0 for the bootstrap:

```bash
uv run python scripts/futures_three_sources_study.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_papers.py tests/test_unit_papers.py tests/test_paper_figures.py -q
```

The study writes `papers/futures-weekly-three-sources-invvol/results.jsonl`. Its rows with `kind` set to `record`, `span`, `versus`, `sleeves`, `episode`, `slump`, `year` and `paper trade` hold every number in the text. The `path` rows hold the monthly wealth of Figure 1. Claude (Anthropic) chose the portfolio's sleeves, wrote its thesis, ran its backtest, and wrote this paper and its study from the record.

### Calendar years

**Table 4.** Net return by calendar year. Before a sleeve's first trade, its column is the bill rate.

| Year | Portfolio | Risk-parity sleeve | ES sentiment sleeve | Euro extremes sleeve | Fixed thirds | Buy and hold | Bills |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2000 | −1.2% | +2.0% | −4.4% | +2.0% | −0.0% | −4.5% | +2.0% |
| 2001 | +10.0% | +6.7% | +13.8% | +3.6% | +8.2% | −15.8% | +3.6% |
| 2002 | +2.2% | +10.0% | −8.1% | +1.6% | +1.2% | +17.5% | +1.6% |
| 2003 | +14.1% | +21.9% | −3.8% | +1.0% | +5.9% | +39.9% | +1.0% |
| 2004 | +8.9% | +12.0% | −3.9% | +6.4% | +4.8% | +23.2% | +1.4% |
| 2005 | +9.5% | +12.0% | +2.0% | +11.5% | +8.6% | +30.9% | +3.2% |
| 2006 | +16.0% | +14.4% | +11.1% | +8.2% | +11.4% | +29.5% | +4.9% |
| 2007 | +13.1% | +18.3% | +3.2% | +5.1% | +8.8% | +22.4% | +4.6% |
| 2008 | −10.9% | −9.1% | −37.7% | +6.4% | −13.8% | −31.4% | +1.5% |
| 2009 | +16.7% | +10.1% | +26.9% | +1.4% | +13.3% | +66.6% | +0.2% |
| 2010 | +19.4% | +19.9% | +3.0% | +11.1% | +11.7% | +28.6% | +0.1% |
| 2011 | +11.8% | +12.1% | +12.8% | +3.1% | +9.6% | −8.7% | +0.1% |
| 2012 | +6.9% | +9.4% | +1.9% | +3.3% | +5.1% | +4.9% | +0.1% |
| 2013 | +7.5% | −1.3% | +32.3% | −3.1% | +8.4% | −19.4% | +0.1% |
| 2014 | +5.6% | +13.9% | −3.8% | −1.5% | +2.8% | −9.9% | +0.0% |
| 2015 | −7.0% | −6.3% | +1.2% | −3.1% | −2.6% | −20.2% | +0.1% |
| 2016 | +8.4% | +7.1% | +3.7% | −0.4% | +3.6% | +12.0% | +0.3% |
| 2017 | +20.5% | +23.1% | +19.8% | +12.3% | +18.4% | +24.6% | +0.9% |
| 2018 | −6.0% | −4.1% | −3.2% | −2.3% | −2.9% | −12.0% | +2.0% |
| 2019 | +25.5% | +24.8% | +19.0% | +1.9% | +15.0% | +16.4% | +2.1% |
| 2020 | +27.3% | +23.6% | +7.2% | +4.4% | +11.7% | +30.3% | +0.4% |
| 2021 | +9.8% | +7.1% | +13.1% | −1.5% | +6.2% | +9.5% | +0.0% |
| 2022 | −26.3% | −26.2% | −16.2% | +0.1% | −14.4% | −15.0% | +2.0% |
| 2023 | +10.5% | +12.9% | +17.3% | +2.4% | +10.8% | +10.9% | +5.2% |
| 2024 | +8.2% | +10.1% | +11.1% | +6.2% | +9.3% | +15.6% | +5.2% |
| 2025 | +15.3% | +21.6% | +7.2% | −0.7% | +9.4% | +51.0% | +4.2% |
| 2026 | +2.7% | −1.2% | +7.3% | +7.0% | +4.5% | −10.8% | +3.7% |

The record starts on 31 August 2000, so the row for 2000 covers four months, and the row for 2026 ends on 16 December.
