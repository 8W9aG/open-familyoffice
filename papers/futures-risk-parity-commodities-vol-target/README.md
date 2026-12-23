# Levered Futures Risk Parity: A Verdict That Rests on Leverage and on the Roll Adjustment

A weekly rule holds six futures (two equity indices, two Treasury bonds, gold and copper) in inverse proportion to their volatility. It scales the book to a 10% volatility target, up to twice its capital. The thesis, from Asness et al. (2012), is that leverage-averse investors overprice risky assets, so a levered book of safer assets earns more for its risk. We test the rule from September 2001 to December 2026 on Yahoo Finance's continuous futures, back-adjusted at each roll, net of costs and UK tax. The rule earned 8.8% a year with a Sharpe ratio of 0.70, against 0.58 for buy and hold of the six futures. Its deflated Sharpe ratio over the seven trials of its family was 0.998, and the evaluator gave it the verdict "paper trade". The verdict rests on three things that the Sharpe ratio does not show. First, its unlevered twin, with the same weights, has the same Sharpe ratio (0.69) but a mean return below buy and hold's, so up to protocol version 10 it was only a "candidate". From protocol version 11 (#2948), the evaluator compares Sharpe ratios, not means, and the twin is a "paper trade" too. Second, the lead over buy and hold comes from 2001 to 2010, inside the source's sample. After 2010, the difference in Sharpe ratio is −0.02, and against buy and hold scaled to the rule's volatility, the excess is 0.3% a year (t = 0.22). Third, harness runs on the same data without the roll adjustment of the bond and index futures give the verdict "candidate". The metals' uncertain roll calendar does not change the verdict. The record supports risk parity as a sound way to hold these futures. It does not show an edge over a passive book of the same risk after 2010, and a paper trade could not show one in any useful time.

**Status:** Published 2026-12-14. Changes since are in the addenda at the end.

## Note of 14 December 2026

From protocol version 11 (#2948), the evaluator's check of the excess after costs and tax compares the Sharpe ratio over the bills with the benchmark's, not the mean return. On the rerun, this rule's Sharpe ratio beats buy and hold's by 0.0026 a period, and its verdict stays "paper trade". Its unlevered twin, `futures-risk-parity-commodities`, beats it by 0.0029 a period, and its verdict moves from "candidate" to "paper trade". So the verdict no longer rests on leverage. The other two findings of this paper, the lead that ends in 2010 and the weight of the roll adjustment, stand.

## Introduction

Risk parity holds assets so that each contributes a similar share of the portfolio's volatility. Maillard et al. (2010, [review](../../docs/literature/equal-risk-contribution.md)) show that weights in inverse proportion to each asset's volatility do this exactly only when all pairs of assets have the same correlation, and the rule in this paper uses that simple form. In practice the bond weight is large and the equity weight small, and the book is levered to reach a useful level of risk. Asness et al. (2012) give it a reason to work: investors who cannot or will not borrow hold risky assets to raise their returns, which pushes the prices of those assets up and their later returns down. An investor who can borrow should then hold more of the safer assets, and lever them. Asness et al. (2012) note that futures give leverage at an implicit cost below LIBOR, because a future posts margin and not its full value.

This paper studies a rule that puts the idea into practice in a simple form. The rule is the strategy `futures-risk-parity-commodities-vol-target`, whose page is at [strategies/futures-risk-parity-commodities-vol-target.html](https://open-familyoffice.com/strategies/futures-risk-parity-commodities-vol-target.html). Its recorded backtest gave it the verdict "paper trade". The project's rule is that each strategy with that verdict gets a paper, which states the claim, the test, the results, what could make the rule fail, and what a paper trade must show.

The verdict came with protocol version 10, which back-adjusts Yahoo's continuous futures at each roll (#2836). Before that change, the rule's verdict was "candidate". The verdict also depends on a check of the mean return over buy and hold, which a levered rule passes more easily than an unlevered one. So this paper asks three questions. Where in time does the rule's lead come from? How much of the verdict comes from leverage, and how much from the roll adjustment? And what would a paper trade have to show?

Our contributions are:

- An account of the rule's lead by period and by calendar year, with a block bootstrap of the difference in Sharpe ratio before and after the source's sample end.
- A comparison of the rule with buy and hold scaled to the rule's volatility, and with the six other trials of its family, which separates the effect of leverage from that of the weights.
- Seven runs of the project's unchanged harness on the same stored data, with the roll adjustment removed for all futures, for the metals only and for the bonds and indices only, and with the metals rolled on three other days.
- What a paper trade can and cannot show for this rule.

The paper bears on question 13 in [`docs/research-questions.md`](../../docs/research-questions.md): what the strategies with the verdict "paper trade" have found, and how far each result can be trusted.

## Related work

Asness et al. (2012, [review](../../docs/literature/leverage-aversion-risk-parity.md)) is the source that the rule names. They weight each asset class by the inverse of its volatility over three years of monthly returns, and lever the book with one constant so that its volatility matches the stock market's over the whole sample. In US stocks and Treasuries from 1926 to 2010, levered risk parity earned a Sharpe ratio of 0.53, against 0.25 for the market and 0.40 for 60/40, financed at the bill rate and before costs. The project's review notes that the leverage constant is set with hindsight, that the paper reports no costs, turnover or drawdowns, and that the broad and global samples fall mostly in the long decline of yields after 1981. The authors work at a firm that sells risk parity funds, and they say so.

This rule differs from the source in five ways. It holds futures, not cash assets. The financing cost of a future is built into its price, which the source puts below LIBOR, and the harness charges no separate spread: the record's leverage check reports financing of 0.00% of the starting capital. It rebalances weekly, with a volatility window of 252 days. It sets its leverage at each date from the book's trailing volatility, with a cap of twice its capital, and not with a constant chosen after the fact. It holds six contracts, among them gold and copper, where the source uses broad asset classes. And it pays costs and UK tax. The record starts in September 2001, so its first nine years overlap the source's samples, which end in June 2010. The harness splits at the end of 2010, so the six months after the source's samples count as before the split.

Harvey et al. (2018, [review](../../docs/literature/impact-of-volatility-targeting.md)) study volatility targeting across assets. They find that it raises the Sharpe ratio of equities and credit, through the leverage effect, but not of bonds, currencies or commodities, and that it cuts the left tail in all of them. The rule targets the volatility of the whole book, which is mostly bonds, so their results by asset suggest that the target should change the rule's risk more than its Sharpe ratio. Their test of 60/40 is closer to this rule: scaling each asset raised its Sharpe ratio from 0.80 to 0.87, and scaling the portfolio as well raised it to 0.90. In their words, the second step "essentially adjusts for time variation in the correlation between different assets". Their estimate has a half-life of 20 days, whereas this rule reads 252 days, so it adjusts to a change of correlation much later. Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)) find that a factor scaled by the inverse of its recent variance earns an alpha over the unscaled factor. Cederburg et al. (2020, [review](../../docs/literature/volatility-managed-portfolios-reply.md)) find that, across 103 strategies, such scaling helps about as often as it hurts, and that the mix built in real time usually does worse than the unscaled factor.

Koijen et al. (2018, [review](../../docs/literature/carry.md)) define the carry of a future as its return if the spot price does not change. They measure the carry of bonds on synthetic one-month futures, as the yield spread over the short rate plus the roll-down along the curve. The step from their definition to the traded Treasury contracts is ours. When a bond's carry is positive, the next contract trades below the current one, and the holder earns the gap as the contract converges. A continuous series that splices one contract after the next without adjustment records that gap as a loss at each roll. A change of the cheapest bond to deliver can also move the gap between two Treasury contracts, and we do not separate it. This is the mechanism behind the roll adjustment that this paper measures.

The evaluation follows the project's protocol. The deflated Sharpe ratio of Bailey and López de Prado (2014) adjusts the Sharpe ratio for the number of trials and for the skewness and kurtosis of returns. The StepM procedure of Romano and Wolf (2005) controls the family-wise error of the test of a zero alpha across the trials of a family. Lo (2002) shows that serial correlation changes how a Sharpe ratio scales with time. The paper on paper-trading length in this repository ([How long must a paper trade run?](../paper-trading-length/README.md)) gives the length of a forward test that can detect a given Sharpe ratio. The paper on [lean hogs when the hog-corn ratio is low](../hog-corn-ratio-low/README.md) found that a rule's edge came from untradable gaps at the rolls of Yahoo's futures, and its finding led the project to protocol version 10. This paper finds the opposite case: a rule whose verdict needed the adjustment.

## Method

**The rule.** Let $r_{i,t}$ be the daily return of future $i$ on day $t$, and let $\sigma_{i,t}$ be the standard deviation of its last 252 daily returns. Each week, the rule sets the unscaled weight of each of the six futures to

$$w_{i,t} = \frac{1/\sigma_{i,t}}{\sum_j 1/\sigma_{j,t}},$$

so the weights are long and sum to 1. It then computes $\hat\sigma_{p,t}$, the standard deviation of the last 252 daily returns of the book with those weights, as an annual figure. It scales every weight by

$$k_t = \min\left(\frac{0.10}{\hat\sigma_{p,t}},\ 2\right),$$

so that the book's trailing volatility is 10% a year, with a gross exposure of at most 2. A held weight does not change unless its new target differs from it by more than 10% of its size. This is the trading buffer, which cuts turnover. The six futures are the E-mini S&P 500 (ES), the E-mini Nasdaq-100 (NQ), the 10-year Treasury note (ZN), the 30-year Treasury bond (ZB), gold (GC) and copper (HG). The window, the target, the cap and the buffer were set before the test and are not tuned here.

**The benchmark.** The benchmark is buy and hold of the six futures in equal parts, with a gross exposure of 1. We also use buy and hold scaled to the rule's volatility: its daily return over bills is that of buy and hold times one constant, $\sigma_{\text{rule}} / \sigma_{\text{bh}} = 1.16$, plus the bill return. The constant uses the whole record, so this series is a yardstick, not a strategy. It has buy and hold's Sharpe ratio and the rule's volatility. The record's own scaled buy and hold (#837) matches the rule's mean gross exposure of 1.61 instead. A gross of 1.61 in an equal-weighted basket carries more risk than the same gross in the rule's bond-heavy book, so we do not use that series to compare returns.

**Data and venue.** The prices are Yahoo Finance's continuous front-month futures, `ES=F`, `NQ=F`, `ZN=F`, `ZB=F`, `GC=F` and `HG=F`. All six trade on regulated exchanges of the CME Group. Since protocol version 10, the harness back-adjusts each series at its rolls by ratio. On the first bar after each contract's last trading day, as the registry states it, every earlier price is scaled by that bar's open over the last close. Each roll pays two fills on its own bar. The record runs from 5 September 2001 to 11 December 2026, which gives 6,389 daily returns. Idle cash earns the three-month Treasury bill rate, FRED series `DTB3`. Each fill pays the cost model of the harness's default venue. The tax regime is the United Kingdom's, with open positions not sold at the end.

**The roll calendar of the metals.** For the equity and bond futures, the registered roll day fits Yahoo's bars well: the median overnight gap on the roll bars is 9 to 14 times that on other bars (#2836). For the metals, no roll gap stands out among the overnight moves, because their contango is small. The registry rolls gold and copper on the first bar of the contract month, a choice that rests on a small gain of gold's future against GLD on that bar (#2836). This is the weak roll calendar that the issue for this paper asks about.

**The measures.** The Sharpe ratio is the mean daily return over bills divided by its standard deviation, times $\sqrt{252}$. The return a year compounds the total return over the calendar span. The maximum drawdown is the largest fall of compounded wealth from a peak, as a share of the peak. The tables give each series net of costs and before tax, computed from the daily series in the record. The record's own summary uses the harness's estimator, which gives a Sharpe ratio of 0.70 for the rule where the daily series gives 0.71, and 0.58 for buy and hold where the daily series gives 0.57. The record's split at the source's sample end gives its Sharpe ratios on returns before bills, which makes them higher than ours before 2011, when bill rates were higher.

**The verdict.** The project's evaluator gives one of three verdicts: rejected, candidate, or paper trade. A paper trade is a forward test with no money at risk, on data that the rule has not seen, before any capital is committed. The verdict "paper trade" needs three things. The deflated Sharpe ratio over the trials of the family must be at least 0.95. StepM must reject a zero alpha at a family-wise error of 10%. The mean excess return over the benchmark, after costs and tax, must be above zero. The harness also checks the rule against a planted look-ahead oracle. Look-ahead bias is the use of information that was not public at the time of the trade. Data snooping is the search of many rules on one sample, and the trial count and the deflated Sharpe ratio adjust for it. This rule's family, `futures-risk-parity-vol-target`, has seven trials.

**The tests.** We split the record at the end of 2010, the source's sample end, as the harness does, and also show 2020 to 2026 apart. The bootstrap resamples the paired daily returns of the rule and of buy and hold in circular blocks of 63 days, 5,000 times with seed 0. The harness runs use the project's harness, unchanged, at the record's own time and with its settings, on the stored data. Each run changes only the registry's roll rule of some futures. Three runs leave all six, the metals, or the bonds and indices without adjustment. Three runs move the metals' roll one bar earlier, one bar later, or to the bar after COMEX's last trading day. Each run keeps the roll costs on the bars of the rule that it uses, and counts the family's other six trials from their records. The run with the rules as registered must give the record row for row, and it does. No run changes a parameter of the rule, so none adds a trial to the family.

**What this paper does not run.** It tests no other target, window, cap or set of futures, because each would be a new trial. Figure 1 animates the build-up of both records over time, period by period, so that the reader can see where the lines part.

## Where does the lead come from?

Over the whole record, the rule beat buy and hold by a moderate margin (Table 1). It earned 8.8% a year against 6.6%, with a Sharpe ratio of 0.71 against 0.57 on the daily series. Its volatility was 10.2%, near its target, against 8.8%. Its maximum drawdown was 30.8%, against 27.4%. Buy and hold scaled to the rule's volatility earned 7.3% a year, with a drawdown of 31.3%.

**Table 1.** The rule, buy and hold of the six futures, and buy and hold scaled to the rule's volatility, net of costs and before tax, from 5 September 2001 to 11 December 2026 (6,389 daily returns), and in three periods. The Sharpe ratio is over bills, a year, from the daily series.

| | Whole record | 2001–2010 | 2011–2019 | 2020–2026 |
| --- | --- | --- | --- | --- |
| Rule: return a year | 8.8% | 11.8% | 8.2% | 5.7% |
| Rule: Sharpe ratio | 0.71 | 0.95 | 0.82 | 0.29 |
| Rule: maximum drawdown | 30.8% | 23.8% | 12.1% | 30.8% |
| Buy and hold: return a year | 6.6% | 7.3% | 5.3% | 7.5% |
| Buy and hold: Sharpe ratio | 0.57 | 0.55 | 0.73 | 0.48 |
| Buy and hold: maximum drawdown | 27.4% | 27.4% | 8.4% | 21.5% |
| Scaled buy and hold: return a year | 7.3% | 8.0% | 6.0% | 8.1% |
| Days | 6,389 | 2,376 | 2,262 | 1,751 |

The lead is not spread evenly over time (Figure 1). From 2001 to 2010, the rule's Sharpe ratio was 0.95 against 0.55, and it lost 9.1% in 2008 where buy and hold lost 20.2%. From 2011 to 2019 the two were close in Sharpe ratio, 0.82 against 0.73, and the rule's higher return came mostly from its higher risk. From 2020 the rule trailed: 0.29 against 0.48. In 2022, when bonds and stocks fell together, the rule lost 26.2% and buy and hold 18.0%. The rule's largest drawdown ran from November 2021 to October 2022, whereas buy and hold's ran from May 2008 to March 2009.

![Figure 1: the growth of 1 for the rule and for buy and hold, built up over time](media/growth.svg)

**Figure 1.** The growth of 1 at each month end, net of costs and before tax, from September 2001 to December 2026. The vertical line is the end of 2010, the source's sample end. The animation adds the lines for 2001 to 2010, 2011 to 2019 and 2020 to 2026 in turn, and the last frame shows them all.

The block bootstrap puts intervals on the difference in Sharpe ratio between the rule and buy and hold. Over the whole record, the difference is 0.14, with a 95% interval of −0.12 to 0.40, and 15.4% of replicates have the rule's ratio at or below buy and hold's. From 2001 to 2010, the difference is 0.40, with an interval of −0.07 to 0.84, and 4.6% of replicates are at or below zero. From 2011 to 2026, the difference is −0.02, with an interval of −0.28 to 0.25, and 56.6% of replicates are at or below zero. After the source's sample end, the rule's risk-adjusted return is the same as buy and hold's.

The record's own split agrees. On returns before bills, the harness gives the rule a Sharpe ratio of 1.15 against 0.76 before the end of 2010, and 0.71 against 0.81 after it. So, by the record's own tests, the lead did not hold after the source's date.

We also fit the rule's daily excess return over bills on the Fama–French five factors plus momentum, from the record. Over 6,324 days the factors explain 29.2% of the variance. The rule's loading on the stock market is 0.28 ($\pm$ 0.01), and on value $-0.13$ ($\pm$ 0.02). Its alpha after the factors is 4.5% a year ($\pm$ 1.7%). The six factors are built from stock returns and hold no bond or commodity premium, so this alpha includes the premia of those assets and is not a measure of skill.

## How much of the verdict comes from leverage?

The rule is one of seven trials in its family (Table 2). Its twin, `futures-risk-parity-commodities`, holds the same six futures with the same inverse-volatility weights, at a gross exposure of 1. Its Sharpe ratio is 0.69, against the rule's 0.70, and its deflated Sharpe ratio is 0.998, the same as the rule's. Both pass StepM. The twin fails only the third check: its mean excess over buy and hold, after costs and tax, is −0.000056 a period. The rule scales the same book to a mean gross exposure of 1.61, which raises its mean return, and its excess becomes +0.000024 a period. That is about 0.6% a year.

**Table 2.** The seven trials of the family `futures-risk-parity-vol-target`, from their records. The excess is the mean daily excess over the trial's own buy and hold, after costs and UK tax. "After 2010" is the record's Sharpe ratio after its split, on returns before bills, against its buy and hold's.

| Trial | Futures | Gross | Sharpe ratio | Excess a period | After 2010 | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| The rule | ES, NQ, ZN, ZB, GC, HG | 1.61 | 0.70 | +0.000024 | 0.71 against 0.81 | paper trade |
| `futures-risk-parity-commodities` | the same | 1.00 | 0.69 | −0.000056 | 0.78 against 0.81 | candidate |
| `futures-risk-parity-vol-target` | ES, NQ, ZN, ZB | 1.67 | 0.54 | −0.000019 | 0.77 against 0.99 | candidate |
| `futures-risk-parity-unlevered` | ES, NQ, ZN, ZB | 0.99 | 0.50 | −0.000076 | 0.80 against 0.99 | candidate |
| `futures-risk-parity-slow-weights` | ES, NQ, ZN, ZB | 1.00 | 0.57 | −0.000094 | 0.82 against 1.00 | candidate |
| `futures-risk-parity-trend-filter` | ES, NQ, ZN, ZB | 0.78 | 0.53 | −0.000107 | 0.89 against 1.02 | candidate |
| `futures-risk-parity-broad-commodities` | 19 futures | 1.00 | 0.45 | −0.000246 | 0.52 against 0.18 | rejected |

Figure 3 shows the same comparison. The rule is the only trial with an excess above zero, and the only one with both commodities and leverage. The trial with leverage and no commodities, `futures-risk-parity-vol-target`, comes closest, at −0.000019. So the verdict is a property of the leverage applied to a book whose Sharpe ratio is already above buy and hold's, and not of a better book.

![Figure 3: each trial's mean excess over buy and hold after tax, with its Sharpe ratio and gross exposure](media/family.svg)

**Figure 3.** Each trial's mean daily excess over its buy and hold, after costs and UK tax, times 252, in percent. Under each bar are the trial's Sharpe ratio over bills and its mean gross exposure.

A fairer yardstick for a levered rule is buy and hold at the same risk. Against buy and hold scaled to the rule's volatility, the rule's mean excess before tax is 1.4% a year over the whole record, with a t-statistic of 1.12. From 2001 to 2010 it is 3.3% a year (t = 1.32). From 2011 to 2026 it is 0.3% a year (t = 0.22). Against buy and hold itself, which has less risk, the excess before tax is 2.2% a year over the whole record (t = 1.81) and 1.0% a year after 2010 (t = 0.76). At the same risk, the rule's lead after 2010 is too small to tell from zero. From protocol version 11 (#2948), the check of the excess compares the Sharpe ratios after costs and tax, which leverage does not change.

The record's scaled buy and hold, at the rule's mean gross of 1.61, gives the opposite answer: the rule trails it by 0.00019 a period. That series levers an equal-weighted basket, which is half equities and metals, so it carries more risk than the rule at the same gross. The record's exposure-matched null, with a p-value of 0.986, is not informative here either. The rule is in the market on every day, so random spells in the market at the rule's count are the rule's own spells.

## How much of the verdict comes from the roll adjustment?

The roll gaps of the bond futures are mostly negative (Table 3). At 81% of ZN's 101 rolls in the record, the next contract opened below the last close of the one before. Over the record, ZN's gaps sum to a log return of −1.8% a year, and ZB's to −1.8% a year. On our reading, this is the carry of a bond future when the curve slopes up: the raw series records as a loss at each roll what the holder earns as the contract converges. The adjustment adds that return back. The equity index gaps are smaller, at −1.1% a year for ES and −0.1% a year for NQ. Gold's gaps are positive, at +1.0% a year: the next contract trades above the current one, as the cost of carrying gold implies (Gorton & Rouwenhorst, 2006). Copper's gaps are +0.4% a year. So the adjustment raises the return of the bonds and the indices, which make up most of the rule's risk-parity book, and lowers that of the metals.

**Table 3.** Each future's roll gaps on Yahoo's raw series, from the first bar of the record to its last. A gap is the log return from the last close of the old contract to the first open of the new one, on the bars of the registered roll rule.

| Future | Rolls | Gaps below zero | Sum a year |
| --- | --- | --- | --- |
| ES | 101 | 58% | −1.1% |
| NQ | 101 | 53% | −0.1% |
| ZN | 101 | 81% | −1.8% |
| ZB | 101 | 79% | −1.8% |
| GC | 152 | 35% | +1.0% |
| HG | 126 | 44% | +0.4% |

The harness runs measure what this does to the verdict (Table 4 and Figure 2). With no future adjusted, which is the view before protocol version 10, the rule's Sharpe ratio is 0.55 against buy and hold's 0.49. Its deflated Sharpe ratio is still 0.989, and StepM still rejects a zero alpha. But its mean excess after tax is −0.000007 a period, so its verdict is "candidate". With the bonds and indices raw and the metals adjusted, the result is the same: 0.53 against 0.48, and "candidate". With only the metals raw, the rule's Sharpe ratio is 0.72, slightly above the record's, and the verdict is "paper trade". So the verdict needs the adjustment of the bond and index futures, and not that of the metals.

**Table 4.** The harness's runs on the stored data, each with a variant of the roll rules, with the harness's own estimator. "Others" are ES, NQ, ZN and ZB. "After 2010" is the Sharpe ratio after the split, on returns before bills.

| Run | Sharpe ratio | Buy and hold | Deflated Sharpe ratio | Excess a period | After 2010 | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| As recorded | 0.70 | 0.58 | 0.998 | +0.000024 | 0.71 against 0.81 | paper trade |
| None adjusted | 0.55 | 0.49 | 0.989 | −0.000007 | 0.58 against 0.72 | candidate |
| Metals raw | 0.72 | 0.58 | 0.999 | +0.000025 | 0.75 against 0.82 | paper trade |
| Others raw | 0.53 | 0.48 | 0.986 | −0.000005 | 0.55 against 0.72 | candidate |
| Metals a bar early | 0.71 | 0.59 | 0.998 | +0.000024 | 0.74 against 0.81 | paper trade |
| Metals a bar late | 0.73 | 0.59 | 0.999 | +0.000024 | 0.75 against 0.83 | paper trade |
| Metals at expiry | 0.76 | 0.61 | 0.999 | +0.000024 | 0.76 against 0.83 | paper trade |

![Figure 2: the Sharpe ratio of the rule and of buy and hold under each roll rule](media/runs.svg)

**Figure 2.** The Sharpe ratio over bills, net of costs, of the rule and of buy and hold, in harness runs on the same stored data with each variant of the roll rules. Under each pair are the run and its verdict.

The metals' weak roll calendar does not threaten the verdict. Moving the metals' roll one bar earlier or one bar later moves the rule's Sharpe ratio to 0.71 or 0.73, and rolling them at COMEX's expiry moves it to 0.76. Buy and hold moves with the rule, from 0.59 to 0.61, and the excess stays at +0.000024 a period. A roll day for the metals that fits Yahoo's series better would therefore change the level of both Sharpe ratios by a few hundredths, and not the verdict.

The adjustment is a correction, not a flaw: a holder of bond futures earns the carry that the raw series drops. So the run with no adjustment is the less accurate one. What the runs show is how close the verdict sits to its boundary. The change from raw to adjusted prices moves the rule's excess by 0.000031 a period, more than its whole excess of 0.000024. A smaller error in the price data, of the same sign, would move the rule back to "candidate".

## What must a paper trade show?

A paper trade would test a rule whose edge over its benchmark, if it has one, is small. The rule holds all six futures on every day and changes its weights slowly, so in most weeks it earns what a levered, bond-heavy book of the same futures earns. A paper trade of a few years would mostly measure the premia of bonds and equities, not the rule's design.

By the first-order length of the paper on paper-trading length, a one-sided test at 5% with 80% power needs about $6.2/S^2$ years, where $S$ is the live annual Sharpe ratio. For the rule's return over bills, the whole record's Sharpe ratio of 0.71 needs 12.4 years, and the 0.56 after 2010 needs 19.5 years. For the rule's return less buy and hold's, which is the rule's edge over its benchmark, the Sharpe ratio of 0.36 over the whole record needs 47.9 years, and the 0.19 after 2010 needs 171 years. For the rule's return less buy and hold scaled to its volatility, the 0.22 over the whole record needs 126 years, and the 0.06 after 2010 needs 1,965 years. None of the lengths for the edge is useful. A paper trade can still check that the rule reads all six front months, rolls each contract on the registered day, holds its volatility near 10% and its gross under 2, and trades within the buffer. It cannot test the edge in any useful time.

The results suggest what a paper trade should watch instead. The rule's weakness is a year like 2022, in which bonds and equities fall together and the rule holds a levered bond book. A paper trade should record the rule's loss in such a year against buy and hold's, and whether the volatility target cuts the gross exposure fast enough. Two results would refute the thesis as this rule tests it. The first is a further decade in which the rule's Sharpe ratio stays at or below buy and hold's, as it has since 2011. The second is a dataset of individual contracts, such as `norgate-futures` or `databento-cme`, on which the rule's mean excess over buy and hold at matched risk is at or below zero over the whole record.

## Discussion

The results fit one reading. Risk parity, as this rule builds it, is a sound way to hold these six futures: it had a higher Sharpe ratio than equal weights over the whole record, and its unlevered twin shows the same. The source's mechanism, a premium for holding safe assets that leverage-averse investors avoid, can explain this. Most of the gain, though, came from 2001 to 2010, when bond yields fell and bonds paid well, and when the rule's bond-heavy weights helped it through 2008. Since 2011, the rule has earned about what buy and hold earns for the same risk. Since 2020, it has earned less, because rising yields hurt its largest positions.

The verdict "paper trade" adds something that the Sharpe ratio does not: leverage. The evaluator's third check asks whether the rule's mean return is above buy and hold's. An unlevered risk-parity book holds mostly bonds and earns less than an equal-weighted basket, whatever its Sharpe ratio, so it fails. The levered book passes, because its volatility target raises its mean return above the basket's. This is the leverage that Asness et al. (2012) argue for, so it is consistent with the thesis. But it means that the verdict tested whether the rule is levered enough, more than whether it has an edge. The maintainer changed the check in protocol version 11 (#2948): it now compares the Sharpe ratios over the bills, after costs and tax. Under it, the levered rule and its unlevered twin both get the verdict "paper trade".

The roll adjustment matters for the same reason. The rule's excess over buy and hold is about 0.6% a year after tax, and the adjustment of the bond futures adds back a carry of about 1.8% a year to each of the rule's largest positions. Without the adjustment, the rule's excess is below zero. The adjustment is right, and the record after it is the better estimate. Still, a verdict this close to its boundary depends on the accuracy of the roll day and of Yahoo's series, more than a strong edge would.

Two other readings must be weighed. The first is that the rule's lead from 2001 to 2010 is real and will return when bond yields fall again. On that reading, the years since 2011 are a period in which the premium was low, not evidence that it has gone. The record cannot tell this reading from the next one, because one long fall of yields is one draw. The second reading is that the lead was the bond bull market, which the source's sample also holds, and that risk parity's edge over a passive book of the same risk is small in general. The family's other trials lean towards the second reading. After 2010, five of the six trail their own buy and hold in Sharpe ratio, and only the trial with 19 futures leads, against a buy and hold of 19 futures whose own Sharpe ratio after 2010 was 0.18.

What could make the rule fail is also clear. The rule trades liquid CME futures weekly, with low turnover, so capacity is unlikely to be its first limit, although we did not measure the markets' depth. Its costs take 19% of its Sharpe ratio before costs, within the limit of a third that Carver (2023, [review](../../docs/literature/advanced-futures-trading-strategies.md)) sets and the harness checks. A lasting positive correlation between bonds and equities, as in 2022, removes the diversification that risk parity relies on: the rule's weights assume that its bonds offset its equities, and in that year they fell together. A tightening of funding could also hurt it. Frazzini and Pedersen (2014, [review](../../docs/literature/betting-against-beta.md)) find that their levered low-risk factor loses when funding tightens. A crowded trade in levered bond books could deepen a sell-off, because the rule's own volatility target would cut its gross exposure in the same weeks as others. This last point is our conjecture, which we do not test.

## Limitations

- **One draw of bond yields.** The record holds one long fall of bond yields to 2020 and one sharp rise after it. The results by period describe this one path.
- **The scaled buy and hold looks ahead.** The constant that scales buy and hold to the rule's volatility uses the whole record. It sets the level of risk only, and does not change buy and hold's Sharpe ratio.
- **Continuous futures from one provider.** The prices are Yahoo's front months, spliced and then adjusted by the registry's roll rules. The metals' rules are a weak fit. The registered datasets that keep each contract, `norgate-futures` and `databento-cme`, are paid, and no fetcher pulls them.
- **Mixed runs.** Each harness run counts the family's other six trials from their records, which use adjusted prices. The deflated Sharpe ratio of a run without the adjustment therefore mixes two kinds of price data. It is above 0.95 in every run, so this does not change a verdict.
- **The source's claim is broad.** Asness et al. (2012) argue for leverage on safe assets, not for exact parity, nor for these six contracts. A failure of this rule would not refute their claim.
- **Serial correlation.** The Sharpe ratios scale daily ratios by $\sqrt{252}$, which assumes independent returns. Lo (2002) shows that serial correlation can bias the scaled ratio. The record's Ljung–Box test does not reject independence at 5% (p = 0.15), but the paper-trade lengths still assume it. The record also warns that the lower tail exponent is near 3, so errors that rest on the kurtosis may be too small.
- **Suspect bars.** The record's data checks flag 152 daily moves of more than four standard deviations across the six futures, spread over the record. Some fall on days of known market stress, such as March 2020, and the data checks also warn of suspect moves in ES, GC and HG. We did not test the rule without them.

## Conclusion

The levered futures risk-parity rule earned a Sharpe ratio of 0.70 against buy and hold's 0.58 from 2001 to 2026, and the evaluator gave it the verdict "paper trade". Its lead came from 2001 to 2010, inside the source's sample. After 2010 its Sharpe ratio is the same as buy and hold's, and at matched risk its excess is 0.3% a year. Its unlevered twin has the same Sharpe ratio but is only a "candidate", because the check of the mean excess rewards leverage. Without the adjustment of the bond and index futures at their rolls, the rule is a "candidate" too, whereas the metals' uncertain roll calendar does not change the verdict. The rule is a reasonable way to hold these futures, but the record does not show an edge over a passive book of the same risk, and a paper trade could not show one in any useful time.

## References

- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2012). *Leverage aversion and risk parity*. Financial Analysts Journal, 68(1), 47–59. [doi.org/10.2469/faj.v68.n1.1](https://doi.org/10.2469/faj.v68.n1.1).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5). [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Carver, R. (2023). *Advanced futures trading strategies: 30 fully tested strategies for multiple trading styles and time frames*. Harriman House. [harriman-house.com](https://harriman-house.com/advancedfuturestradingstrategies).
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics, 138(1), 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015).
- Frazzini, A., & Pedersen, L. H. (2014). *Betting against beta*. Journal of Financial Economics, 111(1), 1–25. [doi.org/10.1016/j.jfineco.2013.10.005](https://doi.org/10.1016/j.jfineco.2013.10.005).
- Gorton, G., & Rouwenhorst, K. G. (2006). *Facts and fantasies about commodity futures*. Financial Analysts Journal, 62(2), 47–68. [doi.org/10.2469/faj.v62.n2.4083](https://doi.org/10.2469/faj.v62.n2.4083).
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., & Van Hemert, O. (2018). *The impact of volatility targeting*. The Journal of Portfolio Management, 45(1), 14–33. [doi.org/10.3905/jpm.2018.45.1.014](https://doi.org/10.3905/jpm.2018.45.1.014).
- Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H., & Vrugt, E. B. (2018). *Carry*. Journal of Financial Economics, 127(2), 197–225. [doi.org/10.1016/j.jfineco.2017.11.002](https://doi.org/10.1016/j.jfineco.2017.11.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Maillard, S., Roncalli, T., & Teïletche, J. (2010). *The properties of equally weighted risk contribution portfolios*. The Journal of Portfolio Management, 36(4), 60–70. [Working paper](http://www.thierry-roncalli.com/download/erc.pdf).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The backtest and its record, then the study, which runs the harness again on the store that the backtest filled, with seed 0 for the bootstrap:

```bash
uv run python scripts/backtest.py futures-risk-parity-commodities-vol-target
uv run python scripts/risk_parity_vol_target_study.py
uv run python scripts/paper_figures.py
```

The study reads the record of protocol version 10, on back-adjusted prices, and the records of the family's other six trials. It stops if its run with the registered roll rules differs from the record, which happens when the store has changed since the record ran. It writes `papers/futures-risk-parity-commodities-vol-target/results.jsonl`. Its lines with `kind` set to `record`, `full`, `period`, `year`, `excess`, `bootstrap`, `drawdown`, `paper trade`, `family`, `run` and `gap` hold every number in the text. The `path` lines hold the growth of 1 for Figure 1. The roll variants are in `scripts/risk_parity_vol_target_rolls.py`.

### Appendix B: Models

Claude, a model by Anthropic, ran the study, drew the figures and wrote this paper. The maintainer set the rule that each unit with the verdict "paper trade" gets a paper.

## Addenda

### 15 December 2026: suspect bars

We reran the rule without the 152 daily bars that the data checks flag across the six futures (#3051). The six `data quality` suspect moves (three in ES, two in GC, one in HG) are a subset of those 152 bars. We tested two replacements in `open_familyoffice/storage/suspect_bars.py`. Mode (a) replaces every flagged bar with the previous unflagged close. Mode (b) replaces a bar only when no registered peer series (`SPY`/`IVV`, `QQQ`, `IEF`, `TLT`, `GLD`/`MGC`, `DBB`) moved in the same direction by at least half the future's return on that date. That leaves 24 unconfirmed bars: none in ES or NQ, two in ZN, one in ZB, five in GC and 16 in HG.

| Run | Bars replaced | Sharpe ratio | Deflated Sharpe ratio | Verdict |
| --- | --- | --- | --- | --- |
| As recorded | 0 | 0.70 | 0.998 | paper trade |
| (a) All flagged flattened | 152 | 0.71 | 0.998 | paper trade |
| (b) Unconfirmed only | 24 | 0.71 | 0.998 | paper trade |

Both reruns lift the Sharpe ratio slightly and leave the deflated Sharpe ratio and the verdict unchanged. The unlevered twin (`futures-risk-parity-commodities`) behaves the same way: 0.70 under (a) and 0.69 under (b), with verdict "paper trade". The harness now runs this diagnostic for every paper-trade rule that reads futures.

### 2026-12-20

**The verdict is now candidate, for its monthly Sharpe gap (#3583).** From protocol version 14 (#3583), the check "excess after costs and tax" tests the gap of the Sharpe ratios on returns compounded by calendar month. It passes only when a one-sided test finds the gap above 0 at the 10% level. Before, any gap per period above 0 passed. On the rerun at the record's time, the rule's monthly Sharpe ratio over the bills, after costs and tax, beats its benchmark's by 0.008, with a one-sided p-value of 0.41 over 304 months. So its verdict is now *candidate*. Its other checks still pass.

### 2026-12-23

**The returns are before UK tax (#3964).** The abstract says that the test is net of costs and UK tax. That is wrong for the returns, the Sharpe ratios and the drawdowns, which are net of costs and before UK tax, as the Method and the tables say. The harness applies UK tax only to the excess over a benchmark, as in the verdict's check. The results that the text marks as after tax, such as those of Table 2 and Figure 3, are such excesses. No number in this paper changes.
