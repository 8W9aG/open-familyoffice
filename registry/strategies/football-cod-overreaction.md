# Back teams whose last month ran below their odds

Draw `draw-1202220230`: an explore draw for a monthly strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the look-back: a team's last five league matches, about one month of fixtures.

## In brief

- **Claim:** Bettors overreact to a run of form, so a team that fell short of its odds is priced too long in its next match.
- **Rule:** Bet one unit on a team whose last five matches scored in the lowest eighth of what its odds implied, at the best pre-match price, in the four English divisions.
- **Result:** Sharpe -0.19 and -9.5% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 94%; rejected.

## The claim

Bettors overreact to a run of form. After a team gets fewer points than its odds said it would, the market prices it too long, and its next match offers good value. So back the home or away team, one unit, at the best pre-match price among individual bookmakers, when its points over its last five league matches of the season are in the lowest eighth of the points that its odds for those matches imply. Over the four English divisions, the return per unit staked is above 0.

## The mechanism

Prices in a fixed-odds market follow where the money goes. Bettors read a bad run as a bad team, when much of it is chance: the hot hand mistake, reversed. They leave a team after a bad month, and bookmakers lengthen its odds to balance their books. The team's true chance has changed less than its price. The ones who lose to the rule are the bettors who chase form, who take the short odds on the team in a good run and leave the long odds on the team in a bad one.

## The sources

- Wheatcroft (2020), "Profiting from overreaction in soccer betting odds", Journal of Quantitative Analysis in Sports 16(3), 193 to 209. Published online on 2020-05-04. Its data are the football-data.co.uk files for 20 European divisions, E0 to E3 among them, from 2005/06 up to the end of the 2017/18 season, 136,011 matches. Its sample end is given as the end of the 2017/18 season, so the split is at 2018. It defines the Combined Odds Distribution (COD) statistic: the quantile of a team's actual points over its last r matches in the distribution of points that the normalised odds of those matches imply, with ties counted half. The odds are the maximum over the bookmakers, normalised by the multiplicative method. With r the whole season so far, teams with a low COD gave a profit at home and away, and betting the lowest three deciles at home and the lowest two away made a profit over the whole sample. For fixed r from 4 to 20, and for cutoffs α of 0.125 to 0.5, it found no robust difference from the whole-season window.
- `football-favourites-best-price` and `football-odds-dispersion`: the same divisions and the same best-price rule for the bet. The favourite rule lost 1.8% per unit staked.

## The exact rule

- Tickers: E0, E1, E2 and E3 from football-data.co.uk, on pre-closing odds, taken on Friday afternoon for a weekend match.
- Best price: the highest odds among the individual bookmakers in the file (Bet365, Pinnacle, William Hill, Bet&Win, Interwetten, Ladbrokes, VC Bet and the rest), not the `Avg` or `Max` summaries and not the Betfair exchange. This is the paper's maximum odds, without the exchange.
- The COD statistic of a team before a match: take its last `r = 5` league matches of the same season and division, each with best prices on all three outcomes. Normalise each match's best prices to probabilities by dividing each `1/O` by their sum. The points of each match are 3, 1 or 0 with those probabilities. Find the exact distribution of the total over the 5 matches, by convolution, not by the paper's 512 simulations. COD is `P(total < actual) + 0.5 P(total = actual)`. A team with fewer than 5 matches in the season, or with a match among its last 5 that lacks best prices, has no COD and is not bet, as in the paper.
- Bet: one unit, 1% of the bankroll, on the home team when its COD is below `α = 0.125`, at its best price, and on the away team when its COD is below 0.125, at its best price. Draws are not bet. Both teams can be bet in one match.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 5`, `alpha: 0.125`, `unit_stake: 0.01`. They are the paper's smallest cutoff and a window inside its tested range, chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected, from the paper: a return per unit staked above 0, and above the -1.8% of the favourite rule, both before and after 2018.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 before 2018 but not after it.

## The result

Rejected. Run on 2000-08-12 to 2026-05-24, 4,760 match dates, with 11,415 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -1.4% | Random bets: -6.7%; the favourite at the average price: -5.2% |
| Mean closing line value | -2.3% | 38.2% of bets beat the closing line |
| Bankroll Sharpe ratio | -0.14 | Cash: +3.24 |
| Max drawdown | -94.3% | — |
| Deflated Sharpe ratio | 0.24 | Level 0.95 |
| Sharpe ratio to 2018 / after 2018 | -0.28 / +0.17 | Cash: +2.94 / +3.83 |
| Return per unit staked to 2018 / after 2018 | -2.4% / +0.8% | — |

- **It loses, but less than the market's margin.** The bookmakers' mean margin is 6.1%, and random bets lose 6.7%. Teams in a bad month, at the best price, lose 1.4%, close to the strong favourites at the best price (-1.8%). Most of the gain over random bets is the best price, not the COD statistic.
- The low-COD teams are mostly longshots: the median odds taken are 2.95 and the mean 3.60, so one unit bet has a standard deviation of 1.57 units. Over 11,415 bets the standard error of the return is about 1.5 points, so -1.4% is about one standard error below 0. It is no evidence of an edge in either direction.
- Its closing line value is -2.3%, and only 38.2% of its bets beat the closing odds: the price of a team in a bad run lengthens further between Friday and kickoff. The market does not correct the overreaction before the match; it adds to it, and the bet taken on Friday is early.
- **In the paper's sample it does not hold.** To the end of 2018, 8,073 bets return -2.4% per unit staked, and the Sharpe ratio is -0.28. After the source's date, 3,342 bets return +0.8% (a standard error of about 2.7 points), and the Sharpe ratio is +0.17, still far below cash. The edge did not appear after publication either.
- The thesis did not hold. The return is not above 0, and the deflated Sharpe ratio is 0.24, below 0.95.

- **Note, 2026-12-03.** The revision `football-cod-overreaction-europe` is the family's second trial, so this record was run again. The deflated Sharpe ratio is now 0.12 over 2 trials. The harness now measures a betting strategy's Sharpe ratio over the bills (#1568), so the bankroll Sharpe ratio reads -0.19. The bets, the returns per unit staked and the verdict did not change.

## What it did without

- **The window.** The paper's main COD reads the whole season so far (`r = N - 1`). This unit reads the last five matches, for the monthly horizon. The paper found no robust difference for fixed `r` from 4 to 20, but its strongest result is with the whole season. A trial with the whole-season window would be a revision in this family.
- **The divisions.** The paper pools 20 European divisions. Only E0 to E3 are registered here, so this tests England alone, where `football-favourites-best-price` also found the market close to efficient.
- **The prices.** The bet is at the Friday pre-closing price. The negative closing line value says that a bet at the closing price would get better odds on these teams. The files have closing prices for every bookmaker only from 2019/20.
- **The exchange.** The Betfair exchange is left out, as in the sibling units, because of its commission.

## Literature

- Wheatcroft (2020) is not yet reviewed in `docs/literature/`. A literature issue is opened for it.
