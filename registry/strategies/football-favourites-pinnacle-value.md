# Back southern European favourites only when the best price beats Pinnacle's fair odds

Draw `draw-1203032301`: a revise draw for a daily strategy in the sports betting market, of `football-favourites-southern-europe`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-favourites-best-price`).

## In brief

- **Claim:** Pinnacle's margin-free odds are a good estimate of the true chance, so a better price elsewhere returns more than its cost.
- **Rule:** Bet one unit on a favourite in I1, SP1 or G1 when its best price among the other bookmakers is above Pinnacle's fair odds.
- **Result:** Sharpe +0.23 and +1.3% a year, against bills' +1.8% a year, from 2000 to 2026, with a drawdown of 41%; rejected.

## What failed before

`football-favourites-southern-europe` backed a team in Serie A (I1), La Liga (SP1) or the Greek Super League (G1) when its best price among the individual bookmakers fell in Angelini and De Angelis's (2019) range for its league. It lost 1.2% per unit staked over 17,618 bets, with a deflated Sharpe ratio of 0.08, and no league was significantly above 0. Its mean closing line value was -1.2%: only 43.2% of bets beat the closing odds. So the rule took prices that the market then judged too short. The odds range picks a kind of team. It does not check that the price on the day is a good one.

This revision keeps the leagues and the ranges unchanged, so that nothing is fitted to the parent's result. It adds one check on the price: the best price must be above Pinnacle's fair odds for that team.

## The claim

In I1, SP1 and G1, a team whose best pre-match price falls in its league's range, and whose best price among the other bookmakers is above Pinnacle's margin-free odds, returns more than its cost. Over the three leagues, the return per unit staked is above 0, and the mean closing line value is above 0. The return stays above 0 after 2017, the end of the source's sample.

## The mechanism

Pinnacle takes large stakes from informed bettors at a low margin, and it moves its price when they bet. So its price, with the margin taken out, is a good estimate of the true probability. The other bookmakers in the file serve mostly recreational bettors. They move their prices more slowly, and some shade their prices on popular teams. When one of them offers more than Pinnacle's fair odds, the bet has positive expected value if Pinnacle's estimate is right. The bookmaker that posted the stale or shaded price loses to it. The favourite–longshot bias that Angelini and De Angelis found would add to that edge in these leagues, because it makes favourites' fair odds longer than their quoted odds.

The parent's negative closing line value says that the favourites the rule chose drifted out before kickoff. A bet that beats Pinnacle's fair price should beat the closing price more often, because Pinnacle's pre-closing price is closer to the close than the soft books' prices are.

## The sources

- **Angelini and De Angelis (2019),** "Efficiency of online football betting markets", *International Journal of Forecasting* 35(2), pp. 712–721. The leagues and the odds range for each league come from this paper (`docs/literature/football-betting-efficiency.md`). Its sample runs from August 2006 to February 2017, and it was published in 2019. The backtest is split at 2017, so the span after it is out of sample.
- **Joseph Buchdahl's articles on football-data.co.uk,** such as "Wisdom of Crowds", which use Pinnacle's margin-free odds as the fair price and test bets at other bookmakers' prices above it. Issue #682 reviews them. They state no single sample end or publication date that this thesis can use, so the split comes from the main source.
- **football-data.co.uk** (`docs/literature/football-data.md`): Pinnacle's odds are in the files from 2012/13, and are "systematically out of date" from 23 July 2025.

## The exact rule

- Tickers: I1, SP1 and G1 from football-data.co.uk, on pre-closing odds, taken on Friday afternoon for a weekend match and Tuesday afternoon for a midweek one.
- Range check, as in the parent: the best home or away price among the individual bookmakers (`football_favourites_best_price.BOOKS`) falls in its league's range.
  - I1: 1.67 or less.
  - SP1: 1.09 to 3.12.
  - G1: 2.08 or less.
- Fair odds: Pinnacle's (`PS`) pre-closing home, draw and away odds, as probabilities scaled to sum to 1. The fair odds of an outcome are 1 over its scaled probability.
- Value check: the best price on that team among the bookmakers in `BOOKS` other than Pinnacle is above its fair odds (`min_edge: 0`, so any excess counts).
- Bet: one unit, 1% of the bankroll, at that best non-Pinnacle price, with that bookmaker. Draws are not bet.
- No bet when Pinnacle has no full set of prices, or when the match is played after 22 July 2025, from which Pinnacle's odds in the files are out of date.
- Forecast for the scoring checks: Pinnacle's scaled probabilities when it has prices, else the mean odds across `BOOKS`, as in the parent.
- Benchmark: cash. The backtest is split at the source's sample end, 2017.

## The result expected, and what refutes it

Expected: far fewer bets than the parent, from 2012/13 only, and a mean closing line value above the parent's -1.2%. The return per unit staked is expected near 0 or slightly above it. Pinnacle's pre-closing price is not its closing price, and the soft books may limit the bettors who win.

The claim is refuted if the return per unit staked is at or below 0, if it is at or below 0 after 2017, if the mean closing line value is at or below 0, or if the deflated Sharpe ratio is below the harness's level.

## The result

Rejected. Run on 2000-09-09 to 2026-05-24, 3,392 match dates. Bets begin on 2012-08-18, when Pinnacle's prices enter the files, and end on 2025-05-25, before Pinnacle's odds go out of date. The rule placed 1,152 bets, against 17,618 for the parent.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -0.8% | The parent: -1.2%. Random bets: -8.6%. The favourite at the average price: -2.9% |
| Mean closing line value | +2.4% | 65.2% of bets beat the closing line. The parent: -1.2% and 43.2% |
| Mean excess of the price over Pinnacle's fair odds | +1.8% | Median +1.1% |
| Bankroll Sharpe ratio | +0.23 | Cash: +3.11 |
| Max drawdown | -41.2% | The parent: -92.4% |
| Deflated Sharpe ratio | 0.46 | Level 0.95, over 3 trials |
| Sharpe ratio before and after 2017 | +0.11 and +0.49 | `after the source` check |

The return per unit staked by league, from the same rule on the same matches, with the t-statistic of the mean:

| League | Bets | To 2017 | After 2017 | All |
| --- | --- | --- | --- | --- |
| I1, 1.67 or less | 205 | +2.1% (t 0.39) | +13.0% (t 1.33) | +4.4% (t 0.92) |
| SP1, 1.09 to 3.12 | 815 | -2.7% (t -0.65) | -2.4% (t -0.32) | -2.6% (t -0.72) |
| G1, 2.08 or less | 132 | +0.2% (t 0.02) | +6.8% (t 0.58) | +2.0% (t 0.28) |
| All | 1,152 | -1.5% (t -0.46) | +1.1% (t 0.19) | -0.8% (t -0.30) |

- **The price check works on the price.** The closing line value turns from -1.2% in the parent to +2.4%, and 65.2% of bets beat the closing odds. So Pinnacle's pre-closing price does pick the soft prices that the market later shortens. That part of the thesis held.
- **It does not turn into a return.** The return per unit staked is -0.8%, with a standard error of about 2.8%. The expected edge from Pinnacle's fair odds, +1.8%, is inside one standard error of the result. So the test cannot tell this rule from a rule with no edge, and the claim that it earns more than its cost is not supported.
- **Spain still loses,** at -2.6% per unit staked, and takes 71% of the bets. Italy and Greece are above 0, but neither is significant.
- **After the source.** The return after 2017 is +1.1% over 286 bets (t 0.19), and the Sharpe ratio is +0.49 against +0.11 before. That is above 0, but far from significant, and few bets pass the check after 2018/19: 9 to 42 a season.
- **Some bookmakers' prices that passed the check lost heavily:** VC lost 33.3% over 61 bets (t -2.81). A price far above Pinnacle's may be a stale quote that the bookmaker would void or not take.
- The scoring checks fail because the forecast is Pinnacle's pre-closing price, which is less accurate than the closing price. That is expected and is not part of the claim.

Refuted on its own terms: the return per unit staked is below 0, and the deflated Sharpe ratio, 0.46, is below the level of 0.95. The closing line value is above 0, as the thesis expected, and the return after 2017 is above 0. With `football-favourites-best-price` and `football-favourites-southern-europe`, the family now has three trials, all rejected. The rerun of the family changed neither earlier verdict.

## What it did without

- **Fewer bookmakers.** The best price comes from football-data's 7 to 9 individual bookmakers in these leagues, not the paper's 41. More bookmakers would give more prices above Pinnacle's fair odds. The spec records this under `wanted`.
- **No Pinnacle after 22 July 2025.** football-data says Pinnacle's odds are out of date from then, so the 2025/26 season has no bets.
- **Pinnacle's pre-closing price as the fair price.** Pinnacle's closing price is sharper, but a bet placed on Friday or Tuesday cannot use it.
- **No stake limits or voided bets.** The test assumes that each soft bookmaker takes the bet at its quoted price. Soft bookmakers limit or close the accounts of bettors who beat the closing line.

## Literature issues

None opened. Angelini and De Angelis (2019) is covered by `docs/literature/football-betting-efficiency.md`, and Buchdahl's articles on Pinnacle as the fair price by the open issue #682.
