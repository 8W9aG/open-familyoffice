# Football favourite–longshot calibration in Italy, Spain and Greece, fitted at Pinnacle and bet at the second-best price

Draw `draw-1219082546`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration-southern-europe`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## What failed before

`football-flb-calibration-southern-europe` fitted one favourite–longshot curve for each of Serie A (`I1`), La Liga (`SP1`) and the Greek Super League (`G1`), on 1 / the best odds of up to 14 bookmakers, and bet at those best odds. It placed 730 bets and was rejected. Two of its failures come from the price that it used:

- **The bets were worse than the closing price.** The mean closing line value was −1.06%, and 41.3% of the bets beat the closing odds. The best of many quotes is often one bookmaker's slow quote, and the market had moved, or then moved, against the bet.
- **The curve had the margin in it.** The margin of the best price fell as the files added bookmakers. The curve was fitted on all the years together, so its intercept held an old, larger margin.

`football-flb-calibration-margin-free` removed the margin, but it kept the best price. 1,066 of its 4,838 bets had a booksum below 1, which are likely stale quotes, and it returned +0.84% per unit staked, not distinct from zero.

`football-flb-calibration-pinnacle-second-best` changed both parts. It fitted the curve on Pinnacle's margin-free probabilities, and it bet at the second-best price, so that two bookmakers must offer it. But it ran only in England, where Angelini and De Angelis (2019) found no profitable bias. Its 99 bets lost 14.85% per unit staked. They were mostly outsiders, because the English curves were near zero and only a long soft price made a bet.

So the family has not tested this rule where its source found the bias. This trial does that. It keeps the rule and every parameter of `football-flb-calibration-pinnacle-second-best`, and it keeps the leagues of the unit that it revises.

## The claim

In Italy, Spain and Greece, the favourite–longshot curve of each league, fitted on Pinnacle's margin-free probabilities, finds sides whose second-best bookmaker price earns more than zero per unit staked.

## The mechanism

Bookmakers set wider margins on longshots, to guard against bettors with inside information (Shin 1991, 1993). When the margin is removed in proportion, a favourite's probability stays too low, and the curve corrects it. Pinnacle sets a thin margin and moves with the market, so its price holds less noise than the best of many quotes. When two bookmakers offer more than the corrected chance pays for, the price is a real offer and not one bookmaker's error. The losers are bettors who back longshots, and the bookmakers whose favourites are priced too long.

In England the curve was flat, so the rule could only follow soft prices on outsiders. In these three leagues the paper found the bias, so the curve should lift the favourites, and the bets should be on them.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. Reviewed in `docs/literature/football-betting-efficiency.md`. Its data end in February 2017 (sample end 2017); it was published in 2019.
- Shin, H. S. (1991, 1993), reviewed in `docs/literature/shin-betting-odds.md`.
- football-data.co.uk's notes, reviewed in `docs/literature/football-data.md`: Pinnacle's pre-match odds are in the files from 2012/13, and they are "systematically out of date" from 23 July 2025.
- `football-flb-calibration-southern-europe`, `football-flb-calibration-margin-free` and `football-flb-calibration-pinnacle-second-best` (this registry): the leagues, the rule and the causes of their failure.

**Hindsight.** This trial isn't blind. The earlier trials read the same matches in these leagues, to May 2026. The ticker reports `docs/tickers/I1.md` and `docs/tickers/SP1.md` (data to 24 May 2026) also show that favourites did better than their price at Pinnacle's close. I read both before I wrote this. The rule and the leagues come from the earlier trials, not from the reports, and the deflated Sharpe ratio counts this as the family's tenth trial.

## The dependency graph

The rule uses no edge of the graph. The graph's series are not match results, so it neither agrees nor disagrees with the thesis.

## The exact rule

- Tickers: `I1`, `SP1`, `G1` (`football-data`).
- Fit: Pinnacle's pre-match home, draw and away odds (`PSH`, `PSD`, `PSA`) give p = 1 / odds. The margin-free probability of a side is q = p / S, where S is the sum of p over the three outcomes. For each league on its own, the weighted least-squares regression of y − q on q, with weights q(1 − q), over the home and away outcomes of every completed earlier match of that league with all three of Pinnacle's prices. Draws are not in the fit. The standard errors are clustered by match.
- Refit: every 90 calendar days (`refit_days: 90`). A league bets only when its fit has at least 1,000 matches (`min_matches: 1000`).
- Price of the bet: the second-highest pre-match odds on the side among the individual bookmakers that quote all three outcomes: `B365`, `1XB`, `BS`, `BW`, `GB`, `IW`, `LB`, `PS`, `SB`, `SJ`, `SO`, `SY`, `VC`, `WH`. The market summaries (`Avg`, `Max`) and the Betfair exchange are left out. When two bookmakers tie at the highest odds, the second-best price is that price. A side with fewer than two such bookmakers has no bet.
- Bet: one unit, 1% of the bankroll, on the home or the away team at the second-best price, when q + α + βq − 1.96 · SE(α + βq) > 1 / the second-best odds (`z_score: 1.96`). Draws are not bet. No bet on a match played on or after 23 July 2025, when Pinnacle's odds in the files become stale.
- Forecast for the scoring checks: q + α + βq for the home and the away team, the draw takes the remainder, and the three are scaled to sum to 1.
- Benchmark: `cash` (`DTB3`).
- Parameters: `min_matches: 1000`, `refit_days: 90`, `z_score: 1.96`, `unit_stake: 0.01`. All are the earlier trials'. None is tuned.
- Code: the module `football_flb_calibration_second_best_southern_europe` only gives this id the `step` of `football_flb_calibration_pinnacle_second_best`.

## The result expected, and what refutes it

Expected: more bets on favourites than in England, most of them in Italy, where the family's slope is steepest. The closing line value should be better than −1.06%. My prior is that the return per unit staked is small, and that the deflated Sharpe ratio stays below 0.95: the rule starts only when Pinnacle has 1,000 matches in a league, about 2015, and the second-best price pays less than the best.

Refuted if the return per unit staked is at or below zero, if the deflated Sharpe ratio is below 0.95, if StepM doesn't reject against `cash`, if the closing line value is negative, or if the return after 2017 is at or below zero.
