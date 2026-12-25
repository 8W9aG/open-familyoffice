# Football favourite–longshot calibration in Portugal, fitted and bet at the second-best price

Draw `draw-1225043011`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration-portugal`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## What failed before

`football-flb-calibration-portugal` is the family's best trial. It bet 1,530 times in the Portuguese Primeira Liga (`P1`) and returned +6.45% per unit staked. It is rejected today, because its deflated Sharpe ratio is 0.940 over thirteen trials, below the level of 0.95. Its other weaknesses come from the price that it used, the best of up to 14 bookmakers' quotes:

- **One bookmaker gave much of the return.** Interwetten had the best price on 459 bets, which returned +12.8%. The other 1,071 bets returned +3.75% (t = +1.92). These figures are in the unit's paper, `papers/football-flb-calibration-portugal/`.
- **Some prices were likely stale.** The 115 bets with a booksum below 1 returned +21.7%.
- **The bets were worse than the closing price.** The mean closing line value was −0.68%.

A bettor can't count on one bookmaker's quote. It can be late, and that bookmaker can limit the stake.

Two other trials used the second-best price, `football-flb-calibration-pinnacle-second-best` in England and `football-flb-calibration-second-best-southern-europe` in Italy, Spain and Greece. They made 99 and 60 bets, and both lost money. But they also fitted the curve at Pinnacle, so they changed two things at once, and neither tested Portugal.

This trial changes one thing in `football-flb-calibration-portugal`. It replaces the best price with the second-best price, in the fit and in the bet.

## The claim

In the Portuguese Primeira Liga, the favourite–longshot bias is wide enough that a causal margin-free curve finds home and away bets that earn more than zero at a price that at least two bookmakers offer.

## The mechanism

Bookmakers set wider margins on longshots, to guard against insiders (Shin 1991, 1993). So the favourite's price is closer to fair. In Portugal, four large clubs win most of their matches, and the revised unit's paper found that they won more often than even the closing price said. If the bias is in the whole market's price, then the second-best quote has it too, and the edge doesn't need one late bookmaker. The losers are bettors who back longshots against the large clubs. If the edge was one bookmaker's slow quotes, this trial loses it.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. Reviewed in `docs/literature/football-betting-efficiency.md`. Its data end in February 2017 (sample end 2017); it was published in 2019. It finds Portugal's slope significant at the best odds (p = 0.014) and at the mean odds (p = 0.026).
- Shin, H. S. (1991, 1993), reviewed in `docs/literature/shin-betting-odds.md`.
- `football-flb-calibration-portugal` and its paper (this registry): the league, the rule and the causes of its weakness.

**Hindsight.** This trial isn't blind. The revised unit read the same matches to May 2026. Its paper also reports that its bets returned +3.72% (t = +2.35) at the average pre-match price. The second-best price is usually between the average and the best, so I expect a return above zero before I run the test. What I don't know is which bets the rule makes when the fit and the threshold use the second-best price, and whether they pass the evaluator. The deflated Sharpe ratio counts this as the family's fourteenth trial.

## What the dependency graph says

Nothing. `P1` has no ticker page and no research report, and the graph has no `P1` series. The rule uses no edge of the graph.

## The exact rule

- Ticker: `P1` (`football-data`).
- Price: for each match and each of the three outcomes, the second-highest pre-match odds among the individual bookmakers that quote all three outcomes (`BOOKS` of `football_favourites_best_price`). When two bookmakers tie at the highest odds, the second-best price is that price. The market summaries (`Avg`, `Max`) and the Betfair exchange are left out. A match with fewer than two such bookmakers is not in the fit and gets no forecast. p = 1 / second-best odds.
- Margin removed: S = p_home + p_draw + p_away of the three second-best prices, and q = p / S.
- Fit: the weighted least-squares regression of y − q on q, with weights q(1 − q), over the home and away outcomes of every completed earlier `P1` match with a price. Draws are not in the fit. Standard errors are clustered by match.
- Refit: every 90 calendar days (`refit_days: 90`), with at least 1,000 matches (`min_matches: 1000`).
- Bet: one unit, 1% of the bankroll (`unit_stake: 0.01`), on the home or the away team at its second-best price, when q + α + βq − 1.96 · SE(α + βq) > p for that side (`z_score: 1.96`). Draws are not bet.
- Forecast for the scoring checks: q + α + βq for the home and the away team, the draw takes the remainder, and the three are scaled to sum to 1.
- Benchmark: `cash` (`DTB3`).
- All parameters are the revised unit's. None is tuned.

## The result expected, and what refutes it

Expected: fewer bets than 1,530, because the second-best price has a larger booksum, and almost none with a booksum below 1. I expect a return per unit between +2% and +6%, mostly on the four large clubs. My prior that it passes every check is weak: a smaller return on fewer bets must clear a deflated Sharpe ratio over fourteen trials, where the best price reached 0.940 over thirteen.

The claim is refuted if any of these holds:

- The return per unit staked is at or below zero.
- The deflated Sharpe ratio is below 0.95, or StepM doesn't reject against `cash`.
- The mean excess return after 2017 is at or below zero.

I don't make a negative closing line value a refutation. The revised unit's paper found that Portugal's closing price keeps the bias, so the closing price isn't a fair measure of these bets. I report the value, and I expect it to be negative, because the second-best price is lower than the best.
