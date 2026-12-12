# Fade the team on a winning streak

Draw: `draw-1212193017` (explore, sports betting, daily). The draw suggested the divisions that no strategy uses much yet: P1, F2, D1, D2 and SP2. This thesis was written before any test.

This unit is the other half of the test that `football-losing-streak` started. That unit backed a team that lost each of its last four league matches, after Camerer (1989), and it was rejected. Camerer's finding has two sides: the market priced teams on a losing streak slightly too low, and teams on a winning streak slightly too high. This unit bets the second side. It reads the same streak with the opposite sign, from the same source, so it is a new trial in the family of `football-losing-streak` (`family: football-losing-streak`), not a separate idea. The family's deflated Sharpe ratio counts both trials.

## In brief

- **Claim:** The odds overrate a team that won each of its last four league matches, so its opponent is too long.
- **Rule:** Bet one unit at the best pre-match price on the opponent of the only team in a match that won each of its last four league matches of the season.
- **Result:** Sharpe -0.38 and -6.8% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 90.0%; rejected.

## The claim

A team that won each of its last four league matches is too short in its next match, so its opponent is too long. In a match where exactly one team won each of its last `min_wins: 4` league matches of the season, back the other team to win, one unit, at the best pre-match price among the individual bookmakers. On the five divisions of the draw (P1, F2, D1, D2 and SP2), the return per unit staked is above 0.

## The mechanism

People expect a run to go on (the hot-hand belief). A winning streak is in plain view in the table and the press, and casual bettors back the team in form. A bookmaker who balances its book, or who shades prices toward what its customers want, then makes the team on the streak too short. Four wins are partly luck, and luck does not persist, so the team's next result reverts toward its true strength. The bettors who lose to the rule are the ones who back the streak to go on.

The counter-claim is strong. `football-losing-streak` lost 6.3% a unit, which says that the market did not underrate a run of defeats in E0, E2, E3, F2 and D2. `football-heavy-win-fade`, which backed the opponent of a team that won its previous match by three goals or more, lost 13.7% a year and was rejected. The opponent of a team on a winning streak is often the underdog, and the favourite-longshot bias makes long prices lose more per unit staked. A streak can also be real news: a new manager, a signing or a fit squad.

## The sources

- Camerer, C. F. (1989). "Does the basketball market believe in the 'hot hand'?" *American Economic Review* 79(5), 1257–1261. The mechanism: the point-spread market priced winning streaks slightly too high and losing streaks slightly too low, though not by enough to beat the bookmaker's margin. The paper is about basketball, not football, and this unit does not have the paper's own text, so the spec gives no `sample_end` or `published` date for it. Its literature issue is #2573, which is open.
- `football-losing-streak` and `football-heavy-win-fade`: the nearest rules in this registry, and both rejected.
- `docs/literature/favourite-longshot-bias.md`: why bets on long prices lose more per unit.

The rule is this unit's own. No source gives its parameters, so the spec has no `source`.

## What the dependency graph says

The dependency graph has no edge between football divisions or from any series to a match result. D1's report (`docs/tickers/D1.md`, section 4) describes calibration at Pinnacle's close, not a predictive edge from form. P1, F2, D2 and SP2 have no report. The thesis uses no edge.

## The exact rule

- Tickers: P1, F2, D1, D2 and SP2 from football-data.co.uk, on pre-closing odds.
- Recent matches: a team's league matches in the same division and season before the match date, in date order.
- Winning streak: the team won each of its last `min_wins: 4` such matches. A draw or a loss ends the streak. A team with fewer than four matches in the season so far is not on a streak.
- Bet: when exactly one of the two teams is on a winning streak, bet one unit on the other team to win. When both or neither are, no bet. The draw and the team on the streak are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `min_wins: 4`, `unit_stake: 0.01`. Four is the length that `football-losing-streak` used, so it is not chosen on these data. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 after the best-price margin, and a verdict of at least `candidate`.

Refuted: a return per unit staked at or below 0, or a `rejected` verdict. A return per unit below the random-bet return would say that the market prices a winning streak correctly or too generously, and that the longshot side the rule backs pays the favourite-longshot bias.

## The result

Rejected. `uv run python scripts/backtest.py football-winning-streak-fade --family`, with the parameters above, ran on 2000-08-11 to 2026-05-31: 4,930 match dates and 1,951 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -9.5% | Random bets: -9.3%; the favourite: -5.7% |
| Mean margin at the best price | 7.9% | — |
| Mean closing line value | -3.9% | 37.2% of the bets beat the closing line |
| Bankroll Sharpe ratio | -0.38 | -6.8% a year, against bills' +1.9% a year |
| Max drawdown | -90.0% | — |
| Deflated Sharpe ratio | 0.025 | Level 0.95, over the family's 2 trials |
| Exposure null p-value | 0.52 | The bets did no better than random bets at the same times |

The thesis did not hold. Both refutation tests failed: the return per unit staked is below 0, and the verdict is `rejected`. The bets lost 9.5% a unit, about what random bets on the same dates lost (9.3%), and more than flat bets on the favourite (5.7%). So the winning streak added nothing to the price: the opponent of a team in form was not too long. The mean closing line value is -3.9%, so the price of the opponent lengthened further before kickoff. The market moved toward the team on the streak, not away from it. The loss beyond the favourite's is what the favourite-longshot bias predicts for a rule that backs the weaker side.

The rule has no `source`, so the harness reports no after-the-source check.

With `football-losing-streak`, the family has now bet both sides of Camerer's (1989) finding in football: the team on a losing streak, and the opponent of the team on a winning streak. Each lost about what random bets lose. The 1X2 price holds a four-match run of results in either direction. The rerun of the family gives `football-losing-streak` two trials; its deflated Sharpe ratio falls from 0.036 to 0.032, and its verdict stays rejected.

## What the unit did without

- No team news: a streak that comes with a new manager or a signing is real information, and the rule can't tell it from luck.
- Only goals and odds: football-data's files for these divisions have no shots or expected goals, which would separate a streak earned by play from one earned by luck.

## Literature

Camerer (1989) is issue #2573, which is open. No new source was read: this was an unattended run, built from the registry and `docs/literature/` only.
