# Coherent Prices Are Not Better Forecasts: Repairing Prediction-Market Strike Ladders

Prediction markets list many contracts on one number, and each contract trades in a book of its own. So the prices of one board can contradict each other: a higher threshold can cost more than a lower one. We ask whether repairing such prices gives better chances, and whether a taker can earn the difference. The data are the hourly bids and asks of 165 Kalshi events on the consumer price index, payrolls, the Federal Reserve and gross domestic product, 12 months of Polymarket's Bitcoin ladders, and 4,309 football matches. Midpoints break the order of strikes on 13% to 28% of the macro boards, but the quotes themselves almost never do. The repair lowers the Brier score from 0.0848 to 0.0835. That sign is a theorem and not a finding, and the size is the evidence: the whole gain comes from boards with a spread over 10 cents. On the other boards it is 0.00001. The repaired chances never beat an ask after the fee, so they produced no trade. A smooth curve through the strikes does not score clearly better than the repair, and neither does a blend with public nowcasts. All eight rules that traded on them had a mean profit within 1.1 standard errors of zero. Incoherent midpoints on these boards are a sign of wide quotes, not of money left by other traders.

**Status:** Preprint. Work left: #4060 (a review of Predd et al., 2009).

## Introduction

A contract that pays one dollar if inflation is above 0.3% cannot be worth more than one that pays if inflation is above 0.2%. Three contracts on a football match, of which exactly one pays, cannot be worth more or less than one dollar together. Prices that obey such rules are called *coherent*. An exchange does not enforce them, because each contract has its own order book and its own traders. A board of prices can therefore break them, and it often seems to.

Two claims follow from this, and they are easy to confuse. The first is about forecasts: if the prices contradict each other, then some repair of them should give better chances. The second is about money: if the prices contradict each other, then someone can buy the cheap side and sell the dear one. The first claim is attractive to any strategy that reads probabilities from prices, because the repair is free. The second needs quotes that a trader can take, on both sides, for less than the fee.

This paper tests both claims on the same boards, with the bid and the ask of each contract. Our contributions are:

- A measure of how often midpoints break the rules of a board, and how often the quotes do, on five sets of strike ladders and on football's three-way boards.
- An argument, from a known theorem, that a repair of this kind must improve the score. Its sign is thus no evidence, and only its size is.
- A comparison of repairs that weigh each quote by its spread with repairs that do not, and of four ways to make three prices sum to one.
- A test of whether a fitted distribution, or a blend with an outside forecast, adds to the repaired prices.
- A trading test at the quotes, with single contracts and with spreads between strikes, in which each rule tried is reported.

The paper bears on question 13 of [the research questions](../../docs/research-questions.md), which collects what the project's prediction-market strategies have found.

## Related work

Predd et al. (2009) prove the result on which our reading rests. A forecast of several related events is coherent if some probability distribution gives all of its chances. They show that, for any proper scoring rule, "If f is incoherent then it is strongly dominated by some coherent forecast g". The better forecast is the projection of the incoherent one onto the coherent set, in the distance that belongs to the score. They credit the idea to de Finetti, who used the quadratic score. We take from this that a repaired board must score better than the board as quoted. The step from forecasts to market boards is ours.

Gneiting and Raftery (2007, [review](../../docs/literature/proper-scoring-rules.md)) set out the scoring rules used here, the Brier score and the logarithmic score.

Saguillo et al. (2025, [review](../../docs/literature/prediction-market-arbitrage.md)) measure incoherence on Polymarket as arbitrage. They estimate that traders took about $40 million in a year, almost all of it within single markets. Their measure reads executed trades and charges no fee. Ours reads standing quotes on Kalshi and charges the taker fee, and it finds very little. The project's own rule on crossed strikes, [`kalshi-strike-ladder-arbitrage`](../../registry/strategies/kalshi-strike-ladder-arbitrage.md), read last trades and earned no more than bills. Its write-up suspected that the crossings were noise of last trades. The quotes used here can test that.

Bürgi et al. (2025, [review](../../docs/literature/kalshi-makers-takers.md)) find that takers on Kalshi lose much more after fees than makers. A rule that takes quotes thus starts behind. Two papers of this project compare outside forecasts with Kalshi's prices. The [Cleveland Fed's nowcast of inflation](../kalshi-cpi-nowcast-value/README.md) was too confident against the CPI markets. A [day-old weather forecast](../weather-forecast-kalshi/README.md) scored worse than the price. This paper adds the board as a whole, and a blend whose weight is learned only from the past.

## Method

**Boards.** A *board* is the set of contracts on one event at one time. In a *ladder*, contract $k$ pays one dollar if the number $X$ is above its strike $k$. Its coherent chances do not rise with the strike. In a *partition*, exactly one contract pays, and the coherent chances sum to one. For a ladder, the rule that a butterfly spread cannot have a negative price adds nothing new. The slope of a call's price in its strike is minus the chance of ending above it, so a convex call price and a falling chance are the same rule.

**Kalshi's macro ladders.** We read every settled event with three contracts or more on four numbers: the monthly change of the consumer price index (CPI), the monthly change of nonfarm payrolls, the Federal Reserve's target rate, and the growth of gross domestic product (GDP). Kalshi's hourly candles give the best bid and ask at the end of each hour. The quote at a time is that of the last candle that ended by then. The *cutoff* of an event is 30 minutes before its scheduled release, or the market's close if that is earlier. We checked the cutoffs against the calendar of releases, and none is after its release. The boards are read 0, 1, 3, 7, 14 and 28 days before the cutoff. The October 2025 CPI event is left out, because that month's change was never published.

**Polymarket's Bitcoin ladders.** Each month, Polymarket lists contracts on whether Bitcoin reaches a price above, or falls to a price below, during the month. Each direction is one ladder. There is no history of quotes, so the price is the last trade in the 24 hours before the decision. Strikes that Bitcoin had already touched are left out. The boards are read 1, 3, 7, 14 and 21 days before the end of the month.

**Football.** Kalshi lists three contracts on a match: home, tie and away. We read twelve European divisions, on the afternoon when a common odds archive takes its prices, and at kick-off.

**Quotes.** A quote counts if its bid is below its ask and the book is not empty, which means a bid of zero with an ask of one dollar. A board needs three such quotes. The raw chance of a contract is its midpoint $m_i$, and its spread is $s_i$.

**Repairs of a ladder.** The repair finds the non-rising chances $p$ that are closest to the midpoints:

$$
\min_{p_1 \ge p_2 \ge \dots \ge p_n} \sum_i w_i (p_i - m_i)^2 .
$$

The *equal* repair sets $w_i = 1$. The *weighted* repair sets $w_i = 1 / s_i^2$, with a least spread of one cent, so that a tight quote moves less than a wide one. Pooling neighbours that are out of order solves both. The issue that opened this work asked also for a projection in the Kullback–Leibler (KL) divergence. For a ladder, that gives the same answer: the pooled means minimise every Bregman divergence summed over the contracts, and the KL divergence of each contract is one. Our tests confirm it numerically.

**Repairs of a partition.** Here the choice matters, and we compare four. *Dividing* by the total is the KL projection of the prices onto a sum of one. *Equal squares* and *weighted squares* are the two repairs above, with the sum in place of the order. *Log odds* moves every contract's log odds by one common amount.

**The curve.** The Normal distribution closest to the repaired chances, with the same weights, gives a smooth chance at each strike.

**The anchors.** An *anchor* is a chance from outside the board. For CPI it is the Cleveland Fed's daily nowcast with a Normal error of 0.14 points, a figure that the project fixed on releases before Kalshi's first CPI market. For GDP it is GDPNow, the Atlanta Fed's nowcast. Its error is the root mean square of its misses in the quarters settled before the decision, at least four of them. For Bitcoin it is the chance that a price with no drift touches the strike, $2\Phi(-|\ln(K/S)| / \sigma)$. Here $S$ is the price, $K$ the strike, and $\sigma$ the volatility to the end of the month, from the last 720 hourly returns. Payrolls and the Fed have no anchor, because the project stores no forecast of them that is free of these same prices.

**The blend.** The blend is a weighted mean of the log odds of the repaired price and of the anchor. The weight of the anchor is one of 0, 0.1, ..., 1. At each decision, it is the one with the least logarithmic loss on the family's events that had settled two days or more before. It needs six such events.

**Scores.** For a chance $p$ and an outcome $y$ of 0 or 1, the Brier score is the mean of $(p - y)^2$. The logarithmic loss is the mean of $-y \ln p - (1 - y) \ln (1 - p)$, with $p$ kept in $[0.01, 0.99]$. Lower is better for both. We average the score over a board's contracts, then over an event's boards. The difference between two methods is paired by event. Its 95% interval comes from 10,000 resamples of the events, because all the boards of one event settle on one number.

**What the theorem fixes in advance.** The outcome of a board is itself coherent: the payouts of a ladder never rise with the strike. The coherent set is convex. A projection onto a convex set moves closer to every point in it, so that for the equal repair

$$
\sum_i (p_i - y_i)^2 \le \sum_i (m_i - y_i)^2 - \sum_i (p_i - m_i)^2 .
$$

The equal repair therefore lowers the Brier score of every incoherent board, whatever happens. A test of whether it "works" cannot fail. What the data can show is how large the gain is, where it arises, and whether other choices with no such promise do better. The weighted repair is one: the inequality holds for it only in the weighted error.

**The trading rules.** A taker buys at the ask, or sells at the bid, which is the same as buying no at one minus the bid. The fee is Kalshi's taker fee of $0.07 P (1 - P)$ dollars a contract at price $P$, rounded up to the cent on an order of 100. A rule compares a fair value with the cost and the fee, and trades when the edge is at least 2 or 5 cents. The *single* shape buys one contract. The *spread* shape buys yes on one strike and no on the next, or the reverse. Each rule decides once a day, from 28 days to 1 day before the cutoff. It buys a contract at most once, and it holds to the payout. Three fair values, two shapes and two edges make 12 trials. The standard error of the mean profit is clustered by event. We report the return at equal numbers of contracts, and also with each stake in proportion to its Kelly share, which grows with the edge.

## How often do the prices contradict each other?

Midpoints often contradict each other, and quotes almost never do (Table 1). On the macro ladders, the midpoints are out of order on 13% to 28% of the boards. A pair of quotes is out of order only if a higher strike's bid is above a lower strike's ask. That happened on none of the scored CPI, GDP and Fed boards, and on 0.4% of the payrolls boards. Bitcoin's last trades are out of order on 34% of the boards, but the repair moves them by only 0.01 cents on average. Those are far strikes that trade within a fraction of a cent of each other.

**Table 1.** The ladders, and how often each breaks the order of its strikes. "Moved" is the mean absolute change of a contract's chance from the weighted repair, over all boards. Dates are of the first and the last cutoff.

| Ladder | Events | Boards | Contracts | From | To | Mean spread | Midpoints out of order | Quotes out of order | Moved |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CPI | 61 | 359 | 3,135 | Nov 2021 | Dec 2026 | 5.4c | 28.4% | 0.0% | 0.39c |
| Payrolls | 45 | 262 | 2,418 | Apr 2023 | Dec 2026 | 6.3c | 13.0% | 0.4% | 0.36c |
| Fed | 39 | 234 | 2,389 | Mar 2022 | Dec 2026 | 1.3c | 19.2% | 0.0% | 0.06c |
| GDP | 20 | 118 | 1,126 | Jan 2022 | Oct 2026 | 4.6c | 26.3% | 0.0% | 0.32c |
| Bitcoin | 12 | 120 | 984 | Dec 2025 | Dec 2026 | none | 34.2% | none | 0.01c |

Figure 1 shows how the two facts fit together, on the board that the repair moves most. Four weeks before the November 2023 CPI release, five strikes had a bid of 1 cent or less and an ask of 99 cents or more. Their midpoints are near 50 cents, although nobody had said that the chance was near one half. The strike at 0.2% had a quote of 3 to 10 cents, so the strikes above it cannot be worth more. The weighted repair takes that one tight quote and carries it to the strikes above.

![Figure 1](media/repair.svg)

**Figure 1.** The board for the November 2023 CPI, 28 days before its cutoff. The grey bars run from the bid to the ask. The figure shows the midpoints, then the weighted repair, then the fitted curve. All three are computed from the measured quotes.

A scan of every hour in the last 28 days gives the same picture (Table 2). A pair of quotes locked in a profit before fees in 0.01% to 0.24% of the hours. After the fees of both legs, 12 pairs of contracts in 8 events remained, in five years. The mean locked profit was 0.4 to 2.3 cents, and the largest was 15.5 cents, in a CPI event. The candles do not say how many contracts were on offer. This agrees with the suspicion in the write-up of the earlier crossed-strikes rule: most crossings of last trades are not crossings of quotes.

**Table 2.** Pairs of strikes whose quotes lock in a profit, over every hour of the last 28 days before the cutoff. "Net" is after Kalshi's taker fee on both legs. The profit of a pair is that of its first such hour.

| Ladder | Event-hours | Hours with a crossing | Hours, net | Events, net | Pairs, net | Mean net profit | Largest |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CPI | 40,940 | 0.08% | 0.06% | 5 | 9 | 2.3c | 15.5c |
| Payrolls | 30,243 | 0.24% | 0.00% | 1 | 1 | 0.9c | 0.9c |
| Fed | 26,247 | 0.03% | 0.03% | 1 | 1 | 0.8c | 0.8c |
| GDP | 12,991 | 0.01% | 0.01% | 1 | 1 | 0.4c | 0.4c |

## Does the repair give better chances?

It does, as it must, and by little. Over the macro ladders, the weighted repair lowers the Brier score by 0.0013, from 0.0848 to 0.0835, and the logarithmic loss by 0.0035 (Table 3). As the theorem says, the equal repair lowered the squared error of all 253 boards that were out of order. The weighted repair lowered it on 95% of them. Weighting by the spread is a real choice, and it helps: the weighted repair gains twice as much as the equal one, and the difference between them is clear of zero.

**Table 3.** The Brier score and the logarithmic loss of each step on the macro ladders, against the step before it. A negative change is an improvement. Intervals are 95%, from resampled events.

| Method | Against | Events | Brier | Change | Interval | Change in log loss | Interval |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Equal repair | midpoints | 165 | 0.0841 | −0.0006 | −0.0011 to −0.0003 | −0.0010 | −0.0016 to −0.0004 |
| Weighted repair | midpoints | 165 | 0.0835 | −0.0013 | −0.0020 to −0.0007 | −0.0035 | −0.0054 to −0.0019 |
| Weighted repair | equal repair | 165 | 0.0835 | −0.0007 | −0.0011 to −0.0003 | −0.0025 | −0.0040 to −0.0013 |
| Curve | weighted repair | 165 | 0.0834 | −0.0001 | −0.0007 to +0.0005 | −0.0021 | −0.0046 to +0.0006 |
| Anchor alone | weighted repair | 77 | 0.0991 | +0.0198 | +0.0048 to +0.0345 | +0.0634 | +0.0183 to +0.1097 |
| Blend | weighted repair | 65 | 0.0767 | +0.0009 | −0.0040 to +0.0062 | +0.0069 | −0.0082 to +0.0242 |

The gain comes only from wide quotes (Figure 2). We split the boards by whether any contract has a spread over 10 cents. On the 156 boards that do, the repair lowers the Brier score by 0.0068, from 0.1128 to 0.1060. On the 817 that do not, it lowers it by 0.00001. A strategy that reads its chances from tight quotes therefore gains nothing that matters from the repair. One that reads midpoints whatever the spread gains more, but most of that gain is a correction of midpoints that were never prices.

![Figure 2](media/gains.svg)

**Figure 2.** The change in the Brier score from the weighted repair, with 95% intervals from resampled events, for all four macro ladders, for the boards split by their widest spread, and for each ladder.

On Bitcoin's ladders, the repair changes the Brier score by less than 0.00001, because the violations there are so small.

## Which way to make three prices sum to one?

On football, all four ways are equally good, because there is almost nothing to repair. The midpoints of the three contracts sum to 99.8% on average at the decision and to 100.2% at kick-off. The asks sum to 103.0% and 102.0%, and the bids to 96.6% and 98.3%. The three asks sum to less than one on 0.2% to 0.6% of the boards, and never after the fees.

Every method lowers the Brier score at the decision by 0.0001 or less, from 0.1986 over 4,278 matches. On the 278 boards whose midpoints were off by 2 cents or more, dividing lowers it by 0.0006 and weighted squares by 0.0011. The difference between those two, 0.0005, has an interval from −0.0013 to +0.0003. At kick-off, no method differs from dividing by more than its interval on either set.

A note on the issue raised one worry about dividing: on boards with many long shots, it takes too much from the favourites. These boards cannot answer it. Three outcomes with a total near one leave no excess to divide. The question stays open for boards with dozens of outcomes, in #4061.

## Does a curve or an outside forecast add anything?

A smooth curve adds little that can be measured. It changes the Brier score by −0.0001 and the logarithmic loss by −0.0021 against the weighted repair, and both intervals include zero. The curve does carry an assumption, that the market's distribution is Normal. The data do not punish that assumption on the macro ladders. On Bitcoin, the curve is slightly worse than the prices, by 0.0003 with an interval from 0.0000 to 0.0006, over only 12 months.

The outside forecasts are worse than the prices. The anchor's Brier score on CPI is 0.0984 against 0.0768 for the repaired prices, and the interval of the difference, 0.0033 to 0.0395, excludes zero. On GDP and on Bitcoin, the anchor is also worse, by 0.0130 and 0.0011, but those intervals include zero.

Nor does a blend help. The weight learned from the past was 0.22 on average for CPI and 0.33 for GDP. With those weights, the blend's score differs from that of the prices by +0.0012 on CPI and −0.0009 on GDP, and both intervals include zero. For Bitcoin, the weight was zero at each decision: the past never favoured the volatility model over the price. The market thus seems to hold what these three public models know. This agrees with the project's earlier tests of a nowcast and of a weather forecast.

## Can a taker earn the difference?

No rule did (Table 4 and Figure 3). The repaired chances produced no trade at all, in any of the four settings. The reason is plain from Table 1. When no two quotes cross, some coherent set of chances fits inside all of them. The repair moves the wide quotes most, and a wide quote has its ask far from any fair value. So no repaired chance beat a cost by 2 cents after the fee. The same holds in football. Over four repairs and three least edges, the rules made between none and ten trades on 4,278 matches, which is too few to judge.

**Table 4.** The taker rules on the macro ladders. Amounts are cents a trade, for one contract or for one spread of two contracts. The profit is net of the spread and the fee, with a standard error clustered by event. "Kelly return" is the return a dollar with each stake in proportion to its Kelly share.

| Fair value | Shape | Least edge | Trades | Events | Mean edge | Mean cost | Mean profit | Error | t | Kelly return |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Weighted repair | both | 2c and 5c | 0 | 0 | none | none | none | none | none | none |
| Curve | single | 2c | 545 | 109 | 3.6 | 59.1 | −0.7 | 1.5 | −0.47 | −0.5% |
| Curve | single | 5c | 168 | 69 | 7.0 | 48.1 | −3.4 | 3.2 | −1.09 | −3.3% |
| Curve | spread | 2c | 285 | 96 | 4.0 | 97.5 | −1.8 | 2.5 | −0.69 | +4.5% |
| Curve | spread | 5c | 118 | 63 | 7.4 | 91.9 | +1.3 | 4.4 | +0.31 | +8.2% |
| Blend | single | 2c | 204 | 44 | 5.7 | 53.7 | −1.2 | 5.0 | −0.24 | −12.8% |
| Blend | single | 5c | 111 | 29 | 9.5 | 57.0 | −8.3 | 7.8 | −1.07 | −18.0% |
| Blend | spread | 2c | 68 | 21 | 3.6 | 96.8 | −2.7 | 4.6 | −0.59 | −4.6% |
| Blend | spread | 5c | 27 | 12 | 6.6 | 93.4 | −4.5 | 8.2 | −0.55 | −10.0% |

The curve and the blend did trade, and they found no profit. Seven of the eight mean profits are negative, and none is more than 1.1 standard errors from zero. Each rule expected 3.6 to 9.5 cents a trade by its own fair value. For the curve's single contracts at the least edge of 2 cents, the expected 3.6 cents is 2.8 standard errors above the profit that came. The fair value was therefore wrong where it disagreed with the market, and not only unlucky. The other rules have too few events for such a statement.

![Figure 3](media/profits.svg)

**Figure 3.** The mean profit of a trade, net of the spread and the fee, for each of the eight rules that traded. Bars are 95% intervals, clustered by event.

Waiting an hour does not change this. If a trade counts only when its price could still be had one hour after the decision, 69% to 85% of the trades remain. Their mean profits run from −6.8 to +0.6 cents, and none is more than one standard error from zero. Sizing by the edge does not help either. The spreads on the curve had a positive Kelly return, but two of eight is what chance could give, and their profit at equal contracts is within 0.7 standard errors of zero.

## Discussion

The results fit one explanation. A midpoint is a chance only when the bid and the ask are close. When they are far apart, the midpoint is an accident of two resting orders, and its neighbours contradict it. The contradiction is real in the arithmetic and absent from the market, because nobody offers to trade at a midpoint. So midpoints are often incoherent, quotes almost never are, the repair helps only on wide boards, and the repair is never worth a trade.

This suggests a practical rule for work that reads chances from ladders. The repair is free, it cannot hurt the squared error, and weighting by the spread makes it better. But a filter on the spread does most of the same work. A board with a spread to 10 cents needs no repair.

It also cautions against one kind of evidence. A study could report that coherent prices beat raw prices, with an interval that excludes zero, and offer that as proof of an inefficient market. Predd et al. (2009) show that the sign was known before the data were read. The comparison that has content is with the size of the spread, or with the ask.

The outside anchors fail for a different reason. They are public, and the traders of these markets can read them. That a learned weight of 0.2 to 0.3 did not improve the score suggests that the market had already used them. It does not show that no forecast could help. The CPI anchor has one error for every horizon, and its chances are known to be too confident.

## Limitations

- **Few independent events.** The macro ladders hold 165 events, the GDP blend 10 and Bitcoin 12. A true edge of one or two cents a contract would not be visible here.
- **No size on offer.** The candles give prices without quantities. The 12 locked pairs may have been for a few contracts each.
- **Hourly quotes.** A crossing that opened and closed within an hour is not seen. The scan therefore understates what a fast trader could find.
- **Taker rules only.** A maker who rests orders at the repaired chance would pay a lower fee and no spread, but would be filled when the market moves against the order. These data cannot test that.
- **Bitcoin has trades, not quotes.** Last trades of different strikes can be up to a day apart, so some of the disorder is a matter of time. No profit is reported there.
- **One curve.** The Normal curve has thin tails. A curve with heavier tails could fit the far strikes better. We tried no other, so that the count of trials stays honest.
- **Three-way boards only.** The comparison of repairs of a partition says nothing about boards with many long shots (#4061).
- **One fee for all years.** The study applies Kalshi's present taker fee to each series and each year.

## Conclusion

Making a board of prices coherent improves its score, but it could not do otherwise. The gain is 0.0013 of a Brier score of 0.0848 on Kalshi's macro ladders, and nothing that matters on boards with tight quotes. Repaired prices gave a taker no trade. A fitted curve and a blend with public nowcasts gave trades with no measurable profit. On these markets, prices that contradict each other show where nobody is quoting, not where somebody is wrong.

## References

- Bürgi, C., Deng, W., & Whelan, K. (2025). *Makers and takers: The economics of the Kalshi prediction market*. UCD Centre for Economic Research Working Paper WP25/19. [ucd.ie](https://www.ucd.ie/economics/t4media/WP2025_19.pdf).
- Gneiting, T., & Raftery, A. E. (2007). *Strictly proper scoring rules, prediction, and estimation*. Journal of the American Statistical Association, 102(477), 359–378. [doi.org/10.1198/016214506000001437](https://doi.org/10.1198/016214506000001437).
- Predd, J., Seiringer, R., Lieb, E. H., Osherson, D., Poor, V., & Kulkarni, S. (2009). *Probabilistic coherence and proper scoring rules*. IEEE Transactions on Information Theory, 55, 4786. [doi.org/10.1109/TIT.2009.2027573](https://doi.org/10.1109/TIT.2009.2027573).
- Saguillo, O., Ghafouri, V., Kiffer, L., & Suarez-Tangil, G. (2025). *Unravelling the probabilistic forest: Arbitrage in prediction markets*. arXiv preprint. [arXiv:2508.03474](https://arxiv.org/abs/2508.03474).

## Appendices

### Reproduce

The Polymarket trades, the nowcasts, the Bitcoin bars and the football quotes are on the project's private data volume. `--pull` reads the Kalshi candles and the Polymarket strikes from their public APIs, in about ten minutes.

```bash
uv run python scripts/coherent_ladders_study.py --pull
uv run python scripts/paper_figures.py coherent-strike-ladders
uv run pytest tests/test_coherent_ladders_measures.py tests/test_coherent_ladders_boards.py tests/test_coherent_ladders_results.py -q
```

The markets were read on 24 December 2026. The bootstrap uses seed 3785. In `results.jsonl`, the `score` rows hold each comparison by ladder and by days to the cutoff. The `partition` rows hold football's. The `trade` rows hold each rule in total, by ladder, and with the price still on offer an hour later. The study tried 12 taker rules on the macro ladders and 12 on football, and all are in the file. Claude models (Anthropic) wrote the study and this paper. No person reviewed the text before it was merged.

### Scores by ladder

**Table 5.** The Brier score of each ladder's midpoints, and the change from each step, with 95% intervals.

| Ladder | Midpoints | Weighted repair against midpoints | Curve against repair | Anchor against repair | Blend against repair |
| --- | --- | --- | --- | --- | --- |
| CPI | 0.0784 | −0.0016 (−0.0029 to −0.0006) | +0.0004 (−0.0005 to +0.0013) | +0.0216 (+0.0033 to +0.0395) | +0.0012 (−0.0036 to +0.0066) |
| Payrolls | 0.1554 | −0.0018 (−0.0036 to −0.0004) | −0.0007 (−0.0022 to +0.0008) | none | none |
| Fed | 0.0060 | −0.0001 (−0.0003 to 0.0000) | 0.0000 (0.0000 to +0.0001) | none | none |
| GDP | 0.0988 | −0.0014 (−0.0040 to 0.0000) | −0.0002 (−0.0025 to +0.0021) | +0.0130 (−0.0046 to +0.0357) | −0.0009 (−0.0161 to +0.0161) |
| Bitcoin | 0.0375 | 0.0000 (0.0000 to 0.0000) | +0.0003 (0.0000 to +0.0006) | +0.0011 (−0.0007 to +0.0032) | 0.0000 (0.0000 to +0.0001) |
