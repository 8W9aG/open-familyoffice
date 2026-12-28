# Back the draw of two draw-prone teams when a soft price beats Pinnacle's fair odds

Draw `draw-1228221011`: a revise draw for a daily strategy in the sports betting market, on `football-draw-prone-teams`. This unit is the fifth trial in that unit's family. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates.

## In brief

- **Claim:** A small draw excess pays when a soft bookmaker's draw price carries no margin against Pinnacle's fair odds.
- **Rule:** Bet one unit on the draw at the best soft price above Pinnacle's fair odds, when the two teams' last 20 matches held more draws than their odds expected.
- **Result:** Sharpe +0.25 and +4.5% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 56.0%; rejected.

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

## The result

Rejected. `uv run python scripts/backtest.py football-draw-prone-teams-pinnacle-value`, on 2000-08-12 to 2026-05-31, 5,029 match dates, with 2,062 bets. The first bet is on 10 August 2012, when Pinnacle's prices are in the files, and the last is on 1 June 2025. The returns, the Sharpe ratio and the drawdown are net of costs and before UK tax.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +4.4%, standard error 3.4% (t +1.31) | Random bets at the same prices: -11.6%; the favourite: -6.2%; the best earlier trial of the family: -3.7% |
| Mean closing line value | +0.9% | 60.1% of the bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | +0.25 | +4.5% a year, against bills' +1.9% a year |
| Max drawdown | -56.0% | Cap 50%. **Failed** |
| Deflated Sharpe ratio | 0.02 | Level 0.95, over 5 trials. **Failed** |
| StepM, at a family-wise error of 10% | does not reject 0 | **Failed** |
| Monthly Sharpe gap over bills, after UK tax | +0.0735, p 0.13 | Level 10%. **Failed** |
| Mean gross exposure | 0.41% | — |

It is the first trial of the family with a return per unit above 0. The forecast scores worse than the closing odds on log score (1.0079 against 1.0032) and Brier score (0.6040 against 0.6011), as every pre-closing forecast in the family does. The after-the-source check has 6 match dates and no bet, so it judges nothing.

The four earlier records were rerun with this one. The family now has five trials, and all four verdicts stay `rejected`.

## Did the thesis hold?

It was not refuted, and it was not supported. The return and the closing line value are both above 0. But the return is 1.3 standard errors above 0, under the two that the thesis asked for, and the filter barely beats the pairs that fail it.

A read-only replay outside the harness gave the same 2,062 bets and the same +4.4%. Its rows are not trials. The first two rows are the comparison that the thesis named before the test. The other rows were read after the result, so they describe the bets and support no new rule.

| Bets at a soft price above Pinnacle's fair odds | Bets | Draw rate | Pinnacle's fair probability | Return per unit | Standard error |
| --- | --- | --- | --- | --- | --- |
| **The pair has a draw excess (the rule)** | 2,062 | 32.1% | 31.2% | +4.4% | 3.4 points |
| **The pair has none** | 1,400 | 31.1% | 30.4% | +3.8% | 4.2 points |
| Either team has fewer than 20 matches | 212 | 25.0% | 30.8% | -19.0% | 9.7 points |
| The rule, 2012 to 2017 | 766 | 34.5% | 31.1% | +12.1% | 5.6 points |
| The rule, 2018 to 2025 | 1,296 | 30.7% | 31.2% | -0.1% | 4.2 points |
| No excess, 2012 to 2017 | 540 | 29.4% | 30.5% | -1.9% | 6.7 points |
| No excess, 2018 to 2025 | 860 | 32.1% | 30.3% | +7.3% | 5.4 points |

- **The price check did the work, not the filter.** The rule returned 0.7 points more than the same check on the pairs that fail the filter, against a standard error of 5.4 points for the gap. The order of the two groups changed between the halves of the sample. So this unit is mostly a smaller sample of `football-draws-pinnacle-value`.
- **The fix of the reference price worked.** The fourth trial's price check chose outlier prices that were too good for a reason, and its closing line value was -0.1%. With Pinnacle as the reference and never as the bet, it is +0.9%. The price was 2.0% above Pinnacle's fair odds when bet, so less than half of that was left at the close.
- **There was no return after 2017,** as in `football-draws-pinnacle-value`: -0.1% per unit over 1,296 bets.
- **Pinnacle may leave a little of the excess out.** Over all the matches with Pinnacle's prices and two full records, with no price check, the pairs with an excess drew 30.0% of 11,553 matches against a fair 29.0%, which is 2.3 standard errors. The pairs without one drew 28.2% of 9,728 against 27.9%. The gap between the two groups is 0.7 points, or 1.1 standard errors, so it is not a finding either.
- **By division,** F2, SP2, I2 and G1 returned from +1.3% to +11.5%, and P1 lost 13.9% on 153 bets. No division has a t above 1.2 in size. Bet365 took 1,108 of the bets and returned +0.5%.

The bets came out a little above the 1,000 to 2,000 expected, and the return is inside the expected range. At this standard error, the test could not tell an edge of 4% from 0.

## What the unit had to do without

- **Pinnacle before 2012 and after 22 July 2025.** The bankroll figures cover 26 years, and the bets cover 13 of them. The other years earn bills.
- **Prices with a time.** The files give one pre-closing price for each bookmaker. The test can't tell a slow price from an error in the file, or whether a bettor could still get it.
- **Stake limits.** The test assumes that each soft bookmaker takes each bet at its quoted price. Soft bookmakers limit the accounts of bettors who win.
- **One set of parameters,** taken from the earlier trials. No other value was run.

No dataset is recorded under `wanted`. `football-draws-other-divisions` (exchange draw prices) and `football-favourites-pinnacle-value-all-divisions` (prices with timestamps) already ask for what would help.

## Literature

The thesis cites only pages already in `docs/literature/`, a report in `docs/tickers/` and units in this registry, so no new literature issue is opened.
