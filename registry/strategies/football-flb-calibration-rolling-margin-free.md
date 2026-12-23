# Football favourite–longshot calibration in Italy, Spain and Greece, margin-free on a rolling window

Draw `draw-1223003631`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration-rolling`. I wrote this thesis before any test. It is the eleventh trial in that unit's family (`family: football-flb-calibration`).

## What failed before

The family contains ten trials, all rejected. Two of them test separate fixes to `football-flb-calibration-southern-europe` on Serie A (`I1`), La Liga (`SP1`) and the Greek Super League (`G1`). Neither fixes both flaws at once.

- `football-flb-calibration-rolling` fitted each league's Angelini–De Angelis curve on its last 2,000 matches, using raw implied probabilities `p = 1 / best odds`. The rolling window tracked the moving bias: Greece stopped betting after 2017 and Spain started in November 2024. Yet raw `p` kept each match's bookmaker margin inside the intercept. As the files added bookmakers and margins shrank, the intercept mixed margin changes with the bias. Italy lost 5.6% over 145 bets, post-2017 bets returned −0.0%, and the unit placed only 325 bets.
- `football-flb-calibration-margin-free` removed each match's best-price margin before the fit (`q = p / S`), so the curve measured the bias alone. It placed 4,838 bets and met the 1% exposure gate. Yet it fitted on every earlier match back to 2003. That all-history fit kept betting on Greece's pre-2017 bias and Spain's flat pre-2017 history, leaving a +0.84% return per unit staked and a −34.5% drawdown.

This trial combines both ideas with no new parameters. It removes each match's best-price margin before the fit, and it fits each league's curve on its last 2,000 matches.

## The claim

In Italy, Spain and Greece, a margin-free Angelini–De Angelis curve on each league's last 2,000 matches tracks moving bias without absorbing margin shifts. Home and away bets at the best individual bookmaker's price where the 95% lower edge exceeds `1 / best odds` earn above zero per unit staked. They also beat `football-flb-calibration-rolling`'s −0.0% after 2017.

## The mechanism

Bookmakers set wider margins on longshots to guard against insiders and to profit from longshot bettors (Shin 1991, 1993). Removing each match's overround proportionally (`q = p / S`) leaves the favourite–longshot distortion in `y − q` while stripping out changes in bookmaker count and average margin.

The strength of that distortion still shifts over time as league competitiveness and bettor mixes change. A 2,000-match rolling window drops stale regimes from five to seven seasons earlier. A league then stops betting when its bias flattens and starts when a bias appears. A bet pays when the recent bias exceeds the match's own best-price margin. The losers are bettors who back longshots in these leagues.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. `docs/literature/football-betting-efficiency.md` reviews it. Its data end in February 2017 (sample end 2017), and the journal published it in 2019.
- Shin, H. S. (1991, 1993). `docs/literature/shin-betting-odds.md` reviews both papers.
- `football-flb-calibration-rolling` and `football-flb-calibration-margin-free` (this registry): the rolling window, the margin-free transformation, and the diagnostics of their failures.

**Hindsight.** This trial is not blind. Earlier family trials read the same matches in `I1`, `SP1` and `G1` through May 2026. I also read section 4 of `docs/tickers/I1.md` and `docs/tickers/SP1.md` (`data_through: 2026-05-24`), which report flat-bet calibration buckets at Pinnacle's close. The rule and every parameter come from the two earlier family trials, not from those reports. The deflated Sharpe ratio counts this as the family's eleventh trial.

## What the dependency graph says

Nothing. `registry/graphs/all.json` has no edge into or out of `I1`, `SP1` or `G1` (`docs/tickers/I1.md` and `docs/tickers/SP1.md`, section 4). The graph reads daily bar series, and football match tables are not daily bars. The rule uses no graph edge, so the graph neither agrees nor disagrees with this thesis.

## The exact rule

- Tickers: `I1`, `SP1`, `G1` (`football-data`).
- Price: for each match, the best pre-match odds on the home team, the draw and the away team among the 14 individual bookmakers in `football-data` (`B365`, `1XB`, `BS`, `BW`, `GB`, `IW`, `LB`, `PS`, `SB`, `SJ`, `SO`, `SY`, `VC`, `WH`). Implied probabilities are `p = 1 / best odds`.
- Margin removal: `S = p_home + p_draw + p_away` across the three best prices, and `q = p / S` for the home and away sides.
- Fit: for each league separately, weighted least squares of `y − q` on `q` with weights `q(1 − q)` and match-clustered standard errors. The fit uses home and away outcomes from the league's last 2,000 completed matches with prices (`window_matches: 2000`), and omits draws.
- Refit: every 90 calendar days (`refit_days: 90`). A league bets only once it has at least 1,000 matches (`min_matches: 1000`). Between 1,000 and 2,000 matches, the window holds all available matches of that league.
- Bet: one unit, 1% of the bankroll, on the home or away team at its best price when `q + α + βq − 1.96 · SE(α + βq) > p` (`z_score: 1.96`). The rule omits draws.
- Forecast for the scoring checks: `q + α + βq` for home and away, the remainder for the draw, floored at `1e-4` and scaled to sum to 1.
- Benchmark: `cash` (`DTB3`).
- Parameters: `min_matches: 1000`, `refit_days: 90`, `z_score: 1.96`, `unit_stake: 0.01`, `window_matches: 2000`. Every parameter matches `football-flb-calibration-rolling` unchanged.

## The result expected, and what refutes it

Expected: removing the margin raises bet count well above `football-flb-calibration-rolling`'s 325, while the 2,000-match window trims `football-flb-calibration-margin-free`'s 4,838 bets and reduces drawdown. Greece should bet less after 2017 as its slope flattens, and Spain should shift bets to after 2020. My prior that the net edge clears all gates is weak. Earlier margin-free trials still took stale best-price quotes (booksum below 1) and lost to or tied the closing line. A 2,000-match window also widens standard errors relative to an all-history fit.

Refuted if the return per unit staked is at or below zero, or if the deflated Sharpe ratio over 11 trials is below 0.95. Also refuted if StepM fails to reject against `cash`, or if the mean closing line value is negative. A post-2017 return per unit staked at or below `football-flb-calibration-rolling`'s −0.0% also refutes it.
