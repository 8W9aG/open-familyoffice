# Three Favourite–Longshot Sleeves With Equal Weights: Diversification That Does Not Beat Its Best Sleeve

A portfolio of near-independent betting rules should keep their edges and cut their risk. We test a portfolio that gives a third of the bankroll to each of three rules. Each rule bets football favourites at the best price, when a favourite–longshot curve fitted on earlier matches says the price is too long. The three rules bet on separate leagues: the first on Italy, Spain and Greece, the second on England, and the third on Portugal. From March 2002 to May 2026 the portfolio placed 7,806 bets and earned 4.1% a year against 1.7% for bills, with a Sharpe ratio over bills of 0.52 and a drawdown of 8.0%. The issue for this paper asks whether the mix adds value over its best sleeve. On the Sharpe ratio it does not. The Portuguese sleeve alone has a Sharpe ratio of 0.77 on the same dates, and it earned 5.8% a year, although a test of the difference cannot tell the two apart (p = 0.30). The sleeves are close to uncorrelated, but equal capital gives 65% of the risk to the weakest sleeve. Even the best fixed weights in hindsight beat the Portuguese sleeve by only 0.05. The mix does cut the drawdown, from 12.1% to 8.0%. Its verdict of *paper trade* rests on a deflated Sharpe ratio over one trial, 0.995. Over the six portfolios of its family it would be about 0.76, below the level of 0.95. A paper trade at the mix's Sharpe ratio needs about 23 years.

**Status:** Preprint. Work left: #1554 (the portfolio's family in its DSR).

## Introduction

Diversification is the central gain of portfolio theory (Markowitz, 1952). When several sources of return are independent and each earns above cash, a mix of them keeps the mean and cuts the variance. Its Sharpe ratio can then exceed that of each source. Betting markets look like a good place for this argument, because the outcomes of matches in different leagues are close to independent. A bettor with several rules that each have a small edge could combine them into one steadier bankroll.

The argument has a known weak point, which is the weights. DeMiguel et al. (2009) found that equal weights, the 1/N rule, often beat optimised weights out of sample, because optimised weights estimate their inputs with error. But equal weights are equal in capital, not in risk. When the sources differ in volatility and in Sharpe ratio, 1/N can give most of the risk to the weakest source. So earlier work leaves open how much a 1/N mix of betting rules gains over its best rule, and what the gain depends on.

This paper studies one such mix, `football-flb-margin-free-equal`, whose page is on the site ([portfolio page](https://open-familyoffice.com/portfolios/football-flb-margin-free-equal.html)). The project's evaluator gave it the verdict *paper trade*, so by the project's rule it gets a paper. The paper bears on the project's thirteenth research question, what the units with the verdict "paper trade" found, and on the first, how to evaluate strategies and portfolios ([`docs/research-questions.md`](../../docs/research-questions.md), RQ13 and RQ1). Its contributions are these:

- A rebuild of the recorded backtest from its stored series, which matches the record's summary and its deflated Sharpe ratio.
- The answer to the question of the issue: the mix against each sleeve, on the same dates, on the Sharpe ratio, the return, the drawdown and the worst year, with a test of the difference of the Sharpe ratios.
- The cause of the answer: each sleeve's share of the risk and of the return, and the Sharpe ratio of the mix as a function of the Portuguese sleeve's weight, with its bound for uncorrelated sleeves.
- The deflated Sharpe ratio over the portfolio's family, which the recorded verdict does not count.
- The failures that could end the edge, and the length of a paper trade.

## Related work

DeMiguel et al. (2009) compare 1/N with fourteen optimised rules on seven sets of equity returns ([review](../../docs/literature/optimal-versus-naive-diversification.md)). Out of sample, 1/N usually had the higher Sharpe ratio. They show that the gain from optimal weights is smaller than the loss from estimating them, unless the estimation window is very long. Our portfolio follows their advice and uses 1/N. Kritzman et al. (2010) reply that 1/N wins only against optimisers that estimate the means from short samples, and that minimum-variance portfolios, which need no means, beat 1/N out of sample ([review](../../docs/literature/fallacy-of-1-over-n.md)). Chopra and Ziemba (1993) give the reason: errors in the means cost a mean-variance investor about eleven times as much as errors in the variances ([review](../../docs/literature/chopra-ziemba-errors.md)). This paper finds a betting portfolio where the sleeves differ so much in Sharpe ratio that 1/N falls well below the best sleeve. A rule that weights by inverse volatility, which needs no means, does better than 1/N here. Maillard et al. (2010) show that inverse volatility gives each asset an equal share of the risk when the correlations are equal ([review](../../docs/literature/equal-risk-contribution.md)), which is close to the case of these sleeves.

Angelini and De Angelis (2019) are the source of the three rules ([review](../../docs/literature/football-betting-efficiency.md)). They fit the forecast error of the odds against the implied probability for eleven European leagues from 2006 to 2017. At the best odds, the slope was significant in Italy, Portugal and Greece. The rules here fit a curve of the same form, on margin-free probabilities and only on earlier matches, and bet only where the curve's lower edge is above the price. Snowberg and Wolfers (2010) explain the favourite–longshot bias at the racetrack by bettors who misjudge small probabilities ([review](../../docs/literature/favourite-longshot-bias.md)). That account predicts that favourites are underpriced, which is the side each rule bets. But the misperception they fit is small near even odds, and it is not an edge by itself once a bookmaker's margin is paid.

Kaunitz et al. (2017) bet where one bookmaker's odds beat the consensus of many ([review](../../docs/literature/beating-the-bookies.md)). Their backtest and their live bets made money, until bookmakers limited their stakes. Each sleeve here takes the best price of many bookmakers, so it shares that risk.

Two earlier papers of this project bear on the result. [Backing Portuguese Favourites at the Best Price](../football-flb-calibration-portugal/README.md) studies the Portuguese sleeve bet by bet. It finds that the closing line keeps the bias in Portugal, that four clubs take 85% of the bets, and that one bookmaker gives about half of the return. This paper does not repeat that work. [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of a paper trade, about $6.2/S^2$ years for a live annual Sharpe ratio $S$.

## Method

**Terms.** A *bet* stakes a share of a bankroll at a decimal price $o$. It returns $o - 1$ per unit if the side wins and $-1$ if it loses. The *implied probability* of a price is $1/o$. The *margin* is the amount by which the implied probabilities of a match's outcomes sum to more than 1. A *sleeve* is one rule's share of the portfolio's bankroll. The *excess return* of a date is the return less the bill rate of the date. The *Sharpe ratio* is the mean excess return over its standard deviation, annualised by the dates a year, with the AR(1) form of the correction of Lo (2002) for autocorrelation. The *maximum drawdown* is the largest fall of wealth from its running peak. A *trial* is one rule tested in a family of related rules. A *paper trade* runs a unit forward on new data with no money at risk.

**The sleeves.** Each rule fits, on every earlier home and away outcome of its leagues,

$$
y - q = \alpha + \beta q + \varepsilon,
$$

where $y$ is 1 if the side won and 0 if not, and $q$ is the side's margin-free probability at the best price. The fit is by weighted least squares with weights $q(1-q)$. Each rule stakes 1% of its sleeve on a home or away side when the curve's 95% lower edge for the side is above $1/o$ at the best price. The three rules differ only in their leagues. `football-flb-calibration-margin-free` bets the Italian Serie A, the Spanish La Liga and the Greek Super League (`I1`, `SP1` and `G1`). `football-flb-calibration-margin-free-england` bets the top four English divisions (`E0` to `E3`). `football-flb-calibration-portugal` bets the Portuguese Primeira Liga (`P1`). No two sleeves bet on the same match.

**The data.** The matches and prices are the files of football-data.co.uk, with the pre-match prices of up to ten bookmakers ([review](../../docs/literature/football-data.md)). The bill rate is FRED's three-month Treasury bill rate (`DTB3`). The data are on the project's private store and are not published with this paper.

**The portfolio.** The calendar is every date on which a sleeve has a return: 5,226 dates from 12 March 2002 to 24 May 2026. Each sleeve gets a third of the bankroll at the first date of each quarter, and drifts between. On a date when a sleeve does not bet, it earns the bill rate. The harness charges no commission, because the best price already includes the margin. Returns are before tax. The benchmark is bills.

**The verdict.** The evaluator gives one of three verdicts: *rejected*, *candidate* or *paper trade*. A paper trade needs a deflated Sharpe ratio (DSR) of at least 0.95 over the unit's trials (Bailey & López de Prado, 2014). It also needs StepM to reject a zero alpha at a 10% family-wise error (Romano & Wolf, 2005), a positive excess over bills, a drawdown of at most 50%, and at least one bet. A portfolio has no family in the project's records yet, so its DSR counts one trial. With one trial the DSR's formula is not defined, and the project's convention is to use the probabilistic Sharpe ratio (PSR) against zero (Bailey & López de Prado, 2012). The portfolio was first rejected, because its mean exposure of 0.50% was below 1%. Since protocol version 12, a betting unit is judged on its bets, and the verdict moved to *paper trade* with the same returns.

**The study.** The recorded backtest stores the portfolio's return on each date, the bill rate, and each sleeve's return alone on the same dates. A script reads it, rebuilds the record's summary and DSR from the series, and stops if they differ (Appendices). The largest difference is $7 \times 10^{-6}$, from the record's rounding to seven decimals. The mixes with other weights in this paper use fixed weights, set again on each date. With equal weights, this gives a Sharpe ratio of 0.516, against the recorded 0.522 with quarterly drift. These mixes come after the test. They describe the portfolio and are not new trials. Figure 1 is animated, because its argument is a build-up of the mix and its sleeves.

## Does the portfolio beat bills?

The portfolio beat bills at a small exposure. Table 1 gives the recorded run. From March 2002 to May 2026 the bankroll grew 167%, or 4.1% a year, against 51% or 1.7% a year for bills. Its Sharpe ratio over bills was 0.52, its volatility 4.6% a year, and its worst drawdown 8.0%. Its DSR over one trial is 0.995, and StepM rejects a zero alpha. The mean exposure was 0.50% of the bankroll, so the return came from many small stakes, not from leverage.

**Table 1.** The recorded run of `football-flb-margin-free-equal`, from 12 March 2002 to 24 May 2026, on 5,226 dates. Returns are before tax. The benchmark is bills.

| Measure | Value |
| --- | --- |
| Bets (Italy, Spain and Greece / England / Portugal) | 7,806 (4,838 / 1,438 / 1,530) |
| Bankroll a year / bills a year | 4.1% / 1.7% |
| Sharpe ratio / volatility a year / maximum drawdown | 0.52 / 4.6% / 8.0% |
| DSR (1 trial) / StepM | 0.995 / rejects a zero alpha |
| Sharpe ratio to 2017 / after 2017 | 0.39 / 0.77 |
| A year to 2017 / after 2017 | 3.0% / 6.3% |
| Worst calendar year | 2012, −2.1% |
| Alpha after six factors / its standard error | 2.45% / 0.93% a year |

The edge did not fall after the source's sample. The Sharpe ratio was 0.39 to the end of 2017 and 0.77 after it. The source was published in 2019, and published stock predictors earned 58% less after publication (McLean & Pontiff, 2016), so a rise is not what that evidence predicts. The equity factors explain none of the return. On the 3,315 dates with factor data, the Fama–French five factors with momentum explain 0.1% of the variance of the excess return. The loading on the stock market is 0.001 ($\pm$ 0.005), and the alpha after the factors is 2.45% a year ($\pm$ 0.93%).

![A third in each sleeve grew the bankroll 167%, with a largest fall of 8%. The Portuguese sleeve alone grew it 291%, with a largest fall of 12%.](media/wealth.svg)

**Figure 1.** Wealth from 1, at each month's end from March 2002. The equal-weight mix (blue) ends at 2.67, the Portuguese sleeve alone (orange) at 3.91, the English sleeve (green) at 2.12, the sleeve of Italy, Spain and Greece (grey) at 1.95, and bills (light grey) at 1.51. Each sleeve runs alone on the mix's calendar. The figure first shows the mix and bills, then adds the sleeves one at a time.

## Does the mix add value over its best sleeve?

The mix does not beat its best sleeve on the Sharpe ratio or on the return. Table 2 runs each sleeve alone on the portfolio's dates. The Portuguese sleeve had a Sharpe ratio of 0.77 and earned 5.8% a year, against 0.52 and 4.1% for the mix. The English sleeve had 0.25, and the sleeve of Italy, Spain and Greece 0.15. The thesis of the portfolio, written before its test, said that the mix's Sharpe ratio would be above each sleeve's. It named a Sharpe ratio at or below the best sleeve's as its refutation, and that is the result.

The gap is large in size but not significant. The test of Ledoit and Wolf (2008) for a difference of two Sharpe ratios on the same dates gives a difference of −0.016 per date, with a standard error of 0.015 and a p-value of 0.30 ([review](../../docs/literature/sharpe-ratio-difference-test.md)). A circular block bootstrap with blocks of 10 dates gives 0.30 too. The two series share the Portuguese sleeve's third, which makes them correlated, but 24 years of daily returns are still too few to separate Sharpe ratios of 0.52 and 0.77. The best sleeve was also chosen after the fact from three. So the data show that the mix did not beat its best sleeve. They do not show that the best sleeve is better.

**Table 2.** The mix and each sleeve alone on the portfolio's 5,226 dates. Each sleeve earns the bill rate on the dates it does not bet. The last row of each pair starts on 2 November 2003, the last sleeve's first bet.

| Run | Sharpe ratio | A year | Volatility | Max drawdown | To 2017 / after | Worst year |
| --- | --- | --- | --- | --- | --- | --- |
| The mix | 0.52 | 4.1% | 4.6% | 8.0% | 0.39 / 0.77 | 2012, −2.1% |
| Portugal | 0.77 | 5.8% | 5.3% | 12.1% | 0.54 / 1.09 | 2013, −4.7% |
| England | 0.25 | 3.2% | 6.1% | 32.4% | 0.26 / 0.26 | 2010, −22.5% |
| Italy, Spain and Greece | 0.15 | 2.8% | 11.1% | 34.5% | 0.11 / 0.23 | 2015, −12.2% |
| The mix, from November 2003 | 0.54 | 4.3% | 4.8% | 8.0% | | |
| Portugal, from November 2003 | 0.80 | 6.1% | 5.5% | 12.1% | | |

The result does not come from the start date. The English sleeve bet from March 2002, and the Portuguese sleeve only from November 2003, so the Portuguese sleeve earned bills for its first 20 months. From November 2003, the mix had a Sharpe ratio of 0.54 and the Portuguese sleeve 0.80. The gap is the same.

The mix does add value on the size of its losses. Its drawdown of 8.0% is two thirds of the Portuguese sleeve's 12.1%, and its worst calendar year lost 2.1% against 4.7%. In the 22 full years from 2004 to 2025, the mix lost money in three years and the Portuguese sleeve in two. The mix beat the Portuguese sleeve in 11 of those years. So the mix is smoother in its losses, but it earns less for each unit of risk. A bettor who cares only about the worst fall could prefer the mix. A bettor who could hold the Portuguese sleeve at a smaller stake would get the same drawdown with more return.

## Why does equal capital fall short?

The sleeves diversify well, but equal capital does not give them equal risk. Their excess returns are close to uncorrelated: the correlations are 0.007 between Italy, Spain and Greece and England, 0.022 between Italy, Spain and Greece and Portugal, and 0.002 between England and Portugal. That is what the separate leagues should give. The problem is the volatilities. The sleeve of Italy, Spain and Greece bets most often, 4,838 times, and has a volatility of 11.1% a year, twice that of the other two. Its profit per unit staked is 0.84%, against 2.67% in England and 6.45% in Portugal.

![Italy, Spain and Greece carry 65% of the mix's risk and earn 27% of its return. Portugal carries 15% of the risk and earns 46%.](media/shares.svg)

**Figure 2.** Each sleeve's share of the variance of the equal-weight mix's excess return (grey), and its share of the mix's mean return (blue), over the whole record. A sleeve's share of the risk is $w_i \operatorname{cov}(x_i, x_p) / \operatorname{var}(x_p)$, where $x_i$ is its excess return and $x_p$ the mix's. The shares of the return are the record's contributions.

Figure 2 shows the mismatch. The sleeve of Italy, Spain and Greece carries 65% of the mix's risk and earns 27% of its return. The Portuguese sleeve carries 15% of the risk and earns 46% of the return. For uncorrelated sleeves, the Sharpe ratio of a mix with weights $w_i$ is

$$
S_p = \frac{\sum_i w_i \mu_i}{\sqrt{\sum_i w_i^2 \sigma_i^2}},
$$

where $\mu_i$ and $\sigma_i$ are the mean and the standard deviation of sleeve $i$'s excess return. The largest $\sigma_i$ dominates the denominator, so the weakest sleeve sets the mix's risk. The best weights give $S_p = \sqrt{\sum_i S_i^2}$, where $S_i$ is sleeve $i$'s Sharpe ratio. This follows from mean-variance algebra with a diagonal covariance (Markowitz, 1952), and the derivation is ours. With 0.15, 0.25 and 0.77, that bound is 0.82. It is only 0.05 above the Portuguese sleeve alone, because the other two sleeves add little in quadrature.

![Equal weights give a Sharpe ratio of 0.52, below the Portuguese sleeve's 0.77. The best fixed weight beats that sleeve by only 0.03.](media/weights.svg)

**Figure 3.** The Sharpe ratio over bills of fixed weights, set on each date, against the Portuguese sleeve's weight. The other two sleeves share the rest equally. The dots are equal weights (blue), inverse volatility (grey), the best weights in hindsight (open) and the Portuguese sleeve alone (orange). The two off the curve do not split the rest equally. The light line is the bound for uncorrelated sleeves.

Figure 3 and Table 3 give the Sharpe ratio of other weights. On the curve, the Sharpe ratio rises from 0.25 with no Portuguese sleeve to a peak of 0.80 at a weight of 0.8, then falls to 0.77 with the Portuguese sleeve alone. Weights by inverse volatility, a rule that needs no means, give 0.66 with volatilities from the whole record, which is between 1/N and the Portuguese sleeve. The best weights in hindsight, 73% in Portugal, 21% in England and 6% in Italy, Spain and Greece, give 0.81, close to the bound. Their drawdown is 5.5%, the lowest in Table 3. No weighting that a bettor could have set in advance is known to reach it.

**Table 3.** Fixed mixes of the three sleeves on the portfolio's dates. The weights are for Italy, Spain and Greece / England / Portugal. The PSR is the probabilistic Sharpe ratio against zero, the recorded DSR's form with one trial. These mixes come after the test and are not trials.

| Mix | Weights | Sharpe ratio | A year | Max drawdown | PSR |
| --- | --- | --- | --- | --- | --- |
| Equal (the portfolio, fixed) | 0.33 / 0.33 / 0.33 | 0.52 | 4.1% | 8.0% | 0.994 |
| Inverse volatility | 0.20 / 0.37 / 0.43 | 0.66 | 4.4% | 7.6% | 0.999 |
| Best in hindsight | 0.06 / 0.21 / 0.73 | 0.81 | 5.2% | 5.5% | 1.000 |
| Without Portugal | 0.50 / 0.50 / 0 | 0.25 | 3.2% | 15.5% | 0.891 |
| Portugal alone | 0 / 0 / 1 | 0.77 | 5.8% | 12.1% | 1.000 |

The mix's verdict rests on the Portuguese sleeve. Without it, the two other sleeves with equal weights have a Sharpe ratio of 0.25 and a PSR of 0.891, below the level of 0.95. So the mix passes because it holds one sleeve that passes alone. The other two sleeves were each rejected in their own family, with DSRs of 0.143 and 0.144 over eight trials, against 0.980 for the Portuguese sleeve.

## How many trials does the verdict count?

The recorded DSR counts one trial, because a portfolio has no family in the project's records. The portfolio's own write-up names five earlier portfolios as its family: three weightings of the same three earlier members, a daily mix of two other rules, and a quarterly mix. The DSR adjusts the best Sharpe ratio for the number of trials and the spread of their Sharpe ratios. Table 4 counts them.

**Table 4.** The portfolio's DSR at three counts of trials. Each count uses the variance of the trials' Sharpe ratios on their own recorded dates.

| Trials | Count | DSR | Verdicts of the others |
| --- | --- | --- | --- |
| Recorded: this portfolio alone | 1 | 0.995 | |
| The family that its write-up names | 6 | 0.759 | 1 paper trade, 4 rejected |
| Every football portfolio of the project | 10 | 0.567 | 1 paper trade, 8 rejected |

Over the six portfolios of its family, the DSR is 0.759, below the level of 0.95. Over the ten football portfolios, it is 0.567. So the verdict of *paper trade* depends on counting one trial. The write-up of the portfolio said so before this paper, and #1554 asks for portfolio families. The members were also chosen after their records were read, which the write-up calls hindsight. Those choices are not in any of these counts, which makes the DSR too high. A second effect pulls the other way. Three of the family's portfolios weight the same three earlier members, so their returns are correlated, and Bailey and López de Prado (2014) count correlated trials as fewer independent ones. That makes the DSR over six trials too low. We do not estimate the net of the two effects. The count does not change the returns. It changes how far a reader should trust that the returns would repeat.

## What could make it fail?

**The Portuguese sleeve.** The mix's excess over bills depends on one sleeve. That sleeve's own paper finds that four clubs take 85% of its bets, and one bookmaker, Interwetten, gives about half of its return. A change in either would remove most of the mix's edge. The other two sleeves would then leave a Sharpe ratio near 0.25.

**Stake limits and capacity.** Each sleeve takes the best of up to ten bookmakers' prices. Kaunitz et al. (2017) found that bookmakers limited the stakes of a winning bettor within weeks or months. The mix spreads its bets across three sets of leagues, which may delay the limits, but each sleeve still needs accounts at the bookmakers that give its best prices.

**The end of the bias.** Each sleeve bets that favourites are underpriced. If sharper money removes that bias, each curve's lower edge would fall below the prices, and the sleeves would bet less often. The sleeves would then earn the bill rate, and the mix with them.

**What would refute it.** The mix fails its paper trade if its excess over bills is at or below zero over the length below. A second test is the question of this paper. If the mix's Sharpe ratio stays below the Portuguese sleeve's, the mix adds nothing that a smaller stake in that sleeve would not give.

## What must a paper trade show?

A paper trade of this mix must run for decades. [How long must a paper trade run?](../paper-trading-length/README.md) shows that a fixed test at 5% with 80% power needs about $((z_{0.05} + z_{0.2}) / S)^2 \approx 6.2/S^2$ years at a live annual Sharpe ratio $S$. At the backtest's 0.52, the mix needs 22.7 years. At half of it, a decay that the evidence on published signals suggests (McLean & Pontiff, 2016), the mix needs 91 years. The Portuguese sleeve alone, at its 0.77 on the same dates, needs 10.5 years, or 42 years at half of it. Its own paper counts the test in bets instead, and finds about six seasons at its backtest's edge.

So a paper trade of the mix cannot confirm the mix in any useful time. It can do three other things. It can record each sleeve's bets and returns, so that each sleeve's own paper trade runs inside the mix. It can record whether each best price was taken at the full stake, which tests the capacity concern. And it can track the weights of Table 3, to see whether the gap between 1/N and the Portuguese sleeve persists.

## Discussion

The mix earns above bills, but it is a weaker unit than its best sleeve. Its Sharpe ratio of 0.52 is two thirds of the Portuguese sleeve's 0.77, and the gap is the same from the last sleeve's first bet. The thesis that diversification would lift the mix above each sleeve failed, and it failed for a clear reason. The sleeves are close to uncorrelated, so the diversification is real, but the weakest and most volatile sleeve carries two thirds of the risk.

The result fits the reply of Kritzman et al. (2010) to DeMiguel et al. (2009) better than the original claim. 1/N wins when the means are too noisy to estimate. Here the sleeves' Sharpe ratios differ by a factor of five, and their volatilities by a factor of two. A rule that uses only the volatilities, which are easier to estimate than the means (Chopra & Ziemba, 1993), would have given 0.66 with volatilities from the whole record. The project tested inverse volatility before, in `football-three-rules-invvol`, but on members with no edge, and it was rejected. A new weighting of these three sleeves would be another trial of the family, so this paper does not propose one.

The DSR result is the more general lesson. The recorded verdict counts one trial, while the portfolio is the sixth of its family and holds members that were chosen after their records were read. Counted over its family, the DSR is 0.76. So the verdict *paper trade* says more about how the project counts portfolio trials than about this portfolio. The equity factors explain none of the return, and the edge held after the source's sample. Both facts are true of the Portuguese sleeve as well, which the mix inherits.

Other explanations remain. The mix's lower drawdown may be a real gain for a bettor whose limit is a loss, not a ratio. The near-zero correlations may also overstate the diversification, because the sleeves share one risk that the data cannot show: the bookmakers that limit a winning bettor's account limit it across all leagues at once.

## Limitations

- **Fixed weights in the counterfactual mixes.** The recorded portfolio sets its weights each quarter and lets them drift. The mixes of Table 3 and Figure 3 set them on each date. For equal weights, the two differ by 0.006 in the Sharpe ratio.
- **Hindsight in the weights.** The curve of Figure 3 and the best weights of Table 3 are chosen on the whole record. They show what the sleeves could give, not what a bettor could have set in advance.
- **Trial counts.** The DSRs of Table 4 use the trials' recorded Sharpe ratios on their own calendars, which differ in length and start. They count each trial as independent, and they do not count the choice of members after their records were read.
- **No significant gap.** The Sharpe ratios of the mix and of the Portuguese sleeve do not differ significantly. The paper's answer to its question rests on the point estimates, the shares of the risk, and the thesis that the portfolio's write-up stated before its test.
- **Prices that may not be taken.** Each sleeve assumes accounts at up to ten bookmakers and no stake limits. The data give no stake sizes and no exchange's executable prices.
- **Before tax.** All returns are before tax. [Does tax change which strategy is best?](../after-tax-ranking/README.md) found that tax regimes treat betting winnings in very different ways.
- **One bet's view.** This paper reads the sleeves' daily returns, not their bets. The bet-level evidence for the Portuguese sleeve is in its own paper. The other two sleeves have no paper, because they were rejected.

## Conclusion

The equal-weight mix of three favourite–longshot sleeves does not add value over its best sleeve, except in the size of its losses. Its Sharpe ratio of 0.52 is below the Portuguese sleeve's 0.77 on the same dates, and its return is lower, although a test cannot separate the two Sharpe ratios. The sleeves are close to independent, but equal capital gives 65% of the risk to the weakest sleeve. Even the best weights in hindsight beat the Portuguese sleeve by only 0.05. The mix's verdict of *paper trade* rests on one trial and on the Portuguese sleeve. Over its family of six portfolios, counted as independent, its DSR would be 0.76. A paper trade at its Sharpe ratio needs about 23 years. So it is better read as a container for the Portuguese sleeve's paper trade than as an edge of its own.

## References

- Angelini, G., & De Angelis, L. (2019). *Efficiency of online football betting markets*. International Journal of Forecasting, 35(2), 712–721. [doi.org/10.1016/j.ijforecast.2018.07.008](https://doi.org/10.1016/j.ijforecast.2018.07.008).
- Bailey, D. H., & López de Prado, M. (2012). *The Sharpe ratio efficient frontier*. Journal of Risk, 15(2), 3–44. [SSRN 1821643](https://ssrn.com/abstract=1821643).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Chopra, V. K., & Ziemba, W. T. (1993). *The effect of errors in means, variances, and covariances on optimal portfolio choice*. The Journal of Portfolio Management, 19(2), 6–11. [doi.org/10.3905/jpm.1993.409440](https://doi.org/10.3905/jpm.1993.409440).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* The Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Kaunitz, L., Zhong, S., & Kreiner, J. (2017). *Beating the bookies with their own numbers - and how the online sports betting market is rigged*. arXiv preprint. [arXiv:1710.02824](https://arxiv.org/abs/1710.02824).
- Kritzman, M., Page, S., & Turkington, D. (2010). *In defense of optimization: The fallacy of 1/N*. Financial Analysts Journal, 66(2), 31–39. [doi.org/10.2469/faj.v66.n2.6](https://doi.org/10.2469/faj.v66.n2.6).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Maillard, S., Roncalli, T., & Teïletche, J. (2010). *The properties of equally weighted risk contribution portfolios*. The Journal of Portfolio Management, 36(4), 60–70. [Working paper](http://www.thierry-roncalli.com/download/erc.pdf).
- Markowitz, H. (1952). *Portfolio selection*. The Journal of Finance, 7(1), 77–91. [jstor.org/stable/2975974](https://www.jstor.org/stable/2975974).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* The Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Snowberg, E., & Wolfers, J. (2010). *Explaining the favorite–long shot bias: Is it risk-love or misperceptions?* Journal of Political Economy, 118(4), 723–746. [doi.org/10.1086/655844](https://doi.org/10.1086/655844).

## Appendices

### Reproduce

The recorded backtest is `backtests/portfolios/football-flb-margin-free-equal.json`, run on 16 December 2026. Its members' records are in `backtests/`, and the portfolio's family's records in `backtests/portfolios/`. The study and the figures run with:

```bash
uv run python scripts/backtest_portfolios.py --betting football-flb-margin-free-equal
uv run python scripts/flb_margin_free_equal_study.py
uv run python scripts/paper_figures.py
```

The study reads only the recorded backtests, and the French library's factors from the shared local cache. It stops unless the series rebuilds the record's summary and DSR, before it writes `results.jsonl`. No step draws random numbers. The measures are in `scripts/flb_margin_free_equal_measures.py`, and `tests/test_flb_margin_free_equal_measures.py` tests them.

### Years

**Table 5.** The return of each calendar year, for the mix and each sleeve alone on the mix's dates. 2002 starts in March and 2026 ends in May.

| Year | The mix | Italy, Spain and Greece | England | Portugal |
| --- | --- | --- | --- | --- |
| 2002 | +2.0% | +1.3% | +3.2% | +1.3% |
| 2003 | +0.6% | 0.0% | +1.8% | 0.0% |
| 2004 | +1.6% | +2.2% | +1.3% | +1.3% |
| 2005 | +3.4% | +4.1% | +3.2% | +3.1% |
| 2006 | +5.1% | +5.0% | +4.2% | +6.1% |
| 2007 | +4.4% | +5.2% | +4.6% | +3.5% |
| 2008 | +3.8% | +4.1% | +4.5% | +2.7% |
| 2009 | −0.6% | −2.7% | +1.2% | −0.8% |
| 2010 | −1.2% | +18.4% | −22.5% | +2.3% |
| 2011 | +4.5% | +5.6% | +3.9% | +3.6% |
| 2012 | −2.1% | −1.6% | −7.2% | +2.2% |
| 2013 | +7.7% | +9.2% | +18.6% | −4.7% |
| 2014 | +6.8% | −3.7% | +16.4% | +6.8% |
| 2015 | +0.0% | −12.2% | +5.1% | +7.0% |
| 2016 | +6.4% | −5.2% | +9.9% | +14.9% |
| 2017 | +6.1% | +2.6% | +3.6% | +8.7% |
| 2018 | +11.8% | +11.2% | +6.9% | +16.9% |
| 2019 | +6.7% | +3.6% | +9.0% | +6.2% |
| 2020 | +3.3% | +4.1% | −0.1% | +5.8% |
| 2021 | +7.5% | +3.8% | −1.8% | +21.4% |
| 2022 | +0.8% | +3.6% | −3.3% | +1.5% |
| 2023 | +9.6% | +1.4% | +4.3% | +23.9% |
| 2024 | +4.6% | +2.3% | +7.3% | +3.8% |
| 2025 | +6.7% | +9.4% | +8.1% | +2.6% |
| 2026 | +2.0% | −0.4% | +1.5% | +5.0% |

The years before 2010 are mostly the bill rate, because each curve's lower edge was too wide to bet often. The large years of single sleeves, such as England's −22.5% in 2010 and +18.6% in 2013, are damped in the mix to −1.2% and +7.7%.

## Addenda

### 2026-12-31

**The verdict is now *candidate* (#5044).** The evaluator caps a portfolio whose members were chosen by their records until later returns earn the verdict on their own (#4253). This portfolio's members were chosen that way, but its specification did not set the date. It now sets `chosen_by_results: 2026-12-11`. No period of the record ends after that date, so `member selection` fails. The returns, the DSR, every other test, and the findings above are unchanged.
