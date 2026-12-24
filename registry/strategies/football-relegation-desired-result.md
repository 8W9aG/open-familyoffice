# Back the result that the team fighting relegation needs on the last day, in five second divisions

The third trial in the family of `football-relegation-sensitive-games` (#610). It was drawn as `draw-1203081643`: a revise draw in sports betting, at a weekly horizon, of `football-relegation-sensitive-games-second-divisions`.

## In brief

- **Claim:** On the last day, a second-division team in danger of relegation gets the result it needs more often than its odds say.
- **Rule:** In its last match against an opponent with nothing at stake, back the team in danger to win, and also the draw when a draw keeps it up, in five second divisions.
- **Result:** +1.9% a year against bills' +1.9% a year from 2000 to 2026, with a drawdown of 8%; rejected.

## What failed in the last trial

`football-relegation-sensitive-games-second-divisions` backed team A to win in the Segunda División (SP2) and Serie B (I2). It returned +10.0% per unit staked over 40 bets (s.e. 15.6%), and it was rejected. Its write-up gives three reasons:

- **The sample.** 40 bets in 26 years. The return is within one standard error of 0, and the position check fails.
- **The bet is not the paper's outcome.** The paper's outcome is the "desired result": "a win or in some cases a draw". The rule backed only the win, also when a draw kept team A up.
- **The market.** The closing line moved away from team A, with a mean closing line value of -8.4% on the 19 bets that have closing odds.

This revision answers the first two. It cannot answer the third, which is a test of the result, not of the rule.

- **The divisions.** It uses every second division in the paper's Appendix B that football-data's files cover: England's Championship (E1), Germany's 2. Bundesliga (D2), France's Ligue 2 (F2), the Segunda División (SP2) and Serie B (I2). D2 and F2 are new to the family. E1 was in the first trial, and SP2 and I2 in the second.
- **The bet.** It backs the paper's desired result. When a draw keeps team A up for certain, it backs team A's win and the draw. Otherwise it backs team A's win, as before.

What was known before this thesis: the earlier trials' results, which are published. In the second trial, team A won or drew in 80.0% of the 40 bets, against 77.5% implied. That is the closest the family came to this rule's bet. It is a small gap, and it is over all 40 bets, not only the ones where a draw was enough. In the first trial, England's 65 bets lost 19.6% per unit staked.

## The claim

On the last day of the season in a second division, a team in danger of relegation that plays an opponent with nothing at stake gets the result it needs more often than its odds imply. Backing that result at the best pre-match price returns more than 0 per unit staked.

## The mechanism

Elaad, Kantor and Krumer find that team A gets the desired result in 61.9% of the last-day matches, against 27.1% against the same opponent in the other rounds of the same season. The gap is larger in countries with a worse score on the Corruption Perceptions Index. They read the gap as a sign of favours traded between clubs. Part of it may also be effort: team A plays for its place in the division, and team B has no reason to play hard.

When a draw is enough, the easiest favour to give is the draw. Neither team must lose. Both teams can play at a pace that keeps the score level. A bookmaker that prices the match from form prices a draw at its usual rate. The people who lose to the rule are the bettors who back team B at prices set from form.

## The sources

- Elaad, G., Kantor, J. and Krumer, A. (2018), "Corruption and Sensitive Soccer Games: Cross-Country Evidence", Journal of Law, Economics, and Organization 34(3), 364 to 394. The working paper (University of St. Gallen Discussion Paper 2017-08) states its data as "827 soccer matches from 75 different countries during the period 2001-2013". It defines the dependent variable as 1 for "the desired result for Team A (a win or in some cases a draw) in the last match against Team B", and 0 for "a loss or in some cases a draw". It analyses the second division in most European countries, "because the last match was decisive for participation in the following year's UEFA Championship League or UEFA Europa League". Its Appendix B lists England, France, Germany, Italy and Spain among the second-division countries. The sample end is given as 2013 and the publication as 2018, so the split is at 2013. The paper does not use betting odds.
- `football-relegation-sensitive-games` and `football-relegation-sensitive-games-second-divisions`: the earlier trials, with the table, the test of danger and the bet that this rule extends.

## The exact rule

The rule is the earlier trials' rule (`open_familyoffice/strategies/football/situational/football_relegation_sensitive_games.py`), with a new bet when a draw is enough.

- Tickers: E1, D2, F2, SP2 and I2 from football-data.co.uk, on pre-closing odds. D2 and F2 are registered in this PR.
- The table: before each match date, the rule builds each division's table for the current season from the season's earlier results. A win gets 3 points and a draw 1 point. Point deductions are not in the data, so they are not applied. The number of teams `n` is the number of teams seen in the season, and each team plays `2(n − 1)` matches.
- Team A, in danger: the match is team A's last of the season. Team A can still finish in the bottom `R` places, and can still finish above them. A level total counts as possible both ways, because the rule does not apply the tie-breaks.
- Team B, with nothing at stake: team B can't finish in the bottom `R` places, and at least `top` other teams finish above its highest total for certain.
- A draw is enough: with a draw, team A has its points plus 1, and fewer than `n − R` other teams can reach that total or more. Each other team's highest total is its points and a win in each match it has left. Team B's highest total counts a win in this match, so the test is strict: a draw is enough only when it is enough for certain.
- Bet:
  - When a draw is enough: one unit on team A's win and the draw together. The unit is split between the two in proportion to their implied probabilities (1/odds), so both outcomes pay the same. Each is at the best price among the individual bookmakers in the file.
  - Otherwise: one unit on team A to win, at the best price.
  - The bookmakers are the individual ones in the file, not the `Avg` or `Max` summaries and not the Betfair exchange. A unit is 1% of the bankroll.
- Relegated places `R`:
  - E1: 3. The Championship relegates its bottom three.
  - D2: 3. The 2. Bundesliga relegates two teams, and the 16th plays a play-off against the 3. Liga's third. That is three places in which a team can be relegated, from 2008/09. Before that, four teams were relegated directly. The value 3 is used in every season.
  - F2: 3. Ligue 2 relegated three teams in most seasons. From 2020/21, the 18th plays a play-off, and it still counts as a place in which a team can be relegated. In 2022/23, four were relegated. The value 3 is used in every season.
  - SP2: 4, as in the second trial.
  - I2: 4, and 3 in the 19-team season (2018/19), as in the second trial.
- Top places `top`: 6 in E1 (two promoted, and the play-offs for places 3 to 6). 3 in D2 (two promoted, and the play-off for the third). 5 in F2 (two promoted, and the play-offs for places 3 to 5 since 2016/17; before that, three promoted). 6 in SP2 and 8 in I2, as in the second trial.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `rounds_left: 1`, `E1_relegated: 3`, `D2_relegated: 3`, `F2_relegated: 3`, `SP2_relegated: 4`, `I2_relegated: 4`, `I2_19_relegated: 3`, `E1_top: 6`, `D2_top: 3`, `F2_top: 5`, `SP2_top: 6`, `I2_top: 8`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected, from the paper: a return per unit staked above 0, both before and after 2013, with a closing line value at or above 0.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio over the family's three trials is below the harness's level. It is weakened if the return is above 0 in one span and not the other. The sample is still small: about 100 to 150 bets in five divisions. The harness's position check will fail for so few bets, so a refutation may only show that the effect is too small to measure here.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 5,604 match dates, with 146 sensitive matches and 178 bets (a match where a draw is enough has two bets). The family now has 3 trials. Both earlier members were run again to count them, and both stay rejected: `football-relegation-sensitive-games` with a DSR of 0.143, and `football-relegation-sensitive-games-second-divisions` with a DSR of 0.544.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +1.6% | Random bets: -7.3%; the favourite at the average price: -5.7% |
| Mean closing line value | -3.9% | 105 bets have closing odds; 30.5% of them beat the closing line |
| Log score / Brier score | 1.0430 / 0.6280 | Closing odds: 1.0394 / 0.6257 |
| Return a year | +1.9% | Bills: +1.9% |
| Bankroll Sharpe ratio | +0.04 | — |
| Max drawdown | -8.3% | — |
| Mean gross exposure | 0.03% | The harness's minimum: 1% |
| Sharpe ratio to 2013 / after 2013 | +0.79 / +0.96 | Bills: +5.84 / +4.29 |
| Deflated Sharpe ratio | 0.394 over 3 trials | The level: 0.95 |

The checks that failed: the DSR, StepM, the position check, the log and Brier scores against the closing odds, and the closing line value. The excess over bills after costs and tax is just above 0, and the mean excess is above 0 both before and after 2013.

A diagnostic outside the harness replayed the same 146 matches. "Implied" is the mean odds across the individual bookmakers, scaled to sum to 1. "Win or draw" is team A's win or the draw. The return is per match, on one unit.

| Matches | Number | Team A won | Implied | Win or draw | Implied | Return per unit |
| --- | --- | --- | --- | --- | --- | --- |
| All | 146 | 52.7% | 44.5% | 71.2% | 71.2% | +1.6% (s.e. 8.0%) |
| A draw is enough: win and draw | 32 | 50.0% | 40.7% | 68.8% | 68.6% | -2.8% (s.e. 12.4%) |
| A win is needed: win only | 114 | 53.5% | 45.5% | 71.9% | 72.0% | +2.8% (s.e. 9.7%) |
| Championship (E1) | 32 | 50.0% | 40.0% | 71.9% | 67.2% | +5.9% (s.e. 19.0%) |
| 2. Bundesliga (D2) | 41 | 39.0% | 41.0% | 58.5% | 66.9% | -10.1% (s.e. 17.1%) |
| Ligue 2 (F2) | 33 | 60.6% | 45.6% | 75.8% | 73.0% | +8.6% (s.e. 14.2%) |
| Segunda (SP2) | 25 | 56.0% | 47.6% | 76.0% | 74.6% | +7.9% (s.e. 19.9%) |
| Serie B (I2) | 15 | 73.3% | 55.8% | 86.7% | 82.3% | -1.2% (s.e. 17.9%) |
| To 2013 | 63 | 54.0% | 45.3% | 76.2% | 72.0% | +0.4% (s.e. 11.8%) |
| After 2013 | 83 | 51.8% | 43.9% | 67.5% | 70.6% | +2.5% (s.e. 11.0%) |
| Unseen: D2 and F2 | 74 | 48.6% | 43.0% | 66.2% | 69.6% | -1.8% (s.e. 11.4%) |

- **The desired result is priced.** Team A won or drew in 71.2% of the matches, and the odds imply 71.2%. When a draw was enough, team A got it in 68.8% of the matches, against 68.6% implied, and the two bets lost 2.8% per unit. The paper's outcome, measured where the paper measures it, earns nothing over the price here.
- **The win is a little more frequent than its price, but not enough to pay.** Team A won 52.7% of the time against 44.5% implied. The return is still only +1.6%, because the extra wins are at short prices: the team that wins more than its odds say is most often the favourite. The standard error is 8.0%, so the return is within one standard error of 0.
- **The new data does not agree.** In D2 and F2, which no trial had seen, the return is -1.8%. D2 loses 10.1% per unit, and team A wins less often than its odds say. F2 gains 8.6%, within one standard error of 0.
- **Both spans are flat.** +0.4% to 2013 and +2.5% after it. The after-the-source check passes as a warning only, because the excess over bills is about 0.
- **The market agrees with the result.** The closing line again moves away from the bets, with a mean closing line value of -3.9%, and the forecast scores worse than the closing odds.
- The thesis did not hold. In the five second divisions that football-data covers, the team in danger gets the result it needs about as often as its price says. The edge that the earlier trials found in Spain and Italy is not in the new divisions, and it shrinks when the draw is bet.

## What it did without

- **Point deductions.** The table counts only results. Serie B and Ligue 2 have deducted points often, and the 2. Bundesliga and the Championship sometimes, so the rule's table is wrong for some clubs' seasons. A wrong table can make a match look sensitive when it is not, and a draw look enough when it is not.
- **The relegation places in each season.** One value is used for each division. D2 relegated four teams directly to 2007/08, F2 relegated four in 2022/23, and F2 had 22 teams in 1996/97 and 1997/98. Each of these seasons uses 3. Serie B's play-out is counted in every season, also when the gap cancels it.
- **The tie-breaks.** A level total counts as possible both ways, so a draw is enough only when it is enough for certain. Where a draw was enough on goal difference, the rule backed only the win.
- **The paper's other countries.** The paper's second-division countries include Russia, Turkey, Greece, Ukraine and Serbia, where its effect is largest. football-data's files have no second division for any of them.
- **The first seasons.** E1 and D2 have results from 1993/94 and F2 from 1996/97, but the run starts in August 2000, so no bet is placed before 2000/01.

## Literature issues

- Issue #1499: Elaad, Kantor and Krumer (2018), the source. It is still open, so no new issue was opened.
