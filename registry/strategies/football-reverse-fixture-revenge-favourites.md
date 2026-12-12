# Back the favourite that lost the reverse fixture heavily

Draw `draw-1211224914`: a revise draw for a weekly strategy in the sports betting market, on `football-reverse-fixture-revenge`. This thesis was written before any test. It is a new trial in that unit's family, `football-reverse-fixture-revenge`, and the earlier unit's result stays published.

## In brief

- **Claim:** Bettors anchor on a heavy loss in the season's first meeting, so a team that lost it heavily but is the favourite in the return match is too long.
- **Rule:** Bet one unit at the best pre-match price on the team that lost the reverse fixture by 2 goals or more, when that price is 2.0 or less.
- **Result:** Sharpe -0.15 and +0.7% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 24.5%; rejected.

## What failed in the earlier unit

`football-reverse-fixture-revenge` backed every team that lost the reverse fixture of the same division and season by 2 goals or more. It lost 3.9% per unit staked over 9,340 bets, from 2000 to 2026, and was rejected. That loss is less than random bets on the same matches (-7.0%) and less than the bookmakers' mean margin (6.3%). So the earlier loser was priced a little long, but not by enough to beat the margin. Its write-up said why the margin was hard to beat: the team that lost a meeting by two goals is more often the weaker team, so the rule often backed the longer price, and the favourite-longshot bias puts more of the margin on long prices.

## The claim

The anchor on the reverse fixture, if it moves prices at all, is worth most where the favourite-longshot bias costs least: on a team that is still the favourite in the return match. So keep only the earlier unit's bets whose best pre-match price is `max_odds: 2.0` or less, that is, a team that the bookmakers make at least an even-money chance before their margin. On the five divisions of the earlier unit (F2, D2, E0, E2 and E3), the return per unit staked of these bets is above 0.

## The mechanism

A team that lost the first meeting heavily but is the favourite in the return match is the stronger team that had one bad day. A heavy loss is the most salient fact in a match preview, and bettors who read it as news about how the two teams match up will lean against the stronger team. That leaning makes the favourite's price a little longer than its chance. On a favourite, the bookmakers' margin is small: the favourite-longshot bias loads the margin on long prices. So the same lean that the earlier unit could not turn into a profit on longshots may be enough to beat a favourite's smaller margin. The ones who lose to the rule are the bettors who back the earlier winner, the longer price, because it "beat them easily last time".

The counter-claim is strong. The earlier unit's mean closing line value was -2.4%: the odds moved away from the earlier loser before kick-off, so the late money did not correct an anchor. `football-heavy-defeat-rebound` found no overreaction to last week's heavy defeat either. And the bookmakers' prices come from rating models that weigh the whole season, not one result.

## The sources

No paper or post found by this unit tests this rule. The rule is this unit's own, so its spec has no `source`.

- Lezana, B. (2026). "Fear of the Draw, Consumption and Mistaken Heuristics: Profit Opportunities in the Football Betting Market." *Journal of Sports Economics* 27(5), 548–596. The claim that bettors' heuristics leave mispricing in football odds. It does not test this rule. Its literature issue is #1590.
- `football-reverse-fixture-revenge`: the parent unit, in this registry.
- `football-cod-overreaction-favourites`: the same repair, a cap of 2.0 on the best price, on another family whose bets were mostly longshots.

## What the dependency graph says

The dependency graph links price series. It has no edges for football match odds, and none of the five divisions has a ticker report in `docs/tickers/`. The rule uses no graph edge.

## The exact rule

- Tickers: F2, D2, E0, E2 and E3 from football-data.co.uk, on pre-closing odds.
- Reverse fixture: the last earlier league match of the same two teams, at either ground, in the same division and season before the match date. A match with no such earlier meeting is not bet.
- Heavy loss: a team lost that meeting by at least `min_margin: 2` goals.
- Bet: when one team lost the reverse fixture by at least `min_margin` goals, and that team's best pre-match price is at most `max_odds: 2.0`, bet one unit on that team to win. Otherwise no bet. The draw and the other team are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1, as in the parent.
- Benchmark: cash.
- Parameters: `min_margin: 2`, `max_odds: 2.0`, `unit_stake: 0.01`. The cap of 2.0 is the one `football-cod-overreaction-favourites` used, chosen before this test and not tuned on these bets. No other value is run.

## The result expected, and what refutes it

Expected: the return per unit staked is above 0, and above the return of the favourites at the average price on the same divisions.

Refuted: the return per unit staked is 0 or less, or the verdict is rejected. A small positive return that the harness cannot tell from luck also does not support the claim. A mean closing line value below 0 would say again that the odds move away from the earlier loser before kick-off.

## The result

Rejected. Run on 2000-08-11 to 2026-05-24, 5,345 match dates, with 1,238 bets at prices from 1.11 to 2.00.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -1.9% | Price-matched random bets: -4.8% (p = 0.118); the favourite: -5.8% |
| Mean closing line value | -1.0% | 42.8% of the 502 bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.15 | +0.7% a year, against bills' +1.9% a year |
| Max drawdown | -24.5% | — |
| Deflated Sharpe ratio | 0.090 | Level 0.95, over 2 trials |
| Mean gross exposure | 0.23% | Under the least of 1% |

The claim is refuted. The cap on the price did what it was meant to do to the loss: the return per unit staked rose from the parent's -3.9% to -1.9%, and the bets beat price-matched random bets by 2.9 points. But the return is still below 0. It is less than the mean margin of 7.6% on these bets, and the harness cannot tell its gain over random bets from luck (p = 0.118). StepM does not reject zero, the excess over cash is below 0, and the deflated Sharpe ratio is 0.090.

The closing line value is again below 0, at -1.0%, though less than the parent's -2.4%. So the odds still move away from the earlier loser before kick-off, even when it is the favourite: the late money does not correct an anchor on the head-to-head result. The mean-odds forecast scores worse than the closing odds on log score (1.029 against 1.025) and Brier score (0.618 against 0.615), as in the parent.

The family now has two trials, so the parent's record was rerun to count both. Its verdict stays rejected.

## What the unit had to do without

- Few bets. Only 1,238 of the parent's 9,340 bets have a price of 2.0 or less, so the bankroll is in the market on 16% of match dates and its mean exposure is under the harness's least of 1%.
- No data on why the first meeting was lost heavily: red cards, injuries or a weakened side.
- Only league matches. A cup meeting of the same two teams is not seen.
- One cap on the price, taken from `football-cod-overreaction-favourites` before the test. No other value was run.

## Datasets that would help

None is recorded under `wanted`. More divisions from football-data.co.uk would add bets, but the closing line value is below 0, so a larger sample would most likely only narrow a loss.

## Literature

The thesis cites Lezana (2026), whose literature issue is #1590. No new issue was opened.
