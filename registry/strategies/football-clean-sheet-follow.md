# Back the team that kept three clean sheets

Draw: `draw-1218193100` (revise, sports betting, weekly). It revises `football-clean-sheet-fade`.

## In brief

- **Claim:** The early odds are too long on a team that conceded no goal in each of its last three league matches.
- **Rule:** Bet one unit at the best pre-match price on the only team in a match that kept a clean sheet in each of its last three league matches of the season.
- **Result:** Sharpe -0.51 and -4.5% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 77.1%; rejected.

## The claim

The team that conceded no goal in each of its last three league matches is too long at the best pre-match price in its next match. `football-clean-sheet-fade` bet on the opponent of such a team, and lost 10.5% per unit staked. Its closing line value was -4.4%, and only 35.4% of its bets beat the closing price. So the price of the team with the run became shorter between the pre-closing odds and kick-off. The late money read the run as news. If the late money is right, the pre-closing price of the team with the run is too long, and a bet on that team at the best pre-closing price earns more than the margin costs.

## The mechanism

The pre-closing odds in football-data's files are taken some days before the match. The closing odds include what the market learns after that: team news, and the bets of informed bettors. In `football-clean-sheet-fade`, the market moved toward the team with the run in about two bets of three. A run of clean sheets can show a real change in a defence: a new goalkeeper, a new back four, or a manager who plays more defensively. The early price may not yet include this. The bettors who lose to the rule are those who back the opponent at the early price, as the rejected unit did.

The counter-claim is strong. A move of the closing line toward a side does not by itself make a bet at the early price pay: the margin is about 7.5% at the mean price, and the best price takes only part of it back. The team with the run is often the favourite, and the favourite at the best price lost 4.8% per unit staked over the same matches. `football-winning-streak-fade` and `football-goal-drought` also lost when they bet against a run, but their mirror rules were not tested here. So the result may be a smaller loss than the fade's, not a profit.

This unit is a new trial in the family of `football-clean-sheet-fade`, so its spec names `family: football-clean-sheet-fade`, and the deflated Sharpe ratio counts both trials.

## The sources

No paper or post read by this unit tests this rule in football. The rule is this unit's own, so its spec has no `source`. This run is unattended and uses no web search, so it reads only the registry and `docs/literature/`.

- `football-clean-sheet-fade`: the closing line value of its bets, which is the reason for this revision.
- Camerer, C. F. (1989). "Does the basketball market believe in the 'hot hand'?" *American Economic Review* 79(5), 1257–1261. Its literature issue is #2573.
- `docs/literature/favourite-longshot-bias.md` and `docs/literature/football-betting-efficiency.md`: the reason that a rule which backs short prices loses less than the mean margin, and the reason that a pre-closing price may lag the closing price.

## What the dependency graph says

The ticker reports in `docs/tickers/` that cover these divisions (D1 and SP1) give no edge from another series to a division's results, and P1, F2 and D2 have no report. The thesis uses no edge.

## The exact rule

- Tickers: the same divisions as `football-clean-sheet-fade`, P1, F2, D2, D1 and SP1, from football-data.co.uk, on pre-closing odds.
- Recent matches: a team's league matches in the same division and season before the match date, in date order.
- Clean-sheet run: the team conceded no goal in each of its last `min_clean: 3` such matches, home or away. A team with fewer than three matches in the season so far has no run.
- Bet: when exactly one of the two teams has a clean-sheet run, bet one unit on that team to win. When both or neither have one, no bet. The draw and the other team are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange. Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1, as in `football-heavy-defeat-rebound`.
- Benchmark: cash.
- Parameters: `min_clean: 3`, `unit_stake: 0.01`, the same as `football-clean-sheet-fade`. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 after the best-price margin, a positive mean closing line value, and a verdict of at least `candidate`.

Refuted: a return per unit staked at or below 0, or a `rejected` verdict. A positive closing line value with a loss would say that the late move toward the team with the run is real but smaller than the margin.

## The result

Rejected. Run on 2000-08-11 to 2026-05-24, 4,639 match dates, with 2,100 bets: the same matches as `football-clean-sheet-fade`, on the other side.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -7.1% | Random bets: -9.1%; the favourite: -4.8%; the fade: -10.5% |
| Mean closing line value | -1.7% | 40.8% of the 1,054 bets with closing odds beat the closing line; the fade: -4.4% and 35.4% |
| Bankroll Sharpe ratio | -0.51 | -4.5% a year, against bills' +1.9% a year |
| Max drawdown | -77.1% | — |
| Deflated Sharpe ratio | 0.004 | Level 0.95, over the family's 2 trials |
| Mean gross exposure | 0.45% | Least 1% |

The claim is refuted. The bets lost 7.1% per unit staked, which is less than the mean margin of 7.5% and less than the fade's 10.5%. But they lost more than the favourite at the best price (-4.8%), and the gain over random bets at the same prices (-9.1%) is not significant (p = 0.27). StepM does not reject a zero alpha.

The closing line value is negative on both sides of these matches: -1.7% for this rule and -4.4% for the fade. So the fade's negative closing line value did not show that the price of the team with the run became shorter by 4.4%. Most of it comes from the choice of the best price: the best price is often one bookmaker's outlier, and that bookmaker moves toward the others before kick-off, whichever side is backed. The part that differs between the two sides, about 1.4 points each way from their mean of -3.1%, is the real move toward the team with the run. It is too small to pay the margin. The mean-odds forecast scores worse than the closing odds on log score and Brier score, as every pre-closing forecast does.

The family's revision did not change the verdict of `football-clean-sheet-fade`. Its record now counts 2 trials, and its deflated Sharpe ratio fell from 0.0023 to 0.0017.

## What the unit had to do without

- No time-stamped odds. The pre-closing odds are a snapshot some days before the match, so the rule cannot bet at a time when the late move has not yet started, or measure the move against a single bookmaker's own price.
- No data on why a team kept clean sheets: a new goalkeeper or manager, or weak opponents.
- No shots or expected goals against, which would separate a run earned by allowing few chances from one earned by the opponents' poor finishing.
- One set of parameters, the fade's. No other value was run. The rule bets rarely (mean gross exposure 0.45%), so the bankroll figures are mostly the bill rate and the losses on the bets.

## Datasets that would help

Recorded under `wanted` in the spec: expected goals against for each match, as for `football-clean-sheet-fade`.

## Literature

The thesis cites no new source. Camerer (1989) has the literature issue #2573, so no new literature issue is opened.
