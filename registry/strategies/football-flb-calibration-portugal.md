# Football favourite–longshot calibration in Portugal, with the margin removed

Draw `draw-1211025823`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## In brief

- **Claim:** The margin-free favourite–longshot curve of the Portuguese league finds best prices on home and away teams that earn more than zero.
- **Rule:** Bet 1% on a home or away team in `P1` when the 95% lower edge of its margin-free curve is above 1 / best odds.
- **Result:** Sharpe +0.81 and +6.1% a year, against bills' +1.7% a year, from 2003 to 2026, with a drawdown of 12%; rejected.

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

## The result

The test: `scripts/backtest.py football-flb-calibration-portugal --family`, on `P1` (`football-data`). Its module gives the unit's id the `step` of `football_flb_calibration_margin_free`, with no change. `P1` was pulled for this trial, for the seasons 1994/95 to 2025/26, and uploaded to the Volume as `matches/P1.jsonl`. Its files have pre-match odds from 2000/01. The fit reached 1,000 matches in November 2003. The unit forecast 4,148 matches with closing prices. The run also refreshed the records of the family's seven earlier trials, so each record counts eight trials. Their verdicts didn't change.

**Verdict label: rejected.** It is the first trial of the family to pass the deflated Sharpe ratio (0.977 over 8 trials, against a level of 0.95) and StepM against `cash`. It also passed the random-bet and favourite benchmarks (p = 0.001) and the pool-candidate check. It failed the position check (0.56% mean gross exposure, against a least of 1%), the closing line value (−0.68%), and the log and Brier scores against Shin's closing odds, though neither score's difference is significant (DM `z = +1.84` and `+0.70`).

| Measure | Value | `football-flb-calibration-margin-free` (`I1`, `SP1`, `G1`) |
| --- | --- | --- |
| Bets | 1,530 | 4,838 |
| Return per unit staked | +6.45% | +0.84% |
| Random bets at the same prices; the favourite | −3.49%; −3.37% | −7.80%; −2.48% |
| Mean closing line value | −0.68% (45.4% of 1,453 bets beat it) | −0.05% (49.8%) |
| Bankroll, a year | +6.1% | +2.8% |
| Bills (`DTB3`), a year | +1.7% | +1.7% |
| Bankroll Sharpe ratio | +0.80 | +0.15 |
| Max drawdown | −12.1% | −34.5% |
| Mean gross exposure | 0.56% | 1.52% |
| Deflated Sharpe ratio | 0.977 (8 trials) | 0.143 (8 trials) |
| Log score | 0.9238, against closing 0.9181 (DM `z = +1.84`) | 0.9508, against 0.9460 |
| Brier score | 0.5427, against closing 0.5420 (DM `z = +0.70`) | 0.5641, against 0.5610 |
| Sharpe ratio to 2017 and after it | +0.84 and +1.46 | +0.23 and +0.43 |

The return per unit staked, from a replay of the same rule on the same matches, with the t-statistic of the mean. The replay gives the harness's 1,530 bets and +6.45%. I made these splits after the test, so they describe the bets. They are not rules to bet.

| Bets | Number | Return per unit staked |
| --- | --- | --- |
| All | 1,530 | +6.45% (t +3.93) |
| To 2017; after 2017 | 652; 878 | +5.85% (t +2.23); +6.90% (t +3.30) |
| Home; away | 980; 550 | +7.06% (t +3.60); +5.37% (t +1.83) |
| Odds below 1.50; 1.50 to 2.50; 2.50 or more | 1,001; 523; 6 | +5.34% (t +3.39); +8.35% (t +2.27); +25.8% (t +0.46) |
| Booksum below 1; 1 to 1.02; 1.02 or more | 115; 605; 810 | +21.7% (t +2.81); +5.51% (t +1.94); +4.99% (t +2.54) |

- **Portugal has the steepest margin-free slope of the family.** On all its matches, α = −0.048 and β = +0.131 (t = +6.17, 7,417 home and away observations). Italy's is +0.117 (t = +5.85) and Greece's +0.100. These fits use all the data, so they are not a test.
- **It is a bet on the large clubs.** Porto (383 bets), Benfica (377), Sporting (317) and Braga (219) took 84% of the bets. The prices were 1.08 to 2.70, and two thirds were below 1.50. Interwetten (459) and Pinnacle (352) gave the best price most often.
- **The bets begin about 2010 and continue.** The rule placed 1 to 14 bets a year to 2010, 61 to 132 a year from 2012 to 2024, and 66 in 2025. Unlike England's margin-free trial, it did not stop after 2019.
- **The return does not rest on stale quotes.** Best prices with a booksum below 1 returned the most, +21.7%, but they are only 115 bets. The 810 bets with a booksum of 1.02 or more, which no bettor could read as an arbitrage, returned +4.99% (t = +2.54).
- **The closing line disagrees.** The bets' prices were 0.68% worse than Shin's closing odds on average, and only 45.4% beat the closing line. So the price moved against these bets after the bet, yet they won. The bias that the rule bets on is also in the closing price. A closing-line check measures whether a bettor knew more than the later market, and this rule does not claim to. But a negative closing line value is in the thesis's refutation clause.
- **After the source.** The Sharpe ratio was +0.84 to 2017 and +1.46 after it. The mean excess over bills was +0.023% a period before and +0.056% after it. The edge did not fall after Angelini and De Angelis's sample end.

The thesis held in part. The margin-free curve found bets in Portugal, as the paper's significant slope suggested. The bets earned +6.45% per unit staked, more than any earlier trial, and they passed the deflated Sharpe ratio and StepM over eight trials. The return held after 2017 and at booksums that are not stale. But the thesis named two other refutations, and both occurred: the 1% exposure gate failed (0.56%), and the closing line value was negative. So the claim is refuted on its own terms.

This is the family's strongest result. Of the leagues that the family tested at the best prices, the two with the largest slopes, Portugal and Italy, earn the most. A revision could increase the stake so that the exposure gate passes. But that is a change in sizing, not in the signal, and it must count as a new trial.

## What it did without

- **Executable prices.** The best of up to 14 bookmakers' quotes assumes accounts at each and no stake limits. Bookmakers limit winning bettors, and a Portuguese league favourite at Interwetten may not take a large stake. The `exchange-executable-odds` entry in `wanted` covers this.
- **The paper's season intercepts.** The paper fitted one intercept for each season. A causal rule can't have the current season's intercept, so this trial used each match's margin in its place, as `football-flb-calibration-margin-free` did.
- **A longer history of Pinnacle's closing prices.** The closing line value covers only bets with a closing price, mostly from 2012/13.

## Literature issues opened

None. The thesis cites only Angelini and De Angelis (2019) and Shin (1991, 1993), which `docs/literature/football-betting-efficiency.md` and `docs/literature/shin-betting-odds.md` already review.

## Note, 2026-12-15: protocol version 12

From 2026-12-15 (#3123), the verdict's position check judges a discrete event run on its bets or filled orders, not on its mean gross exposure. One bet or filled order passes it. The DSR, StepM and the excess check still read the run's excess over the bills. On the rerun, the rule placed 1,530 bets, with a mean gross exposure of 0.56%. Its returns are the same as before. The position check was its only failed check, so the verdict moves from "rejected" to "paper trade". #3169 is its paper.

## Note, 2026-12-17: a ninth trial in the family

`football-flb-calibration-pinnacle-second-best` (`draw-1217160852`) is the ninth trial of the family `football-flb-calibration`. The rerun of the family with it gives this unit the same returns, but its deflated Sharpe ratio now counts nine trials, not eight. It fell from 0.980 to 0.9495, just below the level of 0.95. That was the only check that changed, so the verdict moves from "paper trade" to "rejected". The paper trade on The Odds API's prices (#3252) is not stopped by this note: the maintainer decides whether it goes on.

## Note, 2026-12-23: a twelfth trial in the family

`football-flb-calibration-quadratic` (`draw-1223020106`) is the twelfth trial of the family `football-flb-calibration`. The family rerun gives this unit the same returns, while its deflated Sharpe ratio over twelve trials rises from 0.949 to 0.951, clearing the 0.95 level. That is the only check that changed, so the verdict moves from "rejected" back to "paper trade". Its paper (`papers/football-flb-calibration-portugal/`, #3169) already exists.

## Note, 2026-12-23: a thirteenth trial in the family

`football-flb-calibration-quadratic-pooled` (`draw-1223045527`) is the thirteenth trial of the family `football-flb-calibration`. The family rerun gives this unit the same returns, but its deflated Sharpe ratio now counts thirteen trials. It fell from 0.951 to 0.940, below the level of 0.95. That is the only check that changed, so the verdict moves from "paper trade" to "rejected". The unit went back to `prelive` on 2026-12-23, because a rejected strategy that no live portfolio holds isn't paper traded (#3942). Its paper record stays.
