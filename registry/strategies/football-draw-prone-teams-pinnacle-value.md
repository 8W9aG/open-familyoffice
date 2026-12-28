# Back the draw of two draw-prone teams when a soft price beats Pinnacle's fair odds

Draw `draw-1228221011`: a revise draw for a daily strategy in the sports betting market, on `football-draw-prone-teams`. This unit is the fifth trial in that unit's family. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates.

## The claim

Two teams that drew more often than the odds of their own recent matches said will draw a little more often than their next odds say. That excess is smaller than a bookmaker's margin, so it pays only at a price that carries no margin. When both hold, that is, the pair has a draw excess and a soft bookmaker's draw price is above Pinnacle's margin-free draw odds, a bet on the draw returns more than its cost.

## What failed, and what this revision changes

The family has four trials, and all were rejected:

| Trial | Rule | Bets | Return per unit staked |
| --- | --- | --- | --- |
| `football-draw-prone-teams` | Both teams drew 5 of their last 10 | 1,044 | -4.5% |
| `football-draw-prone-teams-long-window` | Both teams drew 9 of their last 20 | 693 | -3.7% |
| `football-draw-prone-teams-market-blend` | The mean of the draw rate and the market says that the best price has value | 10,931 | -9.1% |
| `football-draw-excess-over-price` | The market's probability, corrected by a regression on the draw excess, says that the best price has value | 1,477 | -11.8% |

The last write-up measured two things. First, about 6% of a pair's draw excess carries over to the next match, which is real but less than the margin. Second, its price check used the mean of all the bookmakers as the fair price, and that chose the wrong prices. The 618 bets whose best price was already above the consensus's fair price lost 20.9% per unit. The likely reason is that the outlier price was the better informed one, and Pinnacle gave 650 of the 1,477 prices.

This revision changes the reference and the bookmakers that it bets with. The fair price is Pinnacle's, not the consensus's. The bet is at the best price among the other bookmakers, and never at Pinnacle's. So an outlier can no longer be the sharp price that the consensus lags. The draw excess, `D / E` over 20 matches, stays as it was in the fourth trial, and is now a filter: the pair must have drawn more often than its odds said. The regression is dropped, because its weight is too small to move a price check by more than about one point.

The last write-up also says that a fifth reading of the same record is unlikely to help, and that a cost below the margin would help more. This revision keeps the reading and lowers the cost.

## The mechanism

Pinnacle takes large stakes from informed bettors at a low margin, so its price with the margin taken out is a good estimate of the true chance. A soft bookmaker moves its prices more slowly. When its draw price is above Pinnacle's fair odds, it charges no margin on that outcome. On top of that, bettors back teams and seldom the draw, so a pair's style of play can stay partly out of every bookmaker's draw price, Pinnacle's too. The slow soft bookmaker loses to the rule.

The counter-claim is strong:

- `football-draws-pinnacle-value` made the same price check on every draw in twelve divisions. It returned +2.10% per unit staked over 9,271 bets (t +1.22), and +0.07% from 2018. It was rejected.
- The price check may do all the work, and the filter none. Then this unit is a smaller sample of that one.
- If Pinnacle prices the draw excess and the consensus does not, the excess is already in the fair odds.
- A draw's return has a standard deviation near 1.6 per unit. With about 1,500 bets the standard error is about 4 points, so an edge of 3% can't be told from 0.

## The sources

This run is unattended and uses no web search, so it reads only the registry and `docs/`. The design rests on the results of earlier trials on the same matches, so it carries hindsight and counts as the family's fifth trial.

- D1's research report, `docs/tickers/D1.md`, section 8 ("Draws at Pinnacle's close"), with `data_through: 2026-05-16`. The check of a draw price against Pinnacle comes from it, through `football-draws-pinnacle-value`. The spec's `source` sets `sample_end: 2026-05-16`. The rule places no bet from 23 July 2025, so no bet falls after that date.
- `football-draws-pinnacle-value`, whose price check this unit takes unchanged. Its result was known when this thesis was written. It holds four of the five divisions here. P1 is not among them.
- `football-draw-excess-over-price`, whose record of draw excess this unit takes unchanged.
- `docs/literature/football-data.md`: Pinnacle's odds are "systematically out of date" from 23 July 2025.
- `docs/literature/shin-betting-odds.md`: the margin's removal in the record, and the weakness of every method on the draw.
- `docs/literature/dixon-coles-football.md`: low-scoring draws are more common than independent goals predict.

## What the dependency graph says

The divisions P1, F2, SP2, I2 and G1 have no ticker report in `docs/tickers/`, and the graph reads daily series, not match tables. The thesis uses no edge, and it agrees or disagrees with none.

## The exact rule

- Tickers: P1, F2, SP2, I2 and G1, the family's divisions, from football-data.co.uk, on pre-closing odds.
- Record: each team's last `window: 20` priced league matches in the same division before the match date. `D` is the draws in the two teams' records together. `E` is the sum of the market's draw probability over the same matches: the mean implied probabilities across the individual bookmakers, with the margin removed by Shin's method.
- Filter: both teams have 20 such matches, and `D` is above `E`.
- Fair odds: Pinnacle's pre-closing home, draw and away odds, as implied probabilities scaled to sum to 1.
- Price: the best draw price among the individual bookmakers other than Pinnacle. The `Avg` and `Max` summaries and the Betfair exchange are left out.
- Value check: that price times Pinnacle's fair draw probability is above 1 + `min_edge`, with `min_edge: 0`.
- Bet: one unit, 1% of the bankroll, on the draw at that price, when the filter and the value check both pass. Home and away wins are never bet.
- No bet when Pinnacle has no full set of prices, or when the match is played on or after 23 July 2025.
- Forecast for the scoring checks: Pinnacle's scaled probabilities when it has prices, else the mean odds.
- Benchmark: cash.
- Parameters: `window: 20`, `min_edge: 0.0`, `unit_stake: 0.01`. They come from the earlier trials. No other value is run.

## The result expected, and what refutes it

Expected: 1,000 to 2,000 bets, all from 2012 to 2025, a mean closing line value above 0, and a return per unit staked from 0% to +5%.

The claim is refuted if the return per unit staked is at or below 0, or if the mean closing line value is at or below 0. It is not supported if the return is above 0 by less than two standard errors, or if it does not beat the same price check on the pairs that fail the filter. That last comparison is a diagnostic outside the harness, stated here before the test.
