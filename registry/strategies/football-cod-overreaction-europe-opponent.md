## In brief

- **Claim:** The price of a team in a bad month goes on lengthening to kickoff, so its opponent is too long on Friday.
- **Rule:** Bet one unit at the best Friday price on the opponent of a team whose last five matches ran in the lowest eighth of what its odds implied, in six divisions outside England.
- **Result:** Sharpe -0.90 and -24.2% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 99.9%; rejected.

## The claim

`football-cod-overreaction-europe` backed a team in a bad month in six divisions outside England, and lost 3.5% per unit staked. Its closing line value was -2.3%: after the Friday price, the team's odds lengthened further before kickoff. Each of the family's six trials found the same drift, from -1.0% to -2.4%. So the market did not overreact to the bad month by Friday. If it did anything, it underreacted, and it went on moving the price toward the opponent.

This revision takes the other side of the same matches. It backs the opponent of the team in a bad month, at the best Friday price.

The claim: in the six divisions D1, I1, I2, SP1, SP2 and G1, the opponent of a team whose last five matches ran in the lowest eighth of what its odds implied is priced too long on Friday, and backing it at the best price returns more than 0 per unit staked.

The idea comes from the family's results, not from a source. It is the seventh trial in the family, and the deflated Sharpe ratio counts it with the six others.

## The mechanism

The closing price holds more information than the Friday price: team news, injuries and the money of informed bettors arrive between the two. A team in a bad month may have a real problem, such as an injury or a dispute, that shows first in its results and then in the late news. The market prices it in only by kickoff. So the Friday price of the opponent is too long, and the price shortens before the match. A bet at the Friday price takes that move. The ones who lose to the rule are the bookmakers whose Friday prices lag, and the bettors who back the team in a bad month on Friday because they expect it to bounce back.

The opponents are mostly favourites, because the teams in a bad month were mostly longshots, with median odds of 3.01. The favourite-longshot bias puts less of the bookmakers' margin on favourites, so the bet does not pay the longshot cost that the parent paid.

## The sources

- Wheatcroft (2020), "Profiting from overreaction in soccer betting odds", Journal of Quantitative Analysis in Sports 16(3), 193 to 209, published online on 2020-05-04. Its data run to the end of the 2017/18 season. It defines the COD statistic and finds the opposite of this claim: that teams with a low COD gave a profit. This trial tests its statistic in the other direction. The split for the `after the source` check stays at 2018, as in the family.
- `docs/literature/favourite-longshot-bias.md` (Snowberg and Wolfers, 2010): odds overprice longshots and underprice favourites.
- The family's trials: `football-cod-overreaction` (closing line value -2.3%), `football-cod-overreaction-europe` (-2.3%), `football-cod-overreaction-deciles` (-2.1%), `football-cod-overreaction-season` (-2.4%), `football-cod-overreaction-favourites` (-1.0%) and `football-cod-overreaction-contrast`.
- `football-winning-streak-fade` backed the opponent of a team on a winning streak, and lost. So taking the other side of a form signal is not enough by itself. This claim needs the drift that the COD statistic found.

## What the dependency graph says

`registry/graphs/all.json` has no edge into or out of D1, I1 or SP1 (`docs/tickers/D1.md`, `I1.md` and `SP1.md`). The graph reads daily series, and a match table is not one. The thesis uses no edge.

## The exact rule

- Tickers: D1, I1, I2, SP1, SP2 and G1, the parent's six divisions, on pre-closing odds.
- The COD statistic of a team before a match: as in the family, over its last `r = 5` league matches of the same season and division, each with best prices on all three outcomes.
- Bet: one unit, 1% of the bankroll, on the opponent of a team whose COD is below `α = 0.125`. When both teams have a COD below 0.125, the match is not bet. Draws are not bet.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the family.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1, as in the family.
- Benchmark: cash.
- Parameters: `window: 5`, `alpha: 0.125`, `unit_stake: 0.01`, the parent's values. No other value is run.

## The result expected, and what refutes it

Expected: a closing line value above 0, and a return per unit staked above 0, both before and after 2018.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the closing line value is above 0 but the return is not: then the drift is real, but it is smaller than the margin at the best price.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 4,820 match dates, with 9,902 bets on six divisions.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -6.66% (a standard error of 1.46 points) | Random bets: -9.5%; the favourite at the average price: -5.4% |
| The team in a bad month, on the same 9,902 matches | -3.40% (1.62 points) | The parent's side of each bet |
| Mean closing line value | -2.60% | 37.4% of bets beat the closing line |
| Bankroll Sharpe ratio | -0.90 | Bills: +1.9% a year |
| Max drawdown | -99.9% | — |
| Deflated Sharpe ratio | 0.000 over 7 trials | Level 0.95 |
| Return per unit staked to 2018 / after 2018 | -7.12% / -5.55% | 7,004 / 2,898 bets |
| Sharpe ratio to 2018 / after 2018 | -0.90 / -0.67 | Cash: +4.01 / +3.66 |

The return per unit staked by side and by division, with its standard error:

| Bets on | Bets | Return per unit staked | Standard error | Median odds |
| --- | --- | --- | --- | --- |
| The home team | 4,913 | -3.94% | 1.67 | 2.05 |
| The away team | 4,989 | -9.33% | 2.38 | 3.36 |
| Bundesliga (D1) | 1,438 | +6.02% | 4.23 | 2.50 |
| Serie A (I1) | 1,691 | -6.93% | 3.52 | 2.50 |
| Serie B (I2) | 2,076 | -8.62% | 2.96 | 2.60 |
| La Liga (SP1) | 1,745 | -8.26% | 3.85 | 2.50 |
| Segunda División (SP2) | 2,058 | -7.70% | 2.94 | 2.60 |
| Greek Super League (G1) | 894 | -16.50% | 4.46 | 2.50 |

- **The closing line value is negative on both sides of the match.** The opponent's bets have a closing line value of -2.60%, a little worse than the -2.3% of the team in a bad month in `football-cod-overreaction-europe`. If the price had moved from one team to the other, one side would gain what the other lost. Both sides lose. So the family's negative closing line value is not information that arrives after Friday. It comes from the best price. The bet takes the highest of many Friday quotes, and the highest quote is often a quote that is out of line. At the close, fewer quotes are out of line. Most of the registered football units that bet at the best price have a closing line value from -1% to -3%, whatever their rule (for example `football-pi-ratings` at -2.4% and `football-relegated-clubs-opponents` at -2.2%). This is the main finding of the trial: the drift that the earlier write-ups read as the market going on with the bad run is a cost of how the bet is priced.
- **The opponent loses more than the team in a bad month.** On the same 9,902 matches, the team in a bad month returns -3.40% and its opponent -6.66%. The gap, 3.3 points, is about 1.5 standard errors of the difference. It is in the direction of the paper's claim, that the team in a bad month is the better bet, but it does not make that team a bet that pays.
- **The opponents are not mostly favourites.** The thesis expected favourites, but the median odds are 2.54, and the away opponents have median odds of 3.36. Only 2,930 bets are at 2.0 or less, and they lose 3.13% (a standard error of 1.48 points). On the same matches, the team in a bad month at 2.0 or less returns +2.58% (2.02 points), as in `football-cod-overreaction-favourites`.
- **No division is clear of chance.** The Bundesliga is the only division above 0, at +6.0%, under 1.5 standard errors from 0. With six divisions, one such result is what chance gives.
- **Before and after the source.** To the end of 2018, the bets return -7.12%. After it, they return -5.55%, with a Sharpe ratio of -0.67, far below cash. The rule loses in both spans.
- The thesis did not hold. The closing line value is not above 0, the return is not above 0, and the deflated Sharpe ratio is 0.000, below 0.95. The claim is refuted, and the weaker form, a real drift that is smaller than the margin, is refuted too.

The family rerun moved each earlier member's record to 7 trials. No member's verdict changed: all seven are rejected.

## What it did without

- **Closing prices.** The bet is at the Friday price, as in the family. A bet at the closing price would test whether the best-price effect above is all of the drift. The harness gives a strategy no closing odds, and the files have closing prices for every bookmaker only from 2019/20.
- **The window and the divisions.** As in the parent: the last five matches, and six of the paper's 20 divisions.
- **The parameters.** The parent's `window` and `alpha` are the one pair run.

## Literature

- Wheatcroft (2020) is not yet reviewed in `docs/literature/`. Its literature issue, #1467, is open.
- Snowberg and Wolfers (2010) is reviewed in `docs/literature/favourite-longshot-bias.md`.
- No new source is cited, so no new literature issue is opened.
