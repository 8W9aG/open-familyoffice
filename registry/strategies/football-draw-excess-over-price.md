# Back the draw when the two teams drew more often than their odds said

Draw: `draw-1223173539` (revise, sports betting, daily). It revises `football-draw-prone-teams`, as a new trial in its family. This thesis was written before any test.

## The claim

Two teams that drew more often than the odds of their own recent matches said will draw more often than the odds of their next match say. The market leaves out a small part of this. A walk-forward regression can measure that part from past matches only. When the corrected draw probability times the best draw price is at least 1, a bet on the draw earns more than the margin costs.

## What failed, and what this revision changes

The family has three trials, and all were rejected:

- `football-draw-prone-teams` bet the draw when both teams drew at least 5 of their last 10 matches. It lost 4.5% per unit staked over 1,044 bets.
- `football-draw-prone-teams-long-window` used 9 of the last 20. It lost 3.7% per unit staked over 693 bets.
- `football-draw-prone-teams-market-blend` bet when the mean of the teams' draw rate and the market's draw probability said that the best price had value. It lost 9.1% per unit staked over 10,931 bets.

The last write-up names two faults, and this revision addresses both:

1. **The record was not compared like with like.** A team's raw draw rate is mostly a property of the matches that it played. A strong team in mismatched games is priced to draw less. The blend was far above the market's probability in mismatched matches, so the rule bet the long draws there. Here each past draw is compared to the market's draw probability of that same match. The record is the draws divided by the draws that the odds expected. It moves the next match's draw probability in proportion, so a long price gets no larger correction than a short one.
2. **The weight of the record was a guess.** The blend gave the record a weight of one half. The long window's bets had about half as many draws again as the league mean in their record, and they returned only about 6 points more than random bets. So the right weight is much less than one half. Here the weight is not chosen. A regression on the earlier matches estimates it again on each match date.

The window stays at the family's 20 matches.

## The mechanism

As in the parent: a bookmaker sets the home and away prices from team strength, and the draw takes the rest. Bettors seldom back the draw, so a bookmaker has little reason to move the draw price on news that is about the draw only. A cautious team that draws more than its strength implies is then priced a little long on the draw in each match. The bettors who lose to the rule are those who back either team in such a match.

The counter-claim is strong. Every draw rule in this registry was rejected. `football-odds-beaters` made the same comparison for points, and found that half a season of results above the odds is luck that the odds already price. If the same holds for draws, the estimated weight is near zero. The rule then bets seldom, and only where one bookmaker's draw price is an outlier. `football-low-scoring-close-draws-fair-price` had such a price gate, and it left 25 bets in 26 years.

## The sources

No paper or post read by this unit tests this rule. The rule is the family's own, so its spec has no `source`. This run is unattended and uses no web search, so it reads only the registry and `docs/literature/`. The design rests on the results of the three earlier trials, which used the same matches. So it carries hindsight, and it counts as the family's fourth trial.

- `docs/literature/dixon-coles-football.md`: Dixon and Coles (1997) model goals from attack and defence strengths with a correction for low-scoring draws. A team-level draw tendency beyond those strengths is what this rule bets on.
- `docs/literature/shin-betting-odds.md`: Shin's method takes the margin out of the odds and allows for the favourite-longshot bias. A plain scaling gives a long draw too high a probability, and a value rule would then select that error.
- `docs/literature/football-betting-efficiency.md` and `docs/literature/favourite-longshot-bias.md`: the calibration of the market's prices.
- `docs/literature/football-data.md`: Pinnacle's prices in these files are out of date from 23 July 2025.
- `docs/literature/islp.md`: the regression has one coefficient, no intercept, no λ and no choice of features. It is fitted only on matches before the date, so no fold is needed.

## What the dependency graph says

The divisions P1, F2, SP2, I2 and G1 have no ticker report in `docs/tickers/`, and the graph gives no edge from another series to their results. The thesis uses no edge.

## The exact rule

- Tickers: P1, F2, SP2, I2 and G1, the parent's divisions, from football-data.co.uk, on pre-closing odds.
- Bookmakers: the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange. Pinnacle is left out from 23 July 2025.
- Market: `q`, the draw probability from the mean implied probabilities across those bookmakers, with the margin removed by Shin's method. A match with no such probability is not used and not bet.
- Record: each team's last `window: 20` priced league matches in the same division before the match date. `D` is the draws in the two teams' records together. `E` is the sum of `q` over the same matches. A fixture where either team has fewer than 20 such matches is not bet.
- Excess: `x = q (D / E - 1)`, the change in this fixture's draw probability if the whole record carried over.
- Weight: `w`, the least-squares slope through the origin of `(drawn - q)` on `x`, over every earlier match of the five divisions with two full records. Each earlier match uses its own record as it stood before that match. No bet is placed before `min_fit: 1000` such matches.
- Estimate: `p = q + w x`.
- Bet: one unit on the draw at the best price when `w x` is above 0 and `p` times the best draw price is at least `1 + min_edge`, with `min_edge: 0`. Home and away wins are never bet. Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the market's Shin probabilities.
- Benchmark: cash.
- Parameters: `window: 20`, `min_fit: 1000`, `min_edge: 0.0`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a weight above 0 and well below one half, far fewer bets than the blend's 10,931, a return per unit staked above 0, and a verdict of at least `candidate`.

Refuted: a return per unit staked at or below 0, or a `rejected` verdict. A weight near 0 would say more: that the market already prices the whole of a team's draw record. A small number of bets with a return above 0 that fails the deflated Sharpe ratio does not support the claim.
