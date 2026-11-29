# Does Closing Line Value Predict Betting Profit? Evidence From 98,000 Football Matches

Bettors and bookmakers treat closing line value, the gap between the price a bettor took and the market's final price, as a sign of skill, but among the work we have reviewed we found no test that it predicts profit. We test it on 98,493 European football matches from 2012 to 2025, with Pinnacle's closing odds as the market's final price. Bet by bet, realised return rose one for one with the return that closing line value implies. The slope was 1.02, with a 95% interval from 0.93 to 1.12, and it was consistent with 1 in each of 13 seasons. A bet's profit is about 240 to 320 times as noisy as its closing line value, so a record of closing line value reaches the same precision with far fewer bets. Across 1,498 pairs of seasons, a betting rule's closing line value in one season ranked its return in the next with a correlation of 0.31, against 0.13 for its own past return. That advantage came from differences between kinds of rule: within one kind of rule in one league, neither measure predicted the next season. Removing the margin in proportion biased closing line value against favourites and towards longshots, and Shin's method removed most of that bias.

**Status:** Preprint. Work left: #793 (other markets, an exchange's close, and the shortfall at large CLV).

## Introduction

A bettor's record is short and noisy. A football bet that wins pays several times its stake and otherwise loses it all, so a return measured over a few hundred bets says little about skill. Records can also end early: bookmakers limited the accounts of Kaunitz et al. (2017) after they won. Bettors therefore look for an earlier signal. One is *closing line value* (CLV): the log of the price a bettor took over the fair price implied by the market's last odds before the match starts. If the closing line is the market's best forecast, a bettor who keeps beating it should profit in the long run, and should see that in far fewer bets than profit itself needs.

The argument rests on an assumption that needs testing: that the closing line is an unbiased forecast of each outcome's chance. If it is, a bet's expected return is $e^{\mathrm{CLV}} - 1$. If it is not, for example because closing odds still carry a favourite–longshot bias (Snowberg & Wolfers, 2010), CLV may mislead. Whether a bettor's CLV in one period predicts their profit in the next, and better than their past profit does, we have not found measured in the work we have reviewed.

This paper measures both on public data. Its contributions are:

- a test, over 883,577 bets on 98,493 matches in 22 European divisions, of whether a bet's realised return follows the return that Pinnacle's closing odds imply, by bin of CLV, by season and for three prices a bettor could take.
- a measure of how much noisier profit is than CLV, and so how many more bets it needs.
- a test of whether a betting rule's CLV in one season predicts its return in the next, against its past return, across kinds of rule and within one kind in one league.
- the returns and CLV of simple rules, including a rule in the spirit of Kaunitz et al. (2017), which show where CLV and profit part.

The question is the sixth of the project's research questions, [*Closing line value*](../../docs/research-questions.md).

## Related work

Kaunitz et al. (2017) bet on football where one bookmaker's odds beat the market average by enough ([review](../../docs/literature/beating-the-bookies.md)). Their backtest made money, and their paper and real-money bets gained too, although that live result was not significant (p = 0.089 against random bets). Bookmakers then limited their accounts. Their rule treats the market's consensus as the fair price, as CLV treats the closing line. Their edge also fell from 9.9% hours before kick-off to 3.5% at the close, which is a closing-line effect in itself. Our value rules follow the same idea, with Pinnacle's pre-match price as the reference.

Wunderlich and Memmert (2020) argue that betting returns measure profitability, not accuracy, and that a return should be tested against random bets ([review](../../docs/literature/betting-returns-accuracy.md)). The review notes that CLV does not depend on the outcome, so it has less noise than profit. Our random bettors and our measure of noise follow from that argument.

Angelini and De Angelis (2019) tested the efficiency of football odds in 11 European leagues with a forecast-error regression ([review](../../docs/literature/football-betting-efficiency.md)). They found mean odds largely efficient, and with the best of 41 bookmakers they reported a favourite–longshot bias in three leagues that they judged profitable, though no mean return was significant. Our bet-level regression is the same kind of test, applied to the closing line. The review warns that the best of many quotes picks up stale or mistaken prices, which our results on the best listed price also suggest.

Snowberg and Wolfers (2010) show that odds overprice longshots and underprice favourites ([review](../../docs/literature/favourite-longshot-bias.md)). Štrumbelj (2014) found that probabilities from Shin's model are more accurate than those from basic normalisation, by a small margin ([review](../../docs/literature/shin-betting-odds.md)). Shin's method takes more of the margin from longshots, so it should correct the bias in a fair price. We remove the closing margin both ways.

The data are football-data.co.uk's season files ([review](../../docs/literature/football-data.md)), which give Pinnacle's closing odds for home, draw and away from 2012/13.

## Method

**Data.** We use the 22 European divisions of football-data.co.uk, the 2012/13 to 2024/25 seasons: 100,234 matches, of which 98,493 have a result and Pinnacle's closing odds on all three outcomes. Each match has pre-match odds from several bookmakers, taken "after market opening": on Friday afternoon for a weekend match and on Tuesday afternoon for a midweek one, without the minute. The data page notes that Pinnacle's odds are unreliable from 23 July 2025, after our last season. The files are cached locally and are not part of the repository. Only derived results are.

**Prices.** For each match and outcome (home, draw, away) a bettor could take one of three pre-match prices: Pinnacle's, Bet365's, or the best price among the listed bookmakers. The best price leaves out Betfair's exchange, whose prices come before its commission. That gives 883,577 bets.

**Fair closing probability.** Pinnacle's closing odds $c_o$ for the three outcomes imply probabilities $1/c_o$ that sum to more than 1, by the bookmaker's margin. We remove the margin in proportion,

$$
q_o = \frac{1/c_o}{\sum_{k} 1/c_k},
$$

and, as a check, by Shin's method, which takes more of the margin from longshots. Pinnacle's close is the usual benchmark for football. It is still one bookmaker's price, and Štrumbelj (2014) found Betfair's exchange the more accurate source in football.

**Closing line value and profit.** A bet on outcome $o$ at odds $p$ has

$$
\mathrm{CLV} = \ln\left(p\, q_o\right), \qquad \text{profit} = p\,\mathbb{1}\{o\ \text{wins}\} - 1.
$$

If $q_o$ is the outcome's true probability, the bet's expected profit is $p\,q_o - 1 = e^{\mathrm{CLV}} - 1$.

**Bet level.** We regress profit on $e^{\mathrm{CLV}} - 1$ for each price. An unbiased closing line gives an intercept of 0 and a slope of 1. Bets on the same day share news and the same market conditions, so the 95% intervals come from 1,000 bootstrap resamples of whole match dates. We repeat the fit for each season, and compare the realised and expected returns by bin of CLV.

**Bettor level.** A *bettor* here is a simple rule applied in one league. The value rules take the best listed price when it beats Pinnacle's own pre-match fair price by a margin of 0%, 2%, 5% or 10%. Two rules back the favourite (Pinnacle's pre-match odds below 1.6) or the longshot (above 5) at Bet365. Three back every home, draw or away outcome at Bet365. For each rule with at least 50 bets in a season and in the next, we take its mean CLV and its return in the first season and its return in the second. We compare how well each first-season measure ranks the second season's return, by Spearman's rank correlation. The rules in a league share its matches, so the intervals come from 1,000 bootstrap resamples of whole leagues. Kinds of rule differ by design, so we repeat the test after taking out the mean of each kind of rule in each league. As a null, 20 random bettors per league each take a tenth of Bet365's prices at random. They enter the rule totals, but not the ranking test, where many identical random rules would count each league many times.

**Setup.** The experiments are `scripts/clv_experiments.py`, and the figures `scripts/clv_figures.py`. The random bettors' seed is 33. Appendix A gives the commands.

## Does a bet's closing line value predict its profit?

The first question is whether a bet earns what its CLV says. Figure 1 plots the mean realised return of each bin of CLV against the mean return that the closing line expects, for the three prices.

![Figure 1](media/calibration.svg)

**Figure 1.** Realised mean return against the mean $e^{\mathrm{CLV}} - 1$ that Pinnacle's closing odds expect, by bin of CLV, for bets at Pinnacle's, Bet365's and the best listed price, with 95% intervals over match dates. The grey line is a perfect forecast. The animation adds one price at a time.

**Table 1.** The regression of profit on $e^{\mathrm{CLV}} - 1$, all seasons, with 95% intervals over match dates.

| Price | Bets | Intercept | Slope |
| --- | --- | --- | --- |
| Pinnacle's, proportional margin | 292,971 | −0.0093 (−0.0132 to −0.0051) | 1.02 (0.93 to 1.12) |
| Pinnacle's, Shin's margin | 292,971 | −0.0037 (−0.0076 to 0.0003) | 1.03 (0.94 to 1.12) |
| Bet365's | 295,127 | −0.0025 (−0.0081 to 0.0026) | 1.11 (1.02 to 1.19) |
| Best listed | 295,479 | −0.0103 (−0.0139 to −0.0070) | 1.00 (0.91 to 1.09) |

Realised returns followed the closing line closely (Table 1). At Pinnacle's prices the slope was 1.02, and the interval from 0.93 to 1.12 held 1. At the best listed price it was 1.00. Bet365's slope of 1.11 excludes 1 narrowly: its bets with high CLV paid a little more than the close implied. Fitted season by season with the proportional margin, every price's slope was consistent with 1 in each of the 13 seasons. Those intervals are wide, from 0.41 to 0.82, so this is consistency, not a sharp confirmation.

The intercept carries the one clear bias. With the margin removed in proportion, Pinnacle's bets returned about 0.9% less than CLV implied, an interval that excludes zero. With Shin's method the gap shrank to 0.4%, and its interval held zero. Proportional removal leaves too much of the margin on longshots, so it overstates their fair chance, as the favourite–longshot bias predicts.

The largest values of CLV at the best listed price were the least reliable. Bets there with a CLV from 0.05 to 0.10 were expected to return 7.4% and returned 4.3% (2.4% to 6.3%). Above 0.20 they were expected to return 32.6% and returned 25.6%, with a wide interval. A bettor who sees a very large CLV at the best price should expect less than it says.

## How much noisier is profit than closing line value?

The second question is how many bets each measure needs. A bet's profit is −1 if it is lost and several times its stake if it wins, so its standard deviation is large. A bet's CLV varies far less. Table 2 gives both.

**Table 2.** Standard deviation per bet of CLV and of profit, and the square of their ratio.

| Price | Standard deviation of CLV | Standard deviation of profit | Ratio squared |
| --- | --- | --- | --- |
| Pinnacle's | 0.087 | 1.56 | 319 |
| Bet365's | 0.098 | 1.51 | 239 |
| Best listed | 0.089 | 1.59 | 318 |

The number of bets needed to tell a given mean from zero grows with the square of the standard deviation. So, by Table 2, a mean of profit needs about 240 to 320 times as many bets as a mean of CLV to reach the same standard error. Because the slopes in Table 1 are near 1, the two means estimate nearly the same quantity, the bet's expected return. To tell a 2% edge from none at two standard errors, profit at Pinnacle's prices needs about 24,000 bets, and CLV about 76, if the closing line is unbiased for those bets.

## Does a bettor's closing line value predict next season's return?

The third question is whether CLV helps rank bettors, not only bets. Figure 2 compares two predictors of a rule's return next season: its CLV this season, and its return this season.

![Figure 2](media/bettors.svg)

**Figure 2.** Spearman's rank correlation of a rule's return next season with its CLV this season (blue) and its return this season (orange), with 95% intervals over leagues. The rules have at least 50 or at least 200 bets in each season. Left: all rules. Right: within each kind of rule in each league.

**Table 3.** Rank correlation with next season's return, with 95% intervals over leagues, and the share of rules whose sign next season matched.

| Rules | Pairs | CLV | Return | Sign right, CLV | Sign right, return |
| --- | --- | --- | --- | --- | --- |
| All, at least 50 bets | 1,498 | 0.31 (0.25 to 0.36) | 0.13 (0.06 to 0.19) | 68% | 61% |
| All, at least 200 bets | 741 | 0.29 (0.22 to 0.34) | 0.12 (0.04 to 0.19) | 75% | 64% |
| Within kind and league, at least 50 bets | 1,498 | 0.02 (−0.03 to 0.07) | −0.08 (−0.13 to −0.02) | 51% | 48% |
| Within kind and league, at least 200 bets | 741 | 0.04 (−0.01 to 0.10) | −0.08 (−0.14 to −0.03) | 52% | 48% |

Across all rules, CLV predicted a rule's next season better than its own return did (Table 3). With at least 50 bets, the rank correlation was 0.31 for CLV and 0.13 for return, and CLV called the sign of next season's return right 68% of the time, against 61%. This comparison mixes kinds of rule: the value rules have positive CLV by design, and the others negative. Within one kind of rule in one league, the picture changes. There, neither measure predicted the next season. CLV's correlation was 0.02 and 0.04, with intervals that held zero, and past return's was slightly negative, −0.08. So CLV told the kinds of betting that pay from those that do not, better than past profit did. It did not tell one rule of a kind from another.

## Where do closing line value and profit part?

The last question is where CLV misleads. Table 4 gives each rule's mean CLV and return over every league and season.

**Table 4.** Mean CLV and return of each rule, all leagues and seasons, with a 95% interval on the return over league-seasons.

| Rule | Bets | Mean CLV | Return |
| --- | --- | --- | --- |
| Value, any margin | 43,695 | 0.012 | 0.009 (−0.008 to 0.027) |
| Value, 2% margin | 19,240 | 0.029 | 0.012 (−0.015 to 0.039) |
| Value, 5% margin | 6,846 | 0.054 | 0.038 (−0.022 to 0.094) |
| Value, 10% margin | 1,980 | 0.092 | −0.035 (−0.170 to 0.096) |
| Favourite, Bet365 | 16,094 | −0.047 | −0.018 (−0.028 to −0.008) |
| Longshot, Bet365 | 33,501 | −0.099 | −0.149 (−0.174 to −0.123) |
| Home, Bet365 | 97,577 | −0.062 | −0.058 (−0.067 to −0.051) |
| Draw, Bet365 | 97,587 | −0.057 | −0.059 (−0.069 to −0.048) |
| Away, Bet365 | 97,587 | −0.072 | −0.082 (−0.094 to −0.070) |
| Random, Bet365 | 590,163 | −0.064 | −0.060 (−0.064 to −0.057) |

For most rules, the mean return sat close to the mean CLV (Table 4). The random bettors had a CLV of −6.4% and returned −6.0%: Bet365's margin, plus how far its price moved from Pinnacle's close. Two departures stand out. First, the favourite and longshot rules split in opposite directions. Favourites returned −1.8% against a CLV of −4.7%, and longshots −14.9% against −9.9%. Proportional removal of the margin misprices both, as Table 1's intercept suggests. Second, the value rules kept a positive CLV that grew with the margin, up to 9.2%, but their returns did not grow with it. At a margin of 10% the return was −3.5%, although its interval is wide and holds the CLV. Together with Figure 1, this suggests that the largest apparent edges at the best listed price are partly prices that the close does not support, such as stale quotes.

## Discussion

Taken together, the results support CLV as an early measure of the expected return of a bet, under two conditions, and they limit what it says about a bettor. Bet by bet, the closing line was close to an unbiased forecast of return: the slope was near 1 at Pinnacle's and the best price, and a little above 1 at Bet365's. Profit needs a few hundred times as many bets to reach the same precision. So a project that judges a betting strategy by its profit alone will wait far longer for an answer, and may be limited by bookmakers before it arrives.

The two conditions are the margin and the size of the edge. Removing the margin in proportion biases CLV against favourites and towards longshots, by about 0.9% overall and by more at the extremes. Shin's method removes most of that bias. And the largest values of CLV, at the best listed price, overstated the return. A measure that is unbiased on average can still mislead for the selection a strategy makes, if the strategy selects the bets where the reference price is most likely wrong.

At the level of a bettor, CLV ranked kinds of rule better than past profit did, but within one kind of rule in one league it carried no information about next season. That is what an efficient market predicts for rules that differ only by chance, so it does not show that CLV fails for a real bettor with a real edge. It does show that CLV's advantage in our test came from telling paying kinds of bet from losing ones.

There are other explanations to weigh. The pre-match prices are snapshots, not the price a bettor would take, and the best listed price assumes accounts at every bookmaker with no limits. The closing price is one bookmaker's, with a margin. And our bettors are mechanical rules, not people: a person's CLV may carry different information from a rule's.

## Limitations

- **Rules, not real bettors.** The bettors are simple rules per league. Real bettors choose bets in ways that may correlate with when the closing line is wrong.
- **Snapshot prices.** The taken prices are football-data.co.uk's pre-match snapshots, not timed bets. The best price assumes a bettor could take any listed quote in size.
- **One closing reference.** Fair probabilities come from Pinnacle's closing odds only. An exchange's last price could differ.
- **Football's main markets only.** Home, draw and away in 22 European divisions. Asian handicaps, totals and other sports are not tested.
- **No account limits.** The data show no limits, which is why CLV matters, but the paper cannot measure how often they bind.
- **Seasons as periods.** The bettor test uses a season as a period. Shorter periods would give more pairs but fewer bets in each.

## Conclusion

Closing line value predicts the profit of a bet in European football. A bet's realised return followed the return its CLV implied, with a slope of 1.02, and profit needed about 300 times as many bets as CLV to reach the same precision. Across kinds of betting rule, CLV in one season predicted the next season's return better than past return did, but within one kind of rule in one league neither did. Use Shin's method to remove the margin, and treat very large CLV at the best listed price with caution.

## References

- Angelini, G., & De Angelis, L. (2019). *Efficiency of online football betting markets*. International Journal of Forecasting, 35(2), 712–721. [doi.org/10.1016/j.ijforecast.2018.07.008](https://doi.org/10.1016/j.ijforecast.2018.07.008).
- Kaunitz, L., Zhong, S., & Kreiner, J. (2017). *Beating the bookies with their own numbers — and how the online sports betting market is rigged*. Preprint. [arXiv:1710.02824](https://arxiv.org/abs/1710.02824).
- Snowberg, E., & Wolfers, J. (2010). *Explaining the favorite–long shot bias: Is it risk-love or misperceptions?* Journal of Political Economy, 118(4), 723–746. [doi.org/10.1086/655844](https://doi.org/10.1086/655844).
- Štrumbelj, E. (2014). *On determining probability forecasts from betting odds*. International Journal of Forecasting, 30(4), 934–943. [doi.org/10.1016/j.ijforecast.2014.02.008](https://doi.org/10.1016/j.ijforecast.2014.02.008).
- Wunderlich, F., & Memmert, D. (2020). *Are betting returns a useful measure of accuracy in (sports) forecasting?* International Journal of Forecasting, 36(2), 713–722. [doi.org/10.1016/j.ijforecast.2019.08.009](https://doi.org/10.1016/j.ijforecast.2019.08.009).

## Appendices

### Appendix A: Reproduce

Download the season files into a cache folder, then run the experiments and the figures from the repository's root:

```bash
mkdir -p cache
uv run python -c "
from pathlib import Path
from open_familyoffice import football
divisions = 'E0 E1 E2 E3 EC SC0 SC1 SC2 SC3 D1 D2 I1 I2 SP1 SP2 F1 F2 N1 B1 P1 T1 G1'.split()
for y in range(2012, 2025):
    s = f'{y % 100:02d}{(y + 1) % 100:02d}'
    for d in divisions:
        Path(f'cache/{d}_{s}.csv').write_text(football.fetch(d, s))
"
uv run python scripts/clv_experiments.py cache   # papers/closing-line-value/results.jsonl
uv run python scripts/paper_figures.py           # papers/closing-line-value/media/*.svg
```

The cache holds one file per division and season, named `<division>_<season>.csv` (such as `E0_2324.csv`). It stays out of the repository. The files were downloaded on 2026-11-29. The run takes about two minutes. `tests/test_clv_experiments.py` tests the margin methods, CLV, profit and the summaries.

### Appendix B: The results file

Each line of `results.jsonl` is one result. The lines give the data counts and the calibration of each price by bin of CLV. They give the regression for each price, overall, for each season and with Shin's method, and the noise of each measure. They also give the bettor test for each threshold, across all rules and within each kind of rule and league, and each rule's totals.

### Appendix C: Who did the work

An agent of the project (Claude Opus 5.5) designed the experiments, wrote the code and the figures, and wrote this paper. A second agent, which did not write it, reviewed its claims and citations against the review pages.
