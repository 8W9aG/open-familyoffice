# Does Closing Line Value Predict Profit in the NFL? A Second Sport for the Football Result

A study of 98,493 European football matches found that a bet's closing line value predicts its profit one for one. We ask whether that holds in a second sport, with 8,144 bets at the opening price on 3,433 NFL games from 2014 to 2026, each judged against the same bookmaker's closing odds. On the money line, realised return rose with the return that closing line value implies, with a slope of 0.98 and a 95% interval from 0.73 to 1.23, which holds the football study's 1.02. The line and total markets had too few bets at unmoved half points to measure a slope. A money-line bet's profit was about 57 times as noisy as its closing line value, against about 300 in football. NFL prices move far more from open to close, and a two-way market's shorter prices make profit less noisy. With 11 rules over 12 pairs of seasons, neither a rule's closing line value nor its return ranked next season's return with any precision, so the football study's bettor-level result neither replicates nor fails here. The bet-level result is consistent with the NFL money line. The bettor-level one needs more data than one league gives.

**Status:** Published 2026-11-30. Changes since are in the addenda at the end.

## Introduction

Closing line value (CLV) is the gap between the price a bettor took and the market's last price before the event. Bettors often treat it as a sign of skill, because a bettor's profit over a few hundred bets says little, while CLV needs no result. The argument rests on one assumption: that the closing line is an unbiased forecast. If it is, a bet's expected profit is $e^{\mathrm{CLV}} - 1$, and a bettor who keeps beating the close should profit.

Our earlier paper tested that assumption on European football ([Does Closing Line Value Predict Betting Profit?](../closing-line-value/README.md)). Bet by bet, profit rose one for one with the return that CLV implies, and a betting rule's CLV in one season ranked its return in the next season better than its own return did. That paper studied one sport, one reference close (Pinnacle's), and prices taken a day or two before kick-off. A result about closing lines in general should hold in another sport, with another market structure and another bookmaker. This paper repeats the tests on the National Football League (NFL).

The NFL differs from European football in ways that bear on the test. A game has two outcomes, not three, so the margin is spread over fewer prices. A week passes between most games, so the opening line is posted days before the close, and the price can move far. Three markets are quoted on most games: the money line, a points handicap called the line, and the total points. The data name one bookmaker at a time, so the opening and the closing price come from the same book, which is how a bettor at that book would measure their own CLV.

Our contributions are:

- A bet-level test of CLV on 6,864 money-line bets on NFL games from 2014 to 2026, with its slope overall, for each bookmaker and for each season.
- A measure of how much noisier profit is than CLV in the NFL, and why it differs from football.
- The bettor-level test of the football study, run on 11 fixed betting rules over 12 pairs of seasons, with a null for the bias of its within-rule version.
- A plain statement of what one league's data can and cannot show at the bettor level.

The question is the project's research question 6 ([`docs/research-questions.md`](../../docs/research-questions.md)), issue #33, and this paper is its follow-up #913.

## Related work

The football study is the direct ancestor of this one, and we keep its definitions and its tests ([paper](../closing-line-value/README.md)). It found a slope of 1.02 (0.93 to 1.12) for Pinnacle's pre-match price against Pinnacle's close, and a rank correlation of 0.31 between a rule's CLV and its next-season return, against 0.13 for its own past return. It also found that within one kind of rule in one league, neither measure predicted the next season.

Kaunitz et al. (2017) bet on football when one bookmaker's odds beat the market average by enough, and their edge was 9.9% at prices hours before kick-off and 3.5% at closing prices, in different periods ([review](../../docs/literature/beating-the-bookies.md)). Their rule treats the market's consensus, less a margin, as the fair price, as CLV treats the closing line. Wunderlich and Memmert (2020) argue that betting returns measure profitability, not accuracy, and that a return should be tested against random bets ([review](../../docs/literature/betting-returns-accuracy.md)). Our random bettors follow the spirit of that argument, as in the football study, though we compare intervals rather than test a p-value.

Snowberg and Wolfers (2010) show that horse-race odds overprice longshots and underprice favourites ([review](../../docs/literature/favourite-longshot-bias.md)). If the NFL's close kept that bias, a fair price from the close would mislead most on longshots. Štrumbelj (2014) found that probabilities from Shin's model are slightly more accurate than those from basic normalisation ([review](../../docs/literature/shin-betting-odds.md)), so we remove the margin both ways. Angelini and De Angelis (2019) test the efficiency of football odds with a regression of forecast error on implied probability ([review](../../docs/literature/football-betting-efficiency.md)), which is the same kind of test as our slope, applied to the opening price rather than the close. Page and Clemen (2013) find that a prediction market's bias grows with the time to expiration ([review](../../docs/literature/prediction-market-calibration.md)). That bears on opening prices posted days before an NFL game, which may carry more bias than the close. Among the work we have reviewed, none tests CLV against profit in the NFL.

## Method

**Data.** The data are the NFL file of aussportsbetting.com (<https://www.aussportsbetting.com/data/historical-nfl-results-and-odds-data/>), which the maintainer supplied on 2026-11-30, since the site refuses automated downloads. The file has 5,594 games from 2006, of which 5,522 have a date and both scores. Each game gives the opening, lowest, highest and closing odds of the money line, the line and the total, in decimal form. Opening and closing odds are both present from 2014. The file's notes name one bookmaker at a time: Pinnacle from 2014 to February 2018, bet365 from September 2018 to February 2025, and betr from September 2025. The notes also say that the file may contain errors. The last games are from 23 November 2026, so the 2026 season is partial. The file is not part of the repository, and only derived results are.

**Markets and bets.** A bet takes one side of one market at its opening price. On the money line the sides are home and away. A tied game voids a money-line bet, so tied games leave that market. On the line, the sides are home and away with the home side's handicap, and on the total they are over and under. A line or total bet counts only on a half point, such as −3.5 or 44.5, which cannot push. It also counts only when the points did not move from open to close, so that the opening and the closing price are for the same bet, as in the football study's follow-up. These rules give 6,864 money-line bets, 666 line bets and 614 total bets, on 3,433 games.

**Fair closing probability.** A side's closing odds $c_s$ imply a chance $1/c_s$, and the two sides' chances sum to more than 1, by the bookmaker's margin. We remove the margin in proportion,

$$
q_s = \frac{1/c_s}{1/c_1 + 1/c_2},
$$

and, as a check, by Shin's method, which takes more of the margin from the longshot (Štrumbelj, 2014).

**Closing line value and profit.** A bet on side $s$ at opening odds $p$ has

$$
\mathrm{CLV} = \ln\left(p\, q_s\right), \qquad \text{profit} = p\,\mathbb{1}\{s\ \text{wins}\} - 1.
$$

If $q_s$ is the side's true chance, the bet's expected profit is $e^{\mathrm{CLV}} - 1$.

**Bet level.** We regress profit on $e^{\mathrm{CLV}} - 1$ in each market. An unbiased close gives an intercept of 0 and a slope of 1. Bets on the same date share news, so the 95% intervals come from 1,000 bootstrap resamples of whole game dates. We repeat the money line's fit for each bookmaker, for each season, and with Shin's method. A season is named by its first year, so the 2024 season includes the playoffs of early 2025. We also compare realised and expected returns by bin of CLV, for each bin with at least 100 bets.

**Noise.** The number of bets an estimate needs to tell a mean of $m$ from 0 grows with $(2\sigma/m)^2$, where $\sigma$ is the measure's standard deviation per bet. The ratio $(\sigma_{\text{profit}}/\sigma_{\text{CLV}})^2$ is how many times more bets profit needs than CLV for the same precision.

**Bettor level.** A *bettor* is a betting rule, fixed before the data were read. Seven money-line rules back the favourite, the underdog, a longshot (opening odds above 3), the home side, the away side, a home underdog or an away favourite. Four back the home or away side of the line, or the over or under of the total. For each rule with at least 30 bets in a season and in the next, we take its mean CLV and its return in the first season, and its return in the second. We compare how well each first-season measure ranks the second season's return, by Spearman's rank correlation. There is one league, so the intervals come from 1,000 bootstrap resamples of whole seasons, where the football study resampled leagues. We repeat the test with at least 100 bets, and within each rule, after taking out each rule's own mean. As in the football study, 20 random bettors each take each money-line bet with a chance of 0.1, as a null for the rules' returns. One bettor may take both sides of a game.

**A null for the within-rule test.** Taking out a rule's mean over a few seasons makes one season's return and the next season's correlate below 0, even when they are independent. We measure that bias directly. We replace each rule-season's mean return with noise of equal variance, keep the data's rules and seasons, and run the within-rule test 100 times. The counts decide only which rule-seasons enter.

**Setup.** The experiments are `scripts/clv_nfl.py`, with seed 913, and the figures `scripts/clv_nfl_figures.py`. The experiments reuse the football study's regression and interval code. Appendix A gives the commands.

## Does a bet's closing line value predict its profit?

The first question is the football study's central one: whether bets earn, on average, what the closing line says they should. We test it in each market with the regression of profit on $e^{\mathrm{CLV}} - 1$.

On the money line, the slope was 0.98, with a 95% interval from 0.73 to 1.23, and the intercept was −0.008 (−0.024 to 0.008). Both are what an unbiased close predicts, and the interval holds the football study's 1.02. Figure 1 shows the same result bin by bin. Across the money line's ten bins of CLV, the realised mean return follows the diagonal from an expected −0.28 to an expected 0.39. One bin, with CLV from 0.05 to 0.10, returned 0.175 (0.076 to 0.282) against an expected 0.075, above the diagonal. With ten bins, one interval that misses is about what chance gives. In the top bin, CLV above 0.20, the realised 0.258 (0.073 to 0.458) fell short of the expected 0.387, but its interval holds the expected value.

![Figure 1. Realised mean return against the return the closing line expects, by bin of CLV, for each market, with 95% intervals over game dates. The marks follow the diagonal of an unbiased close.](media/calibration.svg)

**Figure 1.** Realised mean return against the expected return $e^{\mathrm{CLV}} - 1$, by bin of CLV, for each market, with 95% intervals over game dates. The grey line is an unbiased close. The figure adds one market at a time.

Removing the margin by Shin's method changed little: the slope was 0.94 (0.69 to 1.19). In football, the proportional method biased CLV against favourites and towards longshots, and Shin's method removed most of that bias. Here the two methods agree within their intervals. With two outcomes, Shin's method gives the same probabilities as subtracting half the excess from each side ([review](../../docs/literature/shin-betting-odds.md)). So the check compares that additive method with proportional normalisation, not a longshot correction of three prices.

The line and total markets gave too few bets to measure a slope. Only 666 line bets and 614 total bets were on half points that did not move from open to close. Their slopes were 1.57 (−1.19 to 4.53) and −0.05 (−2.86 to 3.34). Their CLV is also small, with a standard deviation of 0.035 and 0.053, because the points that would carry most of a move are held fixed. These two markets add no evidence either way, and Figure 1 shows their few bins near zero.

## Does the result hold for each bookmaker and each season?

A pooled slope could hide a close that is biased in some periods and not in others. The file names three bookmakers in turn, and 13 seasons, so we fit the money line's slope in each.

Figure 2 shows the slopes. For bet365, from 2018 to 2025, the slope was 1.10 (0.76 to 1.47), and for betr, from 2025, it was 0.97 (0.56 to 1.36). For Pinnacle, from 2014 to 2018, it was 0.63 (0.03 to 1.39). That interval holds 1, but its point estimate is the lowest, and it comes from the earliest period, 2,130 bets.

![Figure 2. The money line's slope of profit on the expected return, overall, with Shin's method, for each bookmaker and for each season, with 95% intervals.](media/slopes.svg)

**Figure 2.** The money line's slope of profit on $e^{\mathrm{CLV}} - 1$, with 95% intervals over game dates: pooled overall, with Shin's method and for each bookmaker (orange), and for each season (blue). A slope of 1 is an unbiased close. Intervals past the axis are cut at its edge.

One season alone is too few games to tell much. Each season has about 270 games and 540 money-line bets. Five of the 13 seasons have intervals that hold both 0 and 1. Twelve of the 13 hold 1. The exception is 2016, with a slope of −0.48 (−1.83 to 0.74). With 13 seasons, one interval in 13 that misses 1 is in line with chance, so the seasons give no sign that the close was biased in any one of them. In football, each of 13 seasons held 1 with far narrower intervals, because each season had tens of thousands of bets.

## How much noisier is profit than closing line value?

The case for CLV is that it measures the same thing as profit with less noise. We measure how many more bets profit needs for the same precision.

On the money line, a bet's profit had a standard deviation of 1.12 and its CLV one of 0.149. So profit needs about 57 times as many bets as CLV to tell the same mean edge from zero. In football the ratio was about 240 to 320, and both of its parts differ here. A two-way market has shorter prices than a three-way one, so an NFL bet's profit varies less, 1.12 against about 1.5 to 1.6 in football. Its CLV varies more, 0.149 against about 0.09, because the opening price comes days before the close, and the price moves with news in between. A record of CLV is still much more precise than a record of profit, by a factor of about 57. For the line and the total, held at unmoved points, the ratios were 746 and 346, because their CLV hardly varies.

## Does a bettor's closing line value predict next season's return?

The football study's second result was at the level of a bettor: a rule's CLV in one season ranked its return in the next season better than its own return did. We test it with 11 rules over 12 pairs of seasons.

The rules' totals first show what they earned. Every rule had a mean CLV between −0.053 and −0.033, because the opening price carries the margin and the close removes it. Their returns were mostly negative too. Backing longshots returned −0.104 (−0.181 to −0.021), and backing favourites −0.037 (−0.063 to −0.009). That is consistent with a favourite–longshot bias at the opening price, though the two intervals overlap. The random bettors returned −0.035 (−0.053 to −0.017), with a mean CLV of −0.047. Their interval is too narrow, since the 20 bettors share games and the bootstrap resamples their season totals as if they did not. No rule's interval lay wholly apart from the random bettors' interval. The lowest return, from backing the away side of the line, was −0.128 (−0.219 to −0.027), on only 333 bets.

Figure 3 shows the ranking test. With at least 30 bets a season, 88 pairs of a rule's seasons gave a rank correlation of 0.16 (−0.18 to 0.46) between this season's CLV and next season's return. This season's return gave −0.21 (−0.53 to 0.08). With at least 100 bets, the 61 pairs gave 0.06 (−0.29 to 0.35) and −0.27 (−0.56 to 0.05). Both intervals for CLV hold 0 and also hold the football study's 0.31. The test cannot tell whether CLV predicts next season's return here, because one league gives only 11 rules and 12 seasons.

![Figure 3. Rank correlation of next season's return with this season's CLV and with this season's return, across all rules and within each rule, with 95% intervals over seasons.](media/bettors.svg)

**Figure 3.** The rank correlation of next season's return with this season's CLV (blue) and return (orange), for rules with at least 30 and at least 100 bets in each season, with 95% intervals over seasons. Left: across all rules. Right: within each rule, after taking out each rule's own mean.

Within each rule, past return pointed the wrong way: −0.28 (−0.53 to −0.01) with at least 30 bets, and −0.35 (−0.59 to −0.07) with at least 100. Part of that is built into the test. When each rule's returns are replaced with noise, the within-rule test gives a mean of −0.08, with 95% of its values between −0.30 and 0.12, for at least 30 bets. For at least 100 bets it gives −0.09, between −0.34 and 0.15. The observed −0.28 is at the low edge of its range, and −0.35 is just below its range, from only 100 null repeats. A season's return thus correlated with the next season's below what the test's own bias gives, which independent seasons would not do. One league's 11 rules cannot say whether that is chance. Within each rule, CLV gave 0.10 (−0.17 to 0.38) and 0.03 (−0.22 to 0.32), so it showed no sign either way.

## Discussion

The bet-level result from football is consistent with the NFL money line. In both, a bet's realised profit follows the return that the closing line implies, with a slope near 1 and an intercept near 0. The NFL test differs from the football one in its sport, its number of outcomes, its bookmakers, and its taken price: the opening line, days before the close, against a pre-match price a day or two before. That the slope stays near 1 across those differences supports reading CLV as an estimate of a bet's expected return, at the money line of a major US market.

The NFL also shows how the noise advantage depends on the market. CLV is worth more as a measure where it varies little relative to profit. In the NFL, opening prices move far before the close, so CLV varies more, and shorter prices make profit vary less. Its advantage over profit falls from about 300 times to about 57 times. That is still large. A bettor with a true edge of 2% per bet, at the money line's noise, needs about $(2 \times 1.12 / 0.02)^2 \approx 12{,}500$ bets for profit to show it at two standard errors, and about 220 for CLV.

The bettor-level result neither replicates nor fails. The football study ranked 1,498 pairs of rule-seasons over 22 leagues, and its advantage for CLV came from differences between kinds of rule. Here, 11 rules in one league give at most 88 pairs, and the intervals are about 0.6 wide. The football study also found that within one kind of rule in one league, neither measure predicted the next season, and the NFL agrees with that: within each rule, CLV showed nothing. The NFL's past-return correlations lean negative, below what the within-rule bias alone gives. Independent seasons would give the null's value, so this is either chance or a real reversal of a rule's returns from one season to the next. The values sit at the edge of the null's range, so chance remains likely.

## Limitations

- **Three bookmakers, one at a time.** The opening and the closing price come from the same book, and the book changes in 2018 and 2025. Each period's close is one bookmaker's, and the football study used Pinnacle's close as its reference. Pinnacle's own period gave the lowest slope, 0.63, with a wide interval.
- **The opening price is a recorded price, not a taken one.** The file gives the first price it recorded, not its time, and not the stake a bookmaker would accept then. A real bettor at the open may face lower limits.
- **The line and the total test only unmoved half points.** That leaves about a tenth of those markets, and selects games whose points did not move, which may be the most efficient ones.
- **One league and few seasons.** With about 270 games a season, one season's slope is imprecise, and the bettor test has 11 rules and 12 pairs of seasons.
- **The rules are simple.** They are fixed rules on favourites, sides and totals, not bettors with skill. A rule with a real edge would test the bettor-level claim better than they do.
- **Ties and a partial season.** Ties leave the money line, and the 2026 season runs to 23 November 2026 only.
- **The data may contain errors,** as their notes say, and no second source checked them.

## Conclusion

In 6,864 NFL money-line bets from 2014 to 2026, profit followed the return that closing line value implies, with a slope of 0.98 (0.73 to 1.23), as in European football. Closing line value was again far less noisy than profit, though by about 57 times rather than 300, because NFL prices move more from open to close. Whether a bettor's closing line value predicts next season's return could not be decided with one league's 11 rules and 12 pairs of seasons.

## References

- Angelini, G., & De Angelis, L. (2019). *Efficiency of online football betting markets*. International Journal of Forecasting, 35(2), 712–721. [doi.org/10.1016/j.ijforecast.2018.07.008](https://doi.org/10.1016/j.ijforecast.2018.07.008).
- Kaunitz, L., Zhong, S., & Kreiner, J. (2017). *Beating the bookies with their own numbers — and how the online sports betting market is rigged*. Preprint. [arXiv:1710.02824](https://arxiv.org/abs/1710.02824).
- Page, L., & Clemen, R. T. (2013). *Do prediction markets produce well-calibrated probability forecasts?* The Economic Journal, 123(568), 491–513. [doi.org/10.1111/j.1468-0297.2012.02561.x](https://doi.org/10.1111/j.1468-0297.2012.02561.x).
- Snowberg, E., & Wolfers, J. (2010). *Explaining the favorite–long shot bias: Is it risk-love or misperceptions?* Journal of Political Economy, 118(4), 723–746. [doi.org/10.1086/655844](https://doi.org/10.1086/655844).
- Štrumbelj, E. (2014). *On determining probability forecasts from betting odds*. International Journal of Forecasting, 30(4), 934–943. [doi.org/10.1016/j.ijforecast.2014.02.008](https://doi.org/10.1016/j.ijforecast.2014.02.008).
- Wunderlich, F., & Memmert, D. (2020). *Are betting returns a useful measure of accuracy in (sports) forecasting?* International Journal of Forecasting, 36(2), 713–722. [doi.org/10.1016/j.ijforecast.2019.08.009](https://doi.org/10.1016/j.ijforecast.2019.08.009).

## Appendices

### Appendix A: Reproduce

Put the file at `nfl.xlsx`, then run the experiments and the figures from the repository's root. The script reads Excel through openpyxl, which the project does not install, so the command adds it:

```bash
(cd scripts && uv run --with openpyxl==3.1.5 python clv_nfl.py ../nfl.xlsx)   # results.jsonl
uv run python scripts/paper_figures.py                                          # media/*.svg
```

The run takes a few seconds. The seed is 913. `tests/test_clv_nfl.py` tests the file's games, the seasons and bookmakers, the markets' bets and their settlement, the rules, and the summaries.

### Appendix B: The results file

Each line of `results.jsonl` is one result. The `data` line gives the counts of games and of bets by market and bookmaker. Lines of `calibration` give each market's bins of CLV. Lines of `slope` give each market's regression overall, for each bookmaker and with Shin's method, and the money line's for each season. Lines of `noise` give each market's standard deviations. Lines of `bettors` give the ranking test for each threshold, across rules and within each rule. Lines of `within-null` give the within-rule test's null, and lines of `rules` give each rule's totals.

### Appendix C: Who did the work

An agent of the project (Claude Opus 5.5) designed the experiments, wrote the code and the figures, and wrote this paper. A second agent, which did not write it, reviewed its claims and citations against the review pages.
