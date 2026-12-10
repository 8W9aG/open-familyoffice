# Back the team on a losing streak

Draw: `draw-1210162021` (explore, sports betting, daily).

## In brief

- **Claim:** The odds overreact to a losing streak, so a team that lost each of its last four league matches is too long in its next match.
- **Rule:** Bet one unit at the best pre-match price on the only team of a match that lost each of its last four league matches of the season.
- **Result:** Sharpe -0.35 and -5.0% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 79.5%; rejected.

## The claim

A team that lost each of its last four league matches is too long in its next match. Bettors read a run of defeats as a crisis and back against the team, and the bookmakers shade their prices toward that view. But four results are mostly noise: much of a run of losses comes from bad luck, which does not persist. So in a match where one team lost each of its last `min_losses: 4` league matches of the season and its opponent did not, back that team to win, one unit, at the best pre-match price among the individual bookmakers. On the five divisions of the draw (E0, E2, E3, F2 and D2), the return per unit staked is above 0.

## The mechanism

People expect a run to go on (the hot-hand belief). Camerer (1989) found that the basketball point-spread market priced teams on a winning streak slightly too high and teams on a losing streak slightly too low, though not by enough to beat the bookmaker's margin. A losing streak is the most visible kind of football form: the table, the press and the manager's position all repeat it. The bettors who lose to the rule are the ones who back the streak to go on.

The counter-claim is strong. In this registry, `football-cod-overreaction` and its family, which back teams after five results below their odds, found no edge. `football-heavy-defeat-rebound`, which backs a team after one heavy defeat, was rejected. A team that loses four in a row is often simply weak, so the rule mostly backs long prices, and the favourite-longshot bias makes long prices lose more per unit staked. A streak can also be real news: injuries, a sale of players, or a manager about to be sacked.

## The sources

No paper or post found by this unit tests this rule in football. The rule is this unit's own, so its spec has no `source`.

- Camerer, C. F. (1989). "Does the basketball market believe in the 'hot hand'?" *American Economic Review* 79(5), 1257–1261. The mechanism: the betting market's response to winning and losing streaks.
- Wheatcroft, E. (2020). "Profiting from overreaction in soccer betting odds." *Journal of Quantitative Analysis in Sports* 16(3), 193–209. Overreaction to a run of results below the odds. Its literature issue is #1467.
- `football-cod-overreaction` and `football-heavy-defeat-rebound`: the nearest rules in this registry.

## What the dependency graph says

The dependency graph and the ticker reports in `docs/tickers/` have no page for the football divisions, so the graph gives no edge between them. The thesis uses no edge.

## The exact rule

- Tickers: E0, E2, E3, F2 and D2 from football-data.co.uk, on pre-closing odds.
- Recent matches: a team's league matches in the same division and season before the match date, in date order.
- Losing streak: the team lost each of its last `min_losses: 4` such matches. A team with fewer than four matches in the season so far is not on a streak.
- Bet: when exactly one of the two teams is on a losing streak, bet one unit on that team to win. When both or neither are, no bet. The draw and the other team are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `min_losses: 4`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 after the best-price margin, and a verdict of at least `candidate`.

Refuted: a return per unit staked at or below 0, or a `rejected` verdict. A loss similar to `football-heavy-defeat-rebound`'s would say that the market prices a run of defeats correctly, or too generously, in these divisions.

## The result

Rejected. Run on 2000-08-11 to 2026-05-24, 5,345 match dates, with 2,335 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -6.3% | Random bets: -8.6%; the favourite: -5.8% |
| Mean closing line value | -3.0% | 36.8% of the bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.35 | -5.0% a year, against bills' +1.9% a year |
| Max drawdown | -79.5% | — |
| Deflated Sharpe ratio | 0.041 | Level 0.95 |
| Mean gross exposure | 0.44% | Least 1% |

The claim is refuted. The bets lost 6.3% per unit staked, a little less than the bookmakers' mean margin of 7.6%. That is better than random bets on the same matches (-8.6%) and about the same as the favourite (-5.8%). So the team on a losing streak is priced about as fairly as any other bet, less the margin, and the market does not mark it down enough to pay the margin back. StepM does not reject zero, and the deflated Sharpe ratio is 0.041.

The closing line value is -3.0%, and only 36.8% of the bets beat the closing price. As with `football-heavy-defeat-rebound`, the odds move away from the team on the streak before kick-off, not toward it. The late money reads a run of four defeats as news, not as noise. The mean-odds forecast scores worse than the closing odds on log score and Brier score, as every pre-closing forecast does. This is the fifth reversal rule in this registry, after the `football-cod-overreaction` family, `football-season-start-reversion`, `football-winter-break-form` and `football-heavy-defeat-rebound`, to find that football odds do not overreact to bad results.

## What the unit had to do without

- No data on why a team lost: injuries, sales of players or a manager under pressure. A manager sacked during the streak may be part of what the closing line prices.
- Only league matches. Cup defeats do not count in a streak, and a cup win does not end one.
- One set of parameters, chosen before the test. No other value was run. The rule bets rarely (mean gross exposure 0.44%), so the bankroll figures are mostly the bill rate.

## Datasets that would help

Recorded under `wanted` in the spec: the dates of each club's manager changes, which would let the rule leave out a streak that ends in a sacking.

## Literature

The thesis cites Camerer (1989), whose literature issue is #2573. That issue also covers Badarinathi and Kochman (1994), "Does the football market believe in the 'hot hand'?" (*Atlantic Economic Journal* 22(4), 76), which asks the same question of a football betting market. Wheatcroft (2020) has an open issue, #1467.
