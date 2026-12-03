# Back the team for which the match decides something against an opponent for which it decides nothing

Draw `draw-1203070735`: an explore draw for a monthly strategy in the sports betting market. The draw suggested the SP2, E0, I2, E3 and D1 tickers and the football-data dataset. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the span in which the rule acts. Early in a season every team can still win the title, be promoted or be relegated, so the rule finds no match where one team has something at stake and the other does not. Its bets fall in the last weeks of each season, as the source says of its own variable.

## In brief

- **Claim:** Late in an English season, a team that can still go up, win the title or go down beats its odds against an opponent with nothing at stake.
- **Rule:** Bet one unit on that team to win, at the best pre-match price, when the match is significant for it alone.
- **Result:** Sharpe -0.13 and -1.6% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 66%; rejected.

## The claim

Late in an English league season, some matches are significant for one team and not for the other. A match is significant for a team when the team can still win the title, be promoted or be relegated. The team for which the match is significant has more reason to try. If the odds price the two teams' strength but not all of this difference in motive, that team is too long. So back that team to win, one unit, at the best pre-match price among the individual bookmakers. Over the Premier League (E0), the Championship (E1), League One (E2) and League Two (E3), the return per unit staked is above 0.

## The mechanism

Goddard and Asimakopoulos model English league results with an ordered probit. Two of its variables mark a match that is significant for the home team but not for the away team (SIGH), and the reverse (SIGA). Their coefficients have the signs that incentive effects predict, and both are "significant at the 1% level". The model's probabilities contain information that "is not impounded into the bookmaker odds", and the model's returns were high "towards the end of the 1998-9 and 1999-2000 seasons". The team with something at stake plays harder, and the team with nothing at stake may rest players or ease off. The people who lose to the rule are the bettors who back the indifferent team or the draw at prices set from form.

This unit tests the significance variable alone, as a rule, and not the whole probit model. `football-relegation-sensitive-games` tested a narrow form of the same motive: the last match of a team in danger of relegation, against an indifferent opponent. It lost 6.0% per unit over 106 bets, and the odds implied 43.2% for a team that won 45.3%. That suggests the market already prices most of the motive on the last day. This unit asks whether the market prices it over the last weeks too, on many more matches, with the source's wider definition: title and promotion races as well as relegation.

## The sources

- Goddard, J. and Asimakopoulos, I. (2004), "Forecasting football results and the efficiency of fixed-odds betting", Journal of Forecasting 23(1), 51 to 66. The text read here is the working paper with the title "Modelling football match results and the efficiency of fixed-odds betting" (University of Wales Swansea and Bangor). The model is estimated over "the previous 15 seasons from 1986-7 to 2000-1", and the betting tests are on "four English league football seasons, from 1998-9 to 2001-2". The sample end is given as 2002, the end of the 2001-2 season. The publication is given as 2004, the year of the journal issue.
  - Its definition: "A match is significant if it is still possible (before the match is played) for the team in question to win the championship or be promoted or relegated, assuming that all other teams currently in contention for the same outcome take one point on average from each of their remaining fixtures." "SIGH i,j = 1 if match has championship, promotion or relegation significance for home team i but not for away team j; 0 otherwise. SIGA i,j = 1 if match has significance for away team j but not for home team i; 0 otherwise."
  - It says the variable identifies "those matches, mostly played during the last few weeks of the season, in which there is a major difference between the incentives facing the teams".
  - It also warns: "There is some evidence, however, that inefficiencies in the bookmakers' prices have diminished over time."
- `football-relegation-sensitive-games`, `football-midweek-away` and `football-favourites-best-price`: the same best-price rule for the bet. They lost per unit staked. Random bets lose about 7%.

## The exact rule

- Tickers: E0 (the Premier League), E1 (the Championship), E2 (League One) and E3 (League Two) from football-data.co.uk, on pre-closing odds. They are the source's own divisions.
- The table: before each match date, the rule builds each division's table for the current season from the season's earlier results in the match history. A win gets 3 points and a draw 1 point. Point deductions are not in the data, so they are not applied. The number of teams `n` is the number of teams seen in the season. Each team plays `2(n − 1)` matches. A team's matches left are `2(n − 1)` less the matches it has played.
- The projection: each other team `k` finishes on its points plus one point for each match it has left (`P_k + m_k`), as the source assumes. The source applies this to "other teams currently in contention for the same outcome". The rule applies it to every other team, which is simpler and almost always the same: a team out of contention for an outcome doesn't change whether team T can reach it.
- The top places: team T can still reach them when fewer than `top` other teams' projected totals are above T's highest total (its points plus 3 for each match left). `top` is 1 in E0 (the title), 6 in E1 and E2 (2 automatic promotions and 4 play-off places), and 7 in E3 (3 automatic promotions and 4 play-off places). European places in E0 are not counted, because the source does not count them.
- Relegation: team T can still be relegated when at least `n − R` other teams' projected totals are level with or above T's points (T loses each match left). `R` is 3 in E0 and E1, 4 in E2, and 2 in E3. League Two relegated only 1 team to 2001-02, so `R` is 1 for E3 in the 0001 and 0102 seasons. A level total counts as possible, because the rule does not apply the tie-breaks.
- Significant for T: T can still reach the top places, or T can still be relegated. The rule does not ask whether the outcome is already certain, because the source's definition asks only whether it is "still possible".
- Bet: when the match is significant for one team and not for the other, one unit, 1% of the bankroll, on that team to win, at the best price among the individual bookmakers in the file (not the `Avg` or `Max` summaries and not the Betfair exchange). The draw is not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `E0_top: 1`, `E1_top: 6`, `E2_top: 6`, `E3_top: 7`, `E0_relegated: 3`, `E1_relegated: 3`, `E2_relegated: 4`, `E3_relegated: 2`, `E3_0001_relegated: 1`, `E3_0102_relegated: 1`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected, from the source: a return per unit staked above 0, and above it more before 2002 than after, because the source saw the inefficiency shrink.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 to 2002 but not after it. The relegation unit's result points to refutation: the market priced the last-day motive. This rule bets on more matches, so its result is a sharper test of whether the market prices motive at all.

## The result

Rejected. Run on 2000-08-12 to 2026-05-24, 4,760 match dates, with 3,715 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -1.5% | Random bets: -6.7%; the favourite at the average price: -5.2% |
| Mean closing line value | -0.9% | 46.2% of 1,940 bets with a closing price beat it |
| Log score / Brier score | 1.0253 / 0.6152 | Closing odds: 1.0220 / 0.6129 |
| Bankroll Sharpe ratio | -0.13 | Cash: the bill rate |
| Max drawdown | -65.9% | — |
| Mean gross exposure | 0.78% | The harness's minimum: 1% |
| Deflated Sharpe ratio | 0.464 | The level: 0.95, over 1 trial |
| Sharpe ratio to 2002 / after 2002 | +0.90 / -0.09 | Cash: +4.98 / +3.04 |

The checks that failed: the deflated Sharpe ratio, StepM, the excess after costs and tax, the position check, the log and Brier scores against the closing odds, the closing line value, and the after-the-source check. The rule beats random bets and the favourite, because it backs the side the odds slightly underrate. But it does not beat the bookmakers' margin.

A diagnostic outside the harness replayed the same 3,715 bets. "Implied" is the mean odds across the individual bookmakers, scaled to sum to 1. "Top" is a bet on a team that can still reach the top places. "Drop" is a bet on a team that can only still be relegated.

| Bets | Number | Won | Implied | Return per unit |
| --- | --- | --- | --- | --- |
| All | 3,715 | 42.3% | 41.2% | -1.5% (s.e. 2.3%) |
| Premier League (E0) | 1,265 | 37.0% | 36.1% | -1.6% (s.e. 4.9%) |
| Championship (E1) | 803 | 44.5% | 43.3% | +0.1% (s.e. 4.4%) |
| League One (E2) | 767 | 43.4% | 42.9% | -4.2% (s.e. 4.4%) |
| League Two (E3) | 880 | 47.0% | 44.9% | -0.4% (s.e. 3.9%) |
| Home team backed | 1,832 | 49.7% | 48.0% | -2.4% (s.e. 2.6%) |
| Away team backed | 1,883 | 35.1% | 34.5% | -0.5% (s.e. 3.8%) |
| Top | 2,047 | 52.7% | 50.4% | -0.7% (s.e. 2.2%) |
| Drop | 1,668 | 29.6% | 29.8% | -2.5% (s.e. 4.4%) |
| To 2002 | 313 | 47.0% | 42.4% | +6.9% (s.e. 7.7%) |
| After 2002 | 3,402 | 41.9% | 41.1% | -2.2% (s.e. 2.4%) |
| February | 59 | 44.1% | 36.1% | +30.7% (s.e. 25.8%) |
| March | 410 | 38.8% | 37.5% | -1.2% (s.e. 7.6%) |
| April | 2,423 | 43.6% | 41.8% | +0.0% (s.e. 2.8%) |
| May | 753 | 41.3% | 42.1% | -6.9% (s.e. 5.1%) |

- **It loses, but by less than the margin.** The team with something at stake wins 42.3% of the time, and the odds imply 41.2%. That gap of 1.1 points is too small to pay a margin of about 6%. So the market prices most of the motive, as it did on the last day in `football-relegation-sensitive-games`, and the rest is less than the cost of the bet.
- **The motive the market misses is in the title and promotion races.** A team that can still go top wins 52.7% against 50.4% implied. A team that can only still go down wins 29.6% against 29.8% implied. The market prices the relegation fight fully.
- **The rule acts in the last month or two, as the source says.** No bet falls before February, and 2,423 of the 3,715 bets fall in April. The monthly horizon holds: the rule is a bet on the last weeks of the season.
- **After the source's date** it does not hold. To 2002, the return is +6.9% per unit (s.e. 7.7%, 313 bets), and the team wins 47.0% against 42.4% implied. After 2002, it is -2.2%. This is the source's own warning: "inefficiencies in the bookmakers' prices have diminished over time". The early span is too short to be significant.
- **The closing line moves a little away from the rule.** The mean closing line value is -0.9%, and 46.2% of the bets beat the closing odds. Sharp money doesn't add to the motive before kickoff.
- The thesis did not hold. The return is not above 0, and the deflated Sharpe ratio is 0.464.

## What it did without

- **The source's whole model.** The source's betting returns come from an ordered probit with many variables: past results over two years, cup elimination, distance between grounds and attendance. This unit tests only the significance variables, as a rule. The source does not report a return for them alone.
- **Point deductions.** The table counts only results. A deduction, common in E1, E2 and E3 when a club is in administration, makes the rule's table wrong for that club's season. The table also ignores the tie-breaks.
- **Outcomes that are already decided.** The source's definition asks only whether an outcome is still possible, so a team that is already promoted still counts as having something at stake. The rule follows the source.
- **European places.** The source does not count them, so a Premier League team chasing a European place counts as having nothing at stake.

## The literature issues opened

- Issue #1601: Goddard and Asimakopoulos (2004), "Forecasting football results and the efficiency of fixed-odds betting".
