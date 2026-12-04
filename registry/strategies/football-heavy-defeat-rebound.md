# Back the team after a heavy defeat in the second divisions

Draw `draw-1204043815`: an explore draw for a daily strategy in the sports betting market. Its suggestions put first the divisions that no strategy uses much yet: F2, D2, E3, SP2 and I2. This thesis was written before any test. The rule reads each team's last league match before each match date and bets on that date, which is the daily horizon. A betting strategy is replayed match by match, on match dates.

## In brief

- **Claim:** The odds overreact to a heavy defeat, so a team that lost its last league match by 3 goals or more is too long in its next match.
- **Rule:** Bet one unit at the best pre-match price on the only team of a match that lost its last league match by 3 or more goals.
- **Result:** Sharpe -0.66 and -13.7% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 98.0%; rejected.

## The claim

A team that lost its last league match by three goals or more is too long in its next match. Bettors, and the bookmakers who shade their prices to them, read a heavy defeat as news about the team's strength. But one score is mostly noise: the goal margin of one match tells little more than its result. So in a match where one team lost its previous league match of the season by `min_margin: 3` goals or more and its opponent did not, back that team to win, one unit, at the best pre-match price among the individual bookmakers. On the five second and fourth divisions of the draw (F2, D2, E3, SP2 and I2), the return per unit staked is above 0.

## The mechanism

Bettors overrate recent results, and a vivid result more than a dull one (the hot-hand fallacy and the availability heuristic). A 0–4 loss is the most vivid result a team can have, and the press repeats it all week. Wheatcroft (2020) finds that football odds overreact to a run of results that is worse than the odds expected. A heavy defeat is a short, sharp form of the same run. The lower divisions have less informed money and thinner markets than the top flights, so the bookmakers can shade their prices toward the public's view with less risk. The ones who lose to the rule are the bettors who back against a team because it was beaten heavily last time.

The counter-claim is strong. In this registry, `football-cod-overreaction` and its family, which back teams after five results below their odds, found no edge. `football-winter-break-form` and `football-season-start-reversion` backed the team in worse form and lost. A team that lost heavily is often the weaker team, so the rule often backs the longer price, and the favourite-longshot bias makes long prices lose more per unit. A heavy defeat can also be real news: an injury, a red card or a sacked manager.

## The sources

No paper or post found by this unit tests this rule. The rule is this unit's own, so its spec has no `source`.

- Wheatcroft, E. (2020). "Profiting from overreaction in soccer betting odds." *Journal of Quantitative Analysis in Sports* 16(3), 193–209. The mechanism of overreaction to results below the odds. Its literature issue is #1467.
- `football-cod-overreaction`: the family of rules that bet on regression after five results below the odds.
- `football-winter-break-form`: the same reversal across the winter break, in this registry.

## The exact rule

- Tickers: F2, D2, E3, SP2 and I2 from football-data.co.uk, on pre-closing odds.
- Previous match: a team's last league match in the same division and season before the match date. A team with no such match (the first match of its season) is not bet.
- Heavy defeat: the team lost its previous match by at least `min_margin: 3` goals.
- Bet: when exactly one of the two teams had a heavy defeat in its previous match, bet one unit on that team to win. When both or neither did, no bet. The draw and the other team are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `min_margin: 3`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: the return per unit staked is above 0, and above the return of a random bet on the same matches.

Refuted: the return per unit staked is 0 or less, or the verdict is rejected. A small positive return that the harness cannot tell from luck also does not support the claim. A mean closing line value below 0 would say that the odds move away from the beaten team before kick-off, so the market does not overreact by kick-off.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 5,473 match dates, with 5,583 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -6.6% | Random bets: -7.3%; the favourite at the average price: -5.9% |
| Mean closing line value | -3.4% | 32.5% of the 3,009 bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.66 | -13.7% a year, against bills' +1.9% a year |
| Max drawdown | -98.0% | — |
| Deflated Sharpe ratio | 0.001 | Level 0.95 |
| Mean gross exposure | 1.02% | — |

The claim is refuted. The bets lost 6.6% per unit staked, about the bookmakers' mean margin of 6.7%. That is a little better than random bets on the same matches (-7.3%) and worse than the favourite (-5.9%), so the team after a heavy defeat is priced about as fairly as any other bet, less the margin. StepM does not reject zero, and the deflated Sharpe ratio is 0.001.

The closing line value is -3.4%, and only 32.5% of the bets beat the closing price, fewer than in `football-winter-break-form` (38.2%). So the odds move away from the beaten team before kick-off, not toward it. The late money does not overrate the heavy defeat; if anything it reads the defeat as more news than the pre-match prices do, for example a red card, an injury or a manager under pressure. The mean-odds forecast also scores worse than the closing odds on log score and Brier score, as every pre-closing forecast does. This is the fourth reversal rule in this registry, after the `football-cod-overreaction` family, `football-season-start-reversion` and `football-winter-break-form`, to find that football odds do not overreact to bad results.

## What the unit had to do without

- No data on why a team lost heavily: red cards, injuries, a weakened side or a sacked manager. A defeat with a red card is likely noise, and one with a long injury is news. football-data's files give cards only for some top divisions, and none for these five.
- Only league matches. A heavy defeat in a cup match is not seen, and a team's previous league match can be weeks before, after a break.
- One set of parameters, chosen before the test. No other value was run.

## Datasets that would help

Recorded under `wanted` in the spec: each match's red cards and goal times for the five divisions, which would let the rule tell a defeat played with ten men from one played with eleven.

## Literature

The thesis cites Wheatcroft (2020), whose literature issue, #1467, is open. No new issue was opened.
