# Back the draw between two low-scoring teams

Draw `draw-1204053445`: an explore draw for a daily strategy in the sports betting market. Its suggestions put first the divisions that no strategy uses much yet: F2, D2, G1, E2 and I2. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The daily horizon is the rule's clock: before each match date it reads each team's recent league matches.

## In brief

- **Claim:** The draw between two teams whose recent matches had few goals is too long, so backing it returns more than its cost.
- **Rule:** Bet one unit on the draw at the best pre-match price when both teams averaged 2.0 goals or fewer a match over their last 10 league matches.
- **Result:** Sharpe -0.20 and -1.9% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 69%; rejected.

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

## The result

Rejected. Run on 2000-08-11 to 2026-05-21, 5,280 match dates, with 2,377 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -3.0% | Random bets: -7.9%; the favourite at the average price: -5.3% |
| Mean closing line value | -1.0% | 41.0% of bets beat the closing line |
| Bankroll Sharpe ratio | -0.20 | -1.9% a year, against bills' +1.9% a year |
| Max drawdown | -69.2% | — |
| Deflated Sharpe ratio | 0.16 | Level 0.95 |
| Mean bookmaker margin | 6.6% | — |

A diagnostic outside the harness replayed the rule's 2,377 bets and compared the share that ended in a draw with the market's draw probability for them. These rows are not trials and do not count in the ledger. They are hints for a revision, which would be a new trial in this family.

| The rule's bets | Bets | Draw rate | Market's draw probability | Return per unit |
| --- | --- | --- | --- | --- |
| All | 2,377 | 30.8% | 30.0% | -3.0% |
| F2 | 843 | 32.3% | 30.8% | -1.7% |
| I2 | 663 | 32.6% | 31.5% | -2.4% |
| G1 | 503 | 25.6% | 28.3% | -13.3% |
| E2 | 270 | 30.7% | 27.7% | +6.6% |
| D2 | 98 | 31.6% | 28.1% | +8.1% |
| To 2012 | 1,244 | 30.1% | 30.5% | -8.7% |
| From 2013 | 1,133 | 31.5% | 29.5% | +3.2% |

- **The claim is refuted.** The draw between two low-scoring teams lost 3.0% per unit staked. StepM does not reject zero, and the deflated Sharpe ratio is 0.16.
- **The market already prices the goals.** The bets ended in a draw 30.8% of the time, against a market draw probability of 30.0%. The market gave these matches a draw probability above the usual 27% to 28%, so it does see the low scoring, and it is off by less than one point. That is far less than the bookmakers' margin of 6.6%.
- **The weak form holds.** The bets lost much less than random bets (-7.9%) and the favourites (-5.3%), as `football-close-match-draws` found for the draw in a close match. The draw at the best price is close to fair, and these bets are close to fair too.
- **The gain is late again.** The bets lost 8.7% to 2012 and won 3.2% from 2013, the same split as `football-close-match-draws`. football-data's files list more bookmakers in later seasons, so the best price is better. The split was chosen after the test, so it is a hint, not evidence.
- Its closing line value is -1.0%, and 41.0% of its bets beat the closing odds. The draw price lengthens a little before kick-off, so the market does not move toward the bet.
- The Greek Super League lost the most, with fewer draws than the market expected. The English and German divisions won, but on 368 bets between them.
- There is no after-the-source check: the rule is this unit's own and has no `source`.

## What it had to do without

- **The over/under odds.** football-data's files have each match's over and under 2.5 goals odds, but the parser keeps only the home, draw and away prices. The market's expected goals for the match would be a better measure than ten past matches, and would test whether the draw price follows the total goals price.
- **A team's matches in other divisions.** A newly promoted or relegated team has no matches in the division at the start of its season, so the rule waits ten matches before it can bet on it.
- **Expected goals.** Ten matches' goals are a noisy measure of how many goals a team allows and makes. Shots or expected goals would be less noisy, but the files have shots for few of these divisions and seasons.

## Literature issues

None opened. The only paper this unit cites, Dixon and Coles (1997), is reviewed in `docs/literature/dixon-coles-football.md`.
