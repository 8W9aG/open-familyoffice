# Football favourite–longshot calibration in England, with the margin removed

Draw `draw-1208200016`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration-by-division`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## What failed before

`football-flb-calibration-by-division` fitted one efficiency curve for each of `E0`, `E1`, `E2` and `E3`, on p = 1 / best odds. It placed no bets from 2002 to 2026. Its write-up found that before 2019 the best of a few bookmakers kept a margin of several points. The fit used every earlier match. So the curve's intercept held the average margin of all the earlier years, and a match in 2024 was judged with the margin of 2005. A thin best-price margin on the day could not bring a bet, because the rule never looked at it.

`football-flb-calibration-margin-free` corrected this defect for Italy, Spain and Greece. It removes each match's margin before the fit, and compares the curve with the match's own price at the bet. It was rejected there, but it bet 4,838 times against 730. The English divisions have not been tested with the correction. This trial takes that rule with no change, and applies it to the four English divisions.

Two things are known before this test, and they are hindsight. The by-division write-up shows each English curve on all its matches, on p: the slope is small and positive in `E0` and `E2`, and negative in `E1` and `E3`. It also shows that every band of implied probability lost money at the best price over all the years. I have not seen the margin-free curves for England.

## The claim

When each match's best-price margin is removed before the fit, the favourite–longshot curve of each English division measures the bias only. A bet that this curve says pays at the match's own best price earns more than zero per unit staked.

## The mechanism

Bookmakers set wider margins on longshots, to guard against insiders and to profit from bettors who like longshots (Shin 1991, 1993). So a favourite's margin-free probability is too low. That error is a function of the fair probability. The margin is a different thing: it depends on how many bookmakers compete for the best price, and that number grew over the files. When the margin of the day is thinner than the bias, the favourite's best price pays more than its chance of winning. The losers are bettors who back longshots, and bookmakers that keep the highest price on a favourite to win customers.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. Reviewed in `docs/literature/football-betting-efficiency.md`. Its data end in February 2017 (sample end 2017); it was published in 2019. It did not find a profitable bias in England, so it is a reason to doubt this claim.
- Shin, H. S. (1991, 1993), reviewed in `docs/literature/shin-betting-odds.md`.
- `football-flb-calibration-by-division` (this registry): the divisions. `football-flb-calibration-margin-free` (this registry): the rule.

## The exact rule

- Tickers: `E0`, `E1`, `E2`, `E3` (`football-data`).
- Price: for each match, the best pre-match odds on the home team, the draw and the away team among the individual bookmakers in football-data's files (`B365`, `1XB`, `BS`, `BW`, `GB`, `IW`, `LB`, `PS`, `SB`, `SJ`, `SO`, `SY`, `VC`, `WH`). The implied probabilities are p = 1 / best odds.
- Margin removed: the booksum S = p_home + p_draw + p_away of the three best prices. The margin-free probability of a side is q = p / S.
- Fit: for each division on its own, the weighted least-squares regression of y − q on q, with weights q(1 − q), over the home and away outcomes of every completed earlier match of that division. Draws are not in the fit. The standard errors are clustered by match.
- Refit: every 90 calendar days (`refit_days: 90`). A division bets only when its fit has at least 1,000 matches (`min_matches: 1000`).
- Bet: one unit, 1% of the bankroll, on the home or the away team at its best price, when q + α + βq − 1.96 · SE(α + βq) > p for that side (`z_score: 1.96`). Draws are not bet.
- Forecast for the scoring checks: q + α + βq for the home and the away team, the draw takes the remainder, and the three are scaled to sum to 1.
- Benchmark: `cash` (`DTB3`).
- Parameters: `min_matches: 1000`, `refit_days: 90`, `z_score: 1.96`, `unit_stake: 0.01`. All are the earlier trials'. None is tuned.

## The result expected, and what refutes it

Expected: the unit places bets, unlike the two earlier English trials. Most come after about 2012, when more bookmakers make the best-price margin thin, and most are on favourites in `E0` and `E2`. My prior that they earn more than zero is weak. England's slopes on p are smaller than Italy's and Greece's, and the same rule earned only +0.84% per unit staked there (t = +0.72). A booksum near or below 1 is often a stale quote, which this rule will bet.

Refuted if the return per unit staked is at or below zero, if the deflated Sharpe ratio is below 0.95, if StepM doesn't reject against `cash`, if the closing line value is negative, or if the return after 2017 is at or below zero. No bets, or too few to meet the 1% exposure gate, also refutes it.
