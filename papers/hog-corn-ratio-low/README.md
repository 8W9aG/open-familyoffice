# Lean Hogs When the Hog-Corn Ratio Is Low: An Edge Made of Roll Gaps

A quarterly rule holds lean hog futures when the ratio of the hog price to the corn price is below its mean over the last three years, and holds Treasury bills otherwise. The mechanism is the hog cycle: when feed is dear against hogs, farmers cut their herds, and the hog price later rises. We test the rule from January 2004 to December 2026 on Yahoo Finance's continuous front-month futures, net of trading costs, as the only trial of its family. On those prices, the rule earned 12.1% a year with a Sharpe ratio over bills of 0.47, against 0.05 for hogs bought and held. Its deflated Sharpe ratio was 0.984, and the evaluator gave it the verdict "paper trade". But Yahoo's series puts one contract after the next with no adjustment, so each roll from one contract month to the next is a price jump that no trader could earn. These jumps are seasonal: up by 5.5% to 7.9% on average at the February and April rolls, and down by 13.7% in August. The rule held hogs in 28 of 42 first and second quarters but in only 9 of 22 third quarters. It earned 1.80 of its total log return of 2.63 on the 101 roll days that it held. When we run the project's harness again, unchanged, on prices with the roll gaps taken out, the rule earns 3.1% a year with a Sharpe ratio of 0.16, its deflated Sharpe ratio falls to 0.751, and the verdict is "rejected". Within each calendar quarter, the rule's quarters still did better than the quarters that it missed, but random quarters of the same seasons matched its timing in 6.1% of draws. The record's verdict rests on an artefact of the data, and a paper trade on the present record would test the artefact, not the hog cycle.

**Status:** Preprint. Work left: #2821 (the review of the source, Liu, 2005).

## Introduction

The hog cycle is a long-studied pattern in agricultural economics. In the usual account, which this paper does not test, a hog farmer's margin depends on the price of hogs against the price of feed, which is mostly corn. When corn is dear against hogs, farmers keep fewer gilts for breeding and sell sows, so the supply of hogs falls some quarters later and the hog price rises. When corn is cheap, the opposite happens. If futures prices did not fully allow for this reversion, a trader could earn money by buying hogs when they are cheap against corn. Liu (2005) reports evidence of this kind: hog, corn and soybean meal futures share one long-run relation, and ex-post trading simulations on that relation "generate significant profits".

This paper studies a rule that tests the idea in its simplest form. The rule is the strategy `hog-corn-ratio-low`, whose page is at [strategies/hog-corn-ratio-low.html](https://open-familyoffice.com/strategies/hog-corn-ratio-low.html). Its thesis was written before its test, and its recorded backtest gave it the verdict "paper trade". The project's rule is that each strategy with that verdict gets a paper, which states the claim, the test, the results, what could make the rule fail, and what a paper trade must show.

The record's own notes warned that the result might not be what it seemed. The rule reads Yahoo's continuous lean hog future, which is not back-adjusted. Hog futures have a strong seasonal pattern between contract months, so the step from one contract to the next can move the series by 10% or more in one day. The harness flagged 104 daily moves of the hog series as suspect, and the thesis's author found by hand that the rule earned much of its return on such days. The central question of this paper is therefore whether the rule's edge survives when the roll gaps are taken out.

Our contributions are:

- A roll calendar for Yahoo's lean hog and corn series, from the exchanges' rules for the last trading day, that accounts for 92 of the harness's 104 suspect moves.
- A rerun of the project's unchanged harness on back-adjusted prices, with the signal and the returns both adjusted, and with the returns alone adjusted. These are checks of one rule on cleaner prices, not new trials.
- An account of how the seasonal roll gaps and the rule's seasonal holdings combine into most of the recorded return.
- A random-quarters null that keeps the rule's count of quarters in each season, which separates the rule's timing from the season.
- What a paper trade can and cannot show for this rule.

The paper bears on question 13 in [`docs/research-questions.md`](../../docs/research-questions.md): what the strategies with the verdict "paper trade" have found, and how far each result can be trusted.

## Related work

Liu (2005) is the source of the rule's mechanism. Its abstract states that hog, corn and soybean meal futures prices "are cointegrated with one single cointegrating vector, whose coefficients are comparable to the ratios used by the United States Department of Agriculture (USDA)". It finds this result "accounting for the significant seasonal factors and time trends". Its ex-post trading simulations, which use the estimated relation, earn significant profits, and its ex-ante simulations with the USDA's ratios "also provide some evidence in this regard". We could read only the abstract, because the publisher's page did not give the text, and the project's review of the paper waits in #2821. So we do not know the paper's sample, its trading rule or its treatment of the roll. Three differences from this test are clear from the abstract alone. Liu uses three futures, and this rule uses two, because soybean meal is not registered. Liu estimates the relation while accounting for seasonal factors, and this rule has no seasonal term. And Liu estimates the long-run relation, whereas this rule compares the simple ratio with its own three-year mean. The step from Liu's result to this rule is ours.

The evaluation follows the project's protocol. The deflated Sharpe ratio of Bailey and López de Prado (2014) adjusts the Sharpe ratio for the number of trials and for the skewness and kurtosis of returns. The StepM procedure of Romano and Wolf (2005) controls the family-wise error of the test of a zero alpha across the trials of a family. Lo (2002) shows that serial correlation changes how a Sharpe ratio scales with time, so the annual figures here, which assume independent daily returns, may be biased. The paper on paper-trading length in this repository ([How long must a paper trade run?](../paper-trading-length/README.md)) gives the length of a forward test that can detect a given Sharpe ratio.

Two papers in this series found that a rule's record came from the design of the test or from a few events, not from a signal that repeats. The paper on [a bubble cap on Bitcoin and Ether](../crypto-mayer-multiple/README.md) found that the verdict came from the rule's quarterly reset against a benchmark that resets daily. The paper on [gold after a real-yield shock](../gold-real-yield-shock-exit/README.md) found that the edge rested on two episodes. This paper finds a third kind of artefact: a price series that holds an untradable seasonal return. Koijen et al. (2018) warn of a related effect, that commodity carry "may be tainted by strong seasonal effects". A seasonal futures curve makes a contract trade above or below the one before it with no expected return, and a continuous series that splices the contracts turns that difference into a price move.

## Method

**The rule.** Let $H_t$ and $C_t$ be the closing prices of lean hog and corn futures on trading day $t$, and let $r_t = H_t / C_t$ be the hog-corn ratio. On the first trading day of each calendar quarter, the rule computes the z-score of the newest ratio against the last 756 daily ratios, about three years:

$$z_t = \frac{r_t - \bar{r}_t}{s_t},$$

where $\bar{r}_t$ and $s_t$ are the mean and the standard deviation of those 756 ratios. The rule holds lean hog futures long with the whole book for the quarter when $z_t < 0$, and three-month Treasury bills otherwise. Corn is read and is never held. The window of 756 days, near the length of the hog cycle, and the threshold of zero were set in the thesis before the test, and were not tuned.

**Data and venue.** The prices are Yahoo Finance's continuous front-month futures: `HE=F` for CME lean hogs from December 2000, and `ZC=F` for CBOT corn. Both trade on regulated exchanges. The record runs from 5 January 2004 to 11 December 2026, which gives 5,768 daily returns. The first 756 bars of the ratio warm up the z-score. The harness's benchmark first holds hogs on 19 April 2005, and the rule first holds hogs in April 2006. Idle cash earns the three-month Treasury bill rate, FRED series `DTB3`. Each fill pays the cost model of the harness's default venue, with half the spread. The tax regime is the United Kingdom's, with open positions not sold at the end.

**The measures.** The Sharpe ratio is the mean daily return over bills divided by its standard deviation, times $\sqrt{252}$. The return a year compounds the total return over the calendar span. The maximum drawdown is the largest fall of compounded wealth from a peak, as a share of the peak. Turnover is the mean absolute change of weight a day. The tables give each series net of costs and before tax, computed from the daily series in the record. The record's own summary uses the harness's estimator, and gives a Sharpe ratio of 0.45 for the rule.

**The verdict.** The project's evaluator gives one of three verdicts: rejected, candidate, or paper trade. A paper trade is a forward test with no money at risk, on data that the rule has not seen, before any capital is committed. The verdict "paper trade" needs three things. The deflated Sharpe ratio over the trials of the family must be at least 0.95. StepM must reject a zero alpha at a family-wise error of 10%. The mean excess return over the benchmark, after costs and tax, must be above zero. The harness also checks the rule against a planted look-ahead oracle. Look-ahead bias is the use of information that was not public at the time of the trade. Data snooping is the search of many rules on one sample, and the trial count and the deflated Sharpe ratio adjust for it. This rule is the only trial of its family.

**The roll calendar.** A futures contract stops trading on a fixed day, and a continuous series then moves to the next contract. The registry gives the contract months: February, April, May, June, July, August, October and December for lean hogs, and March, May, July, September and December for corn. For the last trading day we use the rules as they are commonly stated. We could not check them against the exchanges' rulebooks. They are the tenth business day of the contract month for lean hogs, and the business day before the 15th for corn. The fit to the data, in the next section, is our check. We take a series' roll day to be its first bar after the last trading day, and we count business days by the bars of the series, so that an exchange holiday does not count.

**Back-adjustment.** On a roll day, Yahoo's open is the new contract's first price, so the gap from the last close to that open holds the difference between the two contracts. We scale every bar before each roll by the ratio of the roll day's open to the last close, so that the gap goes away. The move from the roll day's open to its close stays. This adjustment also drops the move of the old contract from its last close to the new open. A trader could have earned that move, but it is small next to the gap. A series of each contract, rolled on a stated rule, would be better, and the Limitations say why we do not have one.

**The runs.** We call the project's harness, unchanged, at the record's own time and with its settings, on three copies of the stored data. The first copy is the data as stored, and its run must reproduce the record row for row, which it does. The second copy back-adjusts the hog series, so that both the signal and the returns read the adjusted prices. The third copy back-adjusts the corn series too. A fourth series, which we call "returns adjusted", keeps the rule's recorded positions and gives them the adjusted hog returns on the roll days. It separates the change of the returns from the change of the signal. No run changes the window or the threshold, so none adds a trial to the family.

**The random-quarters null.** A quarter is the rule's holding period, from the second bar of a calendar quarter to the first bar of the next. From July 2005, when the benchmark holds hogs, there are 86 quarters, and the rule held hogs in 51 of them. A random path holds hogs in 51 quarters drawn at random, and bills in the rest, before costs. A season path also holds hogs in as many first, second, third and fourth quarters of the year as the rule did. We draw 10,000 paths of each kind with seed 0, and compare each path's Sharpe ratio over bills, from quarterly returns times $\sqrt{4}$, with that of the rule's own quarters.

**What this paper does not run.** It tests no other window, threshold or ratio, because each would be a new trial. Figure 1 animates the build-up of both records over time, so that the reader can watch the two lines part.

## Do the roll days carry the record?

The roll calendar fits Yahoo's series well. Of the 104 daily moves of the hog series that the harness flagged as more than four standard deviations, 92 fall on a roll day of the calendar. The gaps are large and they follow the seasons of hog production (Figure 2, left). The gaps say that the contracts of the spring and summer trade above those before them, and the contracts of the autumn trade below, which fits a hog price that is higher in summer. Over 2001 to 2026, the mean gap was +5.5% at the February roll, +7.9% in April, +3.5% in May and +2.0% in June. It was −13.7% in August, where 25 of 26 gaps were negative, and −6.6% in October. A holder of Yahoo's series over a whole year meets all of these gaps, and they nearly cancel: on the 183 roll days in the record, hogs bought and held lost a total log return of only 0.13.

The rule does not hold hogs evenly through the year. It held them in 14 of 21 first quarters and 14 of 21 second quarters, but in only 9 of 22 third quarters (Figure 2, right). So it met more of the spring's positive gaps than of the summer's negative ones. It held hogs on 101 of the 183 roll days, and on those days it earned 1.80 of its total log return of 2.63. Without the roll days, the rule would have earned about a third of its log return.

![Figure 2: Yahoo's mean roll gap by contract month, and hogs' mean quarter by calendar quarter, raw and with the gaps out](media/season.svg)

**Figure 2.** Left: the mean gap from the last close of the old contract to the open of the new one, by the month of the roll, from 2001 to 2026, for Yahoo's lean hog series. Right: the mean return of hogs held for each calendar quarter, from July 2005 to December 2026, on Yahoo's prices and with the gaps taken out, and how many of those quarters the rule held.

The right panel of Figure 2 also shows where hogs' raw seasonality comes from. On Yahoo's prices, hogs gained 13.3% in the mean second quarter and lost 11.5% in the mean third quarter. With the gaps taken out, the calendar quarters' means range only from −0.9% to +3.5%. So a rule that held Yahoo's hog series in the first half of each year would have earned a large return from the rolls alone.

## Does the edge survive on back-adjusted prices?

On back-adjusted prices, the rule's edge shrinks to a fraction of the record, and the harness rejects it (Table 1). With the signal and the returns both adjusted, the rule earned 3.1% a year with a Sharpe ratio of 0.16, against −0.04 for hogs bought and held on the same prices. Its deflated Sharpe ratio was 0.751, below the level of 0.95, so the verdict is "rejected". The harness's exposure null, which compares the rule with random holdings at its mean exposure, matched the rule with a p-value of 0.115, against 0.001 on Yahoo's prices. With the corn series adjusted too, the Sharpe ratio was 0.13, the deflated Sharpe ratio 0.700, and StepM no longer rejected a zero alpha.

**Table 1.** The rule and hogs bought and held, net of costs and before tax, on Yahoo's prices and with the roll gaps taken out, from 5 January 2004 to 11 December 2026 (5,768 daily returns). The Sharpe ratio is over bills, a year. "After 2005" is the Sharpe ratio after the end of the year in which Liu (2005) was published. Only the three harness runs have a verdict.

| | Yahoo's prices | Returns adjusted | Hogs adjusted | Hogs and corn adjusted |
| --- | --- | --- | --- | --- |
| Rule: return a year | 12.1% | 3.6% | 3.1% | 2.4% |
| Rule: Sharpe ratio | 0.47 | 0.19 | 0.16 | 0.13 |
| Rule: maximum drawdown | 58.3% | 66.4% | 74.0% | 70.2% |
| Rule: Sharpe ratio after 2005 | 0.50 | 0.19 | 0.17 | 0.13 |
| Hogs held: return a year | −3.0% | −2.4% | −2.2% | −2.2% |
| Hogs held: Sharpe ratio | 0.05 | −0.05 | −0.04 | −0.04 |
| Hogs held: maximum drawdown | 77.8% | 87.6% | 87.2% | 87.2% |
| Time in hogs | 55% | 55% | 51% | 47% |
| Deflated Sharpe ratio | 0.984 | | 0.751 | 0.700 |
| Exposure null p-value | 0.001 | | 0.115 | 0.204 |
| Verdict | paper trade | | rejected | rejected |

The "returns adjusted" column keeps the rule's recorded positions. It shows that most of the loss comes from the returns, not from a change of the signal: with the same quarters held, the Sharpe ratio falls from 0.47 to 0.19. The adjusted signal holds hogs in a few fewer quarters, in 8 spells rather than 15, and does a little worse again. Figure 1 shows the two records. On Yahoo's prices the rule turns 1 into 13.9, while hogs end at 0.5. With the gaps taken out, the same positions turn 1 into 2.2.

![Figure 1: the growth of 1 for the rule and for hogs held, on Yahoo's prices and with the roll gaps taken out, built up over time](media/growth.svg)

**Figure 1.** The growth of 1 at each month end, net of costs and before tax, on a log scale, from January 2004 to December 2026. Left: Yahoo's continuous front month. Right: the rule's recorded positions, with each roll day's gap taken out of the hog return, and hogs held on the same returns. The animation adds both panels' lines to 2007, 2011, 2015, 2019, 2023 and 2026 in turn, and the last frame shows them all.

The spells show the same pattern one at a time (Appendix B). The rule's best spell on Yahoo's prices, from October 2016 to July 2017, made 78.7%, and 47.5% with the gaps out. The spell of the second quarter of 2018 made 50.1% on Yahoo's prices and −0.4% with the gaps out, because its return came from the April, May and June rolls. The long spell from October 2006 to July 2009 lost 10.4% on Yahoo's prices but 60.8% with the gaps out: the spring rolls hid most of a large fall in the hog price.

## Is there any timing left?

The roll gaps explain most of the record, but they may not explain all of it. Within each calendar quarter, the quarters that the rule held did better than the quarters that it missed, on the adjusted prices as well as on Yahoo's. With the gaps out, the mean held quarter beat the mean missed quarter by 2.5 points in the first quarter, 6.8 points in the second, 9.2 points in the third and 4.3 points in the fourth. If the signal had no information, each of these four differences would be equally likely to have either sign.

The random-quarters null measures how unusual the rule's timing is (Figure 3). On Yahoo's prices, the rule's quarters had a Sharpe ratio before costs of 0.48. Random quarters matched it in 0.03% of draws, and random quarters of the same seasons in 0.18%. The season alone lifts the median of the season paths to 0.17, so part of the rule's raw edge is the season. With the gaps out, the rule's quarters had a Sharpe ratio of 0.21. Random quarters matched it in 8.8% of draws, and random quarters of the same seasons in 6.1%. That is weak evidence of timing, which does not reach the 5% level, on 86 quarters.

![Figure 3: the rule's Sharpe ratio against random quarters of the same seasons, on Yahoo's prices and with the roll gaps out](media/nulls.svg)

**Figure 3.** The Sharpe ratio over bills, before costs, of 10,000 paths that each hold hogs in 51 of the 86 quarters from July 2005, as many of each calendar quarter as the rule held, and bills in the rest. Left: on Yahoo's prices. Right: with the roll gaps taken out. The vertical line is the rule's own quarters.

## What do the factors explain?

We fit the rule's daily excess return over bills on the Fama–French five factors plus momentum, from the record on Yahoo's prices. Over 5,736 days the factors explain 0.27% of the variance, and the rule's loading on the stock market is 0.03 ($\pm$ 0.03). Its alpha after the factors is 13.1% a year ($\pm$ 6.6%), and its beta to hogs held is 0.66. The equity factors do not explain a commodity rule's return, so this alpha mostly restates the record, roll gaps included. It is not evidence of an edge that the roll gaps leave.

## What must a paper trade show?

A paper trade on the present record would test the wrong thing. A paper trade runs on live prices, and a live trader who holds hog futures must roll from one contract to the next. The trader pays the spread between the contracts, and does not receive the gap in Yahoo's series. So a paper trade marked to a back-adjusted series, or to the contracts held, would track the adjusted record, whose Sharpe ratio is near 0.16 to 0.19. A paper trade marked to Yahoo's continuous series would repeat the artefact.

By the first-order length of the paper on paper-trading length, a one-sided test at 5% with 80% power needs about $6.2/S^2$ years, where $S$ is the live annual Sharpe ratio. At the recorded Sharpe ratio of 0.475, that is 27.4 years. At the adjusted Sharpe ratio of 0.185, it is about 180 years. Neither is a useful length. A paper trade can still check that the rule reads the two front months, computes the ratio on the first day of each quarter, and rolls its contracts on the exchange's calendar. It cannot test the edge.

The rule should not go live on the present record. Issue #2836 holds the choice of how the unit's verdict should reflect prices without roll gaps. Two results would refute the thesis on cleaner data. The first is a Sharpe ratio on back-adjusted prices that stays at or below that of hogs held, over a longer history that a dataset of individual contracts would give. The second is that the within-season advantage of the held quarters disappears in the quarters after this paper.

## Discussion

The results fit one reading. The record's verdict comes mostly from an interaction between a seasonal artefact in the data and a signal that is itself seasonal. The signal is seasonal because the ratio reads Yahoo's hog price, whose level jumps at the rolls. After the spring rolls the hog price is high against corn, and after the August and October rolls it is low. So the ratio's z-score tends to be low at the start of the year, and the rule tends to hold hogs in the first half. In that half, Yahoo's series gains from the rolls. A rule with no information about the hog cycle could earn much of the record in this way.

Two other readings must be weighed. The first is that the hog cycle is real but weak. The held quarters beat the missed quarters in all four seasons on adjusted prices, and the season null puts the rule's adjusted timing at the 6.1% level. This is consistent with Liu (2005), whose ex-post simulations, on a relation estimated with seasonal factors, earn significant profits. But a Sharpe ratio of 0.16 to 0.21 before tax, on a book that is out of the market almost half the time, is far from the record, and too small to test in any useful time. The second reading is that the adjustment itself removes real return. On each roll day it drops the old contract's move from its last close to the new contract's open. That move is overnight, and it has no reason to favour the rule. The rule's held roll days also show no sign of large real moves: the gaps match the seasonal spreads between contract months.

The lesson reaches beyond this rule. The harness's "futures roll" check warns of an unadjusted series but does not change the verdict. Any rule on a seasonal future that holds it in some seasons more than others can earn Yahoo's roll gaps. Hogs may be the extreme case, but any future with a seasonal curve can show the same gaps. The project's other futures units may carry the same artefact in smaller amounts, and #2836 holds the question.

What could make the rule fail on clean data is also clear. The rule trades lean hog futures four times a year at most, so capacity is unlikely to be the first limit, although we did not measure the market's depth. A change in the industry could weaken the hog cycle, for example if producers came to respond less to the current margin. We did not study the industry's structure. The soybean meal leg that Liu uses, and the seasonal terms that he models, are both missing here.

## Limitations

- **An approximate back-adjustment.** The adjustment takes the gap from the last close to the new open, from Yahoo's own daily bars. We scale the earlier prices by a ratio, rather than subtract the gap from them, so that no price falls to zero or below and the hog-corn ratio keeps its meaning. A series built from each contract, rolled on a stated rule, would be exact. The registered datasets that keep each contract, `norgate-futures` and `databento-cme`, are paid, and no fetcher pulls them. The issue for a Norgate fetcher was closed without one (#241).
- **The roll calendar.** We take the roll day from the exchanges' rules for the last trading day, and count business days by the series' bars. It accounts for 92 of the 104 suspect moves. Yahoo's roll may differ from the calendar on a few dates, and any such gap stays in the adjusted series.
- **A short history.** Yahoo's hog series starts in December 2000, so the record holds about 26 years of hog prices, and 86 quarters for the null. A history from the 1980s, which `norgate-futures` would give, would add about five cycles.
- **The source read in its abstract.** We could read only the abstract of Liu (2005), and the project's review of it is open (#2821). We do not know its rule, its sample or how it treats the roll.
- **Two futures, not three.** Soybean meal is not registered, so the rule uses the hog-corn ratio alone.
- **Serial correlation.** The Sharpe ratios scale daily ratios by $\sqrt{252}$, which assumes independent returns. Lo (2002) shows that serial correlation can bias the scaled ratio, and the record's Ljung–Box test rejects independence.

## Conclusion

On Yahoo's continuous futures, the rule that holds lean hogs when they are cheap against corn earned 12.1% a year with a Sharpe ratio of 0.47, and the evaluator gave it the verdict "paper trade". Most of that return is an artefact. The rule held hogs more in the seasons in which Yahoo's series jumps up at the rolls, and it earned 1.80 of its total log return of 2.63 on the roll days that it held. On prices with the roll gaps taken out, the unchanged harness gives a Sharpe ratio of 0.16 and the verdict "rejected". Some timing may remain within the seasons, but it does not reach the 5% level. The rule should not be promoted on the present record, and its paper trade would test only the artefact.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5). [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H., & Vrugt, E. B. (2018). *Carry*. Journal of Financial Economics, 127(2), 197–225. [doi.org/10.1016/j.jfineco.2017.11.002](https://doi.org/10.1016/j.jfineco.2017.11.002).
- Liu, Q. W. (2005). *Price relations among hog, corn, and soybean meal futures*. Journal of Futures Markets, 25(5), 491–514. [doi.org/10.1002/fut.20145](https://doi.org/10.1002/fut.20145).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The backtest and its record, then the study, which runs the harness again on the store that the backtest filled, with seed 0 for the random quarters:

```bash
uv run python scripts/backtest.py hog-corn-ratio-low
uv run python scripts/hog_corn_study.py
uv run python scripts/paper_figures.py
```

The study reads the record of protocol version 9, on Yahoo's prices. From protocol version 10 (#2836), the record is on the adjusted prices, so run the study at the commit before #2836. The addendum gives the new record.

The study stops if its run on the stored data differs from the record, which happens when the store has changed since the record ran. It writes `papers/hog-corn-ratio-low/results.jsonl`. Its lines with `kind` set to `record`, `rolls`, `roll month`, `variant`, `run`, `season`, `null` and `paper trade` hold every number in the text. The `path` lines hold the growth of 1 for Figure 1.

### Appendix B: The spells

**Table 2.** Each spell in which the rule held hogs, from the record on Yahoo's prices. "Roll days" counts the hog roll days in the spell. "Adjusted" gives the same positions the adjusted hog return on those days. "Share" is the spell's share of the rule's total log return on Yahoo's prices.

| Spell | Days | Roll days | Yahoo's prices | Adjusted | Share |
| --- | --- | --- | --- | --- | --- |
| 2006-04 to 2006-07 | 63 | 3 | +24.6% | +24.2% | 0.08 |
| 2006-10 to 2009-07 | 692 | 22 | −10.4% | −60.8% | −0.04 |
| 2009-10 to 2010-01 | 64 | 2 | +31.9% | +20.8% | 0.11 |
| 2010-10 to 2013-07 | 690 | 22 | +19.9% | +19.3% | 0.07 |
| 2015-04 to 2016-07 | 316 | 11 | +23.1% | +11.0% | 0.08 |
| 2016-10 to 2017-07 | 186 | 6 | +78.7% | +47.5% | 0.22 |
| 2017-10 to 2018-01 | 63 | 2 | +22.4% | +12.2% | 0.08 |
| 2018-04 to 2018-07 | 64 | 3 | +50.1% | −0.4% | 0.15 |
| 2018-10 to 2019-04 | 124 | 3 | +18.1% | +38.3% | 0.06 |
| 2019-07 to 2020-10 | 317 | 10 | −6.5% | −18.6% | −0.03 |
| 2021-01 to 2021-04 | 61 | 1 | +40.7% | +21.2% | 0.13 |
| 2021-07 to 2021-10 | 64 | 2 | −15.1% | +14.1% | −0.06 |
| 2022-01 to 2023-07 | 375 | 12 | +16.3% | −12.9% | 0.06 |
| 2024-01 to 2024-04 | 61 | 1 | +33.0% | +17.6% | 0.11 |
| 2026-10 to 2026-12 | 50 | 1 | −20.8% | −9.4% | −0.09 |

### Appendix C: Models

Claude, a model by Anthropic, wrote the thesis, ran the study, drew the figures and wrote this paper. The maintainer set the rule that each unit with the verdict "paper trade" gets a paper.

## Addenda

### 2026-12-13

From protocol version 10 (#2836), the harness back-adjusts each of Yahoo's continuous futures at its rolls. Each future states its last trading day in the registry. For lean hogs, it is the 10th business day of the contract month, and for corn, the business day before the 15th. These are the calendars of this paper, and the harness finds the same 207 hog roll days. It finds the same corn roll days too, except one in the first month of the series, which it skips. The adjustment scales each bar before a roll by the roll bar's open over the last close, as the Method's back-adjustment does. The rule and the returns read the adjusted prices, and each roll pays two fills on its own bar.

The record of `hog-corn-ratio-low` is now on these prices, from 5 January 2004 to 11 December 2026 (5,768 daily returns). The verdict is "rejected". By the harness's estimator, the rule earned 2.5% a year with a Sharpe ratio of 0.11 and a maximum drawdown of 70.4%. Hogs held earned −2.2% a year with a Sharpe ratio of −0.04. The deflated Sharpe ratio is 0.705, below the level of 0.95, and StepM does not reject a zero alpha. The exposure null's p-value is 0.196. The harness flags 24 daily moves of the hog series as suspect, against 104 on Yahoo's prices. These numbers are close to the column "Hogs and corn adjusted" of Table 1, whose deflated Sharpe ratio is 0.700. The small differences come from the roll costs, which now fall on the roll days, and from the new ratio of each roll.

So the unit's record now agrees with this paper's conclusion. The rule is not promoted on the present record, and the question of the hog cycle stays with the tests that the Discussion names.
