# Back the draw between two low-scoring, evenly matched teams

Draw `draw-1218182405`: a revise draw for a daily strategy in the sports betting market, on `football-low-scoring-draws`. This unit is a new trial in that unit's family. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The daily horizon is the rule's clock: before each match date it reads each team's recent league matches.

## The claim

The draw between two low-scoring teams is too long only when the market also sees the two teams as even. So bet the draw only when both conditions hold: both teams averaged `max_goals: 2.0` goals or fewer a match over their last `window: 10` league matches, and the market's home and away win probabilities differ by less than `max_gap: 0.10`. On the same five divisions (F2, D2, G1, E2 and I2), the return per unit staked is above 0.

## What failed in the unit it revises

`football-low-scoring-draws` bet the draw in every match between two low-scoring teams, and lost 3.0% per unit staked (rejected). Its bets ended in a draw 30.8% of the time, against a market draw probability of 30.0%. The market saw the low scoring, and the edge left was far less than the bookmakers' margin of 6.6%.

That unit bet the draw whatever the gap between the two teams. A low-scoring match with a clear favourite is still a lopsided match. In this registry, `football-close-match-draws` found that the draw at the best price lost only 0.3% per unit staked in a close match, and much more in a lopsided one: a favourite-longshot bias on the draw. So part of the earlier unit's loss can come from its lopsided matches, where the draw is the longshot. This revision removes those matches. It keeps the rest of the rule, its parameters and its divisions, so the change is one filter whose threshold comes from an earlier unit, not from this test.

## The mechanism

In a model of goals, the chance of a draw depends on two things: how close the teams are, and how many goals the match will have. Dixon and Coles (1997) find that 0–0 and 1–1 are more common than independent Poisson goals predict. The two effects stack: a close match with few expected goals has the highest draw probability of all.

The market prices the draw mostly as what is left after the home and the away win. The draw is the longshot of a lopsided match, and the bettors' taste for longshots there lets the bookmakers shorten it. In a close match the draw is near the middle of the three prices, and that bias is small. If the market adds less to the draw for low scoring than the scores warrant, that shortfall shows best where the longshot bias does not hide it. The bettors who lose to the rule are those who back either side of an even, low-scoring match.

The counter-claim is strong. The earlier unit found that the market adds almost a full point to the draw for low scoring, and bookmakers price the over/under 2.5 goals market on the same match. The close-match filter alone lost money. Two filters that each lost money need not combine into a profit. And the margin is about 6% in these divisions.

## The sources

No paper or post found by this unit tests this rule. The rule is this unit's own, so its spec has no `source`.

- Dixon, M. J. and Coles, S. G. (1997). "Modelling Association Football Scores and Inefficiencies in the Football Betting Market." *Journal of the Royal Statistical Society: Series C* 46(2), 265–280. The excess of low-scoring draws over independent Poisson goals. Reviewed in `docs/literature/dixon-coles-football.md`.
- `football-low-scoring-draws`: the unit this revises, and its diagnostic table.
- `football-close-match-draws`: the close-match filter and its threshold of 0.10.

## What the dependency graph says

Nothing. The five divisions have no daily bars, and `registry/graphs/all.json` and `registry/graphs/suggested-edges.json` have no edge into or out of them (`docs/tickers/D2.md`, section 4, says this for D2). The rule uses no edge.

## The exact rule

- Tickers: F2, D2, G1, E2 and I2 from football-data.co.uk, on pre-closing odds.
- A team's recent matches: its last `window: 10` league matches in the same division before the match date, from this season or earlier seasons. A team with fewer than 10 such matches is not bet.
- Goals a match: the mean, over those 10 matches, of the goals scored plus the goals conceded.
- Market probabilities: for each outcome, the mean of 1 over the odds across the individual bookmakers in the file (not the `Avg` or `Max` summaries and not the Betfair exchange), scaled to sum to 1. They are also the forecast for the scoring checks.
- Bet: when both teams' goals a match are at or below `max_goals: 2.0`, and the market's home and away probabilities differ by less than `max_gap: 0.10`, bet one unit, 1% of the bankroll, on the draw. Home and away wins are never bet.
- Price: the highest draw odds among the same individual bookmakers.
- Benchmark: cash.
- Parameters: `window: 10`, `max_goals: 2.0`, `max_gap: 0.10`, `unit_stake: 0.01`. They come from the two earlier units. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 on the draw bets, and above the earlier unit's -3.0%. The bets should end in a draw more often than the market's draw probability for them, by more than the earlier unit's 0.8 points.

The claim is refuted if the return per unit staked is at or below 0, or the verdict is rejected. A small positive return that the harness cannot tell from luck does not support the claim either. A return that is better than -3.0% but at or below 0 would say only that the lopsided matches cost the earlier unit some of its loss.
