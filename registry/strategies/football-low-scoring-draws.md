# Back the draw between two low-scoring teams

Draw `draw-1204053445`: an explore draw for a daily strategy in the sports betting market. Its suggestions put first the divisions that no strategy uses much yet: F2, D2, G1, E2 and I2. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The daily horizon is the rule's clock: before each match date it reads each team's recent league matches.

## The claim

When both teams of a match have had few goals in their recent league matches, the draw is more likely than its price says. So in each match where both teams averaged `max_goals: 2.0` goals or fewer a match (scored plus conceded) over their last `window: 10` league matches in the division, back the draw, one unit, at the best pre-match price among the individual bookmakers. On the draw's five divisions (F2, D2, G1, E2 and I2), the return per unit staked is above 0.

## The mechanism

In a model of goals, the chance of a draw depends on two things: how close the teams are, and how many goals the match will have. With fewer goals, more matches end 0–0 or 1–1. Dixon and Coles (1997) find that those two scores are even more common than independent Poisson goals predict, by about 12% for 0–0 and 6% for 1–1 in English data. So a match between two teams that score and concede little has a higher draw probability than a match with the same home and away strengths and more goals.

The market prices the draw mostly as what is left after the home and the away win. In this registry, `football-close-match-draws` found that the draw loses less when the market sees two even teams and much more in a lopsided match, a favourite-longshot bias on the draw. If the bookmakers set the draw price from the gap between the two teams and do not follow each match's expected goals, the draw between two low-scoring teams is too long. The bettors who lose to the rule are those who back either team to win a match that is likely to have few goals. Few bettors back the draw for fun, so a bookmaker has little reason to shorten it.

The counter-claim is strong. Bookmakers price the over/under 2.5 goals market on the same match, so they know the expected goals, and a sharp book such as Pinnacle would use them in the draw price. Ten matches are a noisy measure of a team's goals. And the bets pay the bookmakers' margin on the draw, about 6% in these divisions, so a small mispricing does not pay.

## The sources

No paper or post found by this unit tests this rule. The rule is this unit's own, so its spec has no `source`.

- Dixon, M. J. and Coles, S. G. (1997). "Modelling Association Football Scores and Inefficiencies in the Football Betting Market." *Journal of the Royal Statistical Society: Series C* 46(2), 265–280. The excess of low-scoring draws over independent Poisson goals. Reviewed in `docs/literature/dixon-coles-football.md`.
- `football-close-match-draws`: the draw in a close match, at the best price, lost only 0.3% per unit staked, and the leagues with the most draws (Serie B and the Greek Super League) won.

## The exact rule

- Tickers: F2, D2, G1, E2 and I2 from football-data.co.uk, on pre-closing odds.
- A team's recent matches: its last `window: 10` league matches in the same division before the match date, from this season or earlier seasons. Matches in another division do not count, so a newly promoted or relegated team has none at the start of its season. A team with fewer than 10 such matches is not bet.
- Goals a match: the mean, over those 10 matches, of the goals scored plus the goals conceded.
- Bet: when both teams' goals a match are at or below `max_goals: 2.0`, bet one unit, 1% of the bankroll, on the draw. Home and away wins are never bet.
- Price: the highest draw odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`).
- Forecast for the scoring checks: for each outcome, the mean of 1 over the odds across the same bookmakers, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 10`, `max_goals: 2.0`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 on the draw bets, and a draw rate in the bets above the draw rate that the market's probabilities imply for them.

The claim is refuted if the return per unit staked is at or below 0, or the verdict is rejected. A small positive return that the harness cannot tell from luck does not support the claim either. A mean closing line value below 0 would say that the draw price lengthens before kick-off, so the market does not move toward the bet.
