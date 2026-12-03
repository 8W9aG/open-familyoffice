# Back favourites at the best price in Italy, Spain and Greece

Draw `draw-1202232801`: a revise draw for a daily strategy in the sports betting market, of `football-favourites-best-price`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-favourites-best-price`).

## In brief

- **Claim:** Where many bookmakers compete, the best price on a favourite can beat its true chance in Italy, Spain and Greece.
- **Rule:** Bet one unit on a team in I1, SP1 or G1 when its best pre-match odds fall in the paper's range for its league.
- **Result:** Sharpe -0.28 and -8.3% a year, against bills' +1.8% a year, from 2000 to 2026, with a drawdown of 92%; rejected.

## What failed before

`football-favourites-best-price` backed strong favourites (best odds of 1.67 or less) at the best individual bookmaker's price in England's four divisions. It lost 1.8% per unit staked, with a deflated Sharpe ratio of 0.07. Angelini and De Angelis (2019) predicted that result: they found the English market efficient. They found a favourite–longshot bias large enough to profit from only in Italy, Spain and Greece. So the earlier unit tested the rule where its source said it would fail. This revision tests it where the source said it would work, with the source's own odds range for each league.

## The claim

In Serie A (I1), La Liga (SP1) and the Greek Super League (G1), a team whose best pre-match odds among individual bookmakers fall in the paper's range for its league returns more than its cost. Over the three leagues, the return per unit staked is above 0. It stays above 0 after 2017, the end of the paper's sample.

## The mechanism

Bettors overpay for longshots, so bookmakers take more margin on longshots and less on favourites. Where many bookmakers compete for a league's favourites, the best price on a favourite may beat its true chance. The paper finds the slope of this bias significant with best odds in Italy and Greece, and an efficiency curve whose pointwise band clears zero in Spain. The ones who lose are the longshot bettors, who pay for it.

## The sources

- Angelini and De Angelis (2019), "Efficiency of online football betting markets", International Journal of Forecasting 35(2), reviewed in `docs/literature/football-betting-efficiency.md`. Sample end: the 2016/17 season (2017). Published: 2019. Their best-odds strategies, in sample (Table 4):
  - Italy, odds of 1.67 or less: 896 bets, a hit rate of 70.76%, a mean return of 2.09%.
  - Spain, odds of 1.09 to 3.12: 3,618 bets, 55.20%, 2.12%.
  - Greece, odds of 2.08 or less: 1,451 bets, 65.75%, 2.71%.
- The review's warnings: no mean return is significant (t-statistics of 0.95 to 1.39). Each range was picked on the same seasons it was then bet on. Only Greece's slope survives a Bonferroni correction across the 11 leagues.
- `football-favourites-best-price`: the same rule lost 1.8% per unit staked in England, 2000 to 2026.

## The exact rule

- Tickers: I1, SP1 and G1 from football-data.co.uk, on pre-closing odds, taken on Friday afternoon for a weekend match and Tuesday afternoon for a midweek one.
- Best price: the highest home and away odds among the individual bookmakers in the file (`football_favourites_best_price.BOOKS`), not the `Avg` or `Max` summary columns and not the Betfair exchange.
- Bet: one unit, 1% of the bankroll, on the home or away team whose best odds fall in its league's range, at those odds. Draws are not bet, as in `football-favourites-best-price`.
  - I1: 1.67 or less.
  - SP1: 1.09 to 3.12.
  - G1: 2.08 or less.
- Forecast for the scoring checks: the mean odds across those bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- The backtest is split at the source's sample end, 2017. The span after it is out of sample.

## The result expected, and what refutes it

Expected: a return per unit staked near 0. The paper's returns were not significant, its ranges were fitted in sample, and the English test of the same rule lost 1.8%. A small positive return is possible before 2018, inside the paper's sample. After 2017 it is expected to fall.

The claim is refuted if the return per unit staked is at or below 0, if it is at or below 0 after 2017, or if the deflated Sharpe ratio is below the harness's level.

## The result

Rejected. Run on 2000-09-09 to 2026-05-24, 3,392 match dates, with 17,618 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -1.2% | Random bets: -8.6%; the favourite at the average price: -2.9% |
| Mean closing line value | -1.2% | 43.2% of bets beat the closing line |
| Bankroll Sharpe ratio | -0.28 | Cash: +3.11 |
| Max drawdown | -92.4% | — |
| Deflated Sharpe ratio | 0.08 | Level 0.95 |
| Sharpe ratio before and after 2017 | -0.36 and -0.15 | `after the source` check |

The return per unit staked by league, from the same rule on the same matches, with the t-statistic of the mean:

| League | Bets | To 2017 | After 2017 | All |
| --- | --- | --- | --- | --- |
| I1, 1.67 or less | 2,883 | +0.1% (t 0.07) | +1.2% (t 0.57) | +0.5% (t 0.40) |
| SP1, 1.09 to 3.12 | 11,561 | -2.5% (t -2.06) | -1.3% (t -0.73) | -2.1% (t -2.11) |
| G1, 2.08 or less | 3,174 | +2.1% (t 1.18) | -1.6% (t -0.76) | +0.6% (t 0.45) |
| All | 17,618 | -1.3% (t -1.46) | -0.9% (t -0.75) | -1.2% (t -1.62) |

- **Spain loses.** Its range, 1.09 to 3.12, takes most of the bets. It loses 2.1% per unit staked, about 2 standard errors below 0. The review had noted that Spain's best-odds slope is not significant (p = 0.14). The paper counted Spain only through a pointwise band.
- **Italy and Greece are near 0.** Italy returns +0.5% and Greece +0.6%, each well inside one standard error of 0. Greece's +2.1% to 2017, close to the paper's +2.71% in sample, turns to -1.6% after 2017, out of sample.
- **After the source.** The Sharpe ratio after 2017 is -0.15, against -0.36 before. The rule loses less after the paper's sample, but it still loses.
- **The prices are worse than the closing prices.** The closing line value is -1.2%, and only 43.2% of bets beat the closing odds.
- The drawdown of -92.4% comes from staking 1% of the bankroll on each of 17,618 bets at a negative return.

Refuted. With the paper's own league ranges, favourites at the best price lose 1.2% per unit staked in Italy, Spain and Greece together, and no league's return is significantly above 0, before or after 2017. With `football-favourites-best-price` in England, the family now has two trials, both rejected.

## What it did without

- **Fewer bookmakers.** The paper took the best odds across 41 bookmakers. football-data's files give about 7 to 9 individual bookmakers with all three prices for each match in these leagues. The best of fewer prices is lower, so this test is harder on the rule than the paper's. This run didn't search for a source of that many bookmakers' historical odds, so the spec names no `wanted` dataset.
- **Greece from 2005/06.** football-data's G1 files from 2000/01 to 2004/05 name the team columns `HT` and `AT`, which `football.rows` doesn't read. So G1 starts in 2005/06, before the paper's sample starts in 2006.
- **Pre-closing odds.** The bets are at Friday's or Tuesday's prices, not at kickoff.

## Literature issues

None opened. The only new source is Angelini and De Angelis (2019), which `docs/literature/football-betting-efficiency.md` covers.
