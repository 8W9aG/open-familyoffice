# Back the result that the team fighting relegation needs on the last day, in five second divisions

The third trial in the family of `football-relegation-sensitive-games` (#610). It was drawn as `draw-1203081643`: a revise draw in sports betting, at a weekly horizon, of `football-relegation-sensitive-games-second-divisions`.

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

The rule is the earlier trials' rule (`open_familyoffice/strategies/football_relegation_sensitive_games.py`), with a new bet when a draw is enough.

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
