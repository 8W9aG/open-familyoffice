# Back the draw when a soft bookmaker's price beats Pinnacle's fair odds

Draw `draw-1223191707`: a revise draw for a monthly strategy in the sports betting market, of `football-draws-other-divisions`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-draws-other-divisions`), the third. A betting strategy is replayed match by match, on match dates. The rule has no state, and its horizon label is monthly.

## What failed before

`football-draws-other-divisions` backed every draw in eleven divisions at the best individual bookmaker's price. It returned −4.21% per unit staked over 117,723 bets, with a mean closing line value of −2.34%. Its mean margin was 7.55%. The draws lost less than the margin, so the draw may be a little long, but the rule paid too much for it.

`football-draw-return-persistence` kept the price and chose the division-months whose draws had paid over the last twelve months. It returned −2.54% per unit staked over 39,117 bets, with a closing line value of −1.93%. It chose when to bet, and it still paid the margin on every bet.

Both failed on the price. Neither asked whether the price on one match was good. This revision keeps the outcome, the draw, and adds that check: bet only when a soft bookmaker's draw price is above Pinnacle's margin-free draw odds.

## The claim

In the twelve registered football-data divisions, a bet on the draw at the best soft bookmaker's price, placed only when that price is above Pinnacle's margin-free draw odds, returns more than its cost. The return per unit staked is above 0, and the mean closing line value is above 0.

## The mechanism

Pinnacle takes large stakes from informed bettors at a low margin, and moves its price when they bet. So its price with the margin taken out is a good estimate of the true chance. A soft bookmaker serves mostly recreational bettors and moves its prices more slowly. When its draw price is above Pinnacle's fair draw odds, the bet has a positive expected value if Pinnacle's estimate is right. The soft bookmaker that posted the slow price loses to it.

The draw has one more reason. Štrumbelj (2014) found that every method he tested for taking the margin out underestimates the draw. If that holds for Pinnacle, the scaled probability of a draw is a little too low, and its fair odds are a little too long. The check is then strict, and a bet that passes it has more edge than it shows.

The counter-claim is strong:

- `football-favourites-pinnacle-value-all-divisions` made the same check on the match favourite. It returned +2.70% per unit staked over 8,284 bets (t +2.30), and was still rejected on its deflated Sharpe ratio.
- A draw pays about 3.4 to 1, so one bet's return has a standard deviation near 1.6. Over 5,000 bets the standard error is about 2.3%, and an edge of 2% can't be told from 0.
- The best of several prices is also the price most likely to be an error in the file or a stale quote, which a trader could not get.

## The sources

- D1's research report, `docs/tickers/D1.md`, section 8 ("Draws at Pinnacle's close"), with `data_through: 2026-05-16`. The family's idea comes from it. The report read the full history up to that day, so the idea carries hindsight and counts as a trial of the family. The spec's `source` sets `sample_end: 2026-05-16`. The rule places no bet from 23 July 2025, so no bet falls after that date.
- Štrumbelj (2014), `docs/literature/shin-betting-odds.md`: no method handles the draw.
- football-data.co.uk, `docs/literature/football-data.md`: Pinnacle's odds are "systematically out of date" from 23 July 2025.
- `football-favourites-pinnacle-value-all-divisions`, in this registry, whose price check this unit takes unchanged. Its result was known when this thesis was written.

## What the dependency graph says

D1's and D2's reports say that `registry/graphs/all.json` has no edge into or out of their division. The graph reads daily series, and a match table is not one. So this thesis uses no edge, and it agrees or disagrees with none.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds.
- Fair probabilities: Pinnacle's (`PS`) pre-closing home, draw and away odds, as implied probabilities scaled to sum to 1, as in `football-favourites-pinnacle-value`.
- Price: the best draw price among the bookmakers in `football_favourites_best_price.BOOKS` other than Pinnacle. The `Avg` and `Max` summaries and the Betfair exchange are left out.
- Value check: that price times the fair draw probability is above 1 + `min_edge`.
- Bet: one unit, 1% of the bankroll, on the draw at that price, with that bookmaker. Home and away wins are never bet.
- No bet when Pinnacle has no full set of prices, or when the match is played on or after 23 July 2025.
- Forecast for the scoring checks: Pinnacle's scaled probabilities when it has prices, else the mean odds across `BOOKS`.
- Benchmark: cash.
- Parameters: `min_edge: 0.0`, `unit_stake: 0.01`. No other value is run.

## The result expected, and what refutes it

Expected: a few thousand bets, all from 2012/13 to 2024/25, a mean closing line value from +1% to +3%, and a return per unit staked from 0% to +4%.

The claim is refuted if the return per unit staked is at or below 0, or if the mean closing line value is at or below 0. It is not supported if the return is above 0 by less than two standard errors. The harness's own verdict, with the deflated Sharpe ratio over the family's three trials, is reported whatever it is.
