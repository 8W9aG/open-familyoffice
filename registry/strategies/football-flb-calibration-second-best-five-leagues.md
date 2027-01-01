# Football favourite–longshot calibration at the second-best price, in five leagues that the family never read

Draw `draw-0101135240`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration-second-best-portugal`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## What failed before

`football-flb-calibration-second-best-portugal` bet in the Portuguese Primeira Liga (`P1`) at a price that at least two bookmakers offered. It returned +4.17% per unit staked over 815 bets, but it was rejected. Two things held it back:

- **It bet too little.** It read one league, and its first bets came in 2012. Its mean gross exposure was 0.30%, and its deflated Sharpe ratio was 0.500 over fourteen trials.
- **Its sample was not blind.** The family had read the same matches before. Its write-up says that only new matches can test what it found.

This trial changes one thing: the leagues. It keeps the price, the curve, the threshold and the stake, and it applies them to five leagues that no trial of the family has read. That gives the rule more matches, and it makes the test out of sample by league.

## The claim

The favourite–longshot bias that the rule found in Portugal is not special to Portugal. In the other first divisions of Europe, a causal margin-free curve finds home and away bets that earn more than zero at a price that at least two bookmakers offer.

## The mechanism

Bookmakers set wider margins on longshots, to guard against insiders (Shin 1991, 1993), and some bettors like a large payout. So the favourite's price is closer to fair than the longshot's. Portugal has a few large clubs that win most of their matches, so many of its matches have a very short favourite, and there the bias can exceed the margin. Scotland, the Netherlands, Belgium, Turkey and France also have a few large clubs. The losers are the bettors who back small clubs against them.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. Reviewed in `docs/literature/football-betting-efficiency.md`. Its data end in February 2017 (sample end 2017); it was published in 2019. It tests eleven European leagues, and finds a significant slope at the best odds only in Italy, Portugal and Greece.
- Shin, H. S. (1991, 1993), reviewed in `docs/literature/shin-betting-odds.md`.

**The source argues against this claim.** It found no significant slope outside Italy, Portugal and Greece, and at mean odds it calls all its leagues efficient. But a slope that is not significant is not a slope of zero.

**How the leagues were chosen.** They are every first division in the `football-all-divisions` basket that no trial of the family has read: `SC0`, `F1`, `N1`, `B1` and `T1`. I left none out. I checked only how many of their matches have prices, and did not look at their results.

**Hindsight.** Other families have read these leagues, such as `football-odds-dispersion-22-divisions`, which bets prices far above the market's average. `football-strong-favourites-other-divisions` backed strong favourites at Pinnacle's price in twelve divisions and lost outside Portugal. None of its divisions is one of these five, but its result lowers what I expect.

## What the dependency graph says

Nothing. The graph has no series of a football division, and these leagues have no research report. The rule uses no edge of the graph.

## The exact rule

- Tickers: `SC0`, `F1`, `N1`, `B1` and `T1` (`football-data`).
- Price: for each match and each of the three outcomes, the second-highest pre-match odds among the individual bookmakers that quote all three outcomes. A match with fewer than two such bookmakers is not in the fit and gets no forecast. p = 1 / second-best odds.
- Margin removed: S = the sum of p over the home, draw and away outcomes, and q = p / S.
- Fit: for each league alone, the weighted least-squares regression of y − q on q, with weights q(1 − q), over the home and away outcomes of every completed earlier match of that league with a price. Standard errors are clustered by match.
- Refit: every 90 calendar days (`refit_days: 90`), once the league has 1,000 matches (`min_matches: 1000`).
- Bet: one unit, 1% of the bankroll (`unit_stake: 0.01`), on the home or the away team at its second-best price, when q + α + βq − 1.96 · SE(α + βq) > p for that side (`z_score: 1.96`). Draws are not bet.
- Benchmark: `cash` (`DTB3`).
- All parameters are the revised unit's. None is tuned.

The five leagues' prices start in 2005, so the first curves are fitted from 2008 to 2009.

## The result expected, and what refutes it

I expect a return per unit near zero, between −2% and +3%, with most of the bets on a few large clubs. A league whose slope is small makes no bets, so some of the five may make none.

The claim is refuted if any of these holds:

- The return per unit staked over the five leagues is at or below zero, or the rule makes no bets.
- The deflated Sharpe ratio is below 0.95, or StepM doesn't reject against `cash`.
- The mean excess return after 2017 is at or below zero.

I will also report each league alone, as a description and not as a rule to bet. As in the revised unit, a negative closing line value is reported but is not a refutation.
