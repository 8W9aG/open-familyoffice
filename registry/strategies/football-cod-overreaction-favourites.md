# Back a favourite in a bad month

Draw `draw-1203122800`: a revise draw for a monthly strategy in the sports betting market, of `football-cod-overreaction`. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the look-back: a team's last five league matches, about one month of fixtures.

## In brief

- **Claim:** A team in a bad run that is still the favourite is priced too long, once the longshot bias is taken out of the family's bets.
- **Rule:** Bet one unit at the best price on a team whose last five matches scored in the lowest eighth of what its odds implied, when that price is 2.0 or less.
- **Result:** Sharpe +0.14 and +2.8% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 46%; rejected.

## The claim

The family's four trials back a team when its five-match COD statistic is low, at any price. All four lost. The first write-up found why most of the gain over random bets went: the teams in a bad month are mostly longshots, with median odds of 2.95 taken, and the favourite-longshot bias puts more of the bookmakers' margin on longshots. So two effects are mixed in each bet: the overreaction to a bad run, which the paper says pays, and the longshot bias, which costs. This revision removes the second. It bets on a team in a bad month only when the team is still the favourite at the best price.

The claim: on the twelve registered divisions, a team whose last five matches ran in the lowest eighth of what its odds implied, and whose best pre-match price is 2.0 or less, is priced too long, and backing it at the best price returns more than 0 per unit staked.

## The mechanism

Bettors read a run of results as a change in a team's strength, when much of it is chance. A team in a bad run is left, and its price lengthens. When the team is still the favourite, the bad run does not hide a lower true strength as easily: the odds still say it is the stronger side, and the run is more likely to be chance. The bettors who leave it, or who back its opponent on the run, lose to the rule. On a favourite, the bookmakers' margin is smaller, so less of the gap between the price and the true chance goes to the margin.

## The sources

- Wheatcroft (2020), "Profiting from overreaction in soccer betting odds", Journal of Quantitative Analysis in Sports 16(3), 193 to 209. Published online on 2020-05-04. Its data are the football-data.co.uk files for 20 European divisions from 2005/06 to the end of the 2017/18 season. Its sample end is the end of the 2017/18 season, so the split is at 2018, as in the family. It defines the Combined Odds Distribution (COD) statistic and finds that teams with a low COD gave a profit at home and away. For fixed windows from 4 to 20 matches and cutoffs from 0.125 to 0.5, it found no robust difference from the whole-season window.
- `docs/literature/favourite-longshot-bias.md` (Snowberg and Wolfers, 2010): odds overprice longshots and underprice favourites.
- `football-cod-overreaction` (England, -1.4% per unit staked, median odds 2.95), `football-cod-overreaction-europe` (six divisions, -3.5%), `football-cod-overreaction-contrast` and `football-cod-overreaction-deciles`: the family's trials, at any price.
- `football-favourites-best-price`: strong favourites (odds 1.67 or less) at the best price in England lost 1.8% per unit staked. So the bias alone does not pay, and this claim needs the COD statistic to add to it.

## The exact rule

- Tickers: all twelve registered football-data.co.uk divisions, E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1, on pre-closing odds. The paper pools its divisions. The price cap removes most of the family's bets, so the pool keeps the sample large.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the family.
- The COD statistic of a team before a match: as in the family, over its last `r = 5` league matches of the same season and division, each with best prices on all three outcomes.
- Bet: one unit, 1% of the bankroll, on the home or the away team when its COD is below `α = 0.125` and its best price is at most `max_odds = 2.0`. Draws are not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 5`, `alpha: 0.125`, `max_odds: 2.0`, `unit_stake: 0.01`. The cutoff 0.125 is the first trial's. The cap 2.0 is chosen before the test: at 2.0 the price implies a chance of 50% or more before the margin, so the team is the favourite. No other value is run.

## The result expected, and what refutes it

Expected, from the paper and the bias: a return per unit staked above 0, above the family's -1.4%, and above the strong favourites' -1.8%, both before and after 2018.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 before 2018 but not after it, or if it is not above the strong favourites' -1.8%.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 6,312 match dates, with 4,006 bets on twelve divisions.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +0.96% | Random bets: -7.3%; the favourite at the average price: -4.9% |
| Every favourite at 2.0 or less, at the best price, with no COD filter | -1.54% | 54,690 bets |
| Mean closing line value | -1.03% | 44.7% of bets beat the closing line |
| Bankroll Sharpe ratio | +0.14 | Bills: +1.9% a year |
| Max drawdown | -46.2% | — |
| Deflated Sharpe ratio | 0.20 over 5 trials | Level 0.95 |
| Return per unit staked to 2018 / after 2018 | +0.08% / +3.10% | 2,839 / 1,167 bets |
| Sharpe ratio to 2018 / after 2018 | +0.15 / +0.72 | — |

- **It is the first trial of the family to return more than 0 per unit staked.** The cap moved the mean odds taken from 3.60 in the first trial to 1.72. The bets return +0.96% per unit staked, where the first trial lost 1.4% and the strong favourites at the best price lost 1.8%. The bookmakers' mean margin on these matches is 6.2%.
- **The COD statistic adds to the price cap, but not by a clear margin.** Every team at 2.0 or less, at the best price, with no COD filter, loses 1.54% over 54,690 bets (a standard error of 0.36 points). The bad-month teams return 2.5 points more. The standard error of their return is 1.34 points, so the gain is about 1.8 standard errors, and this is the fifth trial of the family.
- **The return is +0.96%, under one standard error above 0.** The deflated Sharpe ratio is 0.20, and StepM does not reject a zero alpha. The bankroll's mean exposure is 0.63%, under the harness's least of 1%, because the rule bets on few dates.
- **Before and after the source.** To the end of 2018, the paper's sample, the 2,839 bets return +0.08% (a standard error of 1.60 points): no edge. After it, the 1,167 bets return +3.10% (a standard error of 2.44 points). The `after the source` check gives a Sharpe ratio of +0.72 after 2018. The gain after publication is within 1.3 standard errors of 0, so it does not show that the edge started then.
- **By side and by country.** Home bets: 3,478 at +0.55%. Away bets: 528 at +3.68% (a standard error of 3.64 points). England: 1,601 bets at -0.54%. The other eight divisions: 2,405 bets at +1.96%. England stays close to efficient, as in `football-favourites-best-price`.
- **The price still drifts against the bet.** The mean closing line value is -1.03%, and 44.7% of the bets beat the closing line: the bad-month favourite lengthens further before kickoff, as in the first trial, but by less.
- The thesis did not hold as stated. The return is above 0 and above the strong favourites' -1.8%, but it is not above 0 before 2018, and the deflated Sharpe ratio is 0.20, below 0.95. Removing the longshot bias recovered the loss of the family's earlier trials, but no edge that can be told from 0.

## What it did without

- **The window.** As in the family, the COD statistic reads the last five matches, for the monthly horizon, not the paper's whole season so far.
- **The divisions.** The paper pools 20 European divisions. Twelve are registered here. The other divisions in football-data's files are recorded under `wanted`.
- **The prices.** The bet is at the Friday pre-closing price, as in the family. The harness gives a strategy no closing odds, so a bet at the closing price is not tested.
- **The cap.** The cap of 2.0 is the one value run. A different cap would be a new trial in this family.

## Literature

- Wheatcroft (2020) is not yet reviewed in `docs/literature/`. Its literature issue, #1467, is open.
- Snowberg and Wolfers (2010) is reviewed in `docs/literature/favourite-longshot-bias.md`.
