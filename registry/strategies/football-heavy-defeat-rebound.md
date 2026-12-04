# Back the team after a heavy defeat in the second divisions

Draw `draw-1204043815`: an explore draw for a daily strategy in the sports betting market. Its suggestions put first the divisions that no strategy uses much yet: F2, D2, E3, SP2 and I2. This thesis was written before any test. The rule reads each team's last league match before each match date and bets on that date, which is the daily horizon. A betting strategy is replayed match by match, on match dates.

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
