# Back the draw between two teams that drew often over their last 20 matches

Draw: `draw-1217213921` (revise, sports betting, daily). It revises `football-draw-prone-teams`, as a new trial in its family.

## In brief

- **Claim:** The draw between two teams that each drew at least 9 of their last 20 league matches is too long.
- **Rule:** Bet one unit on the draw, at the best pre-match price, when both teams drew at least 9 of their last 20 league matches in the division.
- **Result:** Sharpe -0.14 and +0.6% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 23.1%; rejected.

## The claim

The draw between two teams that each drew at least 9 of their last 20 league matches is too long. This is the claim of `football-draw-prone-teams`, read over a longer window. A team's tendency to draw comes from the way it plays, and the market prices the draw mostly from the gap between the two teams. When two teams that draw often meet, the draw comes more often than its price says.

## What failed, and what this revision changes

`football-draw-prone-teams` bet the draw when both teams drew at least 5 of their last 10 matches. It lost 4.5% per unit staked over 1,044 bets. That was better than random bets at the same prices (-10.0%, p = 0.094) and better than the favourite (-6.2%), but below zero, and it was rejected. Its write-up named the likely cause: ten matches is a short sample, so many selected teams are draw-prone only by chance, which dilutes any real effect.

This revision changes only the window and the threshold: `window: 20`, `min_draws: 9`. The binomial chances show why. A team with a true draw rate of 28%, near the league mean, passes 5 of 10 with a chance of 11.8%, and passes 9 of 20 with a chance of 7.8%. A team with a true draw rate of 40% passes 5 of 10 with a chance of 36.7%, and 9 of 20 with a chance of 40.4%. So the ratio of true draw-prone teams to chance ones rises from about 3.1 to about 5.2. The selected matches should hold more real draw tendency, and the bets fewer chance ones. The threshold 9 of 20 (45%) is a little below the parent's 5 of 10 (50%), so that the number of bets doesn't fall too far. Both values are chosen before the test. No other value is run.

## The mechanism

As in the parent: a bookmaker sets the home and away prices from team strength, and the draw takes the rest. Bettors seldom back the draw, so a bookmaker has little reason to move the draw price on news that is about the draw only, such as a team's run of draws. A run over 20 matches is less likely to be luck, but it is also older, and the market may have seen it for longer. The bettors who lose to the rule are those who back either team to win a match that the two teams' styles make a likely draw.

The counter-claim is still strong. Every draw rule in this registry was rejected: `football-draws-other-divisions`, `football-close-match-draws`, `football-low-scoring-draws`, `football-winter-draw` and `football-draw-prone-teams`. The best-price margin on the draw is several percent, and the parent recovered only about half of it.

## The sources

No paper or post read by this unit tests this rule. The rule is the family's own, so its spec has no `source`. This run is unattended and uses no web search, so it reads only the registry and `docs/literature/`.

- `docs/literature/dixon-coles-football.md`: Dixon and Coles (1997) model goals from attack and defence strengths with a correction for low-scoring draws. A team-level draw tendency beyond those strengths is what this rule bets on.
- `docs/literature/favourite-longshot-bias.md` and `docs/literature/football-betting-efficiency.md`: the calibration of the market's prices, and the reason that a bet at prices near 3.3 to 4.0 must beat a margin of several percent.
- `football-draw-prone-teams`: the parent, and its result.

## What the dependency graph says

The divisions P1, F2, SP2, I2 and G1 have no ticker report in `docs/tickers/`, and the graph gives no edge from another series to their results. The thesis uses no edge.

## The exact rule

- Tickers: P1, F2, SP2, I2 and G1, the parent's divisions, from football-data.co.uk, on pre-closing odds.
- Recent matches: a team's last `window: 20` league matches in the same division before the match date, from this season or earlier ones, home or away, in date order.
- Draw-prone: at least `min_draws: 9` of those twenty matches ended level. A team with fewer than twenty such matches is not draw-prone.
- Bet: when both teams are draw-prone, bet one unit on the draw. Home and away wins are never bet.
- Price: the best draw price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange. Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Code: the parent's `step`, with no change. Only the parameters differ.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 after the best-price margin, a return above the parent's -4.5%, and a verdict of at least `candidate`.

Refuted: a return per unit staked at or below 0, or a `rejected` verdict. A return no better than the parent's -4.5% would say that the longer window doesn't pick out more real draw tendency, or that the market already prices it.

## The result

Rejected. Run on 2000-08-12 to 2026-05-31, 5,029 match dates, with 693 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -3.7% | Random bets at the same prices: -10.0% (p = 0.112); the favourite: -6.2%; the parent: -4.5% |
| Mean closing line value | -0.9% | 44.5% of the 328 bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.14 | +0.6% a year, against bills' +1.9% a year |
| Max drawdown | -23.1% | — |
| Deflated Sharpe ratio | 0.21 | Level 0.95, over 2 trials |
| Mean gross exposure | 0.14% | — |

The claim is refuted. The draw between two teams that each drew at least 9 of their last 20 matches lost 3.7% per unit staked. That is a little better than the parent's -4.5%, as the thesis expected, but it is still below zero, and the gap is small against the noise of 693 bets. The gap to random bets at the same prices (-10.0%) is no more significant than the parent's (p = 0.112, against 0.094). StepM does not reject a zero alpha, and the deflated Sharpe ratio is 0.21.

So the longer window removed some of the chance selections, and the loss fell by less than one point per unit. The market's margin, 8.2% on these prices, is still more than twice the information that a team's run of draws adds. The closing line value is -0.9%, the same as the parent's: the late money does not move toward these draws. The mean-odds forecast scores worse than the closing odds on log score and Brier score, as every pre-closing forecast does.

The family now has two trials. The parent's record was rerun with this one, and its verdict stays `rejected`.

## What the unit had to do without

- No totals odds (over and under 2.5 goals), as in the parent. The parent's spec records them under `wanted`. A team that draws because its matches have few goals is priced through the totals market.
- Only league matches in the same division. A team promoted or relegated needs 20 matches in its new division before it can pass, so the rule bets less often than the parent.
- One set of parameters, chosen before the test. No other value was run.

## Literature

The thesis cites only pages already in `docs/literature/` and units in this registry, so no new literature issue is opened.
