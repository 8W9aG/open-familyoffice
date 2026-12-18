# Back the draw between two low-scoring, evenly matched teams

Draw `draw-1218182405`: a revise draw for a daily strategy in the sports betting market, on `football-low-scoring-draws`. This unit is a new trial in that unit's family. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The daily horizon is the rule's clock: before each match date it reads each team's recent league matches.

## In brief

- **Claim:** The draw between two low-scoring teams that the market sees as even is too long, so backing it returns more than its cost.
- **Rule:** Bet one unit on the draw at the best pre-match price when both teams averaged 2.0 goals or fewer over their last 10 league matches and the market's home and away probabilities differ by less than 0.10.
- **Result:** Sharpe -0.08 and +1.1% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 25%; rejected.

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

## The result

Rejected. Run on 2000-08-11 to 2026-05-21, 5,280 match dates, with 686 bets. The rerun of the family counts 2 trials, so `football-low-scoring-draws`'s record now has a DSR of 0.10 over 2 trials. Its verdict stays rejected.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -2.0% | Random bets: -7.5%; the favourite: -6.2%; the unit it revises: -3.0% |
| Mean closing line value | +0.4% | 43.0% of bets beat the closing line |
| Bankroll Sharpe ratio | -0.08 | +1.1% a year, against bills' +1.9% a year |
| Max drawdown | -25.1% | — |
| Deflated Sharpe ratio | 0.27 | Level 0.95, over 2 trials |
| Mean bookmaker margin | 8.0% | — |

A diagnostic outside the harness replayed the rule's 686 bets, as the unit it revises did. These rows are not trials and do not count in the ledger. Its return per unit matches the harness's.

| The rule's bets | Bets | Draw rate | Market's draw probability | Return per unit |
| --- | --- | --- | --- | --- |
| All | 686 | 32.7% | 31.6% | -2.0% |
| F2 | 239 | 36.0% | 32.0% | +5.7% |
| I2 | 182 | 33.0% | 33.2% | -5.7% |
| G1 | 128 | 32.8% | 31.5% | +0.2% |
| E2 | 99 | 28.3% | 28.9% | -5.2% |
| D2 | 38 | 21.1% | 29.0% | -31.7% |
| To 2012 | 337 | 31.8% | 32.0% | -7.9% |
| From 2013 | 349 | 33.5% | 31.3% | +3.7% |

- **The claim is refuted.** The bets lost 2.0% per unit staked. StepM does not reject zero, and the deflated Sharpe ratio is 0.27.
- **The filter helped a little, as the thesis expected, but not enough.** The return rose from -3.0% to -2.0%, and the draw rate beat the market's probability by 1.1 points, against 0.8 points in the unit it revises. The market still saw most of the effect: it gave these bets a draw probability of 31.6%, above the 30.0% of the earlier bets. An excess of 1.1 points is far less than the margin of 8.0%.
- **The bets are fewer, so the risk is less.** The close-match filter kept 686 of the earlier unit's 2,377 bets. The drawdown fell from 69% to 25%, and the bankroll made +1.1% a year, still less than bills.
- **The late gain is there again.** The bets lost 7.9% to 2012 and won 3.7% from 2013, the same split as in `football-low-scoring-draws` and `football-close-match-draws`. The split was chosen after an earlier test, so it is a hint, not evidence.
- **The divisions disagree.** Ligue 2 won 5.7% per unit, and the 2. Bundesliga lost 31.7% on 38 bets. In the unit it revises, the 2. Bundesliga won and the Greek Super League lost the most. A division that wins in one trial and loses in the next is noise, not a market to pick.
- Its closing line value is +0.4%, and 43.0% of its bets beat the closing odds. The draw price shortens a little before kick-off, a weak sign that the market moves toward the bet.
- There is no after-the-source check: the rule is this unit's own and has no `source`.

## What it had to do without

- **The over/under odds.** The parser keeps only the home, draw and away prices, so the rule measures a match's goals from ten past matches and not from the market's totals price. The unit it revises asked for them under `wanted`, and so does this one.
- **A team's matches in other divisions.** A newly promoted or relegated team has no matches in the division at the start of its season, so the rule waits ten matches before it can bet on it.
- **More bets.** Two filters leave 686 bets in 26 years, so a real edge of one or two points per unit would be hard to tell from luck.

## Literature issues

None opened. The only paper this unit cites, Dixon and Coles (1997), is reviewed in `docs/literature/dixon-coles-football.md`.
