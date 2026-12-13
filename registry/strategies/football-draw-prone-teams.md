# Back the draw between two teams that drew half their recent matches

Draw: `draw-1213083023` (explore, sports betting, daily).

## In brief

- **Claim:** The draw between two teams that each drew at least half of their last ten league matches is too long.
- **Rule:** Bet one unit on the draw, at the best pre-match price, when both teams drew at least 5 of their last 10 league matches in the division.
- **Result:** Sharpe -0.20 and -0.4% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 36.5%; rejected.

## The claim

The draw between two teams that each drew at least half of their last ten league matches is too long. The market prices the draw mostly from the gap between the two teams: the closer the match, the shorter the draw. But some teams draw more than their strength says, by the way they play: a cautious side that defends a lead or a point, or a side that scores and concedes little. When two such teams meet, the draw comes more often than the gap between them implies. So a bet on the draw at the best pre-match price, in a match where both teams drew at least `min_draws: 5` of their last `window: 10` league matches in the division, earns more than the margin costs.

## The mechanism

The draw price in a three-way market follows from the home and away prices. A bookmaker sets those from team strength, and the draw takes the rest, so the draw is cheap to model and gets the least attention. Bettors seldom back the draw: they back a team. With little money on the draw, a bookmaker has little reason to move its price on news that is about the draw only, such as a team's recent run of draws. The bettors who lose to the rule are those who back either team to win a match that the two teams' styles make a likely draw.

The counter-claim is strong. A run of draws is a short sample: a team with a true draw rate of 28% draws five or more of ten matches about 13% of the time by chance alone, so many of the selected teams are not draw-prone at all. In this registry every draw rule so far was rejected: `football-draws-other-divisions` (every draw), `football-close-match-draws` (matches with a small gap), `football-low-scoring-draws` (two teams with few goals) and `football-winter-draw`. The nearest is `football-low-scoring-draws`, which picks teams by the goals in their recent matches. This rule picks them by their draws, which is the outcome the bet is on, so it selects a different set of matches. It is a sibling of `football-low-scoring-draws`, not a revision of it, so its spec names no `family`.

## The sources

No paper or post read by this unit tests this rule. The rule is this unit's own, so its spec has no `source`. This run is unattended and uses no web search, so it reads only the registry and `docs/literature/`.

- `docs/literature/dixon-coles-football.md`: Dixon and Coles (1997) model goals from attack and defence strengths with a correction for low-scoring draws. A team-level draw tendency beyond those strengths is what this rule bets on.
- `docs/literature/favourite-longshot-bias.md` and `docs/literature/football-betting-efficiency.md`: the calibration of the market's prices, and the reason that a bet at prices near 3.3 to 4.0 must beat a margin of several percent.
- `football-low-scoring-draws` and `football-close-match-draws`: the nearest rules in this registry.

## What the dependency graph says

The draw's divisions, P1, F2, SP2, I2 and G1, have no ticker report in `docs/tickers/`, and the graph gives no edge from another series to their results. The thesis uses no edge.

## The exact rule

- Tickers: the draw's suggested divisions, P1, F2, SP2, I2 and G1, from football-data.co.uk, on pre-closing odds.
- Recent matches: a team's last `window: 10` league matches in the same division before the match date, from this season or earlier ones, home or away, in date order.
- Draw-prone: at least `min_draws: 5` of those ten matches ended level. A team with fewer than ten such matches is not draw-prone.
- Bet: when both teams are draw-prone, bet one unit on the draw. Home and away wins are never bet.
- Price: the best draw price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1, as in `football-low-scoring-draws`.
- Benchmark: cash.
- Parameters: `window: 10`, `min_draws: 5`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 after the best-price margin, a draw rate on the bets above the mean-odds draw probability, and a verdict of at least `candidate`.

Refuted: a return per unit staked at or below 0, or a `rejected` verdict. A draw rate on the bets equal to the price's would say that the market already reads a team's recent draws.

## The result

Rejected. Run on 2000-08-12 to 2026-05-31, 5,029 match dates, with 1,044 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -4.5% | Random bets at the same prices: -10.0% (p = 0.094); the favourite: -6.2% |
| Mean closing line value | -0.9% | 43.1% of the 492 bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.20 | -0.4% a year, against bills' +1.9% a year |
| Max drawdown | -36.5% | — |
| Deflated Sharpe ratio | 0.15 | Level 0.95 |
| Mean gross exposure | 0.21% | Least 1% |

The claim is refuted. The draw between two draw-prone teams lost 4.5% per unit staked. That is less than the bookmakers' mean margin of 8.2%, and better than random bets at the same prices (-10.0%) and better than the favourite (-6.2%), but the gap to random bets is not significant (p = 0.094), and the return is below zero. StepM does not reject a zero alpha, and the deflated Sharpe ratio is 0.15.

So a team's recent draws carry a little information that the price leaves out, but much less than the margin. This is the same picture as `football-low-scoring-draws` (-3.0% per unit, 2,377 bets): the draw between two teams of a cautious style loses less than other bets, and still loses. The closing line value is -0.9%, with 43.1% of the bets beating the closing price, so the late money does not move toward these draws either: the market does not learn more about them before kick-off. The mean-odds forecast scores worse than the closing odds on log score and Brier score, as every pre-closing forecast does.

## What the unit had to do without

- No totals odds (over and under 2.5 goals). A team that draws because its matches have few goals is priced through the totals market. With those odds, the rule could keep only the teams that draw more than their expected goals say.
- Only league matches in the same division. A team promoted or relegated starts its window again.
- Ten matches is a short sample. Many selected teams are draw-prone only by chance, which dilutes any real effect.
- One set of parameters, chosen before the test. No other value was run. The rule bets rarely (mean gross exposure 0.21%), so the bankroll figures are mostly the bill rate and the losses on the bets.

## Datasets that would help

Recorded under `wanted` in the spec: football-data's own over and under 2.5 goals odds, which would separate a draw-prone team whose matches the totals price already reads as low-scoring from one that draws for another reason.

## Literature

The thesis cites only pages already in `docs/literature/` and units in this registry, so no new literature issue is opened.
