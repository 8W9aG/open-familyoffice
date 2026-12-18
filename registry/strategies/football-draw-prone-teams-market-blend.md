# Back the draw when the teams' draw record says the best price is long

Draw: `draw-1218001031` (revise, sports betting, daily). It revises `football-draw-prone-teams`, as a new trial in its family.

## In brief

- **Claim:** The draw is too long when the mean of the market's draw probability and the two teams' 20-match draw rate says the best price has value.
- **Rule:** Bet one unit on the draw when that blend times the best pre-match draw price is at least 1.05.
- **Result:** Sharpe -1.17 and -34.3% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100.0%; rejected.

## The claim

The market's draw price leaves out part of what the two teams' recent draws say. Blend the market's draw probability with the two teams' pooled draw rate over their last 20 league matches, in equal weight. When that blend times the best draw price gives an expected return of at least 5%, the draw is too long, and a bet on it earns more than the margin costs.

## What failed, and what this revision changes

The family has two trials, and both were rejected:

- `football-draw-prone-teams` bet the draw when both teams drew at least 5 of their last 10 matches. It lost 4.5% per unit staked over 1,044 bets, against -10.0% for random bets at the same prices (p = 0.094).
- `football-draw-prone-teams-long-window` used 9 of the last 20. It lost 3.7% per unit staked over 693 bets (p = 0.112 against random bets).

Both write-ups say the same thing: a team's run of draws carries some information that the price leaves out, but much less than the margin of about 8% on these prices. Both rules bet at whatever price the bookmakers offered. A pair of draw-prone teams whose draw the market already priced short was bet the same as a pair whose draw it priced long. So the bets where the market had already read the teams' draws diluted the bets where it had not.

This revision changes the selection from a threshold on the teams' draws to a threshold on value. It compares the teams' record to the price of each match, and bets only where the record says the price is long by more than the margin left at the best price. It keeps the parent's 20-match window, which the second trial found a little better than 10. The market's own probability is the prior, so a short, noisy record moves the estimate only part of the way: a team that drew 12 of 20 by chance does not alone make a bet.

## The mechanism

As in the parent: a bookmaker sets the home and away prices from team strength, and the draw takes the rest. Bettors seldom back the draw, so a bookmaker has little reason to move the draw price on news that is about the draw only. Where the bookmakers already shortened the draw for two cautious teams, there is nothing left to take. Where they did not, the price is long, and the bet takes the gap. The bettors who lose to it are those who back either team in a match that the two teams' styles make a likely draw.

The counter-claim is strong. Every draw rule in this registry was rejected: `football-draws-other-divisions`, `football-close-match-draws`, `football-low-scoring-draws`, `football-winter-draw`, and both trials of this family. A pooled rate over 40 team-matches has a standard error near 7 points, so the matches with the largest gap between record and price are partly the ones where the record is high by chance: the bet can select its own noise. The equal-weight prior is there to damp that, but it may not damp it enough.

## The sources

No paper or post read by this unit tests this rule. The rule is the family's own, so its spec has no `source`. This run is unattended and uses no web search, so it reads only the registry and `docs/literature/`.

- `docs/literature/dixon-coles-football.md`: Dixon and Coles (1997) model goals from attack and defence strengths with a correction for low-scoring draws. A team-level draw tendency beyond those strengths is what this rule bets on.
- `docs/literature/favourite-longshot-bias.md` and `docs/literature/football-betting-efficiency.md`: the calibration of the market's prices, and why a bet at prices near 3.3 to 4.0 must beat a margin of several percent. The market's mean-odds probability is the prior here because those pages find it well calibrated on average.
- `football-draw-prone-teams` and `football-draw-prone-teams-long-window`: the family's trials and their results.

## What the dependency graph says

The divisions P1, F2, SP2, I2 and G1 have no ticker report in `docs/tickers/`, and the graph gives no edge from another series to their results. The thesis uses no edge.

## The exact rule

- Tickers: P1, F2, SP2, I2 and G1, the parent's divisions, from football-data.co.uk, on pre-closing odds.
- Recent matches: a team's last `window: 20` league matches in the same division before the match date, from this season or earlier ones, home or away, in date order. A fixture where either team has fewer than 20 such matches is not bet.
- Record: `r`, the draws in the two teams' recent matches together, divided by 40.
- Market: `q`, the draw probability of the mean odds across the individual bookmakers, with the three probabilities scaled to sum to 1 (the parent's forecast).
- Blend: `p = (40 r + prior_matches q) / (40 + prior_matches)`, with `prior_matches: 40`, so `p` is the mean of `r` and `q`.
- Bet: one unit on the draw when `p` times the best draw price is at least `1 + min_edge`, with `min_edge: 0.05`. Home and away wins are never bet.
- Price: the best draw price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange. Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, as in the parent, so the scores compare with the family's.
- Benchmark: cash.
- Parameters: `window: 20`, `prior_matches: 40`, `min_edge: 0.05`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0, above the long window's -3.7%, and a verdict of at least `candidate`.

Refuted: a return per unit staked at or below 0, or a `rejected` verdict. A return no better than -3.7% would say that comparing the record to the price adds nothing to a plain threshold on the record: the long prices that the rule picks are long because the market knows more than the record, not less.

## The result

Rejected. Run on 2000-08-12 to 2026-05-31, 5,029 match dates, with 10,931 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -9.1% | Random bets at the same prices: -12.3% (p = 0.011); the favourite: -6.2%; the long window: -3.7%; the parent: -4.5% |
| Mean closing line value | -2.7% | 34.9% of the 7,523 bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -1.17 | -34.3% a year, against bills' +1.9% a year |
| Max drawdown | -100.0% | Cap 50% |
| Deflated Sharpe ratio | 0.00 | Level 0.95, over 3 trials |
| Mean gross exposure | 2.2% | — |

The claim is refuted, and the revision is the worst trial of the family. It bet 16 times as often as the long window, at draw prices from 2.37 to 21.57, and lost 9.1% per unit staked, more than twice the long window's -3.7%. That beats random bets at the same prices (-12.3%, p = 0.011), but only because random bets at these long prices lose even more. The closing line value is -2.7%, against -0.9% for both earlier trials: the late money moved against these draws, so the market learned more before kick-off that the record did not know. A loss of 9.1% on 1% stakes, repeated over 10,931 bets that often fall on the same date, took the bankroll to zero.

The cause is in the rule, not in the data. The record `r` is the same for a pair of teams whatever the gap between them. The market's draw probability `q` is low when one team is much stronger, and the draw price is long. So the blend `(r + q) / 2` is far above `q` exactly in the mismatched matches, and the rule bet the long draws there. In those matches the gap between the teams, not their style, sets the draw's chance, and the market prices that gap well. The rule took a team's draw rate as a property of the team, when it is mostly a property of the matches that the team played. This is the counter-claim of the thesis in another form: the matches with the largest gap between record and price are the ones where the record says least.

The family now has three trials. The two earlier records were rerun with this one, and their verdicts stay `rejected`.

## What the unit had to do without

- No totals odds (over and under 2.5 goals), as in the parent, whose spec records them under `wanted`.
- No model of the matchup. A record that adjusted each team's past draws for the gap in each of those matches (such as a Dixon-Coles fit, `dixon-coles-football`) would compare like with like. The equal-weight blend did not.
- Only league matches in the same division, as in the long window.
- One set of parameters, chosen before the test. No other value was run.

## Literature

The thesis cites only pages already in `docs/literature/` and units in this registry, so no new literature issue is opened.
