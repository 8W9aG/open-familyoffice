# Back the team that lost the reverse fixture heavily

Draw `draw-1204222640`: an explore draw for a weekly strategy in the sports betting market. Its suggestions put first the divisions that no strategy uses much yet: F2, D2, E0, E3 and E2. This thesis was written before any test. The rule reads one result from months before, the season's first meeting of the two teams, and bets on the league's weekly round of matches, which is the weekly horizon. A betting strategy is replayed match by match, on match dates.

## In brief

- **Claim:** Bettors anchor on the season's first meeting of two teams, so the team that lost it by 2 goals or more is too long in the return match.
- **Rule:** Bet one unit at the best pre-match price on the team that lost the reverse fixture of the same division and season by 2 goals or more.
- **Result:** Sharpe -0.46 and -15.4% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 98.9%; rejected.

## The claim

In the second league meeting of two teams in a season, the team that lost the first meeting by two goals or more is too long. Bettors anchor on the head-to-head result, which the previews and the bookmakers' own match pages show first, and read it as news about how the two teams match up. But one result from months before says little about the two teams now. So in a match where the two teams already met in the same division and season, and one of them lost the last such meeting by `min_margin: 2` goals or more, back that team to win, one unit, at the best pre-match price among the individual bookmakers. On the five divisions of the draw (F2, D2, E0, E2 and E3), the return per unit staked is above 0.

## The mechanism

Bettors overrate salient results (the availability heuristic), and a head-to-head result is the most salient fact in a match preview. Lezana (2026) argues that bettors use mistaken heuristics in the football betting market, and finds that prices that come from them leave profit in some outcomes. The return match of a season is played at the other team's ground, often four to six months later, after transfers, injuries and changes of form. So the first result is a weak signal, and a price that leans on it is too long on the team that lost. The ones who lose to the rule are the bettors who back the earlier winner because it "beat them easily last time".

The counter-claim is strong. `football-heavy-defeat-rebound` found that the odds do not overreact to a team's last result, even a heavy defeat a week before. A result from months before is less vivid still. The team that lost a meeting by two goals is more often the weaker team, so the rule often backs the longer price, and the favourite-longshot bias makes long prices lose more per unit. The bookmakers' prices come from rating models that weigh the whole season, not one result.

## The sources

No paper or post found by this unit tests this rule. The rule is this unit's own, so its spec has no `source`.

- Lezana, B. (2026). "Fear of the Draw, Consumption and Mistaken Heuristics: Profit Opportunities in the Football Betting Market." *Journal of Sports Economics* 27(5), 548–596. The claim that bettors' heuristics leave mispricing in football odds. It does not test this rule. Its literature issue is #1590.
- `football-heavy-defeat-rebound`: the same overreaction tested on a team's last result, in this registry.
- `football-cod-overreaction`: the family of rules that bet on regression after five results below the odds.

## The exact rule

- Tickers: F2, D2, E0, E2 and E3 from football-data.co.uk, on pre-closing odds.
- Reverse fixture: the last earlier league match of the same two teams, at either ground, in the same division and season before the match date. A match with no such earlier meeting (the first meeting of the season) is not bet.
- Heavy loss: a team lost that meeting by at least `min_margin: 2` goals.
- Bet: when one team lost the reverse fixture by at least `min_margin` goals, bet one unit on that team to win. A draw or a smaller margin gets no bet. The draw and the other team are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `min_margin: 2`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: the return per unit staked is above 0, and above the return of a random bet on the same matches.

Refuted: the return per unit staked is 0 or less, or the verdict is rejected. A small positive return that the harness cannot tell from luck also does not support the claim. A mean closing line value below 0 would say that the odds move away from the earlier loser before kick-off, so the market does not overreact to the reverse fixture by kick-off.

## The result

Rejected. Run on 2000-08-11 to 2026-05-24, 5,345 match dates, with 9,340 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -3.9% | Random bets: -7.0%; the favourite at the average price: -5.0% |
| Mean closing line value | -2.4% | 38.8% of the bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.46 | -15.4% a year, against bills' +1.9% a year |
| Max drawdown | -98.9% | — |
| Deflated Sharpe ratio | 0.011 | Level 0.95 |
| Mean gross exposure | 1.75% | — |

The claim is refuted. The bets lost 3.9% per unit staked. That is less than the bookmakers' mean margin of 6.3%, less than random bets on the same matches (-7.0%) and less than the favourite (-5.0%). So the team that lost the reverse fixture heavily is priced a little long, by about 2 to 3 points of the margin, but not by enough to beat the margin. StepM does not reject zero, the excess over cash is below 0, and the deflated Sharpe ratio is 0.011.

The closing line value is -2.4%, and only 38.8% of the bets beat the closing price. So the odds move away from the earlier loser before kick-off, not toward it: the late money does not correct an anchor on the head-to-head result. The mean-odds forecast scores worse than the closing odds on log score (1.029 against 1.025) and Brier score (0.618 against 0.615), as every pre-closing forecast does. With `football-heavy-defeat-rebound`, this is the second rule in this registry to find that football odds do not overreact to one heavy loss, whether last week's or the reverse fixture's.

## What the unit had to do without

- No data on why the first meeting was lost heavily: red cards, injuries or a weakened side. football-data's files give cards only for some top divisions.
- Only league matches. A cup meeting of the same two teams is not seen.
- No data on what the previews and the bookmakers showed bettors before each match, so the anchor itself is not measured.
- One set of parameters, chosen before the test. No other value was run.

## Datasets that would help

None is recorded under `wanted`. The return is above random, but its closing line value is below 0, so no dataset named here would likely turn the rule into an edge after the margin.

## Literature

The thesis cites Lezana (2026), whose literature issue is #1590. No new issue was opened.
