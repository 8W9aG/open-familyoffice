# Football favourite–longshot calibration in Portugal, with the margin removed

Draw `draw-1211025823`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## What failed before

The family has seven trials, all rejected.

- `football-flb-calibration`, `football-flb-calibration-by-division` and `football-flb-calibration-pinnacle-england` tested England and placed no bets.
- `football-flb-calibration-margin-free-england` removed each match's margin before the fit. It placed 1,438 bets, 96% of them in the Premier League. They returned +2.67% per unit staked (t = +1.29), and most of that return came from best prices with a booksum below 1, which are likely stale quotes.
- `football-flb-calibration-southern-europe`, `football-flb-calibration-rolling` and `football-flb-calibration-margin-free` tested Italy (`I1`), Spain (`SP1`) and Greece (`G1`). The margin-free trial returned +2.1% per unit staked in Italy, +1.2% in Greece and −5.7% in Spain. None of these is distinct from zero.

What these trials share: they tested only the leagues where Angelini and De Angelis (2019) reported a profitable range of best odds (Italy, Spain, Greece), and England. Spain was the weakest choice: its best-odds slope is not significant in the paper (p = 0.14), and it lost in the family. The paper's slope test is significant at the best odds in three leagues: Italy (p = 0.017), Portugal (p = 0.014) and Greece (p = 0.003). The family has never tested Portugal.

The paper gives a reason why Portugal had a significant slope but no profitable range: Portugal had the largest margin at the mean odds, 5.24%, of the leagues with a significant slope (`docs/literature/football-betting-efficiency.md`). A curve fitted on p = 1 / odds keeps that margin in its intercept, so its lower edge stays below zero although its slope is steep. The margin-free rule removes the margin before the fit. So Portugal is the one league where the paper found the bias and where the family's margin-free rule can still be a new test.

This trial keeps the rule and every parameter of `football-flb-calibration-margin-free`. It changes only the league: the Portuguese Primeira Liga (`P1`).

## The claim

In the Portuguese Primeira Liga, the favourite–longshot curve fitted on margin-free best-price probabilities finds home and away bets at the best individual bookmaker's price that earn more than zero per unit staked, before and after the paper's 2017 sample end.

## The mechanism

Bookmakers set wider margins on longshots, to guard against insiders and to profit from bettors who like longshots (Shin 1991, 1993). Then the favourite's price is closer to fair than the longshot's. In a smaller league, with less betting volume and fewer sharp bettors, a bookmaker has less reason to make this spread fair. Portugal's large mean margin agrees with this. With the margin removed, the fit measures only the spread of the bias over the probability. A bet pays when the curve's probability of the side is above the probability that its best price pays at. The losers are bettors who back longshots in Portugal.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. Reviewed in `docs/literature/football-betting-efficiency.md`. Its data end in February 2017 (sample end 2017); it was published in 2019. It finds Portugal's best-odds slope significant (p = 0.014), but at Bonferroni's level of 0.05/11 only Greece survives. So Portugal's slope is a weak prior, not a result.
- Shin, H. S. (1991, 1993), reviewed in `docs/literature/shin-betting-odds.md`.
- `football-flb-calibration-margin-free` (this registry): the rule.

## What the dependency graph says

Nothing. `P1` has no ticker page and no research report, and the graph has no `P1` series. The rule uses no edge of the graph.

## The exact rule

- Ticker: `P1` (`football-data`), registered in this PR as a new series of the registered dataset.
- Price: for each match, the best pre-match odds on the home team, the draw and the away team among the individual bookmakers in football-data's files (`BOOKS` of `football_favourites_best_price`), as in the earlier trials. p = 1 / best odds.
- Margin removed: S = p_home + p_draw + p_away of the three best prices, and q = p / S.
- Fit: the weighted least-squares regression of y − q on q, with weights q(1 − q), over the home and away outcomes of every completed earlier `P1` match. Draws are not in the fit. Standard errors are clustered by match.
- Refit: every 90 calendar days (`refit_days: 90`). The league bets only when its fit has at least 1,000 matches (`min_matches: 1000`).
- Bet: one unit, 1% of the bankroll, on the home or the away team at its best price, when q + α + βq − 1.96 · SE(α + βq) > p for that side (`z_score: 1.96`). Draws are not bet.
- Forecast for the scoring checks: q + α + βq for the home and the away team, the draw takes the remainder, and the three are scaled to sum to 1.
- Benchmark: `cash` (`DTB3`).
- Parameters: `min_matches: 1000`, `refit_days: 90`, `z_score: 1.96`, `unit_stake: 0.01`. All are the earlier trials'. None is tuned.

## The result expected, and what refutes it

Expected: the margin-free slope in `P1` is positive, as in Italy and Greece, and the rule bets on short-priced favourites, mostly the three large clubs at home. Portugal has 306 matches a season (18 teams) and fewer before 2014, so the fit reaches 1,000 matches after about four seasons with odds. One league gives fewer bets than the three of `football-flb-calibration-margin-free`, so the 1% exposure gate may fail. My prior that the bets earn more than zero is weak: the family's best league, Italy, returned +2.1% per unit staked with t = +1.45.

Refuted if the return per unit staked is at or below zero, if the deflated Sharpe ratio is below 0.95, if StepM doesn't reject against `cash`, if the closing line value is negative, or if the return after 2017 is at or below zero. Too few bets to meet the 1% exposure gate also refutes it.
