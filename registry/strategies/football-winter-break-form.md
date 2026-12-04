# Back the team in worse form before the winter break, in the first quarter after it

Draw `draw-1204040212`: an explore draw for a quarterly strategy in the sports betting market. Its suggestions put first the divisions that no strategy uses much yet: F2, D2, I2, E3 and SP2. This thesis was written before any test. The rule reads each team's form over the last quarter of matches before a division's winter break, and it bets only in the first quarter of matches after the break, which is the quarterly horizon. A betting strategy is replayed match by match, on match dates.

## The claim

Many divisions stop for two weeks or more in December, January or February. During the break, the January transfer window opens, injured players come back, and teams train again as in pre-season. So a team's form in the matches just before the break tells less about the matches just after it than at other times of the season. If the odds after the break still lean on the form before it, the team in worse form is too long. In a match among each team's first 9 matches after the break, when one team's points per match over its last 9 matches before the break are at least 0.5 below its opponent's, back that team, one unit, at the best pre-match price among the individual bookmakers. On the twelve registered divisions (E0 to E3, D1, D2, I1, I2, SP1, SP2, F2 and G1), the return per unit staked is above 0.

## The mechanism

Bettors overrate recent results: they think that a team's strength changes more from month to month than it does (the hot-hand fallacy). Wheatcroft (2020) finds that football odds overreact to a run of good or bad results. A winter break makes this worse, because the last results that bettors saw are the ones before the break, and they had weeks to think about them. A break also resets some of the causes of a bad run, such as injuries, fatigue and a short squad. If the odds lean too much on the form before the break, the team in good form is too short and the team in bad form too long. After a quarter of matches, new results replace the old form, so the rule stops there. The ones who lose to the rule are the bettors who back the team in form when play starts again.

The counter-claim is strong. In this registry, `football-cod-overreaction` and its family, which back teams after a month of results below their odds, found no edge. `football-season-start-reversion`, which backs last season's weaker team after the summer break, lost 12.3% per unit staked, and its closing line value was -2.3%: the odds moved away from the weaker team before kick-off, not toward it. The rule often backs the longer price, and the favourite-longshot bias makes long prices lose more per unit.

## The sources

No paper or post found by this unit tests this rule. The rule is this unit's own, so its spec has no `source`.

- Wheatcroft, E. (2020). "Profiting from overreaction in soccer betting odds." *Journal of Quantitative Analysis in Sports* 16(3), 193–209. The mechanism of overreaction to runs of results. Its literature issue is #1467.
- `football-season-start-reversion`: the same reversal across the summer break, in this registry.
- `football-cod-overreaction`: the family of rules that bet on regression after a month of results.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds. All twelve are read; a division with no winter break in a season is not bet in that season.
- Winter break: in a division and season, the first gap of at least `min_break_days: 14` days between two consecutive match dates of the division, where the later date is in December, January or February. The break's end is that later date. The gap is known on the day play starts again, from the matches before it, so the rule uses no future data.
- Form before the break: a team's points per match (3 for a win, 1 for a draw) over its last `form_matches: 9` matches in the division and season before the break's end. A team with fewer than 9 such matches has no form, and its matches are not bet.
- First quarter after the break: a match is in it when both teams have played fewer than `after_matches: 9` matches in the division since the break's end.
- Bet: in such a match where both teams have a form, when one team's form is at least `min_gap: 0.5` points per match below its opponent's, bet one unit on that team to win. The draw and the other team are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `min_break_days: 14`, `form_matches: 9`, `after_matches: 9`, `min_gap: 0.5`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: the return per unit staked is above 0 across the divisions with a winter break, and above the return of a random bet on the same matches.

Refuted: the return per unit staked is 0 or less, or the verdict is rejected. A small positive return that the harness cannot tell from luck also does not support the claim. A mean closing line value below 0 would say that the odds move away from the team in worse form before kick-off, as they did after the summer break.
