# Back the home favourite that lost the reverse fixture heavily away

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
