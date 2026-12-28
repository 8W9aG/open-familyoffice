# Back the ATP player whose best price is above the favourite–longshot curve of past matches

Draw `draw-1228121810`: an explore draw for a quarterly strategy in the sports betting market. This thesis was written before any test of the rule. The rule's clock is the calendar quarter: it fits one curve at the start of each quarter, and the curve holds until the next.

## In brief

- **Claim:** An ATP favourite wins more often than the closing odds say, and a curve of past matches finds the best prices that pay for it.
- **Rule:** Each quarter, fit the curve, then back a player when its lower edge is above the chance that his best price needs.
- **Result:** Sharpe -0.13 and +0.9% a year, against bills' +1.6% a year, from 2007 to 2026, with a drawdown of 18.9%; rejected.

## The claim

On the ATP tour, a favourite wins more often than the closing odds say once the margin is taken out in proportion. A curve fitted each quarter on all earlier matches measures how much more. When the best named price on a player pays more than the lower edge of that curve needs, a bet on him returns more than 0 per unit staked.

## The mechanism

Bookmakers put more of their margin on longshots. Shin explains it as a guard against insiders, and Snowberg and Wolfers as bettors who misjudge small chances. So the favourite's price is nearer to fair. A bettor who holds several accounts can take the best price on each side, which has a smaller margin than any one bookmaker's. On a strong favourite with a small margin, the bias can be larger than the margin that is left. The bettors who back longshots pay for it.

The counter-claim is strong for three reasons:

- The closing price is the sharpest price of the match.
- The gain on each bet is small. At a chance of 90% and a price of 1.10, a bet that is 1 point better than fair earns about 1%. So the bankroll grows little, and tax or stake limits can take all of it.
- Fewer bookmakers are in the files after 2018, so the best price is worse there and the bets should thin out.

## The sources

- Angelini, G. and De Angelis, L. (2019), "Efficiency of online football betting markets", International Journal of Forecasting 35(2), 712–721, reviewed in `docs/literature/football-betting-efficiency.md`. The regression and the bet on its lower edge are theirs. Their data are football. Sample end: 2017. Published: 2019.
- Snowberg and Wolfers (2010), reviewed in `docs/literature/favourite-longshot-bias.md`, and Shin (1991, 1993), reviewed in `docs/literature/shin-betting-odds.md`: why the bias exists.
- Clegg and Cartlidge (2025), reviewed in `docs/literature/not-feeling-the-buzz.md`: one wrong price can carry a tennis backtest. The guard on the booksum below answers this.

**What was known before.** This is not a blind test, for two reasons:

- **The ATP report.** `docs/tickers/ATP.md` (`data_through: 2026-12-13`) shows returns by price over the full history. At Pinnacle, the longest prices lost the most, and the favourites over 90% lost only 0.6% a bet. So the sign of the bias was known, and also that no group of prices made money at Pinnacle alone. None of the report's ideas is this rule. The curve itself reads only earlier matches, but the choice to try it here carries that hindsight.
- **The football family.** `football-flb-calibration` has 13 trials, all rejected in the end. The best was Portugal's, at +6.45% per unit. This unit takes their rule to another sport, with a fit for two outcomes. It is recorded as a family of its own, as `atp-odds-dispersion` was. So its deflated Sharpe ratio counts one trial, which flatters it.

**The dependency graph.** The graph has no edge into or out of `ATP`, because a match table is not a price series. The thesis uses no graph edge.

## The exact rule

- Ticker: ATP. The results are ESPN's, and the prices are tennis-data.co.uk's closing prices, so the rule decides at the start of the match.
- Best price: for each player, the highest closing price among Pinnacle, bet365, Ladbrokes, Expekt, Stan James, Unibet and Centrebet, each only when it prices both players. The Betfair Exchange is left out, because it charges commission.
- Margin: `S` is the sum of the two `1 / best price`. Each player's margin-free chance is `q = 1 / best price / S`.
- Guard: a match with `S` below 1 is left out of the fit and gets no bet. A bet on both players would always win there, so one of the prices is probably wrong or old.
- Fit: the weighted least-squares regression of `y − q` on `q − 0.5`, through the origin, with weights `q(1 − q)` and errors that allow for unequal variance. In a match of two players, the two sides are mirror images. So the source's intercept must be minus half its slope, and each match gives one observation.
- Which matches: every earlier match with a result and prices, except a walkover and a match that ended before one full set. Those are void at Pinnacle.
- Refit: on the first match date of each calendar quarter, on all earlier matches, once there are at least 1,000 (`min_matches: 1000`).
- Bet: one unit, 1% of the bankroll, on a player when the lower edge of his chance on the curve is above `1 / best price`. The lower edge is the chance less 1.96 standard errors of the curve (`z_score: 1.96`, `unit_stake: 0.01`). A bet that the bookmaker voids gets its stake back.
- The forecast for the scoring checks is the curve's chance of each player.
- Benchmark: cash.
- Every parameter value is the football family's. No other value is run on prices.

## The result expected, and what refutes it

Expected: a positive slope in every quarter, and bets almost only on strong favourites in matches with a small booksum. I expect a return per unit of 0% to 1%, and fewer bets after 2018.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. It is also refuted if the slope isn't positive.

**One check fixed now.** Whatever the result, the rule is run once more outside the harness on Pinnacle's prices alone, for the fit and for the bets. If the curve finds the edge, those bets also return more than random bets at the same prices. If they don't, the choice of the highest quote made the result, and not the bias.

## The result

Rejected. Run on 2007-07-02 to 2026-12-13, 5,535 match dates, with 894 bets. The returns, the Sharpe ratio and the drawdown are net of the bookmaker's margin and before UK tax.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -1.2%, standard error 2.1 points | Harness's random bets: -4.0%, p = 0.09; the favourite: -3.9% |
| Bankroll Sharpe ratio | -0.13 | — |
| Return a year | +0.9% | Bills: +1.6% |
| Max drawdown | -18.9% | Cap: 50% |
| Deflated Sharpe ratio | 0.28 | Level 0.95, over 1 trial |
| Monthly Sharpe ratio over bills, against the benchmark's | -0.04, p = 0.71 | Level 0.10 |

- **The claim is refuted by the test set before the run.** The return per unit staked is below 0, and the deflated Sharpe ratio is below the level. The return is only 0.6 standard errors below 0, so the test can't show that the rule loses either.
- **The bias is there.** The slope was above 0 in all 77 quarters. It was +0.043 in the third quarter of 2015 and +0.025 at the end of 2026, 2.6 standard errors from 0. So a player at a chance of 90% in the prices wins about 91% of the time.
- **It is smaller than the margin.** The rule found bets in 2% of the matches, and only where the best prices left almost no margin. The median booksum of the bets is 1.001.
- **In those matches the players won less often than the curve says.** They won 73.5% of the bets that stood. The best prices with the margin removed gave them 74.3%, the curve 75.2%, and the bets needed 74.4%. A booksum near 1 means that two bookmakers disagree. The bookmaker with the long price on the favourite may be the one that is right. The gap of 1.7 points between the curve and the wins has a standard error of 1.4, so chance can also explain it.
- **After the source.** From 2018, 206 bets return -0.4% (standard error 4.4 points). Up to 2017, 688 bets return -1.4% (2.3).
- **The forecast.** The curve scores slightly worse than the closing prices (log loss 0.5705 against 0.5702, `z = +2.34`). The closing prices there have the margin removed by Shin's method, which already allows for the bias.
- **There is no closing line value.** The bets are at the closing price, so that measure isn't available.

I expected bets almost only on strong favourites. That was wrong: the median price is 1.36, and 281 bets are at 1.50 or more. The bets did thin out after 2018, from 95 in 2017 to 12 in 2025. There were none in 2026.

**The check that the thesis fixed.** It ran outside the harness. Each random bet is drawn from the 200 outcomes nearest in price at the same bookmaker, 2,000 times.

| Prices for the fit and the bets | Bets | Return per unit staked | Random bets at the same prices |
| --- | --- | --- | --- |
| The best named price (the rule) | 894 | -1.2% ± 2.1 | -3.5%, p = 0.14 |
| Pinnacle alone | 29 | -17.3% ± 8.3 | -1.7%, p = 0.99 |

At Pinnacle alone, the slope is also above 0 in every quarter, and as large. But the margin leaves only 29 bets, and they did no better than random. So the curve alone finds no edge. What the rule bets on is the gap between bookmakers, which `atp-odds-dispersion` already tests, and that gap did not pay here.

**Splits read after the test.** No rule was changed for them, and each is a hint at most.

| Bets | Number | Return per unit staked |
| --- | --- | --- |
| At Pinnacle | 412 | -3.5% ± 3.2 |
| At Ladbrokes | 232 | -4.8% ± 3.9 |
| At bet365 | 108 | +6.7% ± 5.8 |
| At Stan James | 73 | +8.8% ± 6.0 |
| At Expekt | 69 | +1.8% ± 6.5 |
| At odds below 1.20 | 151 | +3.2% ± 2.3 |
| At odds from 1.20 to 1.50 | 462 | -3.7% ± 2.7 |
| At odds from 1.50 to 2 | 281 | +0.5% ± 4.6 |
| Above Odds Portal's highest price | 10 | +9.9% ± 13.6 |
| Not above it, or it is missing | 884 | -1.3% ± 2.1 |

The thesis did not hold. The bias exists on the ATP tour, but it is too small to pay the margin at the close.

## What it did without

- **The time of each quote.** The files don't say when each price was taken. So a small booksum may join an old price with a new one, and no bettor could have had both. Timed quotes are under `wanted` in the spec.
- **An early price.** tennis-data has closing prices only. The margin and the bias may both differ when the first prices are quoted.
- **Many bookmakers.** Since 2019, tennis-data has bet365 and Pinnacle only, and Pinnacle has few prices in 2026.
- **A curve that bends.** The line keeps growing up to a chance of 1, where the true bias must be 0. So it is too high for the shortest prices. A bent curve would be a new trial.

## Literature

No new issue was opened. The sources that this thesis cites are already reviewed in `docs/literature/`, and the unattended run made no search.
