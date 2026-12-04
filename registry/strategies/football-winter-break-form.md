# Back the team in worse form before the winter break, in the first quarter after it

Draw `draw-1204040212`: an explore draw for a quarterly strategy in the sports betting market. Its suggestions put first the divisions that no strategy uses much yet: F2, D2, I2, E3 and SP2. This thesis was written before any test. The rule reads each team's form over the last quarter of matches before a division's winter break, and it bets only in the first quarter of matches after the break, which is the quarterly horizon. A betting strategy is replayed match by match, on match dates.

## In brief

- **Claim:** After a winter break, the odds lean too much on form before the break, so the team in worse form is too long.
- **Rule:** Bet one unit at the best pre-match price on the team with 0.5 or more fewer points per match over its last 9 matches before the break, in each team's first 9 matches after it.
- **Result:** Sharpe -0.29 and -11.9% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 97.6%; rejected.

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

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 6,312 match dates, with 6,654 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -3.6% | Random bets: -7.3%; the favourite at the average price: -4.9% |
| Mean closing line value | -2.8% | 38.2% of the 3,440 bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.29 | -11.9% a year, against bills' +1.9% a year |
| Max drawdown | -97.6% | — |
| Deflated Sharpe ratio | 0.08 | Level 0.95 |
| Mean gross exposure | 1.05% | — |

The claim is refuted. The bets lost 3.6% per unit staked. That is less than random bets on the same matches (-7.3%), less than the favourite (-4.9%) and less than the bookmakers' mean margin of 6.2%, so the team in worse form is priced a little better than an average bet. But the loss is still a loss, and the harness cannot tell the difference from the random bets apart from luck: StepM does not reject zero, and the deflated Sharpe ratio is 0.08. The bankroll falls 97.6% because the rule bets many matches in a short window each winter, and the losses compound.

The closing line value is -2.8%, and only 38.2% of the bets beat the closing price. So, as after the summer break in `football-season-start-reversion`, the odds move away from the team in worse form before kick-off, not toward it. The money that comes in after the break does not overrate the team in form. If anything, it says that the form before the break still tells something about the matches after it. The mean-odds forecast also scores worse than the closing odds on log score and Brier score, as every pre-closing forecast does.

## What the unit had to do without

- No dates of the January transfer window, injuries or managers. The rule assumes that the break resets a team's form, but it cannot see which teams changed most.
- The break is found from the match dates. A division with no break of 14 days or more in a season, such as most English seasons, is not bet in that season. A break of 14 days or more is found in most seasons of D1, D2, I1, I2 and F2, in about half of SP1, SP2 and G1, and in few English seasons.
- One set of parameters, chosen before the test. No other value was run.

## Datasets that would help

Recorded under `wanted` in the spec: each club's January transfers, which would let the rule back only teams that strengthened during the break.

## Literature

The thesis cites Wheatcroft (2020), whose literature issue, #1467, is open. No new issue was opened.
