# Back the away team when the market makes it the favourite

Draw `draw-1203035849`: an explore draw for a daily strategy in the sports betting market. The draw suggested the divisions that no strategy uses much yet: the Bundesliga (D1), Serie B (I2), the Segunda División (SP2), the Greek Super League (G1) and La Liga (SP1). This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates.

## In brief

- **Claim:** Bookmakers underrate an away team that is the favourite, so backing it returns more than its cost.
- **Rule:** Bet one unit on the away team at the best pre-match price in each match where its mean odds are below the home team's.
- **Result:** Sharpe -0.66 and -13.4% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 98%; rejected.

## The claim

When the away team is the favourite, the bookmakers underestimate its chance to win. So back the away team, one unit, at the best pre-match price among individual bookmakers, in each league match where the bookmakers' mean odds on the away team are below their mean odds on the home team. Over the five divisions, the return per unit staked is above 0.

## The mechanism

Bettors and bookmakers know that the home team has an advantage, and they price it into every match. An away favourite is a team strong enough to be the favourite in spite of that advantage. If the market gives the home advantage too much weight in these matches, or if home fans bet on their team and bookmakers shade the price to balance their book, the away favourite's odds are too long. The ones who lose to the rule are the bettors who back the home underdog or the draw at prices set by a home advantage that is too large for a mismatch.

The favourite-longshot bias works with the claim: in this registry, favourites at the best price lose less than other bets (`football-favourites-best-price`), so an away favourite starts from a small loss, not from the bookmaker's full margin.

## The sources

- Vlastakis, N., Dotsis, G. and Markellos, R. N. (2009), "How efficient is the European football betting market? Evidence from arbitrage and trading strategies", Journal of Forecasting 28(5), 426 to 444, doi:10.1002/for.1085. EconPapers gives the issue as 2009, volume 28, issue 5, so the publication is given as 2009. Its abstract says that the paper tests forecasts from the online and fixed odds of six major bookmakers, and that simple trading rules give significant positive returns. A later paper (below) reads its finding as an away-favourite bias: the market underestimates the chance of a favourite that plays away from home. The full text is behind Wiley's paywall and could not be read. So its exact definition of a favourite, its leagues and its seasons are not known here, and no sample end is given. The split is at the publication, 2009.
- Daunhawer, I., Schoch, D. and Kosub, S. (2017), "Biases in the football betting market", SSRN technical report, doi:10.2139/ssrn.2977118. With odds from many matches and bookmakers, it confirms the favourite-longshot bias but finds little evidence of the away-favourite bias. It is the result that would refute the claim.
- `football-favourites-best-price`, `football-favourites-southern-europe` and `football-ghost-games-away`: the same best-price rule for the bet. The first two back favourites home and away and lose about 1% to 2% per unit staked. The third backs every away team in 2020/21 and is rejected.

## The exact rule

- Tickers: D1, I2, SP2, G1 and SP1 from football-data.co.uk, on pre-closing odds.
- Away favourite: a match where the mean of the away odds across the individual bookmakers is below the mean of the home odds. The mean, not the best price, defines the favourite, so one bookmaker's stray price can't make a team the favourite. The paper's own definition isn't known here, so this is the rule's own choice, made before the test.
- Best price: the highest away odds among the individual bookmakers in the file (Bet365, Pinnacle, William Hill, Bet&Win, Interwetten, Ladbrokes, VC Bet and the rest), not the `Avg` or `Max` summaries and not the Betfair exchange.
- Bet: one unit, 1% of the bankroll, on the away team of every away-favourite match, at its best price. Home teams, draws and other matches are not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `unit_stake: 0.01`. No threshold is tuned. No other rule is run.

## The result expected, and what refutes it

Expected, from Vlastakis, Dotsis and Markellos: a return per unit staked above 0, before and after 2009. A weaker result that still supports the mechanism: away favourites lose less per unit staked than home favourites in the same odds range.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level, as Daunhawer, Schoch and Kosub would predict. It is weakened if the return is above 0 before 2009 but not after it.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 4,676 match dates, with 9,560 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -3.8% | Random bets: -7.8%; the favourite at the average price: -5.2% |
| Mean closing line value | -2.2% | 40.4% of 6,062 bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.66 | — |
| Max drawdown | -98.2% | — |
| Deflated Sharpe ratio | 0.00 | Level 0.95 |
| Log score / Brier score | 1.0001 / 0.5983 | Closing odds: 0.9950 / 0.5950 |
| Sharpe ratio to 2009 / after 2009 | -0.42 / -0.64 | Cash: +5.94 / +2.99 |

The checks that failed: the deflated Sharpe ratio, StepM, the excess after costs and tax, the log and Brier scores against the closing odds, the closing line value, and the after-the-source check.

A diagnostic outside the harness took every match with a pre-closing price from an individual bookmaker in the five divisions. It found the return per unit staked of the favourite at its best price, with the favourite set by the mean odds, as in the rule. Its away-favourite bets are the unit's 9,560 bets.

| Bet at the best price | Away favourite | Home favourite |
| --- | --- | --- |
| All five divisions | -3.8% (9,560) | -2.6% (36,290) |
| D1 | -3.0% (2,219) | -2.3% (5,736) |
| I2 | -2.6% (1,779) | -4.2% (9,208) |
| SP2 | -7.2% (1,646) | -3.3% (10,263) |
| G1 | -5.0% (1,395) | -3.0% (3,732) |
| SP1 | -2.4% (2,521) | +0.2% (7,351) |
| Mean odds 1.00 to 1.49 | -1.9% (1,037) | +1.9% (4,794) |
| Mean odds 1.50 to 1.99 | -3.7% (2,283) | -2.4% (14,060) |
| Mean odds 2.00 to 2.49 | -3.6% (4,363) | -3.8% (14,702) |
| Mean odds 2.50 to 2.99 | -5.5% (1,868) | -5.3% (2,703) |

- **It loses.** The away favourite at the best price loses 3.8% per unit staked. That is better than random bets (-7.8%) because favourites pay less of the margin, the favourite-longshot bias, and because the best price is above the mean.
- **The weak form fails too.** Away favourites lose more than home favourites (-3.8% against -2.6%). They lose more in four of the five divisions, Serie B being the one exception. In the short odds, below 2.00, where the favourite-longshot bias should help most, away favourites lose 1 to 4 points more than home favourites at the same odds. Between 2.00 and 2.99 the two sides are level. So the market does not underprice the away favourite. If anything, it overprices it a little.
- Its closing line value is -2.2%, and only 40.4% of its bets beat the closing odds. The away favourite's price lengthens between the pre-closing quote and kickoff: the market moves away from it.
- **After the source's date** it does not hold: the return per unit staked is -3.7% to 2009 and -3.8% after, and the Sharpe ratio is -0.42 and -0.64.
- The thesis did not hold. The result agrees with Daunhawer, Schoch and Kosub (2017), who found little evidence of the away-favourite bias.

## What it did without

- **The paper's own rule.** The full text of Vlastakis, Dotsis and Markellos is behind Wiley's paywall. Its definition of a favourite, its leagues, its seasons and its sample end could not be read. The favourite here is set by the mean odds, before the test, and the split is at the publication year, not the sample end.
- **The leagues.** The draw suggested D1, I2, SP2, G1 and SP1. The paper's six bookmakers and leagues are not known here, so the divisions may not be the paper's.
- **The bookmakers.** football-data's files have only a handful of individual bookmakers for each match, fewer than an odds archive. A wider best price would raise both columns of the table above together, so it would not change the sign of the away-against-home comparison.

## Literature issues

- Issue #1570: Vlastakis, Dotsis and Markellos (2009), the source. Ask the maintainer for the PDF.
- Issue #1571: Daunhawer, Schoch and Kosub (2017), the result against the source.
