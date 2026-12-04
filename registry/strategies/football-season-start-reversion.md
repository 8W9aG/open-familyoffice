# Back last season's weaker team in the first month of the new season

Draw `draw-1204005042`: an explore draw for a monthly strategy in the sports betting market. Its suggestions put first the divisions that no strategy uses much yet: F2, D2, E3, SP2 and I2. This thesis was written before any test. The rule acts only in the first month of each season, which is the monthly horizon. A betting strategy is replayed match by match, on match dates.

## The claim

At the start of a season, the odds still rest much on the table of the season before. But a team's strength regresses to the mean over the summer: players leave strong teams, weak teams buy, and luck in last season's points does not repeat. So in the first month of a season, when two teams' points per match last season differ by 0.5 or more, the team with fewer points last season wins more often than its odds say. Back that team, one unit, at the best pre-match price among the individual bookmakers. On the twelve registered divisions (E0 to E3, D1, D2, I1, I2, SP1, SP2, F2 and G1), the return per unit staked is above 0.

## The mechanism

Before a season has results, the bookmakers and the bettors have little new information about a team. The last table is the easiest information to use, and the bettors put their money on the teams they saw win. If the odds give too much weight to that table, the teams that did well are too short and the teams that did badly are too long. After about a month of results, the odds learn the new strength, so the rule stops there. The ones who lose to the rule are the bettors who back last season's winners at the start of the next season.

The counter-claim is strong. The bookmakers know about transfers, and they set the opening odds of a season with care, because many bettors bet then. The rule often backs the longer price, and the favourite-longshot bias makes long prices lose more per unit. In this registry, `football-cod-overreaction` and its family, which back teams after a bad month of results, and `football-relegated-clubs`, which backs clubs with more supporters, have not found an edge.

## The sources

No paper or post found by this unit tests this rule in association football. A web search found reports of a similar effect in American college football: last season's best teams are overpriced at the start of the next season. But no source with a readable rule and dates was found, so this unit cites none and its spec has no `source`. The rule is this unit's own.

- `football-promoted-away-start`: a related start-of-season rule in this registry, which backs promoted teams away from home in their first 9 matches.
- `football-cod-overreaction`: the family of rules that bet on regression after a month of results.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds. All twelve are bet.
- Last season's record: a team's points per match (3 for a win, 1 for a draw) over all its matches in the same division in the season before. A team that did not play in the same division the season before (a promoted or relegated team) has no record, and its matches are not bet.
- Season start: the date of the division's first match in the season.
- First month: a match is in the first month when its date is fewer than `window_days: 31` days after the season start.
- Bet: in a first-month match where both teams have a record, when one team's points per match last season are at least `min_gap: 0.5` fewer than its opponent's, bet one unit on that team to win. The draw and the other team are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window_days: 31`, `min_gap: 0.5`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: the return per unit staked is above 0 across the twelve divisions, and above the return of a random bet on the same matches.

Refuted: the return per unit staked is 0 or less, or the verdict is rejected. A small positive return that the harness cannot tell from luck also does not support the claim.
