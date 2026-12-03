# Back teams whose last month ran below their odds, outside England

Draw `draw-1203055729`: a revise draw for a monthly strategy in the sports betting market, of `football-cod-overreaction`. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the look-back: a team's last five league matches, about one month of fixtures.

## In brief

- **Claim:** Bettors leave a team after a bad run, so the rule of `football-cod-overreaction` should also work outside England.
- **Rule:** Bet one unit on a team whose last five matches scored in the lowest eighth of what its odds implied, in six divisions outside England.
- **Result:** Sharpe -0.46 and -17.0% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 99%; rejected.

## The claim

The rule of `football-cod-overreaction` failed in England: -1.4% per unit staked, with a deflated Sharpe ratio of 0.24. Its write-up named the divisions as one thing it did without. The paper pools 20 European divisions, and England is where `football-favourites-best-price` also found the market close to efficient. This revision runs the same rule, with no change, on the six other divisions of the paper's data that the registry has: the Bundesliga (D1), Serie A (I1), Serie B (I2), La Liga (SP1), the Segunda División (SP2) and the Greek Super League (G1). The claim: in these divisions, a team whose points over its last five league matches are in the lowest eighth of what its odds implied is priced too long, and backing it at the best price returns more than 0 per unit staked.

## The mechanism

The mechanism is the parent's. Bettors read a bad run as a bad team, when much of it is chance. They leave the team, and bookmakers lengthen its odds to balance their books. The team's true chance has changed less than its price. The bettors who chase form lose to the rule. Divisions with less money and less attention, such as the second divisions and the Greek league, should correct this less, because fewer informed bettors move the price back.

## The sources

- Wheatcroft (2020), "Profiting from overreaction in soccer betting odds", Journal of Quantitative Analysis in Sports 16(3), 193 to 209. Published online on 2020-05-04. Its data are the football-data.co.uk files for 20 European divisions from 2005/06 up to the end of the 2017/18 season, 136,011 matches. Its sample end is given as the end of the 2017/18 season, so the split is at 2018, as in the parent. It pools the divisions, and found a profit for low-COD teams at home and away.
- `football-cod-overreaction`: the same rule on E0 to E3. Rejected, -1.4% per unit staked, -2.4% to 2018 and +0.8% after it.
- `football-favourites-southern-europe` and `football-relegation-sensitive-games-second-divisions`: other units on these divisions and the same best-price rule for the bet.

## The exact rule

The rule is the parent's, with no change. Only the divisions differ.

- Tickers: D1, I1, I2, SP1, SP2 and G1 from football-data.co.uk, on pre-closing odds.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange.
- The COD statistic of a team before a match: take its last `r = 5` league matches of the same season and division, each with best prices on all three outcomes. Normalise each match's best prices to probabilities by dividing each `1/O` by their sum. The points of each match are 3, 1 or 0 with those probabilities. The exact distribution of the total over the 5 matches is found by convolution. COD is `P(total < actual) + 0.5 P(total = actual)`. A team with fewer than 5 matches in the season, or with a match among its last 5 that lacks best prices, has no COD and is not bet.
- Bet: one unit, 1% of the bankroll, on the home team when its COD is below `α = 0.125`, at its best price, and on the away team when its COD is below 0.125, at its best price. Draws are not bet. Both teams can be bet in one match.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 5`, `alpha: 0.125`, `unit_stake: 0.01`, the parent's values. No other value is run.

## The result expected, and what refutes it

Expected, from the paper: a return per unit staked above 0, and above the parent's -1.4% in England, both before and after 2018.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 before 2018 but not after it, or if it is above 0 only in one or two of the six divisions.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 4,820 match dates, with 11,122 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -3.5% | Random bets: -7.9%; the favourite at the average price: -4.6% |
| Mean closing line value | -2.3% | 39.9% of bets beat the closing line |
| Bankroll Sharpe ratio, over the bills | -0.46 | — |
| Max drawdown | -99.2% | — |
| Deflated Sharpe ratio | 0.006 | Level 0.95, over 2 trials in the family |
| Sharpe ratio to 2018 / after 2018 | -0.39 / -0.44 | Cash: +4.35 / +3.85 |
| Return per unit staked to 2018 / after 2018 | -3.2% / -4.2% | England: -2.4% / +0.8% |

The return per unit staked in each division, with its standard error:

| Division | Bets | Return per unit staked | Standard error |
| --- | --- | --- | --- |
| La Liga (SP1) | 1,995 | +5.1% | 3.9 |
| Segunda División (SP2) | 2,340 | +1.3% | 3.3 |
| Greek Super League (G1) | 972 | -6.0% | 5.1 |
| Bundesliga (D1) | 1,606 | -7.5% | 3.9 |
| Serie A (I1) | 1,905 | -7.8% | 3.8 |
| Serie B (I2) | 2,304 | -8.3% | 3.1 |

- **It loses more than in England.** Outside England the bookmakers' mean margin is 6.2%, and random bets lose 7.9%. Teams in a bad month, at the best price, lose 3.5%, about two standard errors (1.5 points) below 0 and 2.1 points below the parent's -1.4%. The gain over random bets is again mostly the best price.
- **Home and away differ.** The 5,599 home bets return +0.4% (a standard error of 1.8 points), and the 5,523 away bets return -7.4% (2.5 points). A team in a bad run away from home is priced about right or too short, not too long. The home side alone is no evidence of an edge either.
- **No division is clear of chance.** Only La Liga and the Segunda División are above 0, and neither is two standard errors from it. With six divisions, one at +5.1% is what chance gives. The less watched divisions, Serie B and the Greek league, lose the most, against the mechanism's prediction.
- The low-COD teams are longshots, as in England: the median odds taken are 3.01 and the mean 4.04.
- Its closing line value is -2.3%, and 39.9% of its bets beat the closing odds. As in England, the price of a team in a bad run lengthens further before kickoff.
- **After the source's date it does not hold.** To the end of 2018, 7,884 bets return -3.2% per unit staked. After it, 3,238 bets return -4.2%, and the Sharpe ratio is -0.44, far below cash.
- The thesis did not hold. The return is not above 0, and the deflated Sharpe ratio is 0.006, below 0.95. Across the ten divisions of the family, the five-match COD rule has no edge.

## What it did without

- **The window.** As in the parent, the COD statistic reads the last five matches, not the paper's whole season so far. The paper's strongest result is with the whole season, and it bets more of the low deciles: three at home and two away. A trial with that window, and with a cutoff on the home side only, would be the next revision in this family. The home side is the only side here that is not below 0.
- **The divisions.** The paper pools 20 European divisions. Six of them are registered beyond England. The Dutch, Belgian, Portuguese, Turkish, French and Scottish divisions are not, and the second German division is not.
- **The prices.** The bet is at the pre-closing price. The negative closing line value says that the closing price would give better odds on these teams. The files have closing prices for every bookmaker only from 2019/20.

## Literature

- Wheatcroft (2020) has an open literature issue, #1467. No new source is cited.
