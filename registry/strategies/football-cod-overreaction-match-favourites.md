# Back the match favourite in a bad month

Draw `draw-1217194023`: a revise draw for a monthly strategy in the sports betting market, of `football-cod-overreaction-favourites`. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the look-back: a team's last five league matches, about one month of fixtures.

## In brief

- **Claim:** A team in a bad run that is still the favourite of its match is priced too long, in close matches as in uneven ones.
- **Rule:** Bet one unit at the best price on a team whose last five matches scored in the lowest eighth of what its odds implied, when its price is shorter than its opponent's.
- **Result:** Sharpe +0.20 and +3.8% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 51%; rejected.

## The claim

`football-cod-overreaction-favourites` backs a team in a bad month when its best price is 2.0 or less. Its thesis said that such a team "is still the favourite", but the cap of 2.0 tests a different thing. A price of 2.0 or less is a chance of about 50% or more. In a close match, the favourite has a chance of 40% to 50%, and its price is above 2.0, because the draw takes about a quarter of the chance. So the cap kept mostly home teams in uneven matches, 3,478 of the 4,006 bets, and left out most favourites away from home and most favourites in close matches. Its bets returned +0.96% per unit staked, under one standard error above 0.

This revision tests the thesis as it was stated. It backs a team in a bad month when the team is the favourite of the match: when its best price is shorter than its opponent's best price. No fixed cap is used.

The claim: on the twelve registered divisions, a team whose last five matches ran in the lowest eighth of what its odds implied, and whose best pre-match price is shorter than its opponent's, is priced too long. Backing it at the best price returns more than 0 per unit staked.

## The mechanism

It is the mechanism of `football-cod-overreaction-favourites`. Bettors read a run of results as a change in a team's strength, when much of it is chance. A team in a bad run is left, and its price lengthens. When the odds still make the team the stronger side, the bad run is more likely to be chance. The favourite-longshot bias puts less of the bookmakers' margin on the shorter side of a match. So the rule keeps the overreaction and leaves the longshots, which cost the family's first trials. The bettors who leave the team, or who back its opponent on the run, lose to the rule.

The change is in which teams count as favourites. In a close match, the shorter side is the favourite as surely as in an uneven one, so the mechanism applies to it too. The rule adds those bets, and the larger sample makes an edge of the size seen easier to tell from 0.

## The sources

- Wheatcroft (2020), "Profiting from overreaction in soccer betting odds", Journal of Quantitative Analysis in Sports 16(3), 193 to 209. Published online on 2020-05-04. Its data are the football-data.co.uk files for 20 European divisions from 2005/06 to the end of the 2017/18 season. So its sample end is the end of the 2017/18 season, and the split is at 2018, as in the family. It defines the Combined Odds Distribution (COD) statistic. It finds that teams with a low COD gave a profit at home and away.
- `docs/literature/favourite-longshot-bias.md` (Snowberg and Wolfers, 2010): odds overprice longshots and underprice favourites.
- The family's seven trials. `football-cod-overreaction-favourites` returned +0.96% per unit staked on 4,006 bets, the family's only return above 0. Its away bets returned +3.68% on 528 bets, with a standard error of 3.64 points. That split was seen after its test, so it is not evidence here: this trial counts as one more trial of the family.
- The dependency graph: the football divisions have no daily bars, so the graph has no edges to or from them. The thesis uses no edge.

## The exact rule

- Tickers: all twelve registered football-data.co.uk divisions, E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1, on pre-closing odds, as in `football-cod-overreaction-favourites`.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the family.
- The COD statistic of a team before a match: as in the family, over its last `r = 5` league matches of the same season and division, each with best prices on all three outcomes.
- Bet: one unit, 1% of the bankroll, on the home or the away team when its COD is below `α = 0.125` and its best price is strictly shorter than the opponent's best price. When the two best prices are equal, no team is the favourite, and no bet is made. Draws are not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 5`, `alpha: 0.125`, `unit_stake: 0.01`. These are the earlier trial's values. No other value is run.

## The result expected, and what refutes it

Expected: more bets than the 4,006 of `football-cod-overreaction-favourites`, with more of them away. A return per unit staked above 0 and above that trial's +0.96%, both before and after 2018.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 but not above +0.96%, or above 0 after 2018 but not before it.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 6,312 match dates, with 11,036 bets on twelve divisions. The splits below the table come from a replay of the same rule outside the harness, which gives the same 11,036 bets and the same return per unit staked.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +1.02% (a standard error of 1.02 points) | Random bets at the same prices: -8.0%; the favourite at the average price: -5.7% |
| The same, in `football-cod-overreaction-favourites` | +0.96% (a standard error of 1.34 points) | 4,006 bets |
| Mean closing line value | -1.36% | 42.0% of bets beat the closing line |
| Bankroll Sharpe ratio | +0.20 | Bills: +1.9% a year |
| Max drawdown | -50.6% | The harness's cap: 50% |
| Deflated Sharpe ratio | 0.044 over 8 trials | Level 0.95 |
| Return per unit staked to 2018 / after 2018 | +0.74% / +1.70% | 7,807 / 3,229 bets |
| Sharpe ratio to 2018 / after 2018 | +0.21 / +0.44 | — |

- **The rule found the bets that the thesis expected.** It kept all 4,006 bets of the cap of 2.0, and added 7,030 bets on favourites whose best price was above 2.0, at mean odds of 2.38. The mean odds taken rose from 1.72 to 2.14.
- **The added bets returned the same as the old ones.** The 7,030 added bets returned +1.06% per unit staked (a standard error of 1.41 points), against +0.96% for the 4,006 bets at 2.0 or less. So the return per unit staked did not rise. The larger sample cut its standard error from 1.34 points to 1.02 points, but the return is still one standard error above 0.
- **The thesis did not hold.** The return is above 0, and only just above +0.96%, so the claim is weakened on the second test. The deflated Sharpe ratio is 0.044 over the family's eight trials, below 0.95, and StepM does not reject a zero alpha. The drawdown of 50.6% is over the harness's cap. The bets lost against the closing line, at -1.36%: the price of a favourite in a bad month still lengthens before kickoff.
- **Before and after the source.** To the end of 2018, the paper's sample, the 7,807 bets return +0.74% (a standard error of 1.21 points). After it, the 3,229 bets return +1.70% (a standard error of 1.89 points). The `after the source` check gives a Sharpe ratio of +0.44 after 2018. Neither span shows an edge that can be told from 0, and the two spans agree with each other.
- **By side.** Home bets: 8,983 at -0.67% (a standard error of 1.12 points). Away bets: 2,053 at +8.42% (a standard error of 2.50 points). The away favourites that the cap left out, 1,525 bets, returned +10.06% (a standard error of 3.12 points). This split was not in the thesis. It was seen in the cap trial, at +3.68% on 528 bets, before this test, and this test widened that sample by four. It is the largest effect seen in the family, but it is a split found after a test. A rule that bets only on the away favourite must count as a new trial of this family, and must hold after the split's date.
- **By country.** England: 4,665 bets at +0.35%. The other eight divisions: 6,371 bets at +1.51%. Both are within about one standard error of 0.

## What it did without

- **The window.** As in the family, the COD statistic reads the last five matches, for the monthly horizon, not the paper's whole season so far.
- **The divisions.** The paper pools 20 European divisions. Twelve are registered here. The other divisions in football-data's files are recorded under `wanted`.
- **The prices.** The bet is at the Friday pre-closing price, as in the family. The harness gives a strategy no closing odds, so a bet at the closing price is not tested. The closing line value of -1.36% says that a bet at the close would have had a better price.

## Literature

- Wheatcroft (2020) is not yet reviewed in `docs/literature/`. Its literature issue, #1467, is open.
- Snowberg and Wolfers (2010) is reviewed in `docs/literature/favourite-longshot-bias.md`.
- This trial cites no new source, so no literature issue is opened.
