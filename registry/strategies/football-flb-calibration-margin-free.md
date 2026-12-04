# Football favourite–longshot calibration in Italy, Spain and Greece, with the margin removed

Draw `draw-1204220511`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration-southern-europe`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## In brief

- **Claim:** A favourite–longshot curve fitted on margin-free probabilities in Italy, Spain and Greece finds prices where the best bookmaker's odds earn more than zero.
- **Rule:** Bet 1% on a home or away team when its league's margin-free curve gives the side a 95% lower probability above 1 / its best odds.
- **Result:** Sharpe +0.15 and +2.8% a year, against bills' +1.7% a year, from 2003 to 2026, with a drawdown of 34%; rejected.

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

## The result

The test: `scripts/backtest.py football-flb-calibration-margin-free --family`, on `I1`, `SP1` and `G1` (`football-data`), with the new module `football_flb_calibration_margin_free`. It reuses the family's fit, its clustered errors and the by-division refit, and changes only the probability fitted and the test for a bet. The unit forecast 13,985 matches with closing prices, from March 2003 to May 2026. The run also refreshed the records of the family's four earlier trials, so each record counts five trials. Their verdicts didn't change.

**Verdict label: rejected.** It placed 4,838 bets, more than six times the earlier trial's 730, and it met the exposure gate (1.52% mean gross exposure). It failed the deflated Sharpe ratio (0.471 over 5 trials), StepM, the closing line value, and the log and Brier scores against Shin's closing odds.

| Measure | Value | `football-flb-calibration-southern-europe` |
| --- | --- | --- |
| Bets | 4,838 | 730 |
| Return per unit staked | +0.84% | +3.36% |
| Random bets; the favourite | −7.80%; −2.48% | the same |
| Mean closing line value | −0.05% (49.8% of 4,183 bets beat it) | −1.06% (41.3%) |
| Bankroll, a year | +2.8% | +2.8% |
| Bills (`DTB3`), a year | +1.7% | +1.7% |
| Bankroll Sharpe ratio | +0.15 | +0.38 |
| Max drawdown | −34.5% | −8.0% |
| Mean gross exposure | 1.52% | 0.23% |
| Log score | 0.9508, against closing 0.9460 (DM `z = +5.27`) | 0.9516 |
| Brier score | 0.5641, against closing 0.5610 (DM `z = +6.12`) | 0.5645 |
| Sharpe ratio before and after 2017 | +0.23 and +0.43 (bills +2.54 and +3.39) | +1.15 and +0.82 |

The return per unit staked by league, from a replay of the same rule on the same matches, with the t-statistic of the mean. The replay gives the harness's 4,838 bets and +0.84%. The split is the harness's, at the end of 2017.

| League | Bets | Odds | To 2017 | After 2017 | All |
| --- | --- | --- | --- | --- | --- |
| `I1` | 2,897 | 1.06 to 3.60 | +2.1% (t +1.05) | +2.1% (t +1.01) | +2.1% (t +1.45) |
| `SP1` | 628 | 1.10 to 4.50 | −4.4% (t −0.92) | −10.6% (t −1.17) | −5.7% (t −1.34) |
| `G1` | 1,313 | 1.03 to 3.80 | +0.8% (t +0.33) | +2.0% (t +0.59) | +1.2% (t +0.57) |
| All | 4,838 | 1.03 to 4.50 | +0.7% (t +0.43) | +1.2% (t +0.65) | +0.8% (t +0.72) |

- **Removing the margin made the rule bet much more, but not better.** The bets moved to longer prices, up to 4.50, and to all three leagues, as the thesis expected. Spain, which never bet in the earlier trial, bet 628 times and lost 5.7% per unit staked. Bets at odds of 2.50 or more (196 of them) lost 10.5%. Bets below 1.50 earned +2.0% (t = +1.52), close to the earlier trial's short-priced favourites.
- **The intercept didn't go to zero.** I expected it near zero once the margin was removed. On all its matches, each league's margin-free curve still has a negative intercept and a positive slope, and the slope is steeper than on p: Italy α = −0.045, β = +0.117 (t = +5.85); Spain α = −0.019, β = +0.058 (t = +2.78); Greece α = −0.040, β = +0.100 (t = +4.21). The curve crosses zero at q of about 0.33 to 0.40. This is the bias itself, longshots overpriced against favourites, not the margin. My expectation confused the two.
- **The bets came where the best price was thin, and many were on stale quotes.** The bets rose from 49 in 2009 to 483 in 2014, then fell to about 150 to 260 a year after 2019. 1,066 bets had a booksum below 1, that is, best prices that together paid more than the stake whatever the result. Those returned +2.4% (t = +0.78). Bets with a booksum of 1.02 or more returned −0.0%.
- **The closing line value rose to about zero.** It was −1.06% in the earlier trial and is −0.05% here, with half the bets beating the closing price. So these bets were not worse than the later price on average, but they were not better either.
- **After the source.** The return per unit staked was +0.7% to 2017 and +1.2% after it, and the Sharpe ratio +0.23 and +0.43. Neither is near significance.

The thesis didn't hold. With the margin removed, the curve's lower edge cleared the price far more often, so the unit bet enough to meet the exposure gate. But the extra bets, at longer prices and in Spain, earned nothing, and the return of all the bets, +0.84% per unit staked (t = +0.72), is not distinct from zero. The drawdown, 34.5% against 8.0%, is the cost of the larger exposure.

With five trials, all rejected, the family shows that the favourite–longshot slope in these leagues is real (t of 2.8 to 5.9 on all the matches), but too small to beat the best individual bookmaker's price by more than noise, whether the curve is fitted on p, on a window, or on margin-free probabilities.

## What it did without

- **Executable prices.** The best of up to 14 bookmakers' quotes assumes accounts at each of them and no stake limits. Here this matters more than in the earlier trials: 1,066 bets were on best prices with a booksum below 1, which are likely stale quotes that a bookmaker would correct or refuse. The `exchange-executable-odds` entry in `wanted` covers this.
- **The paper's season intercepts.** The paper fitted one intercept for each season. A causal rule can't have the current season's intercept, so this trial used each match's margin in its place.

## Literature issues opened

None. The thesis cites only Angelini and De Angelis (2019) and Shin (1991, 1993), which `docs/literature/football-betting-efficiency.md` and `docs/literature/shin-betting-odds.md` already review.
