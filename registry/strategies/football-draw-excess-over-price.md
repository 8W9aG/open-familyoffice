# Back the draw when the two teams drew more often than their odds said

Draw: `draw-1223173539` (revise, sports betting, daily). It revises `football-draw-prone-teams`, as a new trial in its family. This thesis was written before any test.

## In brief

- **Claim:** Two teams that drew more often than the odds of their own recent matches said will draw more often than their next odds say.
- **Rule:** Bet one unit on the draw at the best pre-match price when the market's probability, corrected by a walk-forward regression on that excess, gives the bet value.
- **Result:** Sharpe -0.58 and -5.5% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 88.1%; rejected.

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

## The result

Rejected. Run on 2000-08-12 to 2026-05-31, 5,029 match dates, with 1,477 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -11.8% | Random bets at the same prices: -10.8% (p = 0.605); the favourite: -6.2%; the blend: -9.1%; the long window: -3.7%; the parent: -4.5% |
| Mean closing line value | -0.1% | 52.0% of the 1,261 bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.58 | -5.5% a year, against bills' +1.9% a year |
| Max drawdown | -88.1% | Cap 50% |
| Deflated Sharpe ratio | 0.00 | Level 0.95, over 4 trials |
| Mean gross exposure | 0.29% | — |

The claim is refuted. The rule lost 11.8% per unit staked, the worst return per unit in the family, and no better than random bets at the same prices. The bankroll fell less than the blend's only because the rule bet about a seventh as often.

A read-only diagnostic outside the harness replayed the same rule on the same matches, and gave the same 1,477 bets and the same return. Its rows are not trials. They were read after the result, so they explain it and support no new rule.

**The weight is small.** The slope was 0.18 at the first bets, on about 2,000 matches. It fell to 0.01 by 2012 and stood at 0.06 at the end, on about 40,000 matches, with a standard error of 0.03. So about 6% of a pair's draw excess carries over to the next match, and the blend's weight of one half was about eight times too large.

| Matches by the pair's excess, `D / E - 1` | Mean excess | Market's draw probability | Draw rate |
| --- | --- | --- | --- |
| Lowest fifth | -33% | 27.6% | 27.9% |
| Second fifth | -11% | 28.4% | 28.8% |
| Middle fifth | +3% | 28.7% | 29.2% |
| Fourth fifth | +17% | 28.9% | 29.5% |
| Highest fifth | +39% | 29.0% | 30.7% |

The draw rate does rise with the excess a little faster than the market's probability. In the highest fifth the gap is 1.7 points, about 6% of the probability. The mean margin on the bets' prices was 8.2%. This is the family's result in one table: the draw record holds a little information that the price leaves out, and it is less than the margin.

**The price gate chose the wrong prices.** With a small weight, a bet needs a best price that is already near or above the market's fair price.

| The rule's bets | Bets | Draw rate | Market's draw probability | Return per unit | Standard error |
| --- | --- | --- | --- | --- | --- |
| The best price already had value with no correction | 618 | 21.4% | 25.5% | -20.9% | 6.3 points |
| The correction was needed | 859 | 29.0% | 29.2% | -5.4% | 5.1 points |
| Draw price below 3.2 | 333 | 37.5% | 33.3% | +10.3% | 7.9 points |
| 3.2 to 3.6 | 581 | 29.6% | 29.8% | -1.3% | 6.3 points |
| 3.6 to 4.5 | 328 | 19.5% | 25.6% | -22.7% | 8.7 points |
| 4.5 and above | 235 | 8.5% | 17.4% | -54.1% | 10.0 points |

Where one bookmaker's draw price was above the consensus's fair price, the draw came less often than the consensus said. The likely reading is that the outlier price was the better informed one, and the mean of the other bookmakers was behind it. Pinnacle gave 650 of the 1,477 prices. The loss is in the long prices. The +10.3% below 3.2 is 1.3 standard errors from zero, it is one of several splits read after the test, and it is not a finding.

The expected result held only in part: the weight was above 0 and well below one half, and the bets were far fewer than the blend's. The return and the verdict did not hold. The market forecast from pre-closing odds scores worse than the closing odds on log score and Brier score, as every pre-closing forecast in the family does.

The family now has four trials. The three earlier records were rerun with this one, and their verdicts stay `rejected`. Four ways of reading a team's past draws have now lost, and the regression says why: the effect is smaller than the margin. A fifth reading of the same record is unlikely to help. A cost below the bookmakers' margin would help more, such as the exchange prices that `football-draws-other-divisions` lists under `wanted`.

## What the unit had to do without

- No totals odds (over and under 2.5 goals), as in the parent, whose spec records them under `wanted`.
- No quote times. The files give one pre-closing price for each bookmaker without the minute, so an outlier price can be newer or older than the others.
- Only league matches in the same division, as in the family's other trials.
- One set of parameters, chosen before the test. No other value was run.

## Literature

The thesis cites only pages already in `docs/literature/` and units in this registry, so no new literature issue is opened.
