# Back the team with an open outcome at stake against an opponent whose outcomes are all settled

Draw `draw-1218064525`: a revise draw for a monthly strategy in the sports betting market, on `football-match-significance`. This thesis was written before any test. It is the second trial in the family of `football-match-significance`. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the span in which the rule acts: the last weeks of each season.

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
- Open: a tier is open for T when it is possible and not certain. T has something at stake when any of its division's tiers is open for it.
- Bet: when T has something at stake and its opponent has nothing at stake, one unit, 1% of the bankroll, on T to win, at the best price among the individual bookmakers in the file (not the `Avg` or `Max` summaries and not the Betfair exchange). The draw is not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `E0_top: 1`, `E1_top: 6`, `E2_top: 6`, `E3_top: 7`, `E1_up: 2`, `E2_up: 2`, `E3_up: 3`, `title: 1`, `E0_relegated: 3`, `E1_relegated: 3`, `E2_relegated: 4`, `E3_relegated: 2`, `E3_0001_relegated: 1`, `E3_0102_relegated: 1`, `unit_stake: 0.01`. The places are each league's rules, not fitted values. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked a little above the first unit's -1.5%, because the rule stops backing settled teams and starts backing their opponents. The first unit's edge was 1.1 points of win probability against a margin of about 6%, so a gain above 0 is not likely.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio, over the family's two trials, is below the harness's level. It is weakened if the return is above 0 to 2002 but not after it.
