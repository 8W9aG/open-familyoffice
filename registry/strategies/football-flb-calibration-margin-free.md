# Football favourite–longshot calibration in Italy, Spain and Greece, with the margin removed

Draw `draw-1204220511`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration-southern-europe`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## What failed before

The family has four trials, all rejected.

- `football-flb-calibration` and `football-flb-calibration-by-division` tested England and placed no bets.
- `football-flb-calibration-southern-europe` ran the by-division rule on Serie A (`I1`), La Liga (`SP1`) and the Greek Super League (`G1`). It placed 730 bets, all on short-priced favourites, and returned +3.36% per unit staked. It failed the deflated Sharpe ratio, StepM, the 1% exposure gate (0.23%) and the closing line value (−1.06%). Its write-up gave the files' bookmakers as one cause: "Before about 2012 the files have few bookmakers, so the best price keeps a larger margin than the paper's best of 41."
- `football-flb-calibration-rolling` fitted the same curve on each league's last 2,000 matches. It followed the moving bias, but it found false edges in Italy and its bets after 2017 earned nothing.

What these trials share: the regression's left side is y − p with p = 1 / best odds. So the margin of the best price is part of the forecast error, and the intercept α absorbs it. The best price's margin is not constant. It fell as the files added bookmakers and as the market became more competitive. A fit on all earlier matches gives one α for all of them. So the fitted curve has the old, larger margin in it, and it is too low for a recent match whose best price has a small margin. A rolling window removes old matches, but it also removes most of the data, which made the Italy edges noisy. The paper itself let the margin change: it fitted an intercept for each season (`docs/literature/football-betting-efficiency.md`). A causal rule can't have an intercept for the current season before the season has data.

This trial keeps the leagues, the prices, the weights, the band and every parameter of `football-flb-calibration-southern-europe`. It changes only the probability that the curve is fitted on and the test for a bet.

## The claim

When each match's best-price margin is removed before the fit, the favourite–longshot curve of each league in Italy, Spain and Greece measures the bias only, not the bias and the margin. A bet that this curve says pays at the match's own best price earns more than zero per unit staked, and the rule bets more often than the earlier trials.

## The mechanism

The bias is in the bettors' and bookmakers' probabilities: bookmakers set wider margins on longshots, to guard against insiders and to profit from bettors who like longshots (Shin 1991, 1993). That part of the error is a function of the fair probability. The margin is a different thing. It depends on how many bookmakers compete for the best price, and that number changes over the files. With the margin removed, all of a league's history measures one thing, so the fit can use all of it, with no window. The match's own margin is used again only at the bet: a bet pays when the curve's probability of the side is higher than the side's price, 1 / best odds. The losers are bettors who back longshots in these leagues, as in the earlier trials.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. Reviewed in `docs/literature/football-betting-efficiency.md`. Its data end in February 2017 (sample end 2017); it was published in 2019. It fits an intercept for each season, which this trial replaces with each match's margin.
- Shin, H. S. (1991, 1993), reviewed in `docs/literature/shin-betting-odds.md`.
- `football-flb-calibration-southern-europe` and `football-flb-calibration-rolling` (this registry): the rule and the leagues.

## The exact rule

- Tickers: `I1`, `SP1`, `G1` (`football-data`).
- Price: for each match, the best pre-match odds on the home team, the draw and the away team among the individual bookmakers in football-data's files (`B365`, `1XB`, `BS`, `BW`, `GB`, `IW`, `LB`, `PS`, `SB`, `SJ`, `SO`, `SY`, `VC`, `WH`), as in the earlier trials. The implied probabilities are p = 1 / best odds.
- Margin removed: the booksum S = p_home + p_draw + p_away of the three best prices. The margin-free probability of a side is q = p / S. This is the basic normalisation, with no model of how the margin is spread.
- Fit: for each league on its own, the weighted least-squares regression of y − q on q, with weights q(1 − q), over the home and away outcomes of every completed earlier match of that league. Draws are not in the fit. The standard errors are clustered by match. This is the earlier trials' regression with q in place of p.
- Refit: every 90 calendar days (`refit_days: 90`). A league bets only when its fit has at least 1,000 matches (`min_matches: 1000`).
- Bet: one unit, 1% of the bankroll, on the home or the away team at its best price, when q + α + βq − 1.96 · SE(α + βq) > p for that side (`z_score: 1.96`). That is, the lower edge of the curve's probability of the side is above the probability that its best price pays at. Draws are not bet.
- Forecast for the scoring checks: q + α + βq for the home and the away team, the draw takes the remainder, and the three are scaled to sum to 1.
- Benchmark: `cash` (`DTB3`).
- Parameters: `min_matches: 1000`, `refit_days: 90`, `z_score: 1.96`, `unit_stake: 0.01`. All are the earlier trials'. None is tuned. No window is used.

## The result expected, and what refutes it

Expected: the curve's intercept is near zero, because the margin is no longer in it, and its slope is near the earlier trials' (Italy and Greece positive, Spain near zero). The bets move to the years with thin best-price margins, after about 2012, and to slightly longer prices than the earlier trials' 1.03 to 1.62. I expect more bets than the 730 of `football-flb-calibration-southern-europe`. My prior that they earn more than zero is weak. The earlier trials' bets lost to the closing line, and a best price with a booksum near or below 1 is likely a stale quote, which this rule will bet.

Refuted if the return per unit staked is at or below zero, if the deflated Sharpe ratio is below 0.95, if StepM doesn't reject against `cash`, if the closing line value is negative, or if the return after 2017 is at or below zero. Too few bets to meet the 1% exposure gate also refutes it.
