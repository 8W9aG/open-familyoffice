# Back a team in a bad month against a team in a good one

Draw `draw-1203062607`: a revise draw for a monthly strategy in the sports betting market, of `football-cod-overreaction-europe`. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the look-back: a team's last five league matches, about one month of fixtures.

## In brief

- **Claim:** The price of a match reacts to the form of both teams, so a team in a bad run against a team in a good run is too long.
- **Rule:** Bet one unit on a team whose last five matches ran below its odds against an opponent whose last five ran above, at the best pre-match price.
- **Result:** Sharpe -0.09 and -7.4% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 93%; rejected.

## The claim

The family's two trials back a team when its own COD statistic is low, and do not look at the opponent. Both lost: -1.4% per unit staked in England and -3.5% in six other divisions. In the second, the away bets lost 7.4%. Wheatcroft (2020) found that the price of a match reacts to the form of both teams. Its logistic regressions give each team's COD a significant coefficient, and its scatter plots of the two COD statistics (its Figures 10 and 11) show the biggest profits from the home team where the home COD is low and the away COD is high, and the reverse for the away team. This revision bets only on that contrast. The claim: on the ten registered divisions, a team whose last five matches ran in the lowest quarter of what its odds implied, against an opponent whose last five ran in the highest quarter, is priced too long, and backing it at the best price returns more than 0 per unit staked.

## The mechanism

Bettors read a run of results as a change in a team's strength, when much of it is chance. A team in a bad run is left, and a team in a good run is backed. When both happen in one match, both errors push the price the same way: the team in the bad run lengthens and its opponent shortens. The gap between the price and the true chance is then largest. The bettors who chase the hot team lose to the rule. A team's COD alone mixes matches where the opponent's form pulls the price back.

## The sources

- Wheatcroft (2020), "Profiting from overreaction in soccer betting odds", Journal of Quantitative Analysis in Sports 16(3), 193 to 209. Published online on 2020-05-04. Its data are the football-data.co.uk files for 20 European divisions over twelve seasons, from 2005/06 to 2017/18. Its sample end is the end of the 2017/18 season, so the split is at 2018, as in the family. Its Table 3 regresses an away win on the odds-implied probability and both COD statistics; the away COD has a negative coefficient and the home COD a positive one, and the model with both has the lowest AIC. Its Figures 10 and 11 colour each match by the mean profit of its neighbours in the plane of the two COD statistics, and the profit is highest where the backed team's COD is low and the opponent's is high. Its Section 8.2 finds no robust difference between fixed windows from 4 to 20 matches and the whole season, for cutoffs of 0.125, 0.25, 0.375 and 0.5.
- `football-cod-overreaction` (England, -1.4%) and `football-cod-overreaction-europe` (six divisions, -3.5%): the family's trials, on the team's own COD alone.

## The exact rule

- Tickers: all ten registered football-data.co.uk divisions, E0, E1, E2, E3, D1, I1, I2, SP1, SP2 and G1, on pre-closing odds. The paper pools its divisions, and the two earlier trials split them.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the family.
- The COD statistic of a team before a match: as in the family, over its last `r = 5` league matches of the same season and division, each with best prices on all three outcomes. A team without it is not bet, and an opponent without it blocks the bet.
- Bet: one unit, 1% of the bankroll, on the home team when its COD is below `α = 0.25` and the away team's COD is above `1 - α = 0.75`, at its best price. The same, the other way round, for the away team. Draws are not bet. At most one team is bet in a match.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 5`, `alpha: 0.25`, `unit_stake: 0.01`. The cutoff 0.25 is one of the paper's four, chosen before the test so that each side of the contrast is a quarter of the distribution. No other value is run.

## The result expected, and what refutes it

Expected, from the paper: a return per unit staked above 0, and above the family's -1.4% and -3.5%, both before and after 2018.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 before 2018 but not after it, or if it holds at home and not away.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 6,024 match dates, with 11,235 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -0.8% | Random bets: -7.3%; the favourite at the average price: -4.9% |
| Mean closing line value | -2.1% | 39.1% of bets beat the closing line |
| Bankroll Sharpe ratio, over the bills | -0.09 | — |
| Max drawdown | -93.4% | — |
| Deflated Sharpe ratio | 0.15 | Level 0.95, over 3 trials in the family |
| Sharpe ratio to 2018 / after 2018 | -0.17 / +0.25 | Cash: +4.81 / +4.52 |
| Return per unit staked to 2018 / after 2018 | -1.7% / +1.6% | Family: -2.4% and -3.2% to 2018 |

The return per unit staked by side and by division, with its standard error in points:

| Bets | Count | Return per unit staked | Standard error |
| --- | --- | --- | --- |
| Home | 5,606 | +1.2% | 1.8 |
| Away | 5,629 | -2.8% | 2.7 |
| England (E0 to E3) | 5,685 | +1.3% | 2.3 |
| The six other divisions | 5,550 | -2.8% | 2.3 |
| Premier League (E0) | 1,021 | +14.1% | 6.8 |
| La Liga (SP1) | 1,028 | +6.8% | 6.3 |
| Segunda División (SP2) | 1,151 | +4.9% | 5.1 |
| League Two (E3) | 1,570 | +0.1% | 4.0 |
| Championship (E1) | 1,543 | -1.3% | 4.2 |
| League One (E2) | 1,551 | -3.6% | 4.1 |
| Bundesliga (D1) | 808 | -5.3% | 5.8 |
| Serie B (I2) | 1,120 | -6.3% | 4.7 |
| Serie A (I1) | 948 | -11.4% | 5.5 |
| Greek Super League (G1) | 495 | -12.2% | 7.1 |

- **The contrast is better than a team's own COD, but not above 0.** It loses 0.8% per unit staked, against -1.4% and -3.5% for the family's two trials. The standard error is 1.6 points, so the return is half a standard error below 0 and does not separate from it. The DSR is 0.15, below 0.95.
- **Its gain is again mostly the best price.** Random bets lose 7.3% and the margin is 6.1%. The bets are longshots: the median odds taken are 3.15 and the mean 4.08. Its closing line value is -2.1%, and 39.1% of its bets beat the closing odds. The price of the team in the bad run lengthens further before kickoff, so the market moves against the bet, not toward it.
- **Home and away differ again.** Home bets return +1.2% (1.8 points) and away bets -2.8% (2.7 points). Both are within two standard errors of 0. The away side, which lost 7.4% in the six divisions alone, loses less with the contrast.
- **No division is clear of chance.** The Premier League returns +14.1%, two standard errors from 0, and is one of ten divisions; one division that far out is what chance gives. Serie A and the Greek league lose most, as in the family's second trial.
- **After the source's date it is above 0, but not clear of it.** To the end of 2018, 7,960 bets return -1.7%. After it, 3,275 bets return +1.6% with a standard error of 2.9 points, and the Sharpe ratio is +0.25, far below cash at +4.52.
- The thesis did not hold. The return is not above 0, and the deflated Sharpe ratio is 0.15. The opponent's form adds to the signal, as the paper's regressions say, but not enough to beat the margin at the best price in these files.

The family was rerun with this trial. `football-cod-overreaction` now has a DSR of 0.067 and `football-cod-overreaction-europe` 0.002, each over 3 trials. Neither verdict changed.

## What it did without

- **The window.** The COD statistic reads the last five matches, for the monthly horizon. The paper's main window is the whole season so far. Its Section 8.2 finds no robust difference for fixed windows from 4 to 20, but it compares them only after the 20th match of the season.
- **A fit of the contrast.** The paper's evidence for the contrast is a logistic regression and a nearest-neighbour map of the two COD statistics. This rule cuts both at fixed quarters. A fitted rule, with purged folds, would be another trial.
- **The divisions.** The paper pools 20 European divisions. Ten are registered. The Dutch, Belgian, Portuguese, Turkish, French and Scottish divisions, and the second German and French divisions, are not.
- **The prices.** The bet is at the pre-closing price, and its closing line value is negative. The files have closing prices for every bookmaker only from 2019/20.

## Literature

- Wheatcroft (2020) has an open literature issue, #1467. No new source is cited.
