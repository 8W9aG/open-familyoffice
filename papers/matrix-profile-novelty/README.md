# When Nothing Like Today Has Happened Before: A Causal Matrix Profile as a Risk Gate and as a Forecast

The matrix profile gives each window of a time series the distance to its nearest match, and it has two uses in trading that need no search for price patterns. A window with no close match in the past may warn that a strategy is outside its experience, and the returns that followed the closest matches may forecast the next one. We test both with a profile that reads past data only, and with one setting for each use, not chosen by its results. The first use closes a strategy's positions when novelty is above the 90th percentile of its own past. On 49 strategies, net of costs, a gate on the market's novelty changes the mean Sharpe ratio by −0.01. No strategy's gate beats its own random shifts in time on the Sharpe ratio at the corrected level. The gate makes the mean largest loss 1.6 percentage points shallower, but a test that moves the signal to random dates for all strategies at once gives a p-value of 0.06, which does not settle the question. A gate on the strategy's own novelty lowers the mean Sharpe ratio by 0.06. Both cost less return than gates on the level of volatility. The second use forecasts returns from the 50 closest past windows, on 13 funds and coins. It beats the distribution of all past returns by 2.4% in continuous ranked probability score one day ahead. It does not beat past returns rescaled to today's volatility (−0.5%), and it has no skill on the sign. With the same rescaling, the close windows gain 0.6% over all windows at one day and have no gain at longer horizons. Most of what the matrix profile finds here is therefore volatility, and neither use is strong enough to adopt.

**Status:** Published 2026-12-23. Changes since are in the addenda at the end.

## Introduction

A strategy is tested on the past, and it can fail when the present is unlike that past. A natural safeguard is a measure of how unlike the past the present is. The matrix profile (Yeh et al., 2016) offers one. For each window of a series, it gives the distance to the nearest other window. A large distance marks a window with no precedent, and a small one marks a precedent whose sequel is known. The first reading suggests a risk gate, and the second a forecast.

Both readings are tempting because they need no model and few settings. Both are also easy to test badly. The usual profile matches each window with later windows as well as earlier ones, so a backtest that reads it looks ahead. A gate that holds less has less risk whatever its timing. A forecast built from similar windows inherits their volatility, and so can look skilful when it only knows that calm days follow calm days. This paper tests both uses with a control for each of these faults.

The contributions are these:

- A causal matrix profile over several features, which keeps the size of each move and reads only the rows up to each date. On a random walk of 1,500 rows, it agrees with the STUMPY library to within $3 \times 10^{-13}$ of the distance.
- A test of novelty as an exposure gate on 49 strategies, net of costs, against random shifts of the same gate, a volatility target, and a gate on the plain level of volatility.
- A test of analog forecasts on 13 tickers at three horizons, against all past returns and against past returns rescaled to today's volatility.
- Planted cases with a known answer, which show what each tool can find. They also show that novelty fades about two windows after a new state begins, however extreme the state is.

The paper bears on research question 1 in [`docs/research-questions.md`](../../docs/research-questions.md), on how to evaluate strategies.

## Related work

Yeh et al. (2016, [review](../../docs/literature/stumpy.md)) define the matrix profile and give an exact algorithm for it. Law (2019, [review](../../docs/literature/stumpy.md)) implements it in the STUMPY library. Neither work tests prices, and neither claims that a repeated shape predicts anything. This repository's review of both therefore set the library aside, because a rule built on price motifs would carry a vast search. The two uses here avoid that search. Each has one window length, one threshold or one number of neighbours, and no motif is chosen after its outcome is seen.

Kritzman and Li (2010, [review](../../docs/literature/skulls-financial-turbulence.md)) come closest to the first use. They measure how unusual a period's returns are by their Mahalanobis distance from the historical mean, and call the result turbulence. They scale a currency carry strategy by it, and report an information ratio of 0.92. The unfiltered strategy has 0.51. The ratio is 0.50 with the VIX as the filter, and 0.68 with the spread of the 10-year over the 2-year Treasury yield. They state no trading costs. Our novelty differs in one respect that matters. Turbulence is the distance from the average of the past, whereas novelty is the distance from its nearest member. A state that has occurred before is thus turbulent but not novel. Their test has one strategy and no control that holds as much at other times. Ours has 49 strategies and such a control.

Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)) scale factors by the inverse of their recent variance, and argue that this works because variance is persistent and barely predicts returns. Cederburg et al. (2020, [review](../../docs/literature/volatility-managed-portfolios-reply.md)) find that across 103 strategies such scaling alone helps about as often as it hurts. The argument of Moreira and Muir supplies the control for both uses here. If novelty or similarity helps only through volatility, a direct measure of volatility should help as much. An earlier paper in this repository, [Regime Timing That Random Timing Beats](../regime-gates-random/README.md), found that a hidden Markov model's gate does worse than random gates on the same strategies. This paper keeps its strategies, its two market factors and its randomisation test, and replaces the model.

Gneiting and Raftery (2007, [review](../../docs/literature/proper-scoring-rules.md)) define proper scoring rules, which an honest forecast optimises. We use two of them, the continuous ranked probability score and the Brier score. They also warn that a skill score, a ratio to a baseline's score, is in general not proper. We use skill to describe results, and no rule is chosen by it.

## Method

**The causal profile.** Let $x_{k,t}$ be feature $k$ at row $t$, and let $m = 21$ rows be the window. The squared distance between the windows that end at $t$ and at an earlier row $j$ is

$$
D^2_{t,j} = \sum_{k} \frac{1}{\hat\sigma^2_{k,t}} \sum_{i=0}^{m-1} \left(x_{k,t-i} - x_{k,j-i}\right)^2,
$$

where $\hat\sigma^2_{k,t}$ is the variance of feature $k$ over the rows up to $t$. The *novelty* of row $t$ is

$$
N_t = \min_{j \le t-m} D_{t,j},
$$

the distance to the nearest earlier window that does not overlap it. This is the left matrix profile, read at the end of each window. It uses no row after $t$. A test removes or changes every later row and requires the same values. We do not normalise each window to zero mean and unit variance, which is the default of the library, because that would make a calm month and a crash of the same shape identical. The library's function for several series returns only the profile that also matches later windows, so the code for several features is our own.

**The gate.** The *rank* of $N_t$ is the share of the earlier novelties that are below it. The gate is closed when the rank is above 0.90, and the strategy then holds bills. The first novelty needs 252 rows and the first rank 252 earlier novelties. Before the first rank, the gate is open. The rank compares each value with the past only, so the gate is not closed on exactly 10% of days. As the past grows, close matches become more common, so novelty tends to fall and the gate closes less often.

**Four gates.** Two gates read novelty, and two controls read a level:

- M reads the novelty of the market's state: the logarithm of the VIX, and the 10-year Treasury yield less the 2-year yield. Both come from FRED (`VIXCLS` and `T10Y2Y`), and each decision reads only the values published by then.
- O reads the novelty of the strategy's own state, from its returns with no gate: the logarithm of its volatility over the last 21 periods, and its drawdown, which is its fall from its highest past wealth.
- V, the control for M, closes when the VIX itself has a rank above 0.90.
- S, the control for O, closes when the strategy's own volatility has a rank above 0.90.

**The strategies.** The sample is the 49 strategies of the repository's regime study (#1532), which chose them before it ran. Each had passed the evaluation harness with the verdict "candidate" or "paper trade". All 49 are scored. They trade cryptocurrencies, US stocks, exchange-traded funds, futures and a mutual fund, and decide daily, weekly, monthly or quarterly. A gate acts only when its strategy decides, so a monthly strategy can hold through a closed gate until its next decision. Each gated strategy runs through the harness's simulation, with each venue's fees and spreads and with financing. The simulation charges no tax, which the harness applies in a later step. Scoring begins when all four gates have a rank, and ends on 7 December 2026.

**Measures.** The *Sharpe ratio* is the mean return over Treasury bills, divided by its standard deviation and annualised by the number of periods in a year. The *largest loss* is the deepest fall from a peak of wealth. A is the strategy as it is, and D is the strategy with a volatility target of 10% a year (#1532).

**Random shifts.** A gate that closes changes how much a strategy holds as well as when. Each gate is therefore compared with 100 copies of itself, each moved in time by at least a year and wrapped around at the end, the device of the circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)). A copy counts when the share of holding decisions that it keeps is within 10% of the real gate's, over all of the strategy's decisions. The p-value is $(1 + b)/(1 + n)$, where $b$ of the $n$ copies do at least as well as the gate. The *gap* is the gate's measure less the median of its copies. With two novelty gates and two measures, a gate passes at $p < 0.05/4$. With 100 copies, only a gate that beats every copy passes. The level is not corrected for the 49 strategies, so about 0.5 passes in each count are expected by chance.

**The pooled test.** M is one signal for every strategy, so the strategies' gains from it are not independent, and an interval that resamples strategies is too narrow. The pooled test moves the market's rows by one shift for all strategies at once, 100 times. It compares the mean gain with those 100 means. These shifts are not matched on exposure, so the test mixes the timing of the closures with their number in each strategy's span. We added this test after the plan was posted and before the results were complete.

**The analog forecast.** For a ticker's close $P_t$, the features are the daily log return and the logarithm of volatility over 21 days. At day $t$, the forecast of $\log(P_{t+h}/P_t)$ is the set of the same returns that followed the $k = 50$ nearest windows. Only windows whose return was already known at $t$ count, and only those that do not overlap the current one. The first forecast is made after 504 days. The horizons $h$ are 1, 5 and 21 days. The panel is this list: `SPY`, `QQQ`, `IWM`, `EFA`, `EEM`, `TLT`, `IEF`, `HYG`, `GLD`, `SLV` and `USO` from Yahoo Finance, and `BTC-USD` and `ETH-USD` from Coinbase. Closes are adjusted for splits and not for dividends. Three baselines draw on the same windows:

- *Random* takes 50 of them at random.
- *Past* takes all of them.
- *Rescaled* takes all of them, divides each return by its own volatility at the time, and multiplies it by today's.

The third baseline differs from the analogs in two ways: it takes every window, and it is rescaled. A review of the first draft pointed this out. We therefore added the *rescaled analogs*, the 50 nearest windows with the same rescaling. Against the third baseline, they differ only in the choice of windows. This control was added after the other results were known.

**Scores.** The continuous ranked probability score (CRPS) of a forecast sample $X$ for an outcome $y$ is $\mathrm{E}|X - y| - \tfrac12 \mathrm{E}|X - X'|$, where $X'$ is an independent copy of $X$. It rewards a distribution that is both narrow and right. We estimate the second term without the pairs of a value with itself, so that a sample of 50 is not penalised for its size. The Brier score is the squared error of the forecast probability that the return is positive, corrected for the sample size in the same way. *Skill* is the share by which the forecast lowers a baseline's mean score. Its 95% interval resamples blocks of 63 dates. The panel's score on a date is the mean over the tickers with a score that day, each relative to its own *past* score. The earliest dates hold `SPY` alone, and weekends hold the two coins.

**The trials.** No parameter was searched. The plan on issue #3782 set the windows, the threshold, the number of neighbours and the horizons before any result. It called the panel a set of liquid funds and coins, and the code named the 13 tickers before the first score. The warm-up of the forecasts and the block length were also set in the code, not in the plan. No strategy enters the registry.

## Can the tools find what is there?

A null result means little if the tool cannot find a planted effect. These cases test the two detectors. They do not test the power of the comparisons with random shifts. For novelty, two autoregressive features with a coefficient of 0.95 run for 3,000 rows. At row 2,500, one of them jumps by a set number of its standard deviations, for 60 rows. For analogs, a cycle of 21 days is added to daily noise. Each case has 40 series, and Table 1 gives the results.

**Table 1.** The planted cases. "First" is the 21 rows whose whole window lies in the new state and has no earlier match there. "Later" is the rest of the 60 rows. The analog skill is against all past returns, one day ahead.

| Jump, in standard deviations | Closed before | Closed first | Closed later | | Cycle, share of noise | Analog skill | Series with skill above 0 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 4% | 2% | 5% | | 0.00 | +0.0% | 57% |
| 2 | 4% | 32% | 20% | | 0.25 | +0.3% | 82% |
| 4 | 4% | 93% | 63% | | 0.50 | +2.7% | 100% |
| 8 | 4% | 100% | 55% | | 1.00 | +15.7% | 100% |

We split the rows after the jump into two phases when a first test showed the gate opening again. The gate finds a large jump at once, and closes on 93% of the first rows after a jump of four standard deviations. It then opens again. Once a new state has lasted two windows, its own first days are its nearest match, and it is no longer novel. Even a jump of eight standard deviations keeps the gate closed for only 55% of the later rows. Novelty by nearest match is thus an alarm for the first days of a new state and not a measure of its danger. The analog forecast finds a cycle half as large as the noise in every series, and gains nothing from noise alone.

## Does a novelty gate help the strategies?

Figure 1 shows when the market gates close. The novelty gate closes most in 2008 (25% of days), 2001 (24% of days) and 2020 (17% of days). It also closes on 10% and 8% of the days of 2023 and 2024, when the 10-year yield fell as far as 1.08 points below the 2-year yield. Its lowest point from 1990 to 2021 was 0.52 points below, and the VIX averaged only 16 in those two years. The VIX gate is closed on one day of those two years. Novelty therefore carries information that the level of the VIX does not. Their ranks have a median correlation of +0.35 across the strategies' periods.

![The novelty gate closes when a market state is new, mostly in 2001, 2008 and 2020. The VIX gate closes on more days.](media/closures.svg)

**Figure 1.** The share of each year's days on which the two market gates are closed. The years appear in order, and the last frame holds them all.

Table 2 gives the effect on the strategies, and Figure 2 shows each one.

**Table 2.** Each gate across 49 strategies, net of costs. Intervals are 90% and resample strategies. A positive change in the largest loss means a shallower loss, in percentage points. "Passes" counts strategies with $p < 0.05/4$ against their random shifts. The pooled p-value is for the mean change from A, with one shift for all strategies.

| | M, market novelty | V, VIX level | O, own novelty | S, own volatility |
| --- | --- | --- | --- | --- |
| Share of periods closed | 4.6% | 8.1% | 3.7% | 8.5% |
| Strategies whose returns change | 48 | 47 | 45 | 48 |
| Sharpe ratio less A | −0.01 (−0.02 to +0.00) | −0.11 (−0.13 to −0.09) | −0.06 (−0.07 to −0.04) | −0.14 (−0.18 to −0.10) |
| Sharpe ratio less D | +0.08 (+0.04 to +0.11) | −0.03 (−0.06 to +0.00) | +0.03 (−0.00 to +0.06) | −0.05 (−0.09 to −0.01) |
| Sharpe ratio less the shifts (gap) | +0.01 (−0.00 to +0.02) | −0.07 (−0.09 to −0.05) | −0.04 (−0.06 to −0.02) | −0.10 (−0.14 to −0.06) |
| Largest loss less A, points | +1.6 (+0.6 to +2.8) | −0.1 (−0.9 to +0.8) | −0.2 (−1.0 to +0.8) | +2.7 (+1.3 to +4.3) |
| Largest loss less the shifts, points | +1.6 (+0.6 to +2.8) | −0.1 (−0.8 to +0.8) | −0.1 (−1.0 to +0.8) | +2.5 (+1.1 to +4.0) |
| Passes on the Sharpe ratio | 0 | 0 | 0 | 1 |
| Passes on the largest loss | 3 | 0 | 2 | 8 |
| Beats D | 6 | 1 | 3 | 2 |
| Pooled $p$, Sharpe ratio | 0.45 | 0.77 | – | – |
| Pooled $p$, largest loss | 0.06 | 0.82 | – | – |

The market gate leaves the Sharpe ratio almost unchanged. Its mean change from A is −0.01, its gap to its random shifts is +0.01 with an interval that includes zero, and no strategy passes. It has a higher Sharpe ratio than the volatility target in six strategies by the paired test, but none of the six passes against its shifts, and A as it is also has the higher mean. The gate on the strategy's own novelty is worse than its shifts, by 0.04, and lowers the Sharpe ratio by 0.06. The two controls cost more: 0.11 for the VIX and 0.14 for the strategy's own volatility.

The largest loss tells a different story for two gates. The market gate makes it 1.6 points shallower on average, and three strategies pass, all of them in cryptocurrencies. The pooled test gives $p = 0.06$, which is above the corrected level. The gate on the strategy's own volatility makes the largest loss 2.7 points shallower and passes in eight strategies, although it costs the most return. That gate also closes nearly twice as often as the market gate, and no test here compares the two directly.

![Against its own shifts in time, neither novelty gate passes on the Sharpe ratio in any strategy. Most dots lie inside the bars of the shifts.](media/gates.svg)

**Figure 2.** Each strategy's novelty gate against its random shifts. Values beyond 0.5 are drawn at the edge. The rows have the same order in both panels, by the gap of M.

The state in which the gates close helps to explain the result. Table 3 splits each strategy's own returns by the state of the gate.

**Table 3.** The strategies as they are, while each gate is closed and open: the mean over strategies of the excess return and of the volatility, a year. The split by market is of the 26 cryptocurrency strategies and the 23 others. The last row counts the strategies that are more volatile while the gate is closed.

| | M, market novelty | V, VIX level | O, own novelty | S, own volatility |
| --- | --- | --- | --- | --- |
| Excess return while closed | +24.7% | +50.6% | +60.3% | +176.9% |
| Excess return while open | +31.8% | +29.9% | +29.8% | +22.1% |
| Excess return while closed, cryptocurrencies | +31.4% | +66.9% | +96.6% | +318.5% |
| Excess return while open, cryptocurrencies | +53.1% | +50.7% | +50.3% | +35.3% |
| Excess return while closed, others | +17.2% | +32.2% | +20.9% | +16.9% |
| Excess return while open, others | +7.7% | +6.3% | +7.6% | +7.2% |
| Volatility while closed | 50.0% | 46.6% | 48.9% | 73.0% |
| Volatility while open | 37.2% | 37.0% | 37.1% | 33.9% |
| More volatile while closed | 40 | 38 | 33 | 49 |

Every gate closes in riskier periods. Under the market gate, 40 of the 49 strategies are more volatile while it is closed, and their mean volatility rises from 37% to 50% a year. The strategies also keep earning in those periods, so a closed gate gives up return along with risk. The market gate closes in periods that paid the cryptocurrency strategies less than usual, 31% a year against 53%, and the others more, 17% against 8%. Its effect follows: the mean Sharpe ratio changes by +0.01 in the first group and by −0.03 in the second. The other gates close in periods that paid both groups more than usual. The very large mean under the own-volatility gate comes from the cryptocurrency strategies, which had large returns in volatile years.

## Do analogs forecast returns?

Figure 3 and Table 4 give the skill of the analog forecast. One day ahead, it beats all past returns for 12 of the 13 tickers with an interval above zero, and by 2.4% on the panel. At five days the panel's gain is 1.6%, and at 21 days there is none.

![The analog forecast beats all past returns for most tickers, and beats rescaled past returns for none.](media/analogs.svg)

**Figure 3.** The CRPS skill of the analog forecast one day ahead, against all past returns and against past returns rescaled to today's volatility. The bars are 95% intervals.

**Table 4.** The analog forecast's skill on the panel, in percent, with 95% intervals. Positive values favour the analogs. Rescaling a return does not change its sign, so the Brier score has no such row.

| Score | Forecast | Against | 1 day | 5 days | 21 days |
| --- | --- | --- | --- | --- | --- |
| CRPS | analogs | all past returns | +2.4 (+2.1 to +2.8) | +1.6 (+1.1 to +2.1) | −0.6 (−1.9 to +0.6) |
| CRPS | analogs | rescaled past returns | −0.5 (−1.0 to −0.1) | −0.3 (−0.9 to +0.3) | −1.1 (−2.7 to +0.5) |
| CRPS | analogs | 50 random windows | +2.3 (+2.0 to +2.7) | +1.6 (+1.1 to +2.1) | −0.6 (−1.9 to +0.7) |
| Brier | analogs | all past returns | +0.2 (−0.1 to +0.5) | −0.5 (−1.2 to +0.2) | −2.7 (−4.2 to −1.1) |
| Brier | analogs | 50 random windows | +0.2 (−0.3 to +0.7) | −0.5 (−1.3 to +0.2) | −2.9 (−4.4 to −1.3) |
| CRPS | rescaled analogs | rescaled past returns | +0.6 (+0.4 to +0.8) | −0.0 (−0.6 to +0.5) | −2.1 (−3.6 to −0.6) |

Most of the gain is volatility. Against past returns rescaled to today's volatility, the analogs are 0.5% worse at one day, with an interval below zero, and no better at the longer horizons. For no ticker and no horizon is that interval wholly above zero. The Brier scores agree on the panel, although one of the 39 intervals for single tickers, for `SLV` at one day, is above zero. The analogs' probability of a rise is no better than the share of past returns that rose at one and five days, and it is worse at 21 days. The closest windows of the past therefore tell how widely the next return may vary, and not which way it will go.

The rescaled analogs show that the choice of windows still carries something at one day. With both sides rescaled, the 50 nearest windows beat all windows by 0.6% on the panel, with an interval of 0.4% to 0.8%, and the interval is above zero for 7 of the 13 tickers. The gain is about a quarter of the raw gain. At five days it is gone, and at 21 days the nearest windows are worse. A window of 21 days shows the path of volatility and not only its mean, so the gain may still be volatility, read in more detail. We did not separate the two, and the control was added after the other results.

## Discussion

Neither use is strong enough to adopt, for reasons that differ. The analog forecast finds something real, and most of it is volatility, which a single ratio supplies. What remains is a gain of about half a percent in the score at one day, and none beyond it. This does not make a forecast of direction, and it is too small to justify the tool on its own.

The market gate is not a proxy for volatility in the same way. It closes at other times than the VIX gate, it does no harm to the Sharpe ratio, and it does better than the VIX gate on both measures. Its weakness is that it does not improve on the ungated strategy or on its own random shifts. The gate on the strategy's own novelty is worse than its random shifts, and the plain level of the strategy's volatility limits losses more, at a higher cost in return.

Kritzman and Li (2010) report that a filter on unusualness beats a filter on the VIX for a carry strategy. The ordering holds here: the market novelty gate gives a mean Sharpe ratio 0.10 above the VIX gate's. However, the comparison with random shifts shows what the ordering means. The VIX gate costs these strategies more: it closes more often, and in periods that paid. Novelty is the better of two gates, and neither improves on the ungated strategy's Sharpe ratio.

The result for the largest loss deserves care. An interval that resamples strategies would call the market gate's gain clear. The pooled test, which respects the single signal behind it, gives $p = 0.06$. A largest loss is one episode for each strategy, and many of these strategies share their markets. More strategies therefore cannot add more crises. With 100 shifts, five of which did as well, the p-value itself is uncertain by about 0.02. The gain is a hint that the present history cannot settle.

## Limitations

- **One setting.** The window, the threshold, the features and the number of neighbours each have one value. Another choice could do better, and finding it would be a search that must be counted.
- **An on-off gate.** The gate holds all or nothing. A gradual scale by novelty was not tried.
- **Gates act at decisions.** A monthly or quarterly strategy often holds through a closed gate. This follows the harness, and it weakens each gate on slow strategies.
- **Little power.** The gates are closed on 4% to 9% of periods, so a copy that hardly closes still matches within 10%. Of the copies of M, 5% leave a strategy exactly as it is, and 46% leave its largest loss unchanged. For O these shares are 16% and 62%, and for `btc-halving-cycle` every copy of O changes nothing. The test can therefore miss a modest effect.
- **The features hold volatility.** The VIX, a strategy's own volatility and a ticker's own volatility are among the features. Part of the link between novelty, similarity and volatility is thus built in.
- **The analogs are not independent.** Neighbouring days give nearly the same window, so 50 windows form fewer separate episodes. The correction for the size of a sample assumes independent values, and overlapping windows may hurt the analogs, most at 21 days.
- **Earlier forecasts by nearest neighbours.** Such forecasts of financial series exist. We could not read the ones we looked for, so this paper does not compare itself with them.
- **The sample favours the ungated strategies.** They had passed a search without any gate. 26 of the 49 strategies trade cryptocurrencies, whose history begins in 2015.
- **Fading by design.** Novelty by nearest match fades after two windows. A distance from the past's average, such as that of Kritzman and Li (2010), may fade more slowly, and it was not tested here.
- **Features of one ticker.** The analogs read a ticker's own returns and volatility. Windows over several related series, intraday data and representative windows for stress tests remain untested.

## Conclusion

A causal matrix profile finds states without precedent and days with close precedents. For the strategies and tickers tested here, neither helps enough to adopt. A gate on market novelty leaves the Sharpe ratio about where it was. Its shallower losses are a hint, at $p = 0.06$, and not a result. A gate on a strategy's own novelty costs return. Analog forecasts say nothing about direction, and most of what they say about size follows from today's volatility. A test of any measure of novelty or similarity should therefore include a plain volatility control, applied to both sides.

## References

- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics, 138(1), 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015).
- Gneiting, T., & Raftery, A. E. (2007). *Strictly proper scoring rules, prediction, and estimation*. Journal of the American Statistical Association, 102(477), 359–378. [doi.org/10.1198/016214506000001437](https://doi.org/10.1198/016214506000001437).
- Kritzman, M., & Li, Y. (2010). *Skulls, financial turbulence, and risk management*. Financial Analysts Journal, 66(5), 30–41. [doi.org/10.2469/faj.v66.n5.3](https://doi.org/10.2469/faj.v66.n5.3).
- Law, S. M. (2019). *STUMPY: A powerful and scalable Python library for time series data mining*. Journal of Open Source Software, 4(39), 1504. [doi.org/10.21105/joss.01504](https://doi.org/10.21105/joss.01504).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Yeh, C.-C. M., Zhu, Y., Ulanova, L., Begum, N., Ding, Y., Dau, H. A., Silva, D. F., Mueen, A., & Keogh, E. (2016). *Matrix profile I: All pairs similarity joins for time series*. In 2016 IEEE 16th International Conference on Data Mining (pp. 1317–1322). IEEE. [doi.org/10.1109/ICDM.2016.0179](https://doi.org/10.1109/ICDM.2016.0179).

## Appendices

### Appendix A: Reproduce

The gates read the local stores that the regime study filled (`scripts/regime_study.py`), and pull nothing. The analogs read the shared store of the backtests.

```bash
for i in 1 2 3; do uv run python scripts/matrix_profile_study.py gates --shard $i/3 & done; wait
uv run python scripts/matrix_profile_study.py analogs
uv run python scripts/matrix_profile_study.py planted
uv run python scripts/matrix_profile_study.py report
uv run python scripts/paper_figures.py
uv run --with stumpy==1.14.1 python scripts/matrix_profile_stumpy.py
uv run pytest tests/test_matrix_profile_model.py tests/test_matrix_profile_study.py
```

The random shifts use seed 2597, as in the earlier paper. The common shifts, the bootstrap of the scores, the random windows and the planted series use seed 3782. The results are in [`results.jsonl`](results.jsonl). The code is in [`scripts/matrix_profile_model.py`](../../scripts/matrix_profile_model.py), [`scripts/matrix_profile_run.py`](../../scripts/matrix_profile_run.py), [`scripts/matrix_profile_study.py`](../../scripts/matrix_profile_study.py) and [`scripts/matrix_profile_figures.py`](../../scripts/matrix_profile_figures.py).

Claude models, working as agents in this repository, wrote the code, ran the tests and wrote this text.

### Appendix B: Each strategy

Table 5 gives the results behind Figure 2.

**Table 5.** Each strategy's Sharpe ratio over bills, net of costs, as it is (A), with the volatility target (D) and with each gate. For M and O, $p$ is the p-value against the random shifts. The last two columns give the largest loss of A and with M.

| Strategy | Span | A | D | M | $p$ | V | O | $p$ | S | Loss, A | Loss, M |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `asset-growth-sp100` | 2012–2026 | +0.79 | +0.50 | +0.75 | 0.72 | +0.66 | +0.67 | 0.98 | +0.73 | −33% | −33% |
| `bitcoin-attention` | 2017–2026 | +0.54 | +0.52 | +0.54 | 0.50 | +0.42 | +0.50 | 0.82 | +0.68 | −65% | −65% |
| `bitcoin-momentum-180d-vol-target` | 2017–2026 | +0.70 | +0.70 | +0.68 | 0.49 | +0.50 | +0.67 | 0.50 | +0.51 | −51% | −51% |
| `btc-halving-cycle` | 2016–2026 | +1.23 | +1.13 | +1.21 | 0.41 | +1.02 | +1.23 | 1.00 | +0.94 | −59% | −59% |
| `crypto-baa-calm` | 2016–2026 | +0.98 | +0.89 | +0.94 | 0.52 | +0.75 | +0.99 | 0.23 | +0.78 | −75% | −75% |
| `crypto-baa-regime` | 2016–2026 | +0.95 | +0.86 | +1.06 | 0.04 | +0.97 | +0.94 | 0.38 | +0.57 | −76% | −72% |
| `crypto-dollar-falling` | 2017–2026 | +1.50 | +1.24 | +1.53 | 0.11 | +1.46 | +1.50 | 0.93 | +1.31 | −68% | −67% |
| `crypto-dollar-falling-or-trend` | 2017–2026 | +0.88 | +0.84 | +0.82 | 0.67 | +0.78 | +0.88 | 0.58 | +0.58 | −85% | −85% |
| `crypto-faber-10m` | 2017–2026 | +0.56 | +0.62 | +0.69 | 0.04 | +0.36 | +0.60 | 0.11 | +0.52 | −81% | −65% |
| `crypto-fed-holdings-growth` | 2016–2026 | +0.80 | +0.56 | +0.80 | 0.31 | +0.69 | +0.77 | 0.53 | +0.39 | −86% | −86% |
| `crypto-junk-rally` | 2016–2026 | +0.84 | +0.73 | +0.78 | 0.71 | +0.65 | +0.73 | 0.99 | +0.93 | −59% | −60% |
| `crypto-lending-standards` | 2017–2026 | +0.66 | +0.71 | +0.59 | 0.73 | +0.63 | +0.41 | 1.00 | +0.24 | −89% | −89% |
| `crypto-m2-liquidity` | 2017–2026 | +0.92 | +0.97 | +0.86 | 0.69 | +0.86 | +0.65 | 0.99 | +0.51 | −88% | −88% |
| `crypto-m2-liquidity-3m` | 2017–2026 | +0.89 | +0.98 | +0.83 | 0.75 | +0.83 | +0.62 | 0.99 | +0.48 | −88% | −88% |
| `crypto-mayer-multiple` | 2017–2026 | +0.66 | +0.75 | +0.60 | 0.73 | +0.59 | +0.57 | 0.88 | +0.43 | −88% | −88% |
| `crypto-momentum-180d` | 2017–2026 | +0.66 | +0.65 | +0.73 | 0.09 | +0.53 | +0.61 | 0.67 | +0.45 | −86% | −76% |
| `crypto-momentum-30d` | 2017–2026 | +1.02 | +0.83 | +1.03 | 0.30 | +0.91 | +0.93 | 0.88 | +0.71 | −59% | −59% |
| `crypto-momentum-90d-capped` | 2017–2026 | +0.99 | +0.54 | +1.09 | 0.08 | +1.00 | +0.93 | 0.78 | +0.54 | −67% | −61% |
| `crypto-nasdaq-trend` | 2016–2026 | +1.11 | +1.02 | +1.20 | 0.07 | +0.99 | +1.04 | 0.74 | +0.88 | −75% | −69% |
| `crypto-range-breakout` | 2017–2026 | +0.99 | +0.95 | +1.00 | 0.23 | +0.91 | +0.97 | 0.49 | +0.76 | −64% | −61% |
| `crypto-range-breakout-channel` | 2017–2026 | +1.06 | +0.89 | +1.11 | 0.11 | +1.02 | +1.07 | 0.32 | +0.65 | −61% | −61% |
| `crypto-real-yield-or-trend` | 2017–2026 | +0.77 | +0.75 | +0.81 | 0.22 | +0.53 | +0.81 | 0.13 | +0.67 | −74% | −65% |
| `crypto-real-yield-shock` | 2016–2026 | +1.09 | +0.95 | +1.19 | 0.04 | +0.89 | +0.97 | 0.98 | +0.84 | −88% | −71% |
| `crypto-vix-calm` | 2016–2026 | +1.25 | +1.17 | +1.26 | 0.31 | +1.25 | +1.25 | 0.61 | +1.04 | −53% | −53% |
| `crypto-vol-managed` | 2017–2026 | +0.80 | +0.80 | +0.78 | 0.50 | +0.77 | +0.75 | 0.82 | +0.80 | −61% | −61% |
| `crypto-vol-managed-trend` | 2017–2026 | +0.82 | +0.82 | +0.81 | 0.54 | +0.77 | +0.82 | 0.81 | +0.89 | −63% | −63% |
| `equity-premium-combination` | 2005–2026 | +0.52 | +0.33 | +0.53 | 0.28 | +0.38 | +0.46 | 0.79 | +0.39 | −45% | −34% |
| `equity-premium-timing` | 2005–2026 | +0.53 | +0.32 | +0.48 | 0.77 | +0.36 | +0.47 | 0.81 | +0.44 | −40% | −40% |
| `equity-premium-timing-sized` | 2005–2026 | +0.44 | +0.42 | +0.45 | 0.16 | +0.36 | +0.41 | 0.43 | +0.35 | −50% | −50% |
| `es-vol-target` | 2002–2026 | +0.58 | +0.52 | +0.56 | 0.41 | +0.42 | +0.53 | 0.67 | +0.49 | −28% | −25% |
| `etf-momentum` | 1996–2026 | +0.35 | +0.48 | +0.30 | 0.91 | +0.22 | +0.31 | 0.96 | +0.39 | −60% | −66% |
| `eth-btc-rotation-monthly` | 2017–2026 | +0.80 | +0.63 | +0.89 | 0.09 | +0.74 | +0.68 | 1.00 | +0.51 | −90% | −90% |
| `futures-risk-parity-commodities` | 2003–2026 | +0.67 | +0.68 | +0.66 | 0.21 | +0.61 | +0.76 | 0.04 | +0.69 | −21% | −21% |
| `futures-risk-parity-commodities-vol-target` | 2003–2026 | +0.69 | +0.69 | +0.70 | 0.13 | +0.65 | +0.80 | 0.02 | +0.74 | −31% | −31% |
| `gold-dollar-trend-dxy` | 2007–2026 | +0.47 | +0.53 | +0.46 | 0.44 | +0.37 | +0.47 | 0.27 | +0.57 | −49% | −48% |
| `gold-real-yield` | 2006–2026 | +0.53 | +0.46 | +0.46 | 0.89 | +0.39 | +0.48 | 0.83 | +0.44 | −39% | −39% |
| `greenwald-epv-sp100` | 2013–2026 | +0.49 | +0.42 | +0.42 | 0.97 | +0.43 | +0.45 | 0.81 | +0.44 | −29% | −29% |
| `gross-profitability-sp100` | 2012–2026 | +0.82 | +0.59 | +0.74 | 0.90 | +0.58 | +0.66 | 0.95 | +0.62 | −31% | −31% |
| `hyg-lending-standards` | 2009–2026 | +0.49 | +0.18 | +0.43 | 0.87 | +0.24 | +0.40 | 1.00 | +0.49 | −10% | −10% |
| `insider-open-market-buyers` | 2010–2026 | +0.63 | +0.43 | +0.59 | 0.68 | +0.55 | +0.60 | 0.46 | +0.61 | −40% | −28% |
| `macro-cues` | 1997–2026 | +0.27 | +0.28 | +0.27 | 0.37 | +0.27 | +0.25 | 0.76 | +0.37 | −30% | −30% |
| `pead-sp100-sue` | 2013–2026 | +0.56 | +0.43 | +0.53 | 0.64 | +0.39 | +0.51 | 0.78 | +0.49 | −28% | −28% |
| `sp100-momentum-12-1` | 2011–2026 | +0.60 | +0.60 | +0.56 | 0.84 | +0.48 | +0.50 | 0.97 | +0.56 | −44% | −44% |
| `spin-offs` | 2003–2026 | +0.41 | +0.39 | +0.38 | 0.57 | +0.34 | +0.34 | 0.96 | +0.34 | −60% | −61% |
| `spin-offs-capped-2y` | 2003–2026 | +0.38 | +0.27 | +0.33 | 0.85 | +0.34 | +0.34 | 0.65 | +0.32 | −66% | −67% |
| `spin-offs-smallest-8` | 2011–2026 | +0.16 | −0.00 | +0.11 | 0.84 | +0.05 | +0.08 | 0.92 | +0.10 | −83% | −87% |
| `us-intl-dual-momentum-daily` | 2003–2026 | +0.53 | +0.50 | +0.54 | 0.24 | +0.49 | +0.45 | 1.00 | +0.56 | −26% | −26% |
| `volatility-managed-spy` | 1995–2026 | +0.54 | +0.53 | +0.52 | 0.59 | +0.47 | +0.51 | 0.66 | +0.53 | −38% | −41% |
| `vwehx-lending-standards` | 1992–2026 | +0.82 | +0.55 | +0.71 | 0.91 | +0.41 | +0.72 | 0.87 | +0.67 | −9% | −12% |

## Addenda

### 2026-12-23

**The returns are net of the tax withheld on dividends (#3949).** The Method says that the simulation charges no tax. The simulation itself charges none, and the returns are before UK tax on gains and dividends. But it receives each dividend net of the tax withheld at source, which is 15% on a US dividend for a UK holder. Every gated run and its controls have this same basis, and no number changes.
