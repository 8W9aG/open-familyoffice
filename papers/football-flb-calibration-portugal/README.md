# Backing Portuguese Favourites at the Best Price: A Favourite–Longshot Bias That the Closing Line Keeps

Bookmakers price football favourites too long and longshots too short in some leagues, and a bettor who takes the best price among many bookmakers can profit from the bias. We test a rule that fits the favourite–longshot curve of the Portuguese Primeira Liga causally, on margin-free best-price probabilities. It bets 1% of the bankroll on a home or away team when the curve's 95% lower edge is above the price. From November 2003 to May 2026 it placed 1,530 bets that returned +6.45% per unit staked (t = 3.93), and the bankroll earned 6.1% a year against 1.7% for bills, with a drawdown of 12.1%. The deflated Sharpe ratio is 0.980 over the eight trials of its family. Its closing line value is negative, which the issue for this paper asked us to explain. The explanation is that the closing line keeps the bias: the same bets return +5.83% at the best closing price, and sides with a Shin closing probability near 0.84 won 88.4% of the time. But the edge is narrow. Four large clubs take 85% of the bets, and one bookmaker gives 30% of the prices and most of the return. A paper trade needs about 612 bets, or six seasons, to confirm the edge, and four times as many to confirm half of it.

**Status:** Published 2026-12-16. Changes since are in the addenda at the end.

## Introduction

The favourite–longshot bias is a well-known pricing error in betting markets. At the racetrack, bets on longshots lose far more per unit than bets on favourites (Snowberg & Wolfers, 2010). In football, Angelini and De Angelis (2019) fitted the forecast error of the odds against the probability that the odds imply. They found a significant slope at the best odds in Italy, Portugal and Greece, and a profitable range of odds in Italy, Spain and Greece. Their profitable ranges were chosen on the data that they bet on, and only one season was held out. So their work leaves open whether a bettor who fits the curve as the data arrive, with no knowledge of the future, can profit from it, and whether the profit survives after their sample ends.

This paper studies one such rule, `football-flb-calibration-portugal`, whose page is on the site ([strategy page](https://open-familyoffice.com/strategies/football-flb-calibration-portugal.html)). It applies the rule of an earlier trial to the one league with a significant slope for which the source reports no profitable range. The project's evaluator gave it the verdict *paper trade*, so by the project's rule it gets a paper. That rule and this paper bear on the project's thirteenth research question, what the strategies with the verdict "paper trade" have found, and on the sixth, whether closing line value predicts profit ([`docs/research-questions.md`](../../docs/research-questions.md), RQ13 and RQ6).

The rule's record has a puzzle. Its bets made money, but their prices were worse than the closing line on average. A bettor who reads closing line value as the sign of an edge would reject the rule. This paper asks whether the edge is more than a favourite–longshot pattern that the closing line already prices. The contributions are these:

- A replay of the recorded backtest, bet by bet, that matches the record on each of its 2,718 days.
- Two controls on the same matches: every favourite at its best price, and every side priced below 1.50. They separate the rule's selection from the bias that any bettor of favourites collects.
- A test of the closing line: the same bets at the average price, at the best closing price and at Shin's fair closing odds, and the calibration of the closing line against the outcomes.
- The groups, the seasons and a parameter grid, which show where the return comes from and how it depends on the rule's settings.
- The failures that could end the edge, and the number of bets and seasons that a paper trade needs.

## Related work

Angelini and De Angelis (2019) are the source of the rule ([review](../../docs/literature/football-betting-efficiency.md)). They regress the forecast error $y - p$ on $p$, with a weight $p(1-p)$ and standard errors clustered by match, for eleven European leagues from 2006 to 2017. At the best odds, the slope was significant in Italy, Portugal and Greece. Portugal also had the largest margin at the mean odds in the range that our review records, 5.24%. Our review found that none of their mean returns was significant, with t-statistics of 0.95 to 1.39 in sample. The rule here differs from theirs in three ways. It fits the curve only on earlier matches. It removes each match's margin before the fit. And it bets only where the lower edge of the curve, not its centre, is above the price.

Snowberg and Wolfers (2010) explain the bias at the racetrack ([review](../../docs/literature/favourite-longshot-bias.md)). They find that bettors who misjudge small probabilities explain the prices of combination bets better than bettors who love risk. Either account predicts that favourites are underpriced, which is the side this rule bets. Štrumbelj (2014) shows that Shin's model, which assumes that a share of the money comes from insiders, gives more accurate probabilities from football odds than a plain division by the booksum ([review](../../docs/literature/shin-betting-odds.md)). Shin's model already moves probability towards the favourite. The harness reads the closing line through it, so a bias that survives Shin's correction is not an artefact of the margin.

Kaunitz et al. (2017) bet where one bookmaker's odds beat the consensus of many ([review](../../docs/literature/beating-the-bookies.md)). Their backtest and their live bets made money, until bookmakers limited their stakes to a few dollars. Their experience is the main risk to any rule that takes the best price. Wunderlich and Memmert (2020) show that a betting model can profit without being more accurate than the bookmaker ([review](../../docs/literature/betting-returns-accuracy.md)). That result explains how this rule can earn while its forecasts score worse than the closing line.

Pitcan (2026) fits the calibration of Pinnacle's closing prices in the Italian Serie A, and finds a home-win calibration slope of 1.103 on the test seasons ([review](../../docs/literature/pitcan-structural-model-closing-price.md)). A slope above 1 means that outcomes were more extreme than the closing prices said, which is the pattern this paper finds in Portugal. Our review notes that the slope has no standard error.

Two earlier papers of this project bear on the result. [Does closing line value predict betting profit?](../closing-line-value/README.md) found, over 98,493 European matches, that realised returns followed the return that Pinnacle's closing odds imply, with a slope of 1.02. Its test pooled the leagues and the prices. It also found that favourites returned −1.8% against a CLV of −4.7%, and that removing the margin in proportion biases CLV against favourites. Shin's method removed most of that bias there. This paper finds a league and a range of prices where the closing line itself is biased, so closing line value can mislead there. [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of a paper trade, which is counted in bets for a rule whose edge per bet is fixed.

## Method

**Terms.** A *bet* stakes one unit at a decimal price $o$. It returns $o - 1$ per unit if the side wins and $-1$ if it loses. The *implied probability* of a price is $p = 1/o$. The *booksum* $S$ is the sum of $1/o$ over the home win, the draw and the away win. The *margin* is $S - 1$, the bookmaker's share. The *margin-free probability* of a side is $q = p/S$. *Closing line value* (CLV) is $o \cdot c - 1$, where $c$ is the side's Shin probability from the closing prices (Štrumbelj, 2014). The *Sharpe ratio* is the mean return over bills divided by its standard deviation, annualised by the square root of the betting days a year. The *maximum drawdown* is the largest fall of the bankroll from its running peak. A *trial* is one rule tested in a family of related rules. *In sample* and *out of sample* refer to the source's sample end, 31 December 2017.

**The data.** The matches are the Portuguese Primeira Liga (`P1`) files of football-data.co.uk ([review](../../docs/literature/football-data.md)), seasons 1994/95 to 2025/26: 9,264 completed matches. Pre-match odds start in 2000/01. They are taken on the Friday or Tuesday afternoon before the match. Closing odds start in 2012/13, but until 2018/19 they are Pinnacle's alone. From 2019/20 the files give the closing odds of four to six bookmakers. The data's provider reports that Pinnacle's odds have been unreliable since 23 July 2025 ([review](../../docs/literature/football-data.md)). The bill rate is FRED's three-month Treasury bill rate (`DTB3`). The data are held on the project's private store and are not published with this paper.

**The rule.** For each match, the best price of each outcome is the highest pre-match price among the individual bookmakers in the season's file: up to 10 in a season, from 14 bookmaker codes over the years. On every earlier home and away outcome of the league, the rule fits

$$
y - q = \alpha + \beta q + \varepsilon,
$$

where $y$ is 1 if the side won and 0 if not, by weighted least squares with weights $q(1-q)$ and standard errors clustered by match. Draws are not in the fit. The rule refits every 90 days, once the league has 1,000 matches. It bets one unit, 1% of the bankroll, on the home or away team when

$$
q + \hat\alpha + \hat\beta q - 1.96 \cdot \mathrm{SE}(\hat\alpha + \hat\beta q) > p,
$$

that is, when the curve's 95% lower edge for the side is above the probability that its best price pays at. Draws are not bet. Each parameter was the earlier trials' value, and none was tuned on Portugal.

**The harness.** The project's harness replays the rule day by day, on the information known before each match date. Idle cash earns the bill rate. The harness charges no commission, because the best price already includes the bookmaker's margin. It also reports the Shin margin paid, which was 111.65% of the starting capital over the 1,530 bets. Returns are before tax. The evaluator gives one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the rule forward on new data with no money at risk. It needs a deflated Sharpe ratio (DSR) of at least 0.95 over the family's trials (Bailey & López de Prado, 2014). It also needs StepM to reject a zero alpha at a 10% family-wise error (Romano & Wolf, 2005), a positive excess over bills, a drawdown of at most 50%, and at least one bet. Since protocol version 12, a betting rule is judged on its bets, not on its mean gross exposure. The verdict moved from *rejected* to *paper trade* on that change, with the same returns.

**The family.** The rule is the eighth trial of the family `football-flb-calibration`. The seven before it tested England, Italy, Spain and Greece, and all were rejected. The DSR counts all eight. The controls, the groups and the grid in this paper come after the test. They describe the rule, and they are not trials.

**The study.** A script replays the rule with the harness's own replay and keeps each bet (Appendices). The replay matches the recorded backtest on each of its 2,718 days, with the same 1,530 bets. Each t-statistic is the mean profit per unit staked over its standard error, with the bets taken as independent. Figure 1 is animated, because its argument is a build-up of a rule and its two controls over time.

## Does the rule beat bills?

The rule beat bills by a wide margin, at a small exposure. Table 1 gives the recorded run. From November 2003 to May 2026 the bankroll grew 282%, or 6.1% a year, against 1.7% a year for bills. Its Sharpe ratio was 0.81, and its worst drawdown was 12.1%. The DSR is 0.980 over the eight trials, above the level of 0.95, and StepM rejects a zero alpha. The rule staked a mean of 0.56% of the bankroll each day, and it had a bet open on 39.7% of the days. So the return came from a small, steady stake, not from leverage.

**Table 1.** The recorded run of `football-flb-calibration-portugal`, from 2 November 2003 to 16 May 2026, 2,718 betting days. Returns are before tax. The benchmark is bills.

| Measure | Value |
| --- | --- |
| Bets / profit per unit staked | 1,530 / +6.45% (t = 3.93) |
| Share of bets that won | 75.6% |
| Bankroll a year / bills a year | 6.1% / 1.7% |
| Sharpe ratio / maximum drawdown | 0.81 / 12.1% |
| Mean stake of the bankroll / days with a bet | 0.56% / 39.7% |
| DSR (8 trials) / StepM | 0.980 / rejects a zero alpha |
| Random bets at the same prices / the favourite at the average price | −3.49% (p = 0.001) / −3.37% |
| Mean CLV / bets that beat the close | −0.68% / 45.4% of 1,453 |
| Log score / closing log score | 0.9238 / 0.9181 (DM z = +1.84) |
| Brier score / closing Brier score | 0.5427 / 0.5420 (DM z = +0.70) |
| Sharpe ratio to 2017 / after 2017 | 0.83 / 1.50 |

The edge did not fall after the source's sample. The Sharpe ratio was 0.83 to the end of 2017 and 1.50 after it. The bets returned +5.85% per unit (t = 2.23) on 652 bets to 2017 and +6.90% (t = 3.30) on 878 bets after it. This matters because the source was published in 2019, and published stock predictors earned 58% less after publication (McLean & Pontiff, 2016).

The equity factors explain none of the return. On the 1,394 days with factor data, the Fama–French five factors with momentum explain 0.5% of the variance of the excess return. The loading on the stock market is 0.002 ($\pm$ 0.010), and the alpha after the factors is 4.2% a year ($\pm$ 1.1%). Carhart's four factors give an alpha of 4.3%. A bet on a Portuguese league match has no reason to load on equity factors, and it does not.

Two scores in Table 1 fail. The rule's forecasts of every match score worse than the closing line, on the log score and on the Brier score, though neither difference is significant. These scores cover all 4,148 matches with a closing price, not only the bets. Wunderlich and Memmert (2020) show that a bettor can profit while being less accurate than the bookmaker. The rule needs to be right only on the side it bets, at the price it takes. The next two sections ask what it is right about.

## Is the edge more than the bias that any bettor of favourites collects?

The rule bets favourites. Of its 1,530 bets, 1,001 were at a best price below 1.50, and 523 between 1.50 and 2.50. A simpler rule could bet every favourite. Two controls test what the curve adds. Each bets on the same matches, from the rule's first bet in November 2003, at the best price, with the same stake of 1%. The first bets the shorter-priced of the home and away team in every match. The second bets every home or away team whose best price is below 1.50. We chose the cut of the second after seeing that two thirds of the rule's bets were below it, so it favours the control.

**Table 2.** The rule and two controls on the same matches, at the best price, from November 2003. The t-statistic is in brackets.

| Run | Bets | Profit per unit | To 2017 | After 2017 | Bankroll a year | Max drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| The rule | 1,530 | +6.45% (3.93) | +5.85% (2.23) | +6.90% (3.30) | 6.1% | 12.1% |
| Every side below 1.50 | 1,447 | +3.36% (2.45) | +1.69% (0.86) | +5.15% (2.69) | 3.9% | 10.0% |
| Every favourite | 6,407 | −0.25% (−0.20) | −1.75% (−1.11) | +1.93% (1.02) | −0.4% | 60.7% |

Betting every favourite earns nothing. Table 2 shows that the 6,407 favourites returned −0.25% per unit, and the bankroll fell by 60.7% at its worst (Figure 1). So the bias is not a general property of Portuguese favourites at the best price. Betting every side below 1.50 earned +3.36% (t = 2.45), about half of the rule's return. Its return came mostly after 2017, and to 2017 it was not distinct from zero. The rule earned more than this control in both halves, with a similar number of bets.

![Staking 1% a bet, the rule grew the bankroll 282%. Every side below 1.50 grew it 134%, and every favourite lost 8%, all at the best prices.](media/wealth.svg)

**Figure 1.** Wealth from 1, at each month's end from November 2003. The rule (blue) ends at 3.82, the control that bets every side below 1.50 (orange) at 2.34, the control that bets every favourite (green) at 0.92, and bills (grey) at 1.48. The figure first shows the rule and bills, then adds the two controls one at a time.

Most of the edge is the favourite–longshot bias at short prices, and the rest is the curve's selection. The second control shows that a bettor who backs only short-priced sides at the best price collects part of the edge with no model. The curve adds two things. It bets some sides between 1.50 and 2.50, which returned +8.35% per unit (t = 2.27). It also bets only when the fitted bias is large enough, which in the early years kept it out of most matches. The difference between the rule and the second control is not itself a test, because the control's cut was chosen after the fact.

## Does the closing line price the bias?

The rule's CLV is −0.68%, and only 45.4% of its bets beat the closing line. A reader of the closing-line literature would conclude that the rule has no edge. This section tests that reading in two ways: the same bets at other prices, and the calibration of the closing line itself.

**Table 3.** The rule's bets at other prices. Each row keeps the bets that have the other price, and gives their profit at the best pre-match price beside it. The t-statistic is in brackets.

| Price | Bets | Profit per unit at that price | At the best pre-match price |
| --- | --- | --- | --- |
| Average pre-match price | 1,529 | +3.72% (2.35) | +6.52% (3.98) |
| Best closing price | 1,453 | +5.83% (3.46) | +6.21% (3.69) |
| Shin's fair closing odds | 1,453 | +7.12% (4.16) | +6.21% (3.69) |
| Best closing price, 2019/20 to 2024/25 | 627 | +6.64% (2.65) | +6.24% (2.52) |

The bets earn at the close too. Table 3 shows that the same 1,453 bets return +5.83% per unit at the best closing price, against +6.21% at the price the rule took. At Shin's fair closing odds, which have no margin, they return +7.12%. So the price moved against these bets by only 0.38 points per unit. The negative CLV comes from comparing a price that includes a margin with fair odds that do not. Before 2019/20 the best closing price is Pinnacle's alone. In the six seasons from 2019/20 to 2024/25, with five or six closing bookmakers and before Pinnacle's feed became unreliable, the 627 bets returned +6.64% at the best closing price, against +6.24% at the price the rule took. A bettor who waited for the close and took the best closing price would have earned almost as much. At the average price the return halves, to +3.72%, so taking the best price matters more than taking the early price.

![Portuguese favourites won more often than the closing line said: at a closing probability of 0.84, they won 88.4% of the time.](media/calibration.svg)

**Figure 2.** The share of home and away teams that won, by band of $1/o$ at the best pre-match price, against the mean Shin probability of the closing prices. Filled dots are every side from November 2003 with a closing price, and open dots are the rule's bets. Each line is a 95% interval. The diagonal is a side that wins as often as the closing line says.

The closing line underprices short favourites in Portugal. Figure 2 and Table 4 give the calibration of the closing line. In the two bands of $1/o$ at 0.7 or above, sides won 5.3 and 4.7 points more often than their Shin closing probability said, which is 2.8 and 3.1 standard errors. Longshots, below 0.5, won 0.7 points less often than priced. The rule's bets show the same pattern, with gaps of 5.2 and 5.6 points in the two top bands. Shin's model already shifts probability towards the favourite (Štrumbelj, 2014), so this bias remains after the usual correction.

**Table 4.** The calibration of the closing line, by band of $1/o$ at the best pre-match price. "Won" is the share of the sides with a closing price that won, and "Closing" is their mean Shin closing probability. The z-statistic is their difference over the binomial standard error of the share.

| Band of $1/o$ | Every side: count | Won | Closing | z | The rule's bets: count | Won | Closing | z |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| below 0.5 | 6,198 | 0.269 | 0.275 | −1.20 | 64 | 0.547 | 0.463 | 1.34 |
| 0.5 to 0.6 | 674 | 0.536 | 0.529 | 0.34 | 190 | 0.605 | 0.545 | 1.70 |
| 0.6 to 0.7 | 530 | 0.668 | 0.646 | 1.09 | 382 | 0.675 | 0.652 | 0.96 |
| 0.7 to 0.8 | 455 | 0.793 | 0.740 | 2.80 | 404 | 0.795 | 0.742 | 2.60 |
| 0.8 or more | 439 | 0.884 | 0.837 | 3.08 | 413 | 0.893 | 0.838 | 3.69 |

So the answer to the issue's question is no: the closing line does not price the bias away. It keeps it. CLV measures whether a bettor's price beat the market's final view, and that is a useful test where the final view is calibrated. Here the final view is itself biased towards longshots, so a rule that bets the underpriced favourites can earn with a negative CLV. This does not contradict the closing-line paper's pooled result, which averaged over leagues and prices. It shows a corner of the market where the pooled result does not hold.

## Do the groups and the seasons agree?

The return is spread across time and sides, but it rests on a few clubs and one bookmaker. Figure 3 and Table 5 give the groups. Each half of the sample, the home and away bets, and the bets at a booksum of 1.02 or more earn between +4.99% and +7.06% per unit. The booksum test matters: the maximum of many bookmakers' quotes picks up stale or mistaken prices (Angelini & De Angelis, 2019), and a best price with a booksum below 1 may be one that no bettor could take. Those 115 bets returned +21.7%, but the 810 bets at a booksum of 1.02 or more, which are not arbitrage prices, still returned +4.99% (t = 2.54).

![The edge holds after 2017 and at the closing price, but it rests on the large clubs and on Interwetten, and every favourite at the best price earns nothing.](media/groups.svg)

**Figure 3.** Mean profit per unit staked, with a 95% interval, for groups of the rule's bets (blue), the same bets at other prices (orange), and the two controls (green). The grey line is zero.

**Table 5.** The rule's bets by group. The t-statistic is in brackets. The groups were made after the test, so they describe the bets and are not rules to bet.

| Group | Bets | Profit per unit | Share that won |
| --- | --- | --- | --- |
| Home team / away team | 980 / 550 | +7.06% (3.60) / +5.37% (1.83) | 77.9% / 71.6% |
| Best price below 1.50 / 1.50 to 2.50 | 1,001 / 523 | +5.34% (3.39) / +8.35% (2.27) | 82.2% / 63.3% |
| Booksum below 1 / 1 to 1.02 / 1.02 or more | 115 / 605 / 810 | +21.7% (2.81) / +5.51% (1.94) / +4.99% (2.54) | 72.2% / 71.7% / 79.0% |
| Porto / Benfica | 383 / 377 | +6.14% (2.26) / +6.12% (2.22) | 81.2% / 80.9% |
| Sporting / Braga | 317 / 219 | +8.45% (2.63) / +8.02% (1.67) | 79.5% / 71.2% |
| Other clubs | 234 | +3.30% (0.55) | 56.8% |
| Price from Interwetten / from Pinnacle | 459 / 352 | +12.8% (4.24) / +7.16% (2.00) | 78.2% / 74.2% |
| Without Interwetten | 1,071 | +3.75% (1.92) | 74.5% |

Two concentrations limit the result. Porto, Benfica, Sporting and Braga took 1,296 of the 1,530 bets, 84.7%. The other clubs' 234 bets returned +3.30% with a t-statistic of 0.55, so the evidence is about the large clubs only. Interwetten gave the best price on 459 bets, which returned +12.8% per unit. Without them, the other 1,071 bets returned +3.75% (t = 1.92). Pinnacle, whose closing price is the usual benchmark of the closing line, gave the best price on 352 bets, which returned +7.16% (t = 2.00). So the edge does not rest on Interwetten alone, but about half of its size does.

The seasons agree in sign more often than not. The rule placed one to three bets a season until 2009/10, and 28 to 129 bets a season from 2010/11. Of the 16 seasons from 2010/11, 13 returned more than zero. The losing seasons were 2012/13, 2013/14 and 2024/25, each by less than 6% per unit (Appendix, Table 7). No single season carries the result.

## How sensitive is the result to the rule's parameters?

The return does not depend on the rule's two main settings. Table 6 reruns the rule with the lower edge at 1.645, 1.96 and 2.576 standard errors, and with 500, 1,000 and 2,000 matches before the first fit. These runs come after the test and are not new trials. The profit per unit ranges from +5.58% to +6.74%, and every t-statistic is above 3.4. The history before the first fit barely matters, because the curve's band was too wide to bet in the early seasons. A stricter lower edge places fewer bets, 952 at 2.576, with a slightly higher return per bet and a lower return a year.

**Table 6.** The rule with other settings of the lower edge and of the matches before the first fit. The recorded rule is 1.96 and 1,000. The t-statistic is in brackets.

| Lower edge (SE) | Matches before the fit | Bets | Profit per unit | Bankroll a year | Max drawdown |
| --- | --- | --- | --- | --- | --- |
| 1.645 | 500 | 1,811 | +5.67% (3.59) | 5.9% | 12.6% |
| 1.645 | 1,000 | 1,806 | +5.60% (3.55) | 6.2% | 12.6% |
| 1.645 | 2,000 | 1,797 | +5.58% (3.53) | 6.7% | 12.6% |
| 1.96 | 500 | 1,529 | +6.52% (3.98) | 5.8% | 12.1% |
| 1.96 | 1,000 | 1,530 | +6.45% (3.93) | 6.1% | 12.1% |
| 1.96 | 2,000 | 1,527 | +6.45% (3.93) | 6.7% | 12.1% |
| 2.576 | 500 | 952 | +6.74% (3.44) | 4.4% | 9.0% |
| 2.576 | 1,000 | 952 | +6.74% (3.44) | 4.6% | 9.0% |
| 2.576 | 2,000 | 952 | +6.74% (3.44) | 4.9% | 9.0% |

The return a year rises with the matches before the fit only because a later start spreads the same bets over fewer years. The bets after 2017 are the same in every row with the same lower edge, because by then each fit has thousands of matches.

## What could make it fail?

**Stake limits and capacity.** The test assumes that the best of up to 10 bookmakers' prices is available at a stake of 1% of the bankroll. Kaunitz et al. (2017) found that bookmakers limited the stakes of a winning bettor to a few dollars within weeks or months. The return depends on Interwetten for half its size, and the loss of one bookmaker's account would remove that half. The stakes here are small, but a bankroll that grows would need larger stakes on the same few matches each week. Pinnacle's 352 bets, which earned +7.16%, suggest that some of the edge survives at a bookmaker other than Interwetten.

**Crowding and the end of the bias.** The bias has lasted since at least 2003 in this data, and the return after 2017 was higher than before it. Published stock predictors lost about half their return after publication (McLean & Pontiff, 2016). A betting bias may also close, if sharper money moves the prices of the large clubs. The rule would then place fewer bets, because the curve's lower edge would fall below the prices.

**A change in the league.** The rule bets mostly on four clubs that win most of their matches. A change in that structure, such as more equal clubs or a change in the number of teams, would change how often the favourites win. The calibration in Table 4 would then no longer describe the league.

**What would refute it.** The rule fails its paper trade if its bets at the best price return at or below zero over the length below. It also fails if the bets at the best closing price lose, because that would mean the bias has moved out of the closing line. A fall in the gap between the share that won and the closing probability, in the top bands of Table 4, to zero would show the same thing before the returns do.

## What must a paper trade show?

A paper trade of this rule must run for years, not months. [How long must a paper trade run?](../paper-trading-length/README.md) counts a betting rule's test in bets, because each bet keeps its edge. A one-sided test at 5% with 80% power needs about $((z_{0.05} + z_{0.2}) \cdot \sigma / \mu)^2$ bets, where $\mu$ is the planned profit per unit and $\sigma$ is the standard deviation of one bet's profit. Here $\sigma = 0.64$. At the backtest's edge of +6.45%, the test needs 612 bets. At half the edge, +3.2%, it needs 2,447 bets. The rule placed a mean of 108 bets a season from 2018/19 to 2024/25. So the paper trade needs about 5.7 seasons to confirm the full edge, and about 23 seasons to confirm half of it.

The paper trade should record three things beyond the return. First, it should record each bet's price at the best bookmaker and whether that bookmaker took the full stake, which tests the capacity concern. Second, it should record the best closing price, so that the closing return in Table 3 can be measured live. Third, it should record the calibration of the top bands against the closing line, which can show the bias closing before the returns do.

## Discussion

The rule's record is the strongest of its family, and the paper's tests support most of it. The bets earned +6.45% per unit over 22 years and 1,530 bets, with a t-statistic of 3.93 and a DSR of 0.980 over eight trials. The return held after the source's sample, across home and away, at prices that are not stale, and across the settings of the rule. The equity factors explain none of it. These results suggest that a real pricing error lies under it.

That error is the favourite–longshot bias, in a form that the closing line keeps. The negative CLV is not evidence against the rule. The same bets earn almost as much at the best closing price, and the closing line's own probabilities are too low for short favourites. Snowberg and Wolfers (2010) found that bettors who overweight small probabilities explain the bias at the racetrack. We suggest, without data on the money bet, that the same misperception may hold for Portuguese football, although their evidence comes from racetrack pools. Angelini and De Angelis (2019) reported a wide margin in Portugal. We suggest, without a test, that a wide margin on a less-watched league gives the bookmaker less reason to make the spread fair.

The controls show that the bias is narrow. Betting every favourite lost money, and betting every short-priced side earned about half of the rule's return. So the bias is concentrated in the shortest prices of a few clubs, and the curve finds that region better than a fixed cut. A bettor who reads only CLV would reject this rule. The result supports the closing-line paper's caution that its pooled result may not hold in each market.

Other explanations remain. The four large clubs may simply have been stronger than the market expected over these years, which is a bias in the outcomes, not in the pricing. The seasons agree in sign, which argues against one lucky run, but the data cannot separate a persistent bias in the clubs' prices from a persistent run of the clubs' results. The large share of the return from Interwetten also suggests that part of the edge is that one bookmaker's soft prices, not the market's.

## Limitations

- **Prices that may not be taken.** The best price assumes accounts at up to 10 bookmakers and no stake limits. The data give no stake size, and no exchange's executable price. The unit's `wanted` entry for executable exchange odds holds this gap.
- **The time of the price.** The pre-match prices are taken on a Friday or Tuesday afternoon, without the minute. A price may have moved before a bettor could take it.
- **Closing prices only from 2012/13.** The tests of the closing line cover 1,453 of the 1,530 bets, and none of the closing analysis covers the earlier seasons. Until 2018/19 the closing prices are Pinnacle's alone, so the closing line there is one bookmaker's.
- **Pinnacle from July 2025.** The data's provider reports that Pinnacle's odds have been out of date since 23 July 2025. Pinnacle's prices enter the best price, the Pinnacle group and the closing measures of 2025/26, whose 51 bets returned +9.16%. Table 3's row for 2019/20 to 2024/25 leaves that season out.
- **Concentration.** The evidence is mostly about four clubs. The other clubs' bets are too few to say whether the bias extends to them.
- **Post hoc controls.** The cut of the short-price control, the groups and the grid were all chosen after the test. They describe the rule and carry no correction for the choices made.
- **Independence.** The t-statistics take the bets as independent. Bets on the same club in one season may share an error, which would widen the intervals.
- **Before tax.** All returns are before tax. [Does tax change which strategy is best?](../after-tax-ranking/README.md) found that tax regimes treat betting winnings in very different ways.

## Conclusion

The rule found a favourite–longshot bias in the Portuguese Primeira Liga that earned +6.45% per bet over 22 years at the best price, and that held after the source's sample. The edge is not a pattern that the closing line already prices. The closing line keeps the same bias, so the bets earn almost as much at the close, and their negative CLV comes from the margin, not from a lack of edge. But the edge rests on four clubs and, for half its size, on one bookmaker. A paper trade needs about six seasons to confirm the full edge, and it should test whether the best prices can be taken at the stake the rule plans.

## References

- Angelini, G., & De Angelis, L. (2019). *Efficiency of online football betting markets*. International Journal of Forecasting, 35(2), 712–721. [doi.org/10.1016/j.ijforecast.2018.07.008](https://doi.org/10.1016/j.ijforecast.2018.07.008).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Kaunitz, L., Zhong, S., & Kreiner, J. (2017). *Beating the bookies with their own numbers - and how the online sports betting market is rigged*. arXiv preprint. [arXiv:1710.02824](https://arxiv.org/abs/1710.02824).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* The Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Pitcan, Y. (2026). *Does a structural model add anything to the closing price? Calibrated forecasting, incremental information, and match leverage in the Italian Serie A*. arXiv preprint. [arXiv:2608.11505](https://arxiv.org/abs/2608.11505).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Snowberg, E., & Wolfers, J. (2010). *Explaining the favorite–long shot bias: Is it risk-love or misperceptions?* Journal of Political Economy, 118(4), 723–746. [doi.org/10.1086/655844](https://doi.org/10.1086/655844).
- Štrumbelj, E. (2014). *On determining probability forecasts from betting odds*. International Journal of Forecasting, 30(4), 934–943. [doi.org/10.1016/j.ijforecast.2014.02.008](https://doi.org/10.1016/j.ijforecast.2014.02.008).
- Wunderlich, F., & Memmert, D. (2020). *Are betting returns a useful measure of accuracy in (sports) forecasting?* International Journal of Forecasting, 36(2), 713–722. [doi.org/10.1016/j.ijforecast.2019.08.009](https://doi.org/10.1016/j.ijforecast.2019.08.009).

## Appendices

### Reproduce

The recorded backtest is `backtests/football-flb-calibration-portugal.json`, run on 16 December 2026 under protocol version 13. The rule's module is `open_familyoffice/strategies/football/football_flb_calibration_portugal.py`, which reuses the `step` of `football_flb_calibration_margin_free`. The study and the figures run with:

```bash
uv run python scripts/backtest.py football-flb-calibration-portugal
uv run python scripts/flb_portugal_study.py
uv run python scripts/paper_figures.py
```

The study reads `matches/P1.jsonl` from the local staging folder of `football-data` and the bills from the unit's local backtest store. It stops unless its replay matches the record on each day, before it writes `results.jsonl`. No step draws random numbers. The measures are in `scripts/flb_portugal_measures.py`, and `tests/test_flb_portugal_measures.py` tests them.

### Seasons and bookmakers

**Table 7.** The rule's bets by season, from the first season with more than three bets. The t-statistic is in brackets.

| Season | Bets | Profit per unit |
| --- | --- | --- |
| 2010/11 | 28 | +6.75% (0.51) |
| 2011/12 | 38 | +19.4% (2.12) |
| 2012/13 | 75 | −5.64% (−0.71) |
| 2013/14 | 91 | −3.92% (−0.51) |
| 2014/15 | 111 | +10.6% (1.75) |
| 2015/16 | 116 | +13.7% (2.32) |
| 2016/17 | 126 | +0.31% (0.05) |
| 2017/18 | 129 | +15.6% (2.84) |
| 2018/19 | 129 | +4.03% (0.70) |
| 2019/20 | 100 | +3.66% (0.54) |
| 2020/21 | 97 | +9.95% (1.46) |
| 2021/22 | 116 | +8.88% (1.55) |
| 2022/23 | 110 | +10.8% (2.11) |
| 2023/24 | 125 | +4.71% (0.82) |
| 2024/25 | 79 | −2.80% (−0.44) |
| 2025/26, to May | 51 | +9.16% (1.44) |

Before 2010/11, the rule placed nine bets in five seasons. The bookmakers that gave the best price most often were Interwetten (459 bets), Pinnacle (352), Bwin (240) and Bet365 (237). William Hill's 69 bets returned −10.9% per unit (t = −1.18). The bookmakers' returns are in `results.jsonl`.

## Addenda

### 2026-12-17

The paper trade has started (#3252). The hourly tick now reads each Primeira Liga match's prices from The Odds API every 3 hours. It decides once on each match, at the first pull within 48 hours of kick-off, about when football-data takes its pre-closing odds. It records each bet with its price, its bookmaker and the time of the quote, before kick-off, and settles it from The Odds API's scores.

The paper trade can't take the backtest's best price. The rule takes the best price over football-data's individual bookmakers. The Odds API has four of them: Pinnacle, William Hill, Ladbrokes and BetVictor. It doesn't have Interwetten, Bwin or Bet365, which gave the best price on 459, 240 and 237 of the backtest's 1,530 bets. So the paper trade's best price is the same as the backtest's or lower, and the rule will bet less often. A paper return below the backtest's can come from the missing bookmakers, and not from a bias that has closed. The ledger also keeps the Betfair, Smarkets and Matchbook exchange prices, which the rule doesn't read, so that the capacity concern above can be measured.

The paper trade also records each bet's best closing price, which *What must a paper trade show?* asks for (#3307). The tick pulls the league's odds once more in the hour before each kick-off of an open bet, unless a regular pull falls in that hour. At the first tick after the kick-off, it records the best price of the bet's side over the four bookmakers in the last quote before kick-off, with the time of that quote. It also records the side's Shin probability from Pinnacle's closing prices. The strategy's page sets the return at the best closing price and the CLV beside the return at the price taken, as Table 3 and Table 1 do. The calibration of the top bands against the closing line can be computed from the same records when enough bets have settled.

A ninth trial in the family, `football-flb-calibration-pinnacle-second-best` (`draw-1217160852`), was rejected on the same day. The family's rerun gives this rule the same returns, but its DSR now counts nine trials and falls from 0.980 to 0.9495, just below the level of 0.95. So the evaluator's verdict moves from *paper trade* to *rejected*. No other test changed, and the paper trade goes on until the maintainer decides otherwise.

### 2026-12-19

The tick no longer pulls the league's odds every 3 hours (#3598). To stay on The Odds API's free plan, it now pulls them when a match starts in the next 24 hours and has no quote yet. That pull decides each match of the next 48 hours, so most bets are placed 24 to 48 hours before kick-off. The pull in the hour before a bet's kick-off doesn't change. The store keeps fewer quotes of each match between the decision and the close.

### 2026-12-23

A thirteenth trial in the family, `football-flb-calibration-quadratic-pooled` (`draw-1223045527`), was rejected. The family's rerun gives this rule the same returns, but its DSR now counts thirteen trials and is 0.940. With twelve trials it was 0.951. So the evaluator's verdict moves from *paper trade* to *rejected*. No other test changed, and the paper trade goes on until the maintainer decides otherwise.
