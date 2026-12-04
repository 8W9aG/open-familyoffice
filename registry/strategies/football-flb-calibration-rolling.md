# Football favourite–longshot calibration in Italy, Spain and Greece, on a rolling window

Draw `draw-1204075513`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration-southern-europe`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## What failed before

The family has three trials, all rejected.

- `football-flb-calibration` and `football-flb-calibration-by-division` tested England only, and placed no bets.
- `football-flb-calibration-southern-europe` ran the by-division rule on Serie A (`I1`), La Liga (`SP1`) and the Greek Super League (`G1`). It placed 730 bets on short-priced favourites and returned +3.36% per unit staked. It failed the deflated Sharpe ratio, StepM, the exposure gate (0.23% mean gross exposure), and the closing line value (−1.06%).

Its write-up found that the bias moves over time. Greece's slope fell from +0.093 before February 2017 to +0.018 after it. Spain's slope was flat before 2017 (−0.004) and appeared after it (+0.082, t = +2.46). Italy's was the same on both sides (+0.084). The rule fitted each league's curve on every earlier match, back to 2003. So in 2024 the Greek curve still carried the bias of the years before 2017 and kept betting, and the Spanish curve was held flat by the years before 2017 and never bet. The write-up said: "A causal fit on all earlier matches mixes it with the flat years before."

This trial changes only that. Each league's curve is fitted on its last 2,000 matches, not on all its earlier matches. Everything else is the earlier trial's rule.

## The claim

In Italy, Spain and Greece, an Angelini–De Angelis efficiency curve fitted on each league's last 2,000 matches at the best individual bookmaker's price follows the bias as it moves. Bets where its 95% lower edge is above zero earn more than zero per unit staked, and more after 2017 than the all-history fit's bets did.

## The mechanism

The mechanism is the earlier trial's. Bookmakers set wider margins on longshots, to guard against insiders and to profit from bettors who like longshots (Shin 1991, 1993). Where the remaining bias is larger than the best price's margin, a bet on the favourite earns α + βp per unit of probability. The losers are bettors who back longshots.

The bias is not fixed. Margins fell, more bookmakers entered the files after about 2012, and the mix of bettors in each league changed. A curve that weights a match from 2004 as much as one from 2024 measures the average bias of 20 years, not the bias today. A rolling window measures the recent bias. It pays for this with a wider band: 2,000 matches give a standard error about twice as wide as 9,000.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. Reviewed in `docs/literature/football-betting-efficiency.md`. Its data end in February 2017 (sample end 2017); it was published in 2019.
- Shin, H. S. (1991, 1993), reviewed in `docs/literature/shin-betting-odds.md`.
- `football-flb-calibration-southern-europe` (this registry): the rule, and the finding that the slopes moved after 2017.

## The exact rule

- Tickers: `I1`, `SP1`, `G1` (`football-data`).
- Price: for each match, the best pre-match odds on the home team and on the away team among the individual bookmakers in football-data's files (`B365`, `1XB`, `BS`, `BW`, `GB`, `IW`, `LB`, `PS`, `SB`, `SJ`, `SO`, `SY`, `VC`, `WH`). The implied probability is p = 1 / best odds.
- Fit: for each league on its own, the weighted least-squares regression of y − p on p, with weights p(1 − p), over the home and away outcomes of the league's last 2,000 completed matches with prices (`window_matches: 2000`). Draws are left out. The standard errors are clustered by match.
- Refit: every 90 calendar days (`refit_days: 90`). A league bets only when it has at least 1,000 matches (`min_matches: 1000`). Until it has 2,000, the window holds all its matches, as in the earlier trial.
- Bet: one unit, 1% of the bankroll, on the home or the away team at its best price, when α + βp − 1.96 · SE(α + βp) > 0 for its p (`z_score: 1.96`).
- Forecast for the scoring checks: the fitted error is added to the home and the away probabilities, the draw takes the remainder, and the three are scaled to sum to 1.
- Benchmark: `cash` (`DTB3`).
- Parameters: `min_matches: 1000`, `refit_days: 90`, `z_score: 1.96` and `unit_stake: 0.01` are the earlier trials'. `window_matches: 2000` is new. It is twice `min_matches`: about five seasons of Serie A or La Liga (380 matches a season) and seven of the Greek league. It is the only value tried.

## The result expected, and what refutes it

Expected: Greece stops betting some time after 2017, as its recent slope flattens. Spain may start betting after about 2020, once its window holds mostly matches from after 2017. Italy's bias is stable, but the wider band may stop it betting. My prior is that the unit places fewer bets than the 730 of the earlier trial, so it will fail the exposure gate again. What this trial can show is whether the bets it does place after 2017 earn more than the earlier trial's +1.2% per unit staked.

Refuted if the return per unit staked is at or below zero, if the deflated Sharpe ratio is below 0.95, if StepM doesn't reject against `cash`, if the closing line value is negative, or if the return after 2017 is at or below the earlier trial's +1.2% per unit staked. Too few bets to meet the 1% exposure gate also refutes it.
