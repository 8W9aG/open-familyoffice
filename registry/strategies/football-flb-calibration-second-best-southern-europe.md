# Football favourite–longshot calibration in Italy, Spain and Greece, fitted at Pinnacle and bet at the second-best price

Draw `draw-1219082546`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration-southern-europe`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## In brief

- **Claim:** The favourite–longshot curves of Italy, Spain and Greece, fitted at Pinnacle, find sides whose second-best bookmaker price earns more than zero.
- **Rule:** Bet 1% on a home or away team at the second-best of 14 bookmakers' prices when the 95% lower edge of its league's Pinnacle curve is above 1 / that price.
- **Result:** Sharpe −0.07 and +1.9% a year, against bills' +2.1% a year, from 2015 to 2026, with a drawdown of 3%; rejected.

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

## The result

The test: `scripts/backtest.py football-flb-calibration-second-best-southern-europe --family`, on `I1`, `SP1` and `G1` (`football-data`). The unit forecast 10,185 matches with closing prices, from February 2015 to May 2026. The run also refreshed the records of the family's nine earlier trials, so each record counts ten trials.

**Verdict label: rejected.** It placed 60 bets, which lost 2.73% per unit staked. It failed the deflated Sharpe ratio (0.011 over 10 trials), StepM, the excess over bills, and the log and Brier scores against Shin's closing odds.

| Measure | Value | `football-flb-calibration-southern-europe` |
| --- | --- | --- |
| Bets | 60 | 730 |
| Return per unit staked | −2.73% | +3.36% |
| Random bets at the same prices; the favourite | −2.81% (the rule's p = 0.50); −3.23% | −0.31%; −3.30% |
| Mean closing line value | +0.15% (48.3% of 60 bets beat it) | −1.06% (41.3%) |
| Bankroll, a year | +1.9% (bills +2.1%) | +2.8% (bills +1.7%) |
| Bankroll Sharpe ratio | −0.07 | +0.38 |
| Max drawdown | −3.4% | −8.0% |
| Log score | 0.9508, against closing 0.9479 (DM `z = +3.17`) | 0.9516, against 0.9460 |
| Brier score | 0.5645, against closing 0.5625 (DM `z = +3.53`) | 0.5645, against 0.5610 |

The two records cover different years: this one starts in 2015, when Pinnacle has 1,000 matches in a league, and the earlier one in 2003.

A replay of the rule outside the harness gave the same 60 bets and the same return. I made these splits after the test, so they describe the bets. They are not rules to bet.

| Bets | Number | Return per unit staked (standard error) |
| --- | --- | --- |
| `I1` | 54 | −13.0% (11.5%) |
| `SP1` | 0 | — |
| `G1` | 6 | +89.8% (16.0%) |
| To 2017; after 2017 | 18; 42 | −3.8% (22.9%); −2.3% (12.8%) |
| Odds below 1.50; 1.50 to 2.50; 2.50 or more | 27; 30; 3 | −27.3% (12.8%); +10.1% (15.9%); +90.0% (97.1%) |
| Booksum of the best prices below 1; 1 or more | 26; 34 | +10.2% (19.0%); −12.6% (13.3%) |

- **The bets were on favourites, as expected, but there were few.** The median odds were 1.50, against 3.0 in England, and 54 of the 60 bets were in Italy. Milan, Inter and Juventus took 25 of them. Asking for a second bookmaker removed almost all the bets that the best price had made.
- **The slope is there, but two bookmakers seldom pay for it.** On all of Pinnacle's matches before 23 July 2025, the slope β is +0.114 in Italy (t = +4.19), +0.078 in Greece (t = +2.38) and +0.062 in Spain (t = +2.27). These fits use all the data, so they are not a test. Each intercept is negative, from −0.026 to −0.046, so the curve lifts only the strong favourites, and by a few points at most.
- **Each bet needed a soft price above Pinnacle's.** All 60 prices were above Pinnacle's own, by a median of 2.3%. William Hill gave 17 of them, Interwetten 16 and Bwin 12.
- **The closing line value rose to about zero.** It was −1.06% in the revised unit and is +0.15% here. So the price was no longer worse than the close, as the thesis expected. But a price equal to the fair close earns nothing, and neither did these bets.
- **After the source.** The 42 bets after 2017 returned −2.3% per unit, and the mean excess over bills was below zero on both sides of the split. The Sharpe ratio of +1.26 after 2017 is that of the bankroll with its bills, against the bills' +3.60.
- **Greece's six bets all won.** Six wins are too few to read as an edge.

The thesis is refuted. The return per unit staked is below zero, the DSR is below 0.95, StepM doesn't reject, and the return after 2017 is below zero. Only the closing line value met its test. But 60 bets are few: the standard error of the return is 11 points, so this trial can't exclude a small edge, or a small loss.

It shows what the earlier returns in these leagues needed. The bias is in Pinnacle's prices too, but Pinnacle's margin and the second-best price leave almost nothing to bet on. The 730 bets of the revised unit came from the single best quote, and a bettor can't count on that quote.

With ten trials, all rejected, no verdict in the family changed. The earlier trials have the same returns as before, and each deflated Sharpe ratio fell a little, because it now counts ten trials. `football-flb-calibration-southern-europe` fell from 0.373 to 0.361, and `football-flb-calibration-portugal`, the family's best, from 0.950 to 0.946.

## What it did without

- **Pinnacle's prices before 2012/13.** The files have them only from 2012, so the first fits came in February and March 2015, and in January 2017 for Greece.
- **Pinnacle's prices from 23 July 2025.** The files call them stale, so the rule bets nothing after that day.
- **Executable prices.** The second-best price is a check on stale quotes, but the files don't say whether a bookmaker would take the bet. The `exchange-executable-odds` entry in `wanted` covers this.

## Literature issues opened

None. The thesis cites Angelini and De Angelis (2019), Shin (1991, 1993) and football-data.co.uk's notes, which `docs/literature/football-betting-efficiency.md`, `docs/literature/shin-betting-odds.md` and `docs/literature/football-data.md` already review.
