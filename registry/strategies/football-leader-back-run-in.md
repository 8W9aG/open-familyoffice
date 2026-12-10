# Back the league leader in the last quarter of the season

Draw `draw-1210220359`: a revise draw for a quarterly strategy in the sports betting market, on `football-leader-fade-run-in`. This thesis was written before any test. It is a new trial in the family `football-leader-fade-run-in`, and the old unit's result stays published.

## In brief

- **Claim:** In the last quarter of the season the league leader is too long, so backing it at the best price earns money.
- **Rule:** Bet one unit at the best pre-match price on the table leader once it has played 75% of its rounds.
- **Result:** Sharpe +0.11 and +2.4% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 19.8%; rejected.

## The claim

In the last quarter of the season, the team at the top of its division's table is too long, not too short. So in each match that the leader plays in the run-in, back the leader to win, one unit, at the best pre-match price among the individual bookmakers. On the five divisions of the draw (F2, D2, E2, E1 and E3), the return per unit staked is above 0.

## What failed in the unit that this revises

`football-leader-fade-run-in` backed the leader's opponent in the run-in. It was rejected: it lost 12.7% per unit staked on 1,220 bets, more than the 7.7% bookmaker margin and more than price-matched random bets (-8.4%). Its mean closing line value was -4.2%, and only 34.2% of its bets beat the closing price. So the odds moved toward the leader before kick-off. The evidence was against the opponent, not against the leader, so the claim of this unit is the reverse: back the leader, at the same prices, in the same matches.

This direction was chosen after the old unit's result was known. That is hindsight, so this unit is counted as a trial in the same family, and the deflated Sharpe ratio counts both trials.

## The mechanism

- **What is at stake.** In the run-in, the leader plays for the title and promotion, which in these divisions has a large money value. Many of its opponents are mid-table and have nothing to win. The bookmaker's price may not move enough for this difference in effort.
- **The late money.** The old unit's negative closing line value says that informed money backs the leader before kick-off. The best early price is longer than the close, so a bet at that price may keep part of the move.
- **The favourite–longshot bias.** The leader is usually the favourite. Short prices lose less per unit than long ones (`docs/literature/football-betting-efficiency.md`, `docs/literature/favourite-longshot-bias.md`), so the loss from the margin is smaller than on the old unit's bets.

The ones who lose to the rule are the bettors who back the leader's opponent, as an underdog at a long price, and bookmakers whose early price is slow to follow the late money.

Two things cut against the rule. The bookmaker margin is still 5% to 8%, and backing all favourites at the best price was rejected in this registry (`football-favourites-best-price`). `football-match-significance`, which backs the team that still has something to win in English run-ins, was also rejected (Sharpe -0.13). So the bias toward the leader must be larger than the margin, which the old unit's -12.7% against -8.4% for random bets does not show by itself.

## The sources

No paper or post found by this unit tests this rule. The rule is this unit's own, so its spec has no `source`.

- `football-leader-fade-run-in` in this registry: the result that this unit revises.
- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019) and `docs/literature/favourite-longshot-bias.md`: the favourite–longshot bias.
- `football-match-significance` and `football-favourites-best-price` in this registry: a rule on the run-in and a rule on favourites, both rejected.

## What the dependency graph says

Nothing. The graph has no node for a football division (`registry/graphs/all.json` names none, and `docs/tickers/` has no page for one). The thesis uses no edge of the graph.

## The exact rule

- Tickers: F2, D2, E2, E1 and E3 from football-data.co.uk, on pre-closing odds.
- Table, leader and run-in: as in `football-leader-fade-run-in`. The table is each division's table for the season from the league matches before the match date, with 3 points a win and 1 a draw, ordered by points, then goal difference, then goals scored. When the first two teams are level on all three, there is no leader and no bet. A season has `2 × (teams − 1)` rounds. The leader is in its run-in when it has played at least `run_in: 0.75` of them.
- Bet: in a match of the leader in its run-in, bet one unit on the leader to win. The draw and the opponent are never bet. Other matches aren't bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange. Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `run_in: 0.75`, `unit_stake: 0.01`, the same as the old unit. No other value is run.

## The result expected, and what refutes it

Expected: the return per unit staked is above 0, above the return of price-matched random bets, and above the return of backing the favourite. The mean closing line value is above 0.

Refuted: the return per unit staked is 0 or less, or the verdict is rejected. A return between the favourite's return and 0 would say that the leader is priced about as well as any favourite, and that the old unit lost only to the margin and to the favourite–longshot bias.

## The result

Rejected. Run on 2000-08-11 to 2026-05-17, 5,254 match dates, with 1,220 bets: the same matches as `football-leader-fade-run-in`, on the other side.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +1.7% | Price-matched random bets: -8.1% (p = 0.008); the favourite: -6.3% |
| Mean bookmaker margin | 7.7% | — |
| Mean closing line value | -0.9% | 46.0% of the 644 bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | +0.11 | +2.4% a year, against bills' +1.9% a year |
| Max drawdown | -19.8% | — |
| Deflated Sharpe ratio | 0.288 | Level 0.95, over 2 trials |
| Mean gross exposure | 0.23% | — |

Part of the thesis held, but not enough for the verdict. The bets on the leader returned +1.7% per unit staked. That is 9.8 points above price-matched random bets, and the null puts it in its top 1% (p = 0.008). It is also 8 points above backing the favourite in the same divisions. So the leader in the run-in is priced better for the bettor than other teams at the same odds. But the return is small and noisy across 1,220 bets: StepM does not reject zero, and the deflated Sharpe ratio is 0.288 over the family's two trials, far under 0.95.

The second part of the thesis failed. The mean closing line value is -0.9%, and 46.0% of the bets beat the closing price, so the best early price on the leader was usually not longer than the close. The old unit's -4.2% closing line value on the opponent did not move to the leader as a gain: most of it was the margin on long prices. So the return does not come from the late money. If it is real, it comes from the result of the match, which the closing odds also underrate. The mean-odds forecast scores worse than the closing odds on log score and Brier score, as every pre-closing forecast does.

This direction was chosen after the old unit's result, so the +1.7% is less strong than its p-value says. The deflated Sharpe ratio counts the two trials, but not the choice of the side after the first was seen.

The rule bets on few days: it is in the market on 717 of the 5,254 match dates, with a mean gross exposure of 0.23%. So the position check fails too, and most of the bankroll's days earn the bill rate.

## What the unit had to do without

- No point deductions. The table is built from results only, so in a season where a club lost points, the rule's leader can differ from the official one.
- No data on what each team still had to win, so the rule can't tell a leader that is already promoted from one still in a race.
- Only league matches, and only the number of teams seen in the season to count its rounds.
- One set of parameters, the old unit's. No other value was run.

## Datasets that would help

Recorded under `wanted` in the spec: each league's points deductions, which would make the table match the official one, and the money matched on each team on the Betfair exchange, which would show whether the leader's price follows the money.

## Literature

The thesis cites `docs/literature/football-betting-efficiency.md` and `docs/literature/favourite-longshot-bias.md`, both reviewed, and units in this registry. No new source was cited, so no literature issue was opened.
