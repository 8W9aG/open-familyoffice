# Back the home favourite that lost the reverse fixture heavily away

## In brief

- **Claim:** Bettors anchor on a heavy away loss in the season's first meeting, so a home favourite in the return match is too long.
- **Rule:** Bet one unit at the best pre-match price on the home team when it lost the reverse fixture by 2 goals or more and its price is 2.0 or less.
- **Result:** Sharpe -0.18 and +0.6% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 26.5%; rejected.

## What failed in the earlier units

`football-reverse-fixture-revenge` backed every team that lost the reverse fixture of the same division and season by 2 goals or more. It lost 3.9% per unit staked over 9,340 bets, from 2000 to 2026, and was rejected. Its bets were often on the weaker team, at long prices, where the favourite-longshot bias puts most of the bookmakers' margin.

`football-reverse-fixture-revenge-favourites` kept only the bets at a best price of 2.0 or less. The loss per unit staked fell to 1.9% over 1,238 bets, and the bets beat price-matched random bets by 2.9 points (p = 0.118). But the return stayed below 0, and the mean closing line value stayed below 0 (-1.0%). The unit was rejected. The rule still mixed two kinds of bet: a favourite that lost the first meeting at home, and a favourite that lost it away.

## The claim

The anchor on the reverse fixture is worth most where the heavy loss tells least about the two teams: a loss at the opponent's ground. In a double round-robin league, a team that plays the return match at home played the reverse fixture away. So keep only the favourites unit's bets on the home team. On the five divisions of the earlier units (F2, D2, E0, E2 and E3), the return per unit staked of these bets is above 0.

## The mechanism

Home advantage is worth about half a goal a match in these divisions. A loss by 2 goals away is thus a smaller fault than a loss by 2 goals at home, and the return match moves the venue advantage to the other team. A bettor who anchors on the score of the first meeting and does not correct for the venue leans against the team that lost it, most of all when that team is now at home. A home favourite also has a small share of the bookmakers' margin, because the favourite-longshot bias puts the margin on long prices. The ones who lose to the rule are the bettors who back the away team because it "won easily last time".

The counter-claim is strong. Both earlier units had a mean closing line value below 0: the odds moved away from the earlier loser before kick-off. `football-heavy-defeat-rebound` found no overreaction to last week's heavy defeat. And bookmakers price from rating models that weigh the whole season and the venue, not one result.

## The sources

No paper or post found by this unit tests this rule. The rule is this unit's own, so its spec has no `source`.

- Lezana, B. (2026). "Fear of the Draw, Consumption and Mistaken Heuristics: Profit Opportunities in the Football Betting Market." *Journal of Sports Economics* 27(5), 548–596. The claim that bettors' heuristics leave mispricing in football odds. It does not test this rule. Its literature issue is #1590.
- `football-reverse-fixture-revenge` and `football-reverse-fixture-revenge-favourites`: the earlier units of this family, in this registry.

## What the dependency graph says

The dependency graph links price series. It has no edges for football match odds, and none of the five divisions has a ticker report in `docs/tickers/`. The rule uses no graph edge.

## The exact rule

- Tickers: F2, D2, E0, E2 and E3 from football-data.co.uk, on pre-closing odds.
- Reverse fixture: the last earlier league match of the same two teams, at either ground, in the same division and season before the match date. A match with no such earlier meeting is not bet. In these double round-robin divisions, the reverse fixture of a home match was played at the opponent's ground.
- Heavy loss: a team lost that meeting by at least `min_margin: 2` goals.
- Bet: when the home team lost the reverse fixture by at least `min_margin` goals, and its best pre-match price is at most `max_odds: 2.0`, bet one unit on the home team to win. Otherwise no bet. The draw and the away team are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the earlier units. Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1, as in the earlier units.
- Benchmark: cash.
- Parameters: `min_margin: 2`, `max_odds: 2.0`, `unit_stake: 0.01`, all from the earlier units. The only change is the home side. No other value is run.

## The result expected, and what refutes it

Expected: the return per unit staked is above 0, and above the return of price-matched random bets.

Refuted: the return per unit staked is 0 or less, or the verdict is rejected. A small positive return that the harness cannot tell from luck also does not support the claim. A mean closing line value below 0 would say again that the odds move away from the earlier loser before kick-off.

## The result

Rejected. Run on 2000-08-11 to 2026-05-24, 5,345 match dates, with 1,184 bets at prices from 1.11 to 2.00.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -2.4% | Price-matched random bets: -4.8% (p = 0.177); the favourite: -5.8% |
| Mean closing line value | -1.1% | 42.6% of the 458 bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.18 | +0.6% a year, against bills' +1.9% a year |
| Max drawdown | -26.5% | — |
| Deflated Sharpe ratio | 0.048 | Level 0.95, over 3 trials |
| Mean gross exposure | 0.22% | Under the least of 1% |

The claim is refuted. The return per unit staked is -2.4%, below 0 and below the favourites unit's -1.9%. The rule kept 1,184 of that unit's 1,238 bets. A favourite at a price of 2.0 or less that lost the reverse fixture heavily is nearly always the home team in the return match, so the venue split removes almost nothing. The 54 bets that it removed, on away favourites, did better than the rest. The bets beat price-matched random bets by 2.4 points, but the harness cannot tell that from luck (p = 0.177), and the return is far below the mean margin of 7.6%. StepM does not reject zero, the excess over cash is below 0, and the deflated Sharpe ratio is 0.048.

The closing line value is again below 0, at -1.1%. So the odds move away from the earlier loser before kick-off, also when it is the home favourite. The mean-odds forecast scores worse than the closing odds on log score (1.029 against 1.025) and Brier score (0.618 against 0.615), as in the earlier units.

The family now has three trials, so the records of the two earlier units were rerun to count all three. Their verdicts stay rejected.

Over three trials, this family finds that the team that lost the reverse fixture heavily is priced about 2 to 3 points longer than random bets at the same prices, but never by enough to beat the bookmakers' margin. And the late money moves against it. A fourth trial on these divisions and prices is not likely to change that.

## What the unit had to do without

- A real split. Almost all the favourites unit's bets were on home teams, so the venue condition had little to remove. This was not known before the test.
- Few bets. The bankroll is in the market on 16% of match dates, and its mean exposure is under the harness's least of 1%.
- No data on why the first meeting was lost heavily: red cards, injuries or a weakened side.
- Only league matches. A cup meeting of the same two teams is not seen.

## Datasets that would help

None is recorded under `wanted`. The closing line value is below 0, so more matches would most likely only narrow a loss.

## Literature

The thesis cites Lezana (2026), whose literature issue is #1590. No new issue was opened.
