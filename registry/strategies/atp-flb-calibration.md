# Back the ATP player whose best price is above the favourite–longshot curve of past matches

Draw `draw-1228121810`: an explore draw for a quarterly strategy in the sports betting market. This thesis was written before any test of the rule. The rule's clock is the calendar quarter: it fits one curve at the start of each quarter, and the curve holds until the next.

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
