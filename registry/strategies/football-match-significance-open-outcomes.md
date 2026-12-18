# Back the team with an open outcome at stake against an opponent whose outcomes are all settled

Draw `draw-1218064525`: a revise draw for a monthly strategy in the sports betting market, on `football-match-significance`. This thesis was written before any test. It is the second trial in the family of `football-match-significance`. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the span in which the rule acts: the last weeks of each season.

## In brief

- **Claim:** Late in an English season, a team with an outcome still open beats its odds against an opponent whose outcomes are all settled.
- **Rule:** Bet one unit on that team to win, at the best pre-match price, when only it has a title, promotion, play-off or relegation outcome still possible and not yet certain.
- **Result:** Sharpe -0.04 and +0.1% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 54%; rejected.

## The claim

`football-match-significance` (rejected) counted a match as significant for a team when the team could still win the title, go up or go down. Its own write-up names the flaw: "a team that is already promoted still counts as having something at stake". The source asks whether there is "a major difference between the incentives facing the teams". A team that has already won promotion, or that is already relegated, has no such incentive. So the first unit skipped many matches in which only one side had something to play for, and it backed teams with nothing left to win.

This unit counts an outcome as at stake only while it is still open: still possible, and not yet certain. It also counts each tier of the table that a team can still move between: the title, the automatic promotion places and the play-off places. The claim is that the team with an open outcome is too long against an opponent with none, and that this rule's return per unit staked is above 0 over the Premier League (E0), the Championship (E1), League One (E2) and League Two (E3).

## The mechanism

The mechanism is the source's: a team with something to win or lose tries harder, and a team with nothing at stake rests players or eases off. The bettors who lose to the rule back the settled team at a price set from its season's form. A team that has clinched promotion, or is already down, has played well or badly all season, and its price follows that form, not its motive now.

The first unit's diagnostic gives a reason to expect a small gain. The team that could still reach the top places won 52.7% against 50.4% implied, but May, when most outcomes are decided, lost 6.9% per unit. Removing the settled outcomes changes the bets most in May. This diagnostic was read after the first unit's test, so this unit is a revision in the same family, and the deflated Sharpe ratio counts both trials.

Three things cut against the rule. The table is public, so a bookmaker can see a settled outcome as easily as this rule. `football-clinched-champion-fade` (rejected) backed the opponent of a clinched champion, and `football-doomed-team-fade` (rejected) the opponent of a team certain to go down. Both lost to the bills. This rule bets some of the same matches. Lastly, the bookmakers' margin is about 6%, and the first unit's edge over the implied probability was 1.1 points.

## The sources

- Goddard, J. and Asimakopoulos, I. (2004), "Forecasting football results and the efficiency of fixed-odds betting", Journal of Forecasting 23(1), 51 to 66, as cited by `football-match-significance`. Its betting tests end with the 2001-2 season, so the sample end is given as 2002. The publication is given as 2004, the year of the journal issue. Its definition, as quoted there: "A match is significant if it is still possible (before the match is played) for the team in question to win the championship or be promoted or relegated". This unit adds "and not yet certain" to "still possible". That is this unit's change, not the source's.
- `football-match-significance`, `football-clinched-champion-fade` and `football-doomed-team-fade` in this registry, as above.
- Issue #1601 (open) covers the literature review of the source. No new source was read: this run is unattended.

## What the dependency graph says

Nothing. The graph reads daily series, and a match table isn't one. `docs/tickers/E3.md` section 4 says that E3 has no daily bars, and no English division has a node in `registry/graphs/all.json`. The thesis uses no edge of the graph.

## The exact rule

- Tickers: E0, E1, E2 and E3 from football-data.co.uk, on pre-closing odds, as in the first unit.
- The table: as in the first unit. Before each match date, each division's table for the season is built from the season's earlier results, with 3 points a win and 1 a draw, and no point deductions. A season has `2(n − 1)` matches for each team.
- The tiers. Each division has a title tier of 1 place. E1 and E2 have an automatic promotion tier of 2 places, and E3 of 3 places. E1 and E2 have a play-off tier of 6 places, and E3 of 7. E0 has only the title tier, as in the first unit (no European places). The relegation tier has `R` places: 3 in E0 and E1, 4 in E2, 2 in E3, and 1 in E3 in the 0001 and 0102 seasons.
- A top tier of `k` places is possible for team T as in the first unit: fewer than `k` other teams are projected (their points plus one point for each match left) above T's highest total (its points plus 3 for each match left).
- A top tier is certain for T when fewer than `k` other teams can still reach T's points: their highest totals are level with or above T's points. A level total counts as a risk, because the rule does not apply the tie-breaks.
- Relegation is possible for T as in the first unit: at least `n − R` other teams are projected level with or above T's points.
- Relegation is certain for T when at least `n − R` other teams already have more points than T's highest total.
- No outcome is certain before every team has played `n − 1` matches, so a table that doesn't yet hold every team can't settle an outcome, as in `football-doomed-team-fade`.
- Open: a tier is open for T when it is possible and not certain. T has something at stake when any of its division's tiers is open for it.
- Bet: when T has something at stake and its opponent has nothing at stake, one unit, 1% of the bankroll, on T to win, at the best price among the individual bookmakers in the file (not the `Avg` or `Max` summaries and not the Betfair exchange). The draw is not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `E0_top: 1`, `E1_top: 6`, `E2_top: 6`, `E3_top: 7`, `E1_up: 2`, `E2_up: 2`, `E3_up: 3`, `title: 1`, `E0_relegated: 3`, `E1_relegated: 3`, `E2_relegated: 4`, `E3_relegated: 2`, `E3_0001_relegated: 1`, `E3_0102_relegated: 1`, `unit_stake: 0.01`. The places are each league's rules, not fitted values. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked a little above the first unit's -1.5%, because the rule stops backing settled teams and starts backing their opponents. The first unit's edge was 1.1 points of win probability against a margin of about 6%, so a gain above 0 is not likely.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio, over the family's two trials, is below the harness's level. It is weakened if the return is above 0 to 2002 but not after it.

## The result

Rejected. Run on 2000-08-12 to 2026-05-24, 4,760 match dates, with 3,483 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -0.5% | The first unit: -1.5%; random bets at matched prices: -8.2%; the favourite: -6.0% |
| Mean closing line value | -0.6% | 46.8% of 1,828 bets with a closing price beat it |
| Log score / Brier score | 1.0253 / 0.6152 | Closing odds: 1.0220 / 0.6129 |
| Bankroll Sharpe ratio | -0.04 | +0.1% a year, against bills' +1.9% a year |
| Max drawdown | -54.0% | The cap: 50% |
| Deflated Sharpe ratio | 0.360 | The level: 0.95, over the family's 2 trials |
| Sharpe ratio to 2002 / after 2002 | +0.74 / +0.02 | Cash: +4.79 / +2.85 |

The checks that failed: the deflated Sharpe ratio, StepM, the excess after costs and tax, the maximum drawdown, the pool candidate, the log and Brier scores against the closing odds, and the closing line value. The after-the-source check warns. The rule beats random bets and the favourite by far, because it backs the side that the odds slightly underrate. It does not beat the bookmakers' margin.

A diagnostic outside the harness replayed the same 3,483 bets with the unit's own `step`, on the store the harness read. "Implied" is the mean odds across the individual bookmakers, scaled to sum to 1. "Top" is a bet on a team with a top tier open, and "drop" a bet on a team with only relegation open.

| Bets | Number | Won | Implied | Return per unit |
| --- | --- | --- | --- | --- |
| All | 3,483 | 44.4% | 42.7% | -0.5% (s.e. 2.3%) |
| Premier League (E0) | 1,116 | 39.7% | 37.6% | +2.9% (s.e. 5.2%) |
| Championship (E1) | 771 | 47.1% | 45.2% | +0.1% (s.e. 4.3%) |
| League One (E2) | 729 | 45.1% | 44.6% | -4.5% (s.e. 4.3%) |
| League Two (E3) | 867 | 47.4% | 45.6% | -2.1% (s.e. 3.8%) |
| Top | 1,995 | 53.5% | 50.9% | -0.5% (s.e. 2.2%) |
| Drop | 1,488 | 32.1% | 31.8% | -0.5% (s.e. 4.5%) |
| Also bet by the first unit | 3,194 | 43.6% | 42.2% | -0.5% (s.e. 2.5%) |
| New bets | 289 | 52.9% | 48.0% | -0.2% (s.e. 6.1%) |
| To 2002 | 284 | 48.9% | 44.4% | +5.0% (s.e. 7.6%) |
| After 2002 | 3,199 | 44.0% | 42.6% | -1.0% (s.e. 2.4%) |
| April | 2,421 | 44.5% | 42.9% | -0.8% (s.e. 2.7%) |
| May | 527 | 50.1% | 47.6% | +0.9% (s.e. 5.4%) |

- **Dropping the settled outcomes helped, but not enough.** The first unit bet 3,715 times. This unit keeps 3,194 of those bets and adds 289. The 521 bets that it drops, on teams whose outcome was already settled, won 34.4% against 34.6% implied, and lost 7.4% per unit (s.e. 6.8%) in the same replay. Without them, the return goes from -1.5% to -0.5%, and May goes from -6.9% to +0.9%. So the first unit's flaw was real.
- **The edge in win rate is still smaller than the margin.** The backed team wins 44.4% against 42.7% implied, a gap of 1.7 points, larger than the first unit's 1.1. The mean margin is 7.3%. The new bets, on a team with an open outcome against a settled opponent, win 52.9% against 48.0% implied, but at short prices, so they still lose 0.2% per unit.
- **The relegation side now pays as much as the top side.** Both lose 0.5% per unit. In the first unit, the relegation side lost more because it backed teams that were already down.
- **After the source's date** it does not hold. To 2002 the return is +5.0% per unit (s.e. 7.6%, 284 bets), and after 2002 it is -1.0%. The harness's Sharpe ratio after 2002 is +0.02, against cash's +2.85. This repeats the source's own warning that the bookmakers' inefficiencies diminished over time.
- **The closing line still moves a little away from the rule.** The mean closing line value is -0.6%, and 46.8% of the bets beat the closing odds.
- The thesis did not hold. The return is not above 0, and the deflated Sharpe ratio is 0.360 over the family's two trials. The result is as the thesis expected: better than the first unit, and still below the margin.

## What it did without

- **Point deductions and tie-breaks.** The table counts only results. A deduction, common in E1 to E3 when a club is in administration, makes an outcome look open or settled when it is not. A level total counts as a risk, so a team that is safe on goal difference still counts as having something at stake.
- **The play-off final.** A team sure of a play-off place but with no chance of automatic promotion has nothing to play for in the league. The rule counts it as settled, but it may still play for its form before the play-offs.
- **European places.** As in the first unit, a Premier League team chasing a European place counts as having nothing at stake.
- **Lineups.** The mechanism is that a settled team rests players. The rule can't see who plays, so it backs the motive and not the lineup.

## The literature issues opened

None. Issue #1601 (open) already covers Goddard and Asimakopoulos (2004), the only source cited.
