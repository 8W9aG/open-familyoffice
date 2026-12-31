# Betting the Best Price Against a Sharper Reference: A Football Portfolio Whose Edge Is the Price, Not the Forecast

A bookmaker whose price is above a better estimate of the true probability offers a bet with a positive expected value. We test a portfolio of two such rules on twelve European football divisions. One rule bets when the best price beats Pinnacle's fair price for the favourite, and the other when it beats the consensus of many bookmakers. Half of the bankroll goes to each rule, and each bet stakes 1% of its half. From 2000 to 2026 the portfolio placed 10,246 bets that returned +3.12% per unit staked (t = 2.80). The bankroll earned 7.7% a year against 1.9% for bills, with a Sharpe ratio of 0.54 ($\pm$ 0.20) and a drawdown of 33%. The same bets lose 4.05% at the average price, and their profit rises with closing line value at a slope of 1.33. So the edge is the price taken, not a better forecast. The drawdown comes from about 400 bets a year at odds near 2.3, and its depth is inside the range of random orders of the same days. Over the four weightings of its family the deflated Sharpe ratio is 0.85, not the recorded 0.997. A paper trade of the profit needs about 8,100 bets, or 40 years at the recent rate, but a test of closing line value needs about 60 bets.

**Status:** Published 2026-12-16. Changes since are in the addenda at the end.

## Introduction

Football bookmakers do not all post the same price. Some are slow to move, and some post generous prices for their own customers. A bettor who holds accounts at many bookmakers can take the best price on offer. That price has a positive expected value whenever it is above the outcome's true probability. Nobody knows the true probability, but two estimates of it are common. One is the price of a bookmaker with a small margin whose prices bettors treat as sharp, such as Pinnacle. The other is the consensus, the mean price of many bookmakers. Kaunitz et al. (2017) reported that a rule which bets where one bookmaker beats the consensus made money in a backtest, in a paper trade and with real money, although the live result was not significant. Bookmakers then limited their accounts.

This paper studies a portfolio that holds two such rules, `football-price-beats-reference-equal`, whose page is on the site ([portfolio page](https://open-familyoffice.com/portfolios/football-price-beats-reference-equal.html)). The project's evaluator gave it the verdict *paper trade*, so by the project's rule it gets a paper. Its record leaves two questions open. Its rules' forecasts score worse than the closing odds, so where does its excess come from? And why is its drawdown 33% when each bet stakes only 1% of a sleeve? The paper bears on the project's thirteenth research question, what the units with the verdict "paper trade" have found ([research questions](../../docs/research-questions.md)). It also bears on the sixth, whether closing line value predicts profit.

The contributions are these:

- A replay of the recorded backtest, bet by bet, that matches the record on each of its 6,312 match dates and on each of its 10,246 bets.
- A test of where the excess comes from: the same bets at the average price, their closing line value, and their profit against the edge that each rule promised.
- An account of the drawdown: the bets on each match date, the risk of a flat stake, and the drawdowns of random orders of the same daily returns.
- The groups, the seasons, the bookmakers and the deflated Sharpe ratio over the portfolio's family and its members' families.
- The failures that could end the edge, and what a paper trade must measure, and for how long.

## Related work

Kaunitz et al. (2017) are the source of the consensus rule ([review](../../docs/literature/beating-the-bookies.md)). They estimate each outcome's probability as one over the mean price of 3 to 32 bookmakers, less a margin $\alpha$. They bet when the best price is above one over that probability, with $\alpha = 0.05$ chosen on the same data. Their closing-odds backtest from 2005 to 2015 returned 3.5% on 56,435 bets. Their 672 live and paper bets returned 6.2%, but our review found that this is not significant against a random bettor (p = 0.089). The rule here uses their $\alpha$ unchanged. Our review warns that $\alpha$ was chosen on data from 2005 to 2015, which overlap most of this test. So the consensus sleeve's bets to 2015 are in the sample that chose its parameter, and only its later bets are out of sample. The rule also differs in its data: football-data's mean and best prices on twelve divisions, with far fewer bets.

Angelini and De Angelis (2019) test the efficiency of eleven European leagues with the best price of 41 bookmakers ([review](../../docs/literature/football-betting-efficiency.md)). They found a favourite–longshot bias at the best price in some leagues, but our review found that none of their mean returns was significant. The Pinnacle rule comes from a family that started from their work. It keeps only one idea from it: a best price that is above a fair price is worth a bet.

Snowberg and Wolfers (2010) find that favourites are underpriced at the racetrack, and explain it by bettors who misjudge small probabilities ([review](../../docs/literature/favourite-longshot-bias.md)). The Pinnacle rule bets only favourites, so part of its edge may be this bias rather than price dispersion. Its reference, Pinnacle's fair price, would carry the same bias, so the rule bets only where the best price is above even that.

Wunderlich and Memmert (2020) show that a bettor can profit without being more accurate than the bookmaker ([review](../../docs/literature/betting-returns-accuracy.md)). The bettor only chooses which prices to take, so an error in the bookmaker's price is enough. Both rules here are an extreme case. Their forecasts are other bookmakers' prices, so they cannot be more accurate than the market. Štrumbelj (2014) shows that Shin's model gives more accurate probabilities from football prices than a plain division by the sum of the implied probabilities ([review](../../docs/literature/shin-betting-odds.md)). The harness reads the closing line through Shin's model.

DeMiguel et al. (2009) found that equal weights, 1/N, usually beat optimised weights out of sample, because the optimiser's inputs carry large errors ([review](../../docs/literature/optimal-versus-naive-diversification.md)). The portfolio uses 1/N for that reason, since two sleeves that bet in different weeks give poor estimates of risk.

Three earlier papers of this project bear on the result. [Does closing line value predict betting profit?](../closing-line-value/README.md) found, over 98,493 European matches, that realised returns followed closing line value with a slope of 1.02. It also found that a bet's profit is about 240 to 320 times as noisy as its closing line value. [Backing Portuguese favourites at the best price](../football-flb-calibration-portugal/README.md) found a rule whose edge rested for half its size on one bookmaker, Interwetten. [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of a paper trade, about $6.2/S^2$ years for a live annual Sharpe ratio $S$, or a count of bets for a betting rule.

## Method

**Terms.** A *bet* stakes one unit at a decimal price $o$. It returns $o - 1$ per unit if the outcome happens and $-1$ if not. The *implied probability* of a price is $1/o$. The *margin* of a set of prices is the sum of their implied probabilities less 1. A *fair probability* is an implied probability with the margin taken out. A rule's *reference probability* $r$ is its estimate of the true probability, from a source other than the price it takes. The *promised edge* of a bet is

$$
e = o \cdot r - 1,
$$

its expected profit per unit if the reference is true. *Closing line value* (CLV) is $o \cdot c - 1$, where $c$ is the outcome's Shin probability from the closing prices (Štrumbelj, 2014). The closing prices are Pinnacle's, or the average's, or Bet365's, in that order. The *Sharpe ratio* is the mean return over bills divided by its standard deviation, annualised by the square root of the match dates a year. The *maximum drawdown* is the largest fall of the bankroll from its running peak. A *trial* is one unit tested in a family of related units.

**The data.** The matches are football-data.co.uk's files of twelve divisions: the four English divisions, the top two of Germany, Italy and Spain, France's second division and Greece's first ([review](../../docs/literature/football-data.md)). Pre-match prices are taken on the Friday or Tuesday afternoon before each match. The files hold Pinnacle's pre-match prices only from 2012/13. Closing prices are Pinnacle's alone from 2012/13, and those of several bookmakers from 2019/20. The data's provider reports that Pinnacle's prices have been out of date since 23 July 2025. The bill rate is FRED's three-month Treasury bill rate (`DTB3`). The data are held on the project's private store and are not published with this paper.

**The two rules.** The *Pinnacle sleeve* is `football-favourites-pinnacle-value-all-divisions`. For each match, Pinnacle's home, draw and away prices, with the margin taken out, give the fair probabilities. The favourite is the outcome with the highest one. When the favourite is the home or away team, the rule bets on it at its best price among the other individual bookmakers in the file, if that price is above its fair odds. It places no bet without Pinnacle's prices, or from 23 July 2025. The *consensus sleeve* is `football-odds-dispersion-all-divisions`. For each outcome, the consensus probability is one over the mean pre-match price, less $\alpha = 0.05$. The rule bets on the outcome at the best price in the market when that price is above one over the consensus probability. Each rule stakes 1% of its own bankroll a bet.

**The portfolio.** Each sleeve gets half of the bankroll, set again on each match date. On a date when a sleeve has no bet, its half earns the bill rate. So each bet stakes about 0.5% of the whole bankroll. The calendar is every date on which a match was played, 6,312 dates from 11 August 2000 to 31 May 2026. The first five seasons have no bet, because the consensus rule needs the market's mean and best prices, which start in 2005/06.

**The harness.** The project's harness replays each rule day by day, on the information known before each match date. It charges no commission, because the price already holds the bookmaker's margin. Returns are before tax. The evaluator gives one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the unit forward on new data with no money at risk. It needs a deflated Sharpe ratio (DSR) of at least 0.95 over the family's trials (Bailey & López de Prado, 2014). It also needs StepM to reject a zero alpha at a 10% family-wise error (Romano & Wolf, 2005), a positive excess over bills, a drawdown of at most 50%, and at least one bet. Since protocol version 12, a betting unit is judged on its bets, not on its mean gross exposure. The verdict moved from *rejected* to *paper trade* on that change, with the same returns.

**The family.** The portfolio is the fourth trial of its family. The three before it weighted three other football rules by hierarchical risk parity (López de Prado, 2016), by 1/N and by inverse volatility, and all were rejected. The recorded DSR counts one trial, because a portfolio cannot yet name its family (#1554). The two members come from families of seven and two trials. This paper gives the DSR over those trials too.

**The study.** A script replays each sleeve with the harness's own replay and keeps each bet (Appendices). It judges the portfolio with the harness's own portfolio code. The run matches the recorded backtest on each of its 6,312 dates, with a largest difference of $5 \times 10^{-8}$, and with the same 10,246 bets. Each t-statistic is the mean profit per unit staked over its standard error, with the bets taken as independent. The groups, the bands and the random orders come after the test. They describe the recorded portfolio, and they are not new trials. Figure 1 is animated, because its argument is a build-up: the two sleeves, then their sum.

## Does the portfolio beat bills?

The portfolio beat bills, but with a large drawdown for its stake. Table 1 gives the recorded run. From August 2000 to May 2026 the bankroll grew 577%, or 7.7% a year, against 1.9% a year for bills. Its Sharpe ratio was 0.54, with a standard error of 0.20 (Lo, 2002). Its volatility was 11.2% a year, and its worst drawdown was 33.0%. The DSR is 0.997 over one trial, and StepM rejects a zero alpha. The mean stake of the bankroll on a date was 0.81%, and a bet was placed on 2,461 of the 6,312 dates.

**Table 1.** The recorded run of `football-price-beats-reference-equal`, from 11 August 2000 to 31 May 2026, 6,312 match dates. Returns are before tax. The benchmark is bills.

| Measure | Value |
| --- | --- |
| Bets / profit per unit staked | 10,246 / +3.12% (t = 2.80) |
| Bankroll a year / bills a year | 7.7% / 1.9% |
| Sharpe ratio / maximum drawdown | 0.54 ($\pm$ 0.20) / 33.0% |
| Volatility a year / Sortino ratio | 11.2% / 0.83 |
| Mean stake of the bankroll / dates with a bet | 0.81% / 2,461 |
| DSR (1 trial) / StepM | 0.997 / rejects a zero alpha |
| Pinnacle sleeve: bets / profit per unit / CLV | 8,284 / +2.70% (2.30) / +2.08% |
| Consensus sleeve: bets / profit per unit / CLV | 1,962 / +4.89% (1.60) / +9.60% on 425 |
| Random bets at the same prices, Pinnacle / consensus | −7.13% / −8.31% (p = 0.001 each) |
| Log score / closing log score, Pinnacle sleeve | 1.0128 / 1.0095 (DM z = +11.54) |

![Half in each sleeve grew the bankroll 6.8-fold from 2000 to 2026, against 1.61 for bills, but its largest fall, 33%, came from the consensus sleeve's first two seasons.](media/wealth.svg)

**Figure 1.** Wealth from 1, at each month's end. The consensus sleeve (green) bets from 2005 and ends at 3.50. The Pinnacle sleeve (orange) bets from 2012 and ends at 9.69. The portfolio (blue), half in each, ends at 6.77, and bills (grey) at 1.61. A sleeve holds cash before its first bet. The figure adds the consensus sleeve, then the Pinnacle sleeve, then the portfolio.

The two sleeves combine well because their returns are nearly unrelated. The correlation of their daily returns over bills is 0.03. Alone, the Pinnacle sleeve had a Sharpe ratio of 0.46 and a drawdown of 47.1%, and the consensus sleeve 0.33 and 59.4%. Together, at half each, the Sharpe ratio is 0.54 and the drawdown 33.0%. The Pinnacle sleeve gave about two thirds of the excess over bills, 0.000215 a date against 0.000114 for the consensus sleeve. This is the plain gain of diversification across two sleeves whose risks barely overlap, not a test of 1/N against other weights.

The equity factors explain none of the return. On the 3,968 dates with factor data, the five Fama–French factors with momentum, from Kenneth French's data library, explain 0.07% of the variance of the excess return. The loading on the stock market is 0.001 ($\pm$ 0.010), and the alpha after the factors is 6.0% a year ($\pm$ 2.2%). A football bet has no reason to load on equity factors, and these do not.

## Where does the excess come from?

The excess comes from the price taken. Each rule takes a price above its reference, so each bet promises a small edge: +1.85% per unit on average for the Pinnacle sleeve, and +7.55% for the consensus sleeve. The bets returned +2.70% and +4.89%. Table 2 sets these beside the same bets at the average price, and beside their closing line value.

**Table 2.** Each sleeve's bets at the price taken and at the average pre-match price, their promised edge and their closing line value. The t-statistic is in brackets. CLV covers the bets with a closing price.

| Sleeve | Bets | At the price taken | At the average price | Promised edge | CLV (share above 0) |
| --- | --- | --- | --- | --- | --- |
| Pinnacle | 8,284 | +2.70% (2.30) | −2.65% | +1.85% | +2.08% (63.5%) |
| Consensus | 1,962 | +4.89% (1.60) | −9.94% | +7.55% | +9.60% (88.0%), 425 bets |
| Both | 10,246 | +3.12% (2.80) | −4.05% | +2.94% | +2.44% (64.7%), 8,706 bets |

At the average price the same bets lose 4.05% per unit. So the rules do not pick outcomes that win more often than the market expects. They pick prices that are higher than the market's. A bettor who backed the same outcomes at an ordinary bookmaker would have lost about the market's margin. Random bets at the same prices, the test that Wunderlich and Memmert (2020) and Kaunitz et al. (2017) use, lost 7.13% and 8.31%. That is near the mean margins of 7.49% and 6.84% that the harness reports.

The closing line supports the edge. The closing price is the market's last view before kick-off, so it holds information that the Friday price did not. Of the bets with a closing price, 64.7% were at a price above the closing fair odds. Figure 2 shows that profit rose with closing line value: in its five bands, the mean CLV ran from −9.3% to +15.2%, and the profit from −11.7% to +20.4%. Bet by bet, the slope of profit on CLV is 1.33, with a standard error of 0.15. The closing-line paper found slopes of 1.00 to 1.03 over 22 European divisions, at the best listed price and with Shin's margin. A slope above 1 here suggests that the closing line still underprices these outcomes a little, but the 95% intervals overlap. That paper also warned that the largest CLV at the best listed price overstated the return, because a rule that selects prices far above a reference may select stale quotes. These rules make exactly that selection. Here the warning did not hold: the bets with a CLV of 10% or more returned +20.4% against a mean CLV of +15.2%.

![The bets earned what the closing line said they would: profit rose with closing line value with a slope of 1.33, and bets that the close moved against lost.](media/closing.svg)

**Figure 2.** Mean profit per unit staked, with a 95% interval, against the mean expected value in five bands of closing line value (circles) and of the promised edge (squares). The diagonal is a profit equal to the expected value. The bands of promised edge with fewer than 300 bets are left out.

The promised edge predicts profit less well than closing line value. Over the bands of promised edge with at least 300 bets, profit lies near the diagonal in Figure 2. Bet by bet, the slope is 1.62 ($\pm$ 0.49) in the Pinnacle sleeve but 0.03 ($\pm$ 0.11) in the consensus sleeve. The consensus sleeve's largest promised edges come at long prices, above 5, where its 101 bets returned +22.8% with an interval from −25.6% to +71.1%. Such prices are too noisy to rank. The closing line is the better test of a bet, because it scores the price against the market's own later view.

This answers why the rules' scores trail the closing line. The harness scores each rule's forecast of every match, 68,028 of them, not only its bets. Each forecast is a pre-match price: Pinnacle's, or the consensus. The closing price comes later and knows more, so it must score better, and it did in a test of Diebold and Mariano (1995) (Table 1). The rules never claim a better forecast. They claim only that one bookmaker's price is above the reference, which Wunderlich and Memmert (2020) show is enough to profit.

The loser is the bookmaker with the high price. In the Pinnacle sleeve, Interwetten gave the best price on 3,132 of the 8,284 bets, which returned +4.70% (t = 2.63). The other bookmakers' 5,152 bets returned +1.46% (t = 0.95). So most of the Pinnacle sleeve's edge was at one bookmaker. In the Portuguese paper, Interwetten gave about half of the edge. The consensus sleeve takes football-data's best price in the market, which names no bookmaker, so the same test cannot be made for it.

## Why is the drawdown so large for a stake of 1%?

The drawdown is large because the portfolio places many bets, not because it stakes much on any one. A bet at a price near 2.3 has a standard deviation of profit of about one stake. The bets' standard deviation is 1.13 units, and the portfolio placed 397 bets a year over the whole run. With 0.5% of the bankroll a bet, the volatility a year is about $0.005 \times 1.13 \times \sqrt{397} = 11.2\%$, which is the recorded volatility. The mean stake of 0.81% is an average over all 6,312 dates. It hides that the bets come together. On the 2,461 dates with a bet there were 4.2 bets on average, 15 or more on 5% of them, and 37 on the busiest, 20 September 2014. So 13.7% of the bets fell on dates with 20 or more bets.

The worst drawdown came from the consensus sleeve's first seasons. The bankroll fell 33.0% from 12 August 2005 to 18 February 2007, and it was back at its peak on 30 May 2009. The consensus sleeve fell 59.4% over the same dates. Its 509 bets of 2005/06 returned −11.8% (t = −2.09), and its 259 bets of 2006/07 returned −6.8%. The portfolio lost 24.4% in 2005 and 2.6% in 2006, and gained in every other year. The Pinnacle sleeve's own worst fall, 47.1%, ran from November 2014 to October 2016. In the portfolio it was smaller, because the consensus sleeve gained over those dates.

A drawdown of this depth is likely for a flat stake on a small edge. Figure 3 shuffles the 6,312 daily returns into 1,000 random orders. A random order keeps each date's result but breaks any run of good or bad dates. The median of the orders' worst drawdowns is 24.8%, and 8.7% of them fall further than the recorded 33.0%. So the recorded order is worse than most, but not rare. Magdon-Ismail and Atiya (2004) give the expected maximum drawdown of a long record from its growth, its volatility and its length ([review](../../docs/literature/maximum-drawdown.md)). At 7.7% a year, a volatility of 11.2% and 25.8 years, their limit gives 26.8%, close to the median of the random orders. The edge of about 3% a bet is small against a standard deviation of 113%, so long losing runs are expected even when the edge is real.

![The 33% drawdown is deep but not rare: in random orders of the same days the median is 25%, and 8.7% fall further.](media/drawdowns.svg)

**Figure 3.** The largest drawdown of the portfolio's 6,312 daily returns in each of 1,000 random orders, in bins of 2 percentage points. The blue line marks the recorded order, and the grey line the median of the random orders.

The 2005/06 losses may also be a fault of the early data. Before 2019/20, the files take the market's mean and best prices from Betbrain, a site that compared many bookmakers. The consensus member's `wanted` entry suggests that some of those early best prices were stale quotes. This paper cannot test that, because the files name no bookmaker for the best price. Without the first two seasons the drawdown would be smaller, but the seasons cannot be dropped after the fact.

## Do the groups, the seasons and the family agree?

The groups agree in sign, but most of them are not distinct from zero alone. Figure 4 and Table 3 give them. The bets after 2015 returned more than those before: +4.56% (t = 2.70) against +2.17% (t = 1.47). The consensus sleeve's split at its source's sample end gives +2.34% on 1,694 bets to 2015 and +21.0% (t = 2.90) on 268 bets after. So the edge did not fall after the end of Kaunitz et al.'s (2017) sample, in June 2015, which is also the end of the data that chose $\alpha$. Their paper appeared in October 2017, and published stock predictors earned 58% less after publication (McLean & Pontiff, 2016). This test cannot measure such a fall well, because after 2015 the consensus sleeve placed fewer than 70 bets in most seasons.

![The edge is in the price: at the price taken most groups earn a few per cent a unit, and at the average price 10 of the 11 groups lose.](media/groups.svg)

**Figure 4.** Mean profit per unit staked of groups of the bets, with a 95% interval, at the price taken (filled dots), and of the same bets at the average pre-match price (open circles). The grey line is zero.

**Table 3.** The bets by group. The t-statistic is in brackets. The groups were made after the test, so they describe the bets and are not rules to bet.

| Group | Bets | Profit per unit | At the average price |
| --- | --- | --- | --- |
| To 2015 / after 2015 | 6,168 / 4,078 | +2.17% (1.47) / +4.56% (2.70) | −5.61% / −1.68% |
| Home team / away team | 6,947 / 3,195 | +1.71% (1.35) / +6.75% (3.05) | −4.68% / −1.83% |
| Draw, consensus sleeve only | 104 | −14.3% (−0.96) | −30.4% |
| Pinnacle sleeve: Interwetten / other books | 3,132 / 5,152 | +4.70% (2.63) / +1.46% (0.95) | |
| Consensus sleeve: to 2015 / after 2015 | 1,694 / 268 | +2.34% (0.70) / +21.0% (2.90) | −12.4% / +5.67% |
| Best price 1.50 to 2.00 / 2.00 to 3.00 | 2,744 / 6,183 | +5.22% (3.20) / +1.68% (1.13) | −0.30% / −4.76% |

The away bets earned more than the home bets, +6.75% against +1.71%. The Pinnacle rule bets an away team only when it is the favourite, which happens in fewer matches. We have no test of why these prices were more often generous. The bets at prices from 1.50 to 2.00 earned +5.22% (t = 3.20), more than the longer prices. No band of price, side or period loses at the price taken, except the 104 draws.

The seasons agree in sign more often than not. Appendix Table 4 gives each sleeve's bets by season. The Pinnacle sleeve placed 846 to 1,339 bets a season from 2012/13 to 2017/18, and 97 to 382 from 2018/19. Nine of its 13 seasons returned more than zero. The consensus sleeve placed 509 bets in 2005/06 and fewer than 100 in most seasons from 2009/10. The fall in both counts follows the files: they hold fewer bookmakers' prices in later seasons, so there are fewer prices to beat the reference.

The family makes the result weaker than its recorded DSR. Table 4 gives the DSR when other trials count. Over the four weightings of the portfolio's family, the DSR is 0.847, below the level of 0.95. With the members' own families too, there are 13 trials and the DSR is 0.435. Their returns are correlated, and the harness's estimate of the independent trials is 4, which gives 0.813. So under any count of the family, the portfolio would not pass the DSR check, and its verdict rests on the count of one trial. #1554 asks to let a portfolio name its family.

**Table 4.** The DSR of the portfolio over other counts of its trials, on the dates that all the units share.

| Trials counted | Trials | Shared dates | DSR |
| --- | --- | --- | --- |
| The record (a portfolio has no family) | 1 | 6,312 | 0.997 |
| The four weightings of its family | 4 | 5,322 | 0.847 |
| With the members' families | 13 | 2,035 | 0.435 |
| The same, as independent trials | 4 | 2,035 | 0.813 |

The choice of members also saw their results. The thesis of the portfolio says that its author read the members' records before choosing them, and both were rejected alone. So the portfolio is not free of hindsight, and the four-trial and 13-trial rows are closer to its true chance of passing than the record's row.

## What could make it fail?

**Stake limits.** The test assumes that each best price takes a stake of 0.5% of the bankroll. Kaunitz et al. (2017) had their stakes limited to as little as 1.25 to about 11 US dollars, within weeks or months of their first real bets. The Pinnacle sleeve's edge is mostly at Interwetten, so the loss of one account would remove most of it. A larger bankroll would need larger stakes at the same bookmakers, so the rule's capacity is small.

**The end of Pinnacle's prices.** The Pinnacle sleeve places no bet from 23 July 2025, because its reference is out of date in the files from that day. A live portfolio needs a current feed of Pinnacle's prices. Without one, the portfolio is the consensus sleeve and cash, whose recent rate was 7 to 32 bets a season.

**Fewer prices.** The rules need many bookmakers' prices. In the files, the count of bets fell by a factor of about 5 after 2018, because the files hold fewer prices. A live trader with more accounts would see more prices, and also more stale ones. The members' `wanted` entries name the odds archives that would test this.

**A sharper market.** The edge exists because some bookmakers post prices above a sharp reference. If they follow the sharp prices faster, the rules would place fewer bets, and the bets' closing line value would fall towards zero.

**What would refute it.** The portfolio fails its paper trade if its bets' mean CLV is at or below zero over the length below. It also fails if the bets lose over the much longer length that a test of profit needs. A slope of profit on CLV well below 1 would show that the closing line no longer measures the edge.

## What must a paper trade show?

A paper trade of the profit alone would take decades. [How long must a paper trade run?](../paper-trading-length/README.md) counts a betting rule's test in bets. A one-sided test at 5% with 80% power needs about $((z_{0.05} + z_{0.2}) \cdot \sigma / \mu)^2$ bets, where $\mu$ is the planned profit per unit and $\sigma$ is the standard deviation of one bet's profit. Here $\sigma = 1.13$. At the backtest's edge of +3.12%, the test needs 8,082 bets. At half the edge it needs 32,329. The portfolio placed 205 bets a year in 2021/22 to 2023/24, the last three full seasons with Pinnacle's prices. So the test of profit needs about 40 years at the full edge. The paper's calendar rule, $6.2/S^2$ years, gives 21 years at a Sharpe ratio of 0.54.

A paper trade of closing line value is short. Its mean is +2.44% and its standard deviation 0.077 per bet, so the same test needs 62 bets at the full CLV and 247 at half of it. At 205 bets a year that is about four months and 15 months. The closing-line paper found that CLV is far less noisy than profit, and that it predicted profit one for one. This paper finds the same within the portfolio, with a slope of 1.33. So CLV is the measure that a paper trade can test in a useful time, and profit is the check on it over the years.

The paper trade should record four things. First, each bet's price, its bookmaker, and whether the bookmaker took the full stake, which tests the capacity concern. Second, the closing price of the same bookmaker set, so that CLV can be measured. Third, the share of bets at the bookmaker that gives the most of them, which tests the concentration. Fourth, it needs a current source of Pinnacle's prices before the Pinnacle sleeve can trade at all.

## Discussion

The portfolio's record shows a real but small edge in the prices it takes. The bets earned +3.12% per unit over 10,246 bets, with a t-statistic of 2.80. The same bets lose at the average price, and profit follows closing line value bet by bet. The two sleeves are nearly uncorrelated, so equal weights gave a higher Sharpe ratio than either sleeve alone. The equity factors explain none of the return.

The answer to the issue's first question is that the excess comes from price dispersion, not from forecasting. The rules' forecasts are other bookmakers' prices, so they score worse than the closing line, as any earlier price must. The rules earn because a few bookmakers post prices above the sharp or consensus price, and the closing line moves towards the sharp price. This agrees with Kaunitz et al. (2017), and with Wunderlich and Memmert's (2020) point that profit and accuracy are different things.

The answer to the second question is that the drawdown follows from the number of bets. A flat stake of 0.5% of the bankroll on about 400 bets a year, each with a standard deviation of profit of one stake, gives a volatility of 11% a year. At an edge of 3% a bet, a fall of a third is inside the range that random orders of the same days give. The mean stake of 0.81% is an average over many idle dates, so it understates the risk. The worst fall came from the consensus sleeve's first two seasons, whose prices may have been stale.

Other explanations remain. The edge may be one bookmaker's soft prices, not the market's: Interwetten gave most of the Pinnacle sleeve's edge, and about half of the Portuguese rule's. The early consensus bets may include stale quotes that no bettor could take. And the recorded DSR counts one trial, while its family and its members' families hold 13. Under those counts the portfolio would be rejected, so its verdict depends on a rule of the evaluator that #1554 may change.

## Limitations

- **Prices that may not be taken.** The best price assumes accounts at many bookmakers and no stake limits. The data give no stake size. The members' `wanted` entries ask for exchange prices with matched volume.
- **The time of the price.** The pre-match prices are taken on a Friday or Tuesday afternoon, without the minute. A price may have moved before a bettor could take it.
- **Closing prices.** Closing prices start in 2012/13, so the consensus sleeve's CLV covers 425 of its 1,962 bets. Until 2018/19 the closing prices are Pinnacle's alone.
- **A parameter chosen on the test's data.** The consensus rule's $\alpha = 0.05$ was chosen by its source on data from 2005 to 2015. Only the consensus sleeve's 268 bets after 2015 are out of sample.
- **The family.** The recorded DSR counts one trial. Table 4 shows that other counts give 0.85 or less. The members were chosen after their records were seen.
- **Pinnacle from July 2025.** The Pinnacle sleeve cannot bet on the files after 23 July 2025. The portfolio as recorded cannot trade that sleeve without a new data source.
- **Post hoc groups.** The groups, the bands and the random orders come after the test. They describe the portfolio and carry no correction for the choices made.
- **Independence.** The t-statistics take the bets as independent. Bets on the same date share a calendar and some share a match, which would widen the intervals.
- **Before tax.** All returns are before tax. [Does tax change which strategy is best?](../after-tax-ranking/README.md) found that tax regimes treat betting winnings in very different ways.

## Conclusion

The portfolio earned 7.7% a year against 1.9% for bills from 2000 to 2026, from 10,246 bets that returned +3.12% per unit. Its excess comes from taking prices above a sharp or consensus reference, not from a better forecast. The same bets lose at the average price, and their profit follows closing line value. Its 33% drawdown is what a flat stake on about 400 bets a year gives at a small edge. But the edge rests mostly on one bookmaker, the Pinnacle sleeve cannot bet after July 2025, and over its family's trials the DSR is below the level. A paper trade can test the closing line value in about a year, but a test of profit would take decades.

## References

- Angelini, G., & De Angelis, L. (2019). *Efficiency of online football betting markets*. International Journal of Forecasting, 35(2), 712–721. [doi.org/10.1016/j.ijforecast.2018.07.008](https://doi.org/10.1016/j.ijforecast.2018.07.008).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Diebold, F. X., & Mariano, R. S. (1995). *Comparing predictive accuracy*. Journal of Business & Economic Statistics, 13(3), 253–263. [doi.org/10.1080/07350015.1995.10524599](https://doi.org/10.1080/07350015.1995.10524599).
- Kaunitz, L., Zhong, S., & Kreiner, J. (2017). *Beating the bookies with their own numbers - and how the online sports betting market is rigged*. arXiv preprint. [arXiv:1710.02824](https://arxiv.org/abs/1710.02824).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- López de Prado, M. (2016). *Building diversified portfolios that outperform out-of-sample*. Journal of Portfolio Management, 42(4), 59–69. [doi.org/10.3905/jpm.2016.42.4.059](https://doi.org/10.3905/jpm.2016.42.4.059).
- Magdon-Ismail, M., & Atiya, A. F. (2004). *Maximum drawdown*. Risk, 17(10). [SSRN 874069](https://ssrn.com/abstract=874069).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Snowberg, E., & Wolfers, J. (2010). *Explaining the favorite–long shot bias: Is it risk-love or misperceptions?* Journal of Political Economy, 118(4), 723–746. [doi.org/10.1086/655844](https://doi.org/10.1086/655844).
- Štrumbelj, E. (2014). *On determining probability forecasts from betting odds*. International Journal of Forecasting, 30(4), 934–943. [doi.org/10.1016/j.ijforecast.2014.02.008](https://doi.org/10.1016/j.ijforecast.2014.02.008).
- Wunderlich, F., & Memmert, D. (2020). *Are betting returns a useful measure of accuracy in (sports) forecasting?* International Journal of Forecasting, 36(2), 713–722. [doi.org/10.1016/j.ijforecast.2019.08.009](https://doi.org/10.1016/j.ijforecast.2019.08.009).

## Appendices

### Reproduce

The recorded backtest is `backtests/portfolios/football-price-beats-reference-equal.json`, run on 16 December 2026 under protocol version 13. The members' modules are in `open_familyoffice/strategies/football/`. The study and the figures run with:

```bash
uv run python scripts/backtest_portfolios.py --betting football-price-beats-reference-equal --store <store>
uv run python scripts/price_beats_reference_study.py --store <store>
uv run python scripts/paper_figures.py
```

The store holds the twelve divisions' `matches/<division>.jsonl` and FRED's `DTB3`. The study stops unless its run matches the record on each date and on each bet, before it writes `results.jsonl`. The random orders of Figure 3 use the seed 3173. The measures are in `scripts/price_beats_reference_measures.py`, and `tests/test_price_beats_reference_measures.py` tests them.

### Seasons

**Table 5.** Each sleeve's bets by season, with the profit per unit staked. The t-statistic is in brackets. The Pinnacle sleeve has no prices before 2012/13, and no bets from 23 July 2025.

| Season | Pinnacle sleeve: bets | Profit per unit | Consensus sleeve: bets | Profit per unit |
| --- | --- | --- | --- | --- |
| 2005/06 | | | 509 | −11.8% (−2.09) |
| 2006/07 | | | 259 | −6.8% (−0.86) |
| 2007/08 | | | 357 | +5.2% (0.74) |
| 2008/09 | | | 209 | +21.7% (1.90) |
| 2009/10 | | | 81 | +3.8% (0.23) |
| 2010/11 | | | 65 | +42.6% (2.03) |
| 2011/12 | | | 41 | +19.8% (0.79) |
| 2012/13 | 1,339 | +2.5% (0.86) | 26 | −4.1% (−0.17) |
| 2013/14 | 1,261 | +5.4% (1.80) | 47 | +3.8% (0.19) |
| 2014/15 | 1,315 | −2.4% (−0.81) | 91 | +18.8% (1.39) |
| 2015/16 | 1,094 | +1.9% (0.60) | 35 | +12.1% (0.77) |
| 2016/17 | 963 | +7.0% (2.05) | 53 | +14.5% (1.09) |
| 2017/18 | 846 | +0.4% (0.11) | 69 | +26.8% (1.83) |
| 2018/19 | 382 | +5.8% (1.07) | 21 | −2.4% (−0.09) |
| 2019/20 | 188 | −1.6% (−0.20) | 18 | +21.7% (0.67) |
| 2020/21 | 196 | +7.2% (0.90) | 7 | +58.7% (0.91) |
| 2021/22 | 309 | +7.4% (1.18) | 19 | −35.2% (−1.71) |
| 2022/23 | 174 | −1.5% (−0.18) | 7 | +46.6% (1.17) |
| 2023/24 | 97 | +12.8% (1.19) | 8 | +82.8% (1.83) |
| 2024/25 | 120 | −3.6% (−0.39) | 8 | −38.0% (−0.93) |
| 2025/26, to May | | | 32 | +46.4% (1.75) |

The divisions' returns, the bookmakers' returns, and the bands of price, promised edge and CLV are in `results.jsonl`.

## Addenda

### 2026-12-31

**The verdict is now *candidate* (#5044).** The evaluator caps a portfolio whose members were chosen by their records until later returns pass the checks (#4253). This portfolio's members were chosen that way, but its specification did not set the date. It now sets `chosen_by_results: 2026-12-11`. No period of the record ends after that date, so `member selection` fails. The returns, the DSR, every other check, and the findings above are unchanged.
