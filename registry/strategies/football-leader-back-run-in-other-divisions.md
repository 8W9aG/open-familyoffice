# Back the league leader in the run-in, in the divisions the family hasn't tested

Draw `draw-1213113208`: a revise draw for a quarterly strategy in the sports betting market, on `football-leader-back-run-in`. This thesis was written before any test. It is a new trial in the family `football-leader-fade-run-in`, and the results of the earlier units stay published.

## In brief

- **Claim:** In the run-in the league leader is too long at the best price, also in divisions the family hasn't tested.
- **Rule:** Bet one unit at the best pre-match price on the table leader of E0, D1, I1, I2, SP1, SP2, G1 or P1 once it has played 75% of its rounds.
- **Result:** Sharpe -0.16 and +0.3% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 32.9%; rejected.

## The claim

In the last quarter of the season, the team at the top of its division's table is too long at the best pre-match price. This is true in divisions where the family has not looked. So the rule of `football-leader-back-run-in`, with no change, returns more than 0 per unit staked on the eight registered divisions that no member of the family used: the Premier League (E0), the Bundesliga (D1), Serie A (I1), Serie B (I2), La Liga (SP1), La Segunda (SP2), the Greek Super League (G1) and the Primeira Liga (P1).

## What failed in the unit that this revises

`football-leader-back-run-in` was rejected. On F2, D2, E1, E2 and E3 it returned +1.7% per unit staked on 1,220 bets. That was 9.8 points above price-matched random bets (p = 0.008), but the bankroll Sharpe ratio was +0.11 and the deflated Sharpe ratio was 0.288 over two trials. Two things made the result weak:

- **The side was chosen after a result was known.** The first unit backed the leader's opponent and lost. The second unit took the other side of the same 1,220 bets. So its p-value overstates the evidence: the data that suggested the side also tested it.
- **There were few bets.** The rule was in the market on 717 of 5,254 match dates, and the return was too noisy to separate from 0.

This revision addresses both. It changes nothing in the rule, and it tests it on matches that neither earlier unit saw. These eight divisions are new data for the family, so a positive return here is evidence that the first two units' data did not make. It also adds bets: the eight divisions have about as many seasons as the first five.

## The mechanism

- **What is at stake.** In the run-in the leader plays for the title. In the top divisions the title also brings a place in the Champions League and its prize money, and in I2 and SP2 the leader plays for promotion. Many opponents are mid-table, with nothing to win. The price may not move enough for this difference in effort.
- **The favourite–longshot bias.** The leader is usually the favourite, and short prices lose less per unit staked than long ones (`docs/literature/football-betting-efficiency.md`, `docs/literature/favourite-longshot-bias.md`).

Those who lose to the rule are bettors who back the leader's opponent at a long price, and bookmakers who do not price the difference in effort.

Three things cut against the rule here. The top divisions have the most liquid markets and the smallest margins, so a mispricing is less likely to last there. A leader in a top division is often very short, near 1.3 or less, where the margin is a large part of the payout. And the earlier unit's closing line value was -0.9%, so its return did not come from prices that moved toward the leader: the effect, if real, comes only from match results, which is the part most likely to be chance.

## The sources

No paper or post found by this unit tests this rule. The rule is the family's own, so the spec has no `source`.

- `football-leader-back-run-in` and `football-leader-fade-run-in` in this registry: the rule and the results that this unit revises.
- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019) and `docs/literature/favourite-longshot-bias.md`: the favourite–longshot bias.
- `football-match-significance` in this registry, a rejected rule that backs the team with something to win in English run-ins.

## What the dependency graph says

Nothing. The graph has no node for a football division (`registry/graphs/all.json` names none, and `docs/tickers/` has no page for one). The thesis uses no edge of the graph.

## The exact rule

- Tickers: E0, D1, I1, I2, SP1, SP2, G1 and P1 from football-data.co.uk, on pre-closing odds.
- Table, leader and run-in: as in `football-leader-fade-run-in`. The table is each division's table for the season from the league matches before the match date, with 3 points a win and 1 a draw, ordered by points, then goal difference, then goals scored. When the first two teams are level on all three, there is no leader and no bet. A season has `2 × (teams − 1)` rounds. The leader is in its run-in when it has played at least `run_in: 0.75` of them.
- Bet: in a match of the leader in its run-in, bet one unit on the leader to win. The draw and the opponent are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange. Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `run_in: 0.75`, `unit_stake: 0.01`, the same as both earlier units. No other value is run, and no division is dropped after the test.

## The result expected, and what refutes it

Expected: the return per unit staked is above 0 and above that of price-matched random bets, as it was on the first five divisions.

Refuted: the return per unit staked is 0 or less. Then the +1.7% on the first five divisions was most likely chance, found by the choice of side after the first unit's result. A return between that of random bets and 0 would say that the leader is priced better than other teams at the same odds, but not by enough to beat the margin.

## The result

Rejected. Run with `scripts/backtest.py --family` on 2000-08-11 to 2026-05-31, 5,410 match dates, with 1,686 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -1.8% | Price-matched random bets: -9.1% (p = 0.022); the favourite: -5.0% |
| Mean bookmaker margin | 7.4% | — |
| Mean closing line value | -0.7% | 47.8% of the 937 bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.16 | +0.3% a year, against bills' +1.9% a year |
| Max drawdown | -32.9% | — |
| Deflated Sharpe ratio | 0.020 | Level 0.95, over 3 trials |
| Mean gross exposure | 0.31% | — |

The thesis is refuted. On the eight divisions that neither earlier unit saw, backing the leader in its run-in lost 1.8% per unit staked. That is the result that the thesis named as a refutation: a return of 0 or less. So the +1.7% on F2, D2, E1, E2 and E3 did not carry to new data. It was most likely chance, found by the choice of side after the first unit's result.

One part of the old pattern did come back. The return is again well above price-matched random bets (7.3 points, p = 0.022) and above backing the favourite (3.1 points). So the leader in the run-in is priced better for the bettor than other teams at the same odds, in both sets of divisions. But that gap is no larger than the margin: the bets still lose. It is what the favourite–longshot bias alone predicts for short prices, and `football-favourites-best-price` already shows that no favourite beats the margin. The thesis named this as the middle case.

The closing line value is -0.7%, and 47.8% of the bets beat the closing price, as on the first five divisions. So again the early price on the leader was not longer than the close, and the late money did not favour the leader. The mean-odds forecast scores worse than the closing odds on log score and Brier score, as every pre-closing forecast does.

The rule is in the market on 835 of the 5,410 match dates, with a mean gross exposure of 0.31%, so the position check fails too.

The family's rerun counts three trials for each member. Neither earlier verdict changes: both stay rejected. The deflated Sharpe ratio of `football-leader-back-run-in` falls from 0.294 to 0.237.

## What the unit had to do without

- No point deductions. The table is built from results only, so in a season where a club lost points, the rule's leader can differ from the official one. Serie A's 2006 penalties are an example.
- No data on what each team still had to win, so the rule can't tell a champion that is already certain from a leader still in a race.
- Only league matches. A top-division leader also plays in Europe, and the rule can't see a match between two European games.
- P1's match table was not in the local cache, so it was copied from the Modal Volume before the run.
- One set of parameters, the family's. No other value was run.

## Datasets that would help

Recorded under `wanted` in the spec: each league's points deductions, and the money matched on each team on the Betfair exchange.

## Literature

The thesis cites `docs/literature/football-betting-efficiency.md` and `docs/literature/favourite-longshot-bias.md`, both reviewed, and units in this registry. No new source was cited, so no literature issue was opened.
