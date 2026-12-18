# Backing a Named Bookmaker Against the Consensus: A Football Edge That Rests on Prices the Market's Maximum Never Saw

A price that is far above the consensus of many bookmakers can have a positive expected value. We study a rule that bets one unit at the best price of up to 14 named bookmakers when that price is above the consensus probability, less a margin of 0.05. The rule runs on twelve European football divisions. From 2005 to 2026 its 856 bets returned +22.0% per unit staked (t = 4.32). The bankroll earned 10.9% a year against 1.8% for bills, with a Sharpe ratio of 0.96 and a drawdown of 14%. But 553 of the bets are at a named price above football-data's maximum price for the same outcome. If that maximum covers the named bookmakers, the two prices were not taken at the same moment. Those bets return +27.6%, and the other 303 return +11.6% (t = 1.70). The same 856 bets earn +0.9% at the average price, and +10.5% when each price is cut to the maximum. A paper trade of the profit needs about 284 bets, which is 16 years at the 18 bets a season of recent files. A paper trade that records each price and the consensus at one time can answer the main doubt much sooner.

**Status:** Published 2026-12-18. Changes since are in the addenda at the end.

## Introduction

Football bookmakers do not all post the same price at the same time. A bettor who holds accounts at many bookmakers can take the best price on offer. That price has a positive expected value when it is above the outcome's true probability. Kaunitz et al. (2017) estimate that probability by the consensus, the mean price of many bookmakers. They report that a rule which bets where the best price beats the consensus made money in a backtest, in a paper trade and with real money. Their live result was not significant, and the bookmakers then limited their accounts.

This paper studies one form of that rule, `football-odds-dispersion-named-books`, whose page is on the site ([strategy page](https://open-familyoffice.com/strategies/football-odds-dispersion-named-books.html)). It bets at the best price of the bookmakers that the data name, not at the anonymous best price of the whole market. The project's evaluator gave it the verdict *paper trade*, so by the project's rule it gets a paper. Its record leaves one doubt that comes before all others. In most of its bets, the named bookmaker's price is above the market's maximum price in the same file. That cannot happen if both prices were taken at one moment from one set of bookmakers that includes the named one. So the rule may use a consensus taken at one time to find a price that was on offer only at another time. The paper bears on the project's thirteenth research question, what the units with the verdict "paper trade" have found ([research questions](../../docs/research-questions.md)). It also bears on the fifth, how long to paper trade, and the sixth, whether closing line value predicts profit.

The contributions are these:

- A replay of the recorded backtest, bet by bet, that matches the record on each of its 5,071 match dates and on each of its 856 bets.
- A test of the main doubt: the bets above the market's maximum against the rest, in each of the two eras of the data, and the same bets at the maximum, at the average price and at the closing prices.
- A comparison with the rule's parent, which bets at the anonymous maximum, on the same matches.
- The groups, the bookmakers, the divisions and the seasons, with the equity factors.
- The failures that could end the edge, and what a paper trade must measure, and for how long.

## Related work

Kaunitz et al. (2017) are the source of the consensus rule ([review](../../docs/literature/beating-the-bookies.md)). They estimate each outcome's probability as one over the mean price of 3 to 32 bookmakers, less a margin $\alpha$. They bet when the best price is above one over that probability, with $\alpha = 0.05$. Their closing-odds backtest from 2005 to 2015 returned 3.5% on 56,435 bets. Their 672 live and paper bets returned 6.2%, which our review found is not significant against a random bettor (p = 0.089). Our review also notes two points that matter here. They chose $\alpha$ from ten values on the same data as the backtest. And they give no results by bookmaker, so the edge may belong to a few soft bookmakers rather than to the market. This paper gives those results. It also differs from the source in its data: pre-match prices of twelve divisions, not closing prices of 818 leagues.

Angelini and De Angelis (2019) test the efficiency of eleven European leagues with the best price of 41 bookmakers ([review](../../docs/literature/football-betting-efficiency.md)). They use the same files as this paper. Our review found that none of their mean returns was significant. Our review notes that their best price may not be bettable, because the maximum of many quotes picks up stale or mistaken prices. This rule's parent bets at such a maximum, and this rule tries to avoid it.

Wunderlich and Memmert (2020) show that a bettor can profit without being more accurate than the bookmaker ([review](../../docs/literature/betting-returns-accuracy.md)). The bettor only chooses which prices to take, so an error in one bookmaker's price is enough. This rule is an extreme case: its forecast is the bookmakers' own mean, so it cannot be more accurate than the market. Štrumbelj (2014) shows that Shin's model gives more accurate probabilities from football prices than a plain division by the sum of the implied probabilities ([review](../../docs/literature/shin-betting-odds.md)). The harness reads the closing line through Shin's model.

Four earlier papers of this project bear on the result. [Betting the best price against a sharper reference](../football-price-beats-reference-equal/README.md) studies a portfolio whose consensus sleeve is this rule's parent. It found that the parent's early losses came in its first two seasons, and that its prices there may have been stale. [Backing Portuguese favourites at the best price](../football-flb-calibration-portugal/README.md) found a rule whose edge rested for half its size on one bookmaker, Interwetten. [Does closing line value predict betting profit?](../closing-line-value/README.md) found that realised returns follow closing line value one for one, and that closing line value is far less noisy than profit. [How long must a paper trade run?](../paper-trading-length/README.md) counts a betting rule's test in bets.

## Method

**Terms.** A *bet* stakes one unit at a decimal price $o$. It returns $o - 1$ per unit if the outcome happens and $-1$ if not. The *implied probability* of a price is $1/o$. The *margin* of a bookmaker's three prices on a match is the sum of their implied probabilities less 1. A *fair probability* is an implied probability divided by that sum. The *consensus probability* of an outcome is

$$
p_{\mathrm{cons}} = \frac{1}{\bar{o}},
$$

where $\bar{o}$ is the mean pre-match price of the outcome across the bookmakers that the data follow. The *maximum price*, called `Max` in the files, is the highest pre-match price of the outcome across those bookmakers. A *named price* is the price of one bookmaker that the files name. *Closing line value* (CLV) is $o \cdot c - 1$, where $c$ is the outcome's Shin probability from the closing prices (Štrumbelj, 2014). The *Sharpe ratio* is the mean return over bills divided by its standard deviation, annualised by the square root of the match dates a year. The *maximum drawdown* is the largest fall of the bankroll from its running peak. *Out of sample* means after the source's sample ended. A *trial* is one unit tested in a family of related units.

**The data.** The matches are football-data.co.uk's files of twelve divisions: the four English divisions, the top two of Germany, Italy and Spain, France's second division and Greece's first ([review](../../docs/literature/football-data.md)). The files give each match's pre-match prices, taken on the Friday afternoon before a weekend match or the Tuesday afternoon before a midweek match. They give no minute for any price. They give the mean and the maximum price across all the bookmakers that their source follows, and the prices of some named bookmakers. The rule reads 14 bookmakers' codes, and most matches hold fewer of them. The mean and the maximum come from Betbrain to 2018/19 and from Oddsportal from 2019/20. Our review of the files warns that the averages change source, so they are not one consistent series, and the paper splits the bets by era for that reason. Closing prices are Pinnacle's from 2012/13, and those of several bookmakers from 2019/20. The data's provider reports that Pinnacle's prices have been out of date since 23 July 2025. The bill rate is FRED's three-month Treasury bill rate (`DTB3`). The data are held on the project's private store and are not published with this paper.

**The rule.** For each match and each outcome, the rule computes $p_{\mathrm{cons}}$ from the mean price. It finds the highest pre-match price of the outcome among the named bookmakers that have all three prices of the match. From 23 July 2025 it leaves Pinnacle out. It bets one unit, 1% of the bankroll, at that price and with that bookmaker, when

$$
o > \frac{1}{p_{\mathrm{cons}} - \alpha}, \qquad \alpha = 0.05.
$$

It places no bet on a match without a mean price, or with no named bookmaker that has all three prices. The rule's forecast for the scoring checks is the consensus probabilities, scaled to sum to 1. The market is football's home, draw and away bets at individual bookmakers. The horizon is daily, and the data run from 29 July 2005 to 31 May 2026, on 5,071 match dates.

**The parent.** The rule revises `football-odds-dispersion-all-divisions`, which applies the same consensus and margin but bets at the maximum price. That rule placed 1,962 bets that returned +4.9% per unit staked, and it was rejected. Its write-up named the weakness that this rule tries to fix: the maximum names no bookmaker. So it may hold stale quotes, wrong quotes and prices that a bettor cannot take. The rule here keeps everything else unchanged, and bets only at a price that a named bookmaker posted.

**The harness.** The project's harness replays each rule day by day, on the information known before each match date. It charges no commission, because the price already holds the bookmaker's margin. Returns are before tax. The evaluator gives one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the unit forward on new data with no money at risk. It needs a deflated Sharpe ratio (DSR) of at least 0.95 over the family's trials (Bailey & López de Prado, 2014). It also needs StepM to reject a zero alpha at a 10% family-wise error (Romano & Wolf, 2005), a positive excess over bills, a drawdown of at most 50%, and at least one bet. The record ran under protocol version 13.

**The family and the trials.** The rule is the third trial of the `football-odds-dispersion` family. The first ran the source's rule on the four English divisions, with 598 bets that lost 1.6% per unit, and the second is the parent. Both were rejected. This revision was chosen after both results were known, and its thesis was written before its test. The recorded DSR counts the three trials. The source chose $\alpha$ on data from 2005 to 2015, so the bets to the end of 2015 are inside the sample that chose the parameter. Only the bets after 2015 are out of sample. Data snooping, the choice of a rule after seeing results on the same data, is a risk for the revision as a whole, and the DSR allows only for the count of trials.

**The study.** A script replays the rule with the harness's own replay and keeps each bet (Appendices). The run matches the recorded backtest on each of its 5,071 dates, with a largest difference of 0, and with the same 856 bets. The script also replays the parent on the same matches, which gives its recorded 1,962 bets. Each t-statistic is the mean profit per unit staked over its standard error, with the bets taken as independent. The groups, the prices and the counts come after the test. They describe the recorded rule, and they are not new trials. Figure 1 is animated, because its argument is a build-up: the parent, then the rule.

## Does the rule beat bills?

The rule beat bills by a wide margin, with a small drawdown. Table 1 gives the recorded run. From July 2005 to May 2026 the bankroll grew 764%, or 10.9% a year, against 1.8% a year for bills. Its Sharpe ratio was 0.96 and its volatility 9.2% a year. Its worst drawdown was 13.7%. The DSR is 0.994 over three trials, and StepM rejects a zero alpha. The mean stake of the bankroll on a date was 0.17%, and the rule had a bet open on 12% of the dates.

**Table 1.** The recorded backtest, 29 July 2005 to 31 May 2026, 5,071 match dates. Returns are net of the prices taken and before tax. The random bets are at the same prices as the rule's bets, and the favourite control bets the favourite of each of the same matches.

| Measure | The rule | Reference |
| --- | --- | --- |
| Bets | 856 | The parent: 1,962 |
| Profit per unit staked | +21.97% (t = 4.32) | The parent: +4.89% (t = 1.60) |
| Share of bets won | 49.3% | — |
| Mean price | 2.78 | — |
| Return a year | 10.9% | Bills: 1.8% |
| Sharpe ratio | 0.96 | — |
| Maximum drawdown | 13.7% | The parent: 59.4% |
| Deflated Sharpe ratio | 0.994 over 3 trials | Level: 0.95 |
| Random bets at matched prices | −7.98% per unit | — |
| Favourite of the same matches | −4.97% per unit | — |
| Mean CLV, 341 bets with a close | +10.0% | 88.0% beat the close |
| Log loss of the consensus | 1.0135 | Closing prices: 1.0095 |

The record passes every check of the verdict. It fails only the log and Brier scores against the closing prices. The forecast is the consensus of pre-match prices, unchanged from the parent, so the closing prices, which know more, score better. The rule does not need a better forecast. It needs a price above the consensus, which is a question of prices, not of forecasts (Wunderlich & Memmert, 2020).

![Figure 1](media/wealth.svg)

**Figure 1.** The bankroll of the parent at the maximum price, then of the rule at a named price, with three-month bills, from July 2005. Each line is the wealth at each month's end, from 1, staking 1% a bet. The figure shows the parent first, then adds the rule.

The difference from the parent is in its first two seasons. Figure 1 shows the parent losing 59% of its bankroll in 2005/06 and 2006/07, when its 768 bets lost 10.1% per unit (t = −2.21). In the same seasons, the rule placed 238 bets at +20.8% (t = 1.98). After those seasons, the parent's 1,194 bets returned +14.6% and the rule's 618 bets +22.4%. The two rules share 326 bets, on the same outcome of the same match, and those returned +11.7%. So the rule kept a minority of the parent's bets, and added 530 bets that the parent did not place.

The result holds after the source's sample. Inside it, to the end of 2015, 625 bets returned +22.4% (t = 3.55), with a Sharpe ratio of 1.28. After it, 231 bets returned +20.8% (t = 2.59), with a Sharpe ratio of 1.02 over 2,595 dates. The equity factors explain none of the return. On 3,179 days with factor data, the Fama–French five factors with momentum explain 0.2% of the variance of the excess return. The loading on the stock market is −0.018 ($\pm$ 0.011), and the alpha after the factors is 9.2% a year ($\pm$ 2.1%).

## Are the named prices on offer at the time of the consensus?

The main doubt is about time, and the files cannot settle it, but they bound it. The maximum is the highest price across the bookmakers that the source follows, and we assume that these include the named ones. Then a named price above the maximum means the two were not taken from the same set of prices at the same moment. The provider's page supports a separate collection: its odds come from Betbrain, Oddsportal and the bookmakers themselves. In the matches from the rule's first bet, a named bookmaker has some price above the maximum in 14.7% of 69,241 matches before 2019/20, and in 2.3% of 33,547 matches after. These counts leave Pinnacle out from 23 July 2025, as the rule does, because its stale prices would add many more.

Most of the rule's bets are such prices. Of its 856 bets, 553 are at a named price above the maximum for the same outcome, by a median of 9.0%. Table 2 splits them from the rest, in each era of the data. The bets above the maximum returned +27.6% per unit, at a mean price of 3.04. The bets at or under the maximum returned +11.6%, at a mean price of 2.29, with a t-statistic of only 1.70. The split is the same in each era: about +30% and +12% to 2018/19. From 2019/20, only 14 bets are at or under the maximum.

**Table 2.** The rule's bets at a named price above football-data's maximum price for the same outcome, and at or under it, by the source of the mean and maximum prices.

| Group | Bets | Mean price | Profit per unit | t |
| --- | --- | --- | --- | --- |
| All bets | 856 | 2.78 | +21.97% | 4.32 |
| Above the maximum | 553 | 3.04 | +27.62% | 3.99 |
| At or under the maximum | 303 | 2.29 | +11.64% | 1.70 |
| Betbrain, to 2018/19, above | 443 | 3.13 | +29.56% | 3.69 |
| Betbrain, to 2018/19, at or under | 289 | 2.30 | +11.69% | 1.67 |
| Oddsportal, from 2019/20, above | 110 | 2.67 | +19.83% | 1.53 |
| Oddsportal, from 2019/20, at or under | 14 | 2.27 | +10.71% | 0.31 |

Two causes fit the bets above the maximum, and they predict different things for a live trader. The first cause is the rule's thesis: a slow or independent bookmaker posts a line that differs from the market's, and a bettor at that moment can take it. The second is a gap in time. The named price may have been read before the market moved, and the mean after it. The rule would then use a later consensus to find an earlier price, which a trader who saw that consensus could not take. The bookmaker's whole line supports neither cause over the other. On a median bet, the bookmaker's own fair probability of the outcome is 5.7 points under the consensus, and its margin is 9.7%. The bookmaker is not offering one cheap price. Its whole line differs from the market's.

![Figure 2](media/prices.svg)

**Figure 2.** The mean profit per unit staked, with a 95% interval, of the rule's bets at the price taken and at other prices, of its groups, and of the parent. The rows from "Bets with a close" are the 341 bets with a closing price of a named bookmaker. The rows from "Own book closes" are the 136 bets with a closing price of the bookmaker that gave the price.

The other prices of the same bets show how much of the return rests on the gap. Table 3 gives each. Cut to the maximum where the maximum is lower, the 856 bets return +10.5% (t = 2.42), half of the recorded return. At the average price they return +0.9% (t = 0.22). So the bets are near fair at the consensus price, as the consensus model expects. The whole of their profit is in the price above the consensus, and half of it is in the part of the price above the maximum.

**Table 3.** The same bets at other prices. Each line compares the bets that have the other price, at that price and at the price taken.

| Price | Bets | Profit at that price | Profit at the price taken |
| --- | --- | --- | --- |
| Cut to the maximum | 856 | +10.48% (t = 2.42) | +21.97% |
| The average price | 856 | +0.85% (t = 0.22) | +21.97% |
| The best named closing price | 341 | +1.91% (t = 0.32) | +10.53% (t = 1.64) |
| The fair closing price | 341 | −0.72% (t = −0.13) | +10.53% |
| The same bookmaker's closing price | 136 | +6.08% (t = 0.56) | +11.26% (t = 0.98) |

The closing prices add a little evidence for the thesis. Of the 136 bets with a closing price of the same bookmaker, 64% have the same price at the close, and 32% a lower one. A price that did not move can be a slow bookmaker, which is the thesis, or a stale entry in the files. The 341 bets with a closing price of a named bookmaker have a mean CLV of +10.0%, and 88.0% of them beat the close. Their CLV is +11.6% above the maximum and +8.7% at or under it. But the rule takes the best of many prices, so most of its bets beat a closing consensus partly by construction. At the best named closing price, the same bets return only +1.9%. These closing prices exist only from 2012/13, and mostly from 2019/20, so they cover few of the early bets above the maximum.

## Do the groups, the bookmakers and the seasons agree?

The return is spread across the divisions and the bookmakers, but it rests on long prices and on a few bookmakers. Every division returned more than zero, from +1.5% in the English third tier to +35.1% in Italy's first division (Appendices, Table 7). Away bets returned +35.4% on 357 bets, and home bets +13.2% on 446. The 53 draws returned +5.4%. Bets at prices below 2.50 returned +11.0% (t = 2.50), those from 2.50 to 5 returned +25.4%, and the 55 bets at 5 or more returned +92.6%. So the longer the price, the larger the return. The favourite–longshot bias predicts the opposite at a fair price, because long prices tend to be too short (Snowberg & Wolfers, 2010). The long bets are few, so this pattern is weak evidence either way.

**Table 4.** The rule's bets by the bookmaker that gave the price.

| Bookmaker | Bets | Mean price | Profit per unit | t |
| --- | --- | --- | --- | --- |
| Interwetten | 275 | 2.10 | +11.60% | 1.85 |
| Stan James | 117 | 3.42 | +50.96% | 2.67 |
| Bet&Win | 116 | 3.12 | +33.87% | 2.32 |
| William Hill | 114 | 2.70 | +12.19% | 0.98 |
| Bet365 | 66 | 3.12 | +23.24% | 1.05 |
| Ladbrokes | 53 | 3.04 | +49.30% | 2.23 |
| VC Bet | 52 | 3.72 | +10.79% | 0.44 |
| Sportingbet | 25 | 2.73 | +23.02% | 0.88 |
| Blue Square | 17 | 2.64 | −5.65% | −0.16 |
| Pinnacle | 12 | 3.07 | −66.67% | −2.90 |
| Gamebookers | 9 | 2.15 | −6.00% | −0.20 |

Four bookmakers give 622 of the 856 bets (Table 4). Interwetten gives the most, at short prices and a modest return, as in the Portuguese paper. Stan James gives the largest return, +51.0% on 117 bets. Without it, the other 739 bets return +17.4% (t = 3.44). Pinnacle, whose closing line is the usual benchmark of the market ([review](../../docs/literature/football-data.md)), gives 12 bets that lost two thirds of their stakes. That agrees with the thesis in one way: where the sharpest bookmaker is above the consensus, the consensus was right. A live trader would need accounts at these bookmakers, or at the ones that now hold their customers.

The seasons agree to 2017/18 and then thin out. The rule returned more than zero in 14 of the 21 seasons (Appendices, Table 6). It placed 142 bets in 2005/06 and 54 in 2017/18, but only 124 in the seven seasons from 2019/20. Figure 3 shows the fall. The files hold fewer named bookmakers in recent seasons, and the named prices are above the maximum far less often. So the recent seasons say little: their 124 bets returned +18.8% on average, with losses in four of the seven seasons.

![Figure 3](media/seasons.svg)

**Figure 3.** The bets of the rule at a named price and of the parent at the maximum price, in each season from 2005/06 to 2025/26.

## What could make it fail?

**A price that was not on offer.** If the named prices above the maximum were read at another time than the consensus, a trader cannot take them at the consensus's time. The return would then fall towards that of the bets at or under the maximum, +11.6% with a t-statistic of 1.70, or towards the +10.5% of the bets cut to the maximum. Both are still positive, but neither is significant on its own at the usual level.

**Stake limits.** The test assumes that each named price takes a stake of 1% of the bankroll. Kaunitz et al. (2017) had their stakes limited to as little as 1.25 to about 11 dollars, within weeks or months of their first real bets. The edge here is at a few bookmakers, and not at Pinnacle. So the rule's capacity is small, and an account that is limited ends its share of the edge.

**Fewer bets.** The rule placed about 18 bets a season from 2019/20. The bookmakers named in the files have changed, and some have left. A live trader with more accounts would see more prices, and more of them stale. The rule's `wanted` entry names the dataset that would test this: the prices of each bookmaker with the time of each quote.

**A sharper market.** Bookmakers that follow the market faster would post fewer prices above the consensus. The rule would place fewer bets, and their CLV would fall towards zero.

**What would refute it.** The rule fails its paper trade if its bets, taken at prices that are on offer at the time of the consensus, show a mean CLV at or below zero over the length below. It also fails if a large share of its signals are at prices that are gone by the time a bet can be placed. A loss over the much longer length that a test of profit needs would refute it as well.

## What must a paper trade show?

A paper trade of the profit alone would take many years. [How long must a paper trade run?](../paper-trading-length/README.md) counts a betting rule's test in bets. A one-sided test at 5% with 80% power needs about

$$
n = \left(\frac{(z_{0.05} + z_{0.2})\,\sigma}{\mu}\right)^2
$$

bets, where $\mu$ is the planned profit per unit and $\sigma$ is the standard deviation of one bet's profit. Here $\sigma = 1.49$. Table 5 gives $n$ for three planned edges. At the recorded edge of +22.0%, the test needs 284 bets. At the +11.6% of the bets at or under the maximum, it needs 1,012. The rule placed 17.7 bets a season from 2019/20 to 2025/26. So the test of profit needs 16 years at the full edge and 57 years at the smaller one. The paper's calendar rule, $6.2/S^2$ years, gives about 7 years at a Sharpe ratio of 0.96.

**Table 5.** The bets and the seasons that a one-sided test at 5% with 80% power needs, at 17.7 bets a season.

| Planned edge | Measure | Bets | Seasons |
| --- | --- | --- | --- |
| +21.97%, the record | Profit | 284 | 16.0 |
| +11.64%, at or under the maximum | Profit | 1,012 | 57.1 |
| +10.98%, half the record | Profit | 1,136 | 64.1 |
| +10.0%, the mean CLV | CLV | 9 | 0.5 |
| +5.0%, half the mean CLV | CLV | 36 | 2.0 |

A paper trade of CLV is short, but here it must be measured with care. The CLV of the 341 bets with a close has a mean of +10.0% and a standard deviation of 0.12 per bet, so the test needs 9 bets at the full CLV and 36 at half of it. But the rule's CLV is high partly by construction, because it takes the best of many prices. And a stale price in the data would give a high CLV too. So a test of CLV is useful only on prices that were truly on offer.

The paper trade should record four things for each signal. First, the time at which it read the consensus and the named price, from one snapshot of the market. Second, whether the named bookmaker still offered the price when a bet could be placed, and whether it took the full stake. Third, the closing price of the same bookmaker and of the market, so that CLV can be measured on prices that were on offer. Fourth, whether the price was above the market's maximum in the same snapshot. The share of signals still on offer answers the main doubt within one season. The CLV of those signals then tests the edge within about two seasons, and the profit is the check on it over the years.

## Discussion

The rule's record shows a large return, but most of it rests on a feature of the data that a live trader may not see. The bets earned +22.0% per unit over 856 bets, with a t-statistic of 4.32, a DSR of 0.994 over three trials, and a drawdown of 14%. They earned after the source's sample, in every division, and without any one bookmaker. The equity factors explain none of the return. These results suggest that the named prices do hold information that the maximum lost.

The thesis held in its own terms. The parent's losses in its first two seasons were at maximum prices that no named bookmaker offered, and the rule avoided them. But the rule's gain over the parent did not come only from avoiding those prices. It came more from a second set of prices: named prices above the maximum, which return +27.6%. Those prices are evidence that the named prices and the maximum were not read together. That agrees with what Kaunitz et al. (2017) saw in their paper trade, where about 30% of the prices had already changed when they were checked.

Three explanations remain, and the files cannot choose between them. The first is the thesis: some named bookmakers post lines that differ from the market's for a time, and a bettor can take them. The second is a gap in time between the named prices and the consensus, which would make the bets above the maximum a form of look-ahead bias, the use of information not known when a bet is placed. The third is errors in the files' named prices. The second and third predict that a live trader cannot take the prices. The return at or under the maximum, +11.6%, and the return cut to the maximum, +10.5%, are near the size of the parent's return after its first two seasons, +14.6%. So without the doubtful prices, the rule may hold an edge of about 10%, which the files cannot show to be significant.

The closing prices give a partial check. The bets beat the closing line by +10.0% on average, which agrees with the closing-line paper's finding that CLV and profit move together. But the rule's bets are near fair at both the average price and the best named closing price. That is what both the thesis and a gap in time predict, so the check does not separate them.

## Limitations

- **The time of the prices.** The files give no minute for any price, and the named prices and the mean may come from different reads. This is the main limit of the paper, and only new data can remove it.
- **Closing prices.** Closing prices of a named bookmaker start in 2012/13, so CLV covers 341 of the 856 bets, and few of the early bets above the maximum.
- **A parameter chosen on the test's data.** The source chose $\alpha = 0.05$ on data from 2005 to 2015. Only the 231 bets after 2015 are out of sample.
- **The family.** The DSR counts three trials. The revision was chosen after its two siblings' results were known, and the correction for that choice is only the count of trials.
- **Post hoc groups.** The groups, the prices and the counts come after the test. They describe the rule and carry no correction for the choices made.
- **Independence.** The t-statistics take the bets as independent. Bets on the same date share a calendar and some share a match, which would widen the intervals.
- **Stakes.** The data give no stake size, and the test assumes that each price takes the full stake.
- **Before tax.** All returns are before tax. [Does tax change which strategy is best?](../after-tax-ranking/README.md) found that tax regimes treat betting winnings in very different ways.

## Conclusion

The rule earned 10.9% a year against 1.8% for bills from 2005 to 2026, from 856 bets that returned +22.0% per unit at the best named bookmaker's price. It avoided the stale maximum prices that cost its parent 59% of its bankroll. But 553 of its bets, and most of its return, are at named prices above the market's maximum in the same file, so the prices and the consensus were probably read at different times. Without those prices the rule returns about +11%, which is not significant on the files' bets. A paper trade that reads each price and the consensus from one snapshot can settle this doubt within a season, and its CLV can then test the edge within about two seasons.

## References

- Angelini, G., & De Angelis, L. (2019). *Efficiency of online football betting markets*. International Journal of Forecasting, 35(2), 712–721. [doi.org/10.1016/j.ijforecast.2018.07.008](https://doi.org/10.1016/j.ijforecast.2018.07.008).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Kaunitz, L., Zhong, S., & Kreiner, J. (2017). *Beating the bookies with their own numbers - and how the online sports betting market is rigged*. arXiv preprint. [arXiv:1710.02824](https://arxiv.org/abs/1710.02824).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Snowberg, E., & Wolfers, J. (2010). *Explaining the favorite–long shot bias: Is it risk-love or misperceptions?* Journal of Political Economy, 118(4), 723–746. [doi.org/10.1086/655844](https://doi.org/10.1086/655844).
- Štrumbelj, E. (2014). *On determining probability forecasts from betting odds*. International Journal of Forecasting, 30(4), 934–943. [doi.org/10.1016/j.ijforecast.2014.02.008](https://doi.org/10.1016/j.ijforecast.2014.02.008).
- Wunderlich, F., & Memmert, D. (2020). *Are betting returns a useful measure of accuracy in (sports) forecasting?* International Journal of Forecasting, 36(2), 713–722. [doi.org/10.1016/j.ijforecast.2019.08.009](https://doi.org/10.1016/j.ijforecast.2019.08.009).

## Appendices

### Reproduce

The recorded backtest is `backtests/football-odds-dispersion-named-books.json`, run on 18 December 2026 under protocol version 13. The rule's module is `open_familyoffice/strategies/football/pricing/football_odds_dispersion_named_books.py`. The backtest, the study and the figures run with:

```bash
uv run python scripts/backtest.py football-odds-dispersion-named-books
uv run python scripts/odds_named_books_study.py
uv run python scripts/paper_figures.py
```

The study reads the twelve divisions' `matches/<division>.jsonl` from the local staging folder of football-data, and FRED's `DTB3` from the unit's backtest store. It stops unless its run matches the record on each date and on each bet, before it writes `results.jsonl`. No step is random. The measures are in `scripts/odds_named_books_measures.py`, and `tests/test_odds_named_books_measures.py` tests them. The models that proposed, ran and wrote this study were Anthropic's Claude models, working as the project's agents.

### Seasons

**Table 6.** The rule's and the parent's bets by season, with the rule's profit per unit staked and its t-statistic. A season with one bet has no t-statistic.

| Season | Parent's bets | Rule's bets | Rule's profit per unit | t |
| --- | --- | --- | --- | --- |
| 2005/06 | 509 | 142 | +15.34% | 1.27 |
| 2006/07 | 259 | 96 | +28.93% | 1.52 |
| 2007/08 | 357 | 70 | +17.66% | 1.04 |
| 2008/09 | 209 | 76 | +50.12% | 2.18 |
| 2009/10 | 81 | 45 | +19.44% | 0.74 |
| 2010/11 | 65 | 59 | +52.85% | 2.71 |
| 2011/12 | 41 | 27 | +45.19% | 1.45 |
| 2012/13 | 26 | 34 | +2.91% | 0.13 |
| 2013/14 | 47 | 29 | −34.72% | −2.32 |
| 2014/15 | 91 | 38 | −4.82% | −0.27 |
| 2015/16 | 35 | 21 | +25.48% | 1.15 |
| 2016/17 | 53 | 29 | +27.41% | 1.44 |
| 2017/18 | 69 | 54 | +27.59% | 1.82 |
| 2018/19 | 21 | 12 | −39.17% | −1.77 |
| 2019/20 | 18 | 12 | −10.42% | −0.36 |
| 2020/21 | 7 | 22 | +31.68% | 0.97 |
| 2021/22 | 19 | 62 | +39.65% | 2.22 |
| 2022/23 | 7 | 13 | −21.54% | −0.63 |
| 2023/24 | 8 | 8 | +7.63% | 0.18 |
| 2024/25 | 8 | 6 | −63.33% | −1.73 |
| 2025/26 | 32 | 1 | −100.00% | — |

### Divisions

**Table 7.** The rule's bets by division.

| Division | Bets | Mean price | Profit per unit | t |
| --- | --- | --- | --- | --- |
| England, Premier League (E0) | 13 | 2.03 | +13.00% | 0.38 |
| England, Championship (E1) | 29 | 2.75 | +5.86% | 0.23 |
| England, League One (E2) | 36 | 2.70 | +1.50% | 0.07 |
| England, League Two (E3) | 48 | 2.86 | +24.31% | 1.09 |
| Germany, Bundesliga (D1) | 68 | 1.96 | +20.28% | 1.61 |
| Germany, 2. Bundesliga (D2) | 135 | 2.80 | +27.38% | 1.98 |
| Italy, Serie A (I1) | 32 | 2.19 | +35.09% | 2.10 |
| Italy, Serie B (I2) | 132 | 3.29 | +30.32% | 1.91 |
| Spain, La Liga (SP1) | 29 | 2.27 | +21.72% | 0.94 |
| Spain, Segunda (SP2) | 110 | 3.00 | +26.73% | 1.82 |
| France, Ligue 2 (F2) | 129 | 2.99 | +8.25% | 0.59 |
| Greece, Super League (G1) | 95 | 2.52 | +25.36% | 2.02 |
