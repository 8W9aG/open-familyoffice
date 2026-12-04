# Football favourite–longshot calibration in Italy, Spain and Greece, on a rolling window

Draw `draw-1204075513`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration-southern-europe`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## In brief

- **Claim:** A favourite–longshot curve fitted on each league's last 2,000 matches follows the bias as it moves in Italy, Spain and Greece, and its bets earn more than zero.
- **Rule:** Bet 1% on a home or away team when its league's rolling-window efficiency curve has a 95% lower edge above zero.
- **Result:** Sharpe +0.22 and +2.2% a year, against bills' +1.7% a year, from 2003 to 2026, with a drawdown of 10%; rejected.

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

## The result

The test: `scripts/backtest.py football-flb-calibration-rolling --family`, on `I1`, `SP1` and `G1` (`football-data`), with the new module `football_flb_calibration_rolling`. It reuses the by-division prices, band and forecast, and fits each league's curve on its last `window_matches` matches. The unit forecast 13,985 matches with closing prices, from March 2003 to May 2026. The run also refreshed the records of the family's three earlier trials, so each record counts four trials. Their verdicts didn't change.

**Verdict label: rejected.** It placed 325 bets, fewer than the earlier trial's 730. It failed the deflated Sharpe ratio (0.595 over 4 trials), StepM, the position check (0.10% mean gross exposure, against a least of 1%), the closing line value, and the log and Brier scores against Shin's closing odds.

| Measure | Value | Earlier trial (all matches) |
| --- | --- | --- |
| Bets | 325 | 730 |
| Return per unit staked | +3.21% | +3.36% |
| Random bets; the favourite | −7.80%; −2.48% | the same |
| Mean closing line value | −0.88% (41.8% of 297 bets beat it) | −1.06% (41.3%) |
| Bankroll, a year | +2.2% | +2.8% |
| Bills (`DTB3`), a year | +1.7% | +1.7% |
| Bankroll Sharpe ratio | +0.22 | +0.38 |
| Max drawdown | −9.8% | −8.0% |
| Log score | 0.9512, against closing 0.9460 (DM `z = +5.41`) | 0.9516 |
| Brier score | 0.5642, against closing 0.5610 (DM `z = +6.29`) | 0.5645 |
| Sharpe ratio before and after 2017 | +1.49 and +0.80 (bills +2.54 and +3.39) | +1.15 and +0.82 |

The return per unit staked by league, from a replay of the same rule on the same matches, with the t-statistic of the mean. The replay gives the harness's 325 bets and +3.21%. With no window, the same replay gives the earlier trial's 730 bets and +3.36%.

| League | Bets | Dates of the bets | To 2017 | After 2017 | All |
| --- | --- | --- | --- | --- | --- |
| `I1` | 145 | Nov 2013 to May 2022 | −5.0% (36 bets) | −5.8% (t −0.95) | −5.6% (t −1.07) |
| `SP1` | 115 | 2013, and Nov 2024 to May 2026 | +17.2% (33 bets) | +8.6% (t +1.46) | +11.1% (t +2.47) |
| `G1` | 65 | Jan 2010 to Mar 2020 | +10.6% (t +2.49) | −44.5% (2 bets) | +8.9% (t +1.99) |
| All | 325 | Jan 2010 to May 2026 | +8.0% (t +2.15) | −0.0% (t −0.01) | +3.2% (t +1.08) |

- **The window moved the bets as the thesis expected.** Greece's curve stopped clearing zero after April 2016, except for one day in 2020. Its bets after 2017 fell from 130 to 2. Spain started to bet in November 2024, when its window held mostly matches from after 2017. Its 82 bets since then returned +8.6% per unit staked (t = +1.46).
- **But Italy turned from a small gain to a loss.** With all its matches, Italy's curve cleared zero only from September 2014, and its bets returned +0.8%. With 2,000 matches, its band cleared zero in other years, from 2013 to 2022, and its 145 bets returned −5.6%. The narrower sample found an edge in Italy that wasn't there.
- **After the source, the return was zero.** The bets after 2017 returned −0.0% per unit staked, below the earlier trial's +1.2%. This is the thesis's refutation clause. Spain's gain after 2024 and Italy's loss cancel.
- **The prices were still worse than the closing prices.** The closing line value is −0.88%, and only 41.8% of bets beat the closing odds.
- **The deflated Sharpe ratio rose with more trials.** The DSR measures a Sharpe ratio against the best Sharpe ratio that luck gives, from the variance of the family's Sharpe ratios. The two English trials placed no bets. So this trial and the southern-Europe trial are the family's only trials with Sharpe ratios, and these are close (+0.22 and +0.38 a year). Their variance is small, so the bar is low. This is why the southern-Europe trial's DSR rose from 0.000 over 3 trials to 0.831 over 4. Neither reaches 0.95, and the verdicts don't change.

The thesis didn't hold. The rolling window did follow the bias: it stopped betting in Greece when the bias there shrank, and it started betting in Spain when the bias there appeared. But a curve on 2,000 matches is noisy enough to find false edges, as in Italy. The bets after 2017 earned nothing, and the unit held too little to meet the exposure gate.

With four trials, all rejected, the family shows that the favourite–longshot bias in these leagues is real but small and moves over time. At the best individual bookmaker's price, a causal curve on either all the history or the recent history doesn't turn it into a return above bills.

## What it did without

- **Executable prices.** As in the earlier trial, the best of up to 14 bookmakers' quotes assumes accounts at each of them and no stake limits. The earlier trial's `exchange-executable-odds` entry in `wanted` covers this, and applies here too.
- **A second window.** One window, 2,000 matches, was tried. A search over windows would add trials to the family and would fit the window to Spain's recent bets.

## Literature issues opened

None. The thesis cites only Angelini and De Angelis (2019) and Shin (1991, 1993), which `docs/literature/football-betting-efficiency.md` and `docs/literature/shin-betting-odds.md` already review.
