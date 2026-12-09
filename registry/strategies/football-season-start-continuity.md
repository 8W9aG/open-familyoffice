# Back last season's stronger team in the first month of the new season

Draw `draw-1209092108`: a revise draw for a monthly strategy in the sports betting market, on `football-season-start-reversion`. This thesis was written before any test. It is a new trial in the family `football-season-start-reversion`, and it does not replace that unit, whose result stays published.

## In brief

- **Claim:** In a season's first month, the pre-match odds give last season's stronger team too little weight.
- **Rule:** Bet one unit at the best pre-match price on the team with 0.5 or more points per match more last season, in the first 31 days of each season of twelve divisions.
- **Result:** Sharpe -0.39 and -1.6% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 48.8%; rejected.

## The claim

In the first month of a season, the pre-match odds give last season's stronger team too little weight, not too much. So when two teams' points per match last season differ by 0.5 or more, back the team with more points last season, at the best pre-match price among the individual bookmakers. On the twelve registered divisions (E0 to E3, D1, D2, I1, I2, SP1, SP2, F2 and G1), the return per unit staked is above 0.

## What failed in the unit that this revises

`football-season-start-reversion` backed last season's weaker team in the same matches. It was rejected: it lost 12.3% per unit staked, more than random bets on the same matches (-7.3%). Its mean closing line value was -2.3%, and only 40.2% of its bets beat the closing line. So between the pre-closing price and the close, the odds moved toward last season's stronger team. Its write-up also said that it mostly backed the longer price, so the favourite-longshot bias added to the loss.

This revision takes the other side of the same matches. That addresses both failures: the move to the close is now in the bet's favour, and the bet is mostly on the shorter price, where the favourite-longshot bias costs less.

This idea comes from the parent's result, so it carries hindsight. It is counted as a second trial in the family, and the deflated Sharpe ratio counts both trials. The parameters are the parent's, and no other value is run.

## The mechanism

Before a season has results, a bookmaker shades its opening prices toward the mean, because it is not sure about the summer's changes, and because many recreational bettors back the long price in the first rounds. The money that comes in close to kick-off is better informed, and it moves the odds back toward last season's table: the parent's closing line value measured that move. If the pre-closing best price has not yet taken all of that move, a bet at that price on the stronger team earns it. The ones who lose to the rule are the bettors who back last season's weaker team at the start of the season, and the bookmakers that are slow to move their pre-closing prices.

The counter-claim is strong. A closing line value of +2.3% is less than the bookmakers' mean margin of about 6%, and the best price among the books recovers only part of that margin. The favourite at the average price lost 4.9% per unit staked in the parent's matches. So the bet can beat the close and still lose money. In this registry, `football-favourites-best-price` and its family back favourites at the best price, and they have not found an edge.

## The sources

No paper or post found tests this rule in association football. A web search found a study of American college football (Journal of Economics and Finance, `s11293-019-09611-y`) which says that last season's top-ten teams are overvalued at the start of the next season. That is the opposite direction to this claim, so it is a reason to doubt it, not a source for it. The spec has no `source`, and the harness makes no split.

- `football-season-start-reversion`: the parent unit, whose closing line value is the evidence for this revision.
- `football-favourites-best-price`: the bookmakers whose best price is used.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds. All twelve are bet.
- Last season's record: a team's points per match (3 for a win, 1 for a draw) over all its matches in the same division in the season before. A team that did not play in the same division the season before has no record, and its matches are not bet.
- Season start: the date of the division's first match in the season.
- First month: a match is in the first month when its date is fewer than `window_days: 31` days after the season start.
- Bet: in a first-month match where both teams have a record, when one team's points per match last season are at least `min_gap: 0.5` more than its opponent's, bet one unit on that team to win. The draw and the other team are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange. Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window_days: 31`, `min_gap: 0.5`, `unit_stake: 0.01`, the parent's. No other value is run.

## The result expected, and what refutes it

Expected: a positive mean closing line value, about the parent's 2.3% with the other sign, and a return per unit staked above 0 and above the return of a random bet on the same matches.

Refuted: the return per unit staked is 0 or less, or the verdict is rejected. A positive closing line value with a negative return also refutes the claim: it would say that the odds move toward the stronger team, but not by more than the margin.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 6,312 match dates, with 1,906 bets: the same matches as the parent's, on the other team.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -4.2% | Random bets: -8.2%; the favourite at the average price: -5.7% |
| Mean closing line value | -1.4% | 42.7% of the bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.39 | -1.6% a year, against bills' +1.9% a year |
| Max drawdown | -48.8% | — |
| Deflated Sharpe ratio | 0.02 | Level 0.95, over the family's 2 trials |
| Exposure null | p = 0.10 | Percentile 0.90 of random bets with the same exposure |
| Mean gross exposure | 0.3% | — |

The claim is refuted. The bets on last season's stronger team lost 4.2% per unit staked. That is less than random bets on the same matches (-8.2%), the favourite at the average price (-5.7%) and the bookmakers' mean margin of 7.5%. But it is still a loss, and the exposure null cannot tell it from luck (p = 0.10).

The expected positive closing line value did not come. It is -1.4%, and only 42.7% of the bets beat the close. So the parent's negative closing line value did not show a move of the odds toward last season's stronger team: the bets on both teams of the same matches lose to the close. The measure compares the best pre-closing price with the closing price, and both sides of a match lose that comparison on average. The parent's -2.3% was mostly this common loss, and not a signal about which team the late money backs. The difference between the two sides, about 0.9 points, is small.

What the revision did fix is the favourite-longshot bias. It backs the shorter price, so it loses about a third of what the parent lost per unit staked, and its drawdown is about half. That is the known bias, and not an edge at the start of a season.

**After the source.** The spec has no `source`, so the harness makes no split.

**What the unit did without.**

- A source. No paper or post tests this in association football, and the one study found, on American college football, points the other way. The rule comes from the parent's result, so it carries hindsight, and the family counts it as a second trial.
- Opening prices. football-data's files give a pre-closing and a closing price, not the prices of the first days of a season. A move of the odds over the summer cannot be seen.
- Summer transfers and coaching changes, as for the parent. Promoted and relegated teams are not bet.

**Datasets that would make it better** are under `wanted` in the spec: each squad's market value at the start of each season, so that the rule measures the summer's change in strength and not only last season's points.

**Literature issues opened:** none. No source was found that tests this rule, and the college-football study is about another sport's market.
