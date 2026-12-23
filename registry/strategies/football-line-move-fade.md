# Bet against the team that the closing line moved away from, at a price above Pinnacle's fair odds

Draw `draw-1223133204`: a revise draw for a monthly strategy in the sports betting market, on `football-line-move-momentum`. This thesis was written before any test. It is the third trial in the family `football-line-move-momentum`. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the rule's clock: it reads each team's matches in the last 31 days.

## In brief

- **Claim:** A team whose Pinnacle price lengthened before kick-off over the last month lengthens again, so its opponent's next price is too long.
- **Rule:** Bet one unit on the opponent of a team whose mean Pinnacle move was at most -2 points in 31 days, at a soft price above Pinnacle's fair odds.
- **Result:** Sharpe +0.05 and +1.5% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 40%; rejected.

## The claim

When Pinnacle's price on a team lengthened before kick-off in its league matches of the last 31 days, by a mean of at least 2 percentage points of win probability, it lengthens again before the next one. So the next pre-closing price on the team's opponent is too long. Back that opponent, one unit, at the best price among the bookmakers other than Pinnacle, and only when that price is above Pinnacle's margin-free pre-closing odds. Over the twelve registered divisions, the return per unit staked is above 0, and above the return of the same price check without the signal.

## What failed in the family, and what this changes

- **The parent backed the wrong tail.** `football-line-move-momentum` backed the team whose price shortened over the last month. It returned +0.06% per unit staked and lost 0.23% on the closing line, so a shortening price does not repeat.
- **The first revision backed the wrong side.** `football-line-move-reversal` backed the team whose price lengthened. It lost 4.14% per unit staked and 4.35% on the closing line, and only 31.5% of its bets beat that line. The price of such a team kept drifting out.
- **Neither checked the price.** Both took the best pre-closing price, whatever it was. So each bet paid what was left of the margin.

This revision changes two things. It bets against the drifting team, on its opponent. And it bets only when the price has no margin left, against Pinnacle's own fair odds. The write-up of `football-line-move-reversal` named the first change, and warned that the drift may be smaller than the margin. The second change answers that warning.

**Hindsight.** The side comes from the result of `football-line-move-reversal`, on the same matches. The price check comes from `football-favourites-pinnacle-value-all-divisions`, where it returned +2.70% per unit staked on favourites, also on the same matches. So a good result here is partly known in advance. This is the family's third trial, and the deflated Sharpe ratio counts all three. The comparison with the price check alone, below, says what the signal adds.

## The mechanism

A drift out over several matches says that informed bettors rate a team lower than the bookmakers' ratings do: injuries, a dressing-room problem, or poor play that the results hide. The bookmakers cut their rating too little, because a popular team in poor form still draws bets. The informed bettors then push the price out again. The team's opponent gains what the team loses, less the share that goes to the draw. A soft bookmaker that already quotes the opponent above Pinnacle's fair odds is late twice: against Pinnacle now, and against the move to come. The ones who lose to the rule are that bookmaker, and the bettors who back the drifting team.

The counter-claim is that the price check does all the work. A price above Pinnacle's fair odds has a positive closing line value whatever the team's past. Then the signal only cuts the number of bets.

## The sources

- `football-line-move-momentum` and `football-line-move-reversal`: the move, the window, the bound, and the results that this revision reads. The rule is the family's own. It gives no `source`, so the backtest is not split at a source date.
- `football-favourites-pinnacle-value-all-divisions`: the price check, unchanged, with `min_edge` at 0.
- `docs/literature/football-data.md`: the pre-closing and closing odds, and closing line value.
- Moskowitz, T. J., "Asset Pricing and Sports Betting", *Journal of Finance* 76(6), 2021. It is not read: issue #1952 asks for a copy, and this run reads no web pages.

## What the dependency graph says

Nothing. `registry/graphs/all.json` has no edge into or out of a football division: the graph reads daily series, and a match table is not one (`docs/tickers/D1.md`, section 4). The thesis uses no edge.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk.
- Move of a team in a past match: Pinnacle's closing win probability for the team less its pre-closing one, each scaled so that home, draw and away sum to 1. This is the family's move, unchanged.
- Momentum of a team: the mean move over its league matches in the same division in the `window_days: 31` days before the match date, from at least `min_matches: 2` matches with a move. Unchanged.
- Signal: one team's momentum is at most `-min_move`, with `min_move: 0.02`, and the other team's is not. Unchanged from `football-line-move-reversal`.
- Side: the opponent of that team, to win, home or away. The draw is not bet.
- Price: the best pre-closing price on the opponent among the individual bookmakers other than Pinnacle. Bet one unit, 1% of the bankroll, only when that price times Pinnacle's scaled pre-closing probability is above 1.
- No bet on a match from 23 July 2025 on, when football-data says Pinnacle's odds are out of date (`PINNACLE_STALE_FROM`).
- Forecast for the scoring checks: the family's, the mean odds across the individual bookmakers as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window_days: 31`, `min_matches: 2`, `min_move: 0.02`, `unit_stake: 0.01`, the family's values. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 and a mean closing line value above 0, on fewer bets than the family's 9,000 to 10,000.

One comparison is fixed now. The control backs any home or away team that passes the same price check, on the same divisions and dates, with no signal. It is a reading of the mechanism and not a candidate rule.

- The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level.
- The mechanism is refuted if the bets' mean closing line value is not above the control's. Then the price check does all the work.
- The mechanism is supported, but the claim refuted, if the bets beat the control on the closing line and still fail the harness.

## The result

Rejected. Run with `scripts/backtest.py football-line-move-fade --family` on 2000-08-11 to 2026-05-31, 6,312 match dates. Pinnacle's closing odds start in 2012/13, so the first bet was on 2012-08-17, and the last was on 2025-05-24. The rule placed 1,603 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +1.18% (t +0.25) | Price-matched random bets: -8.61%; the favourite: -5.69% |
| Mean closing line value | +1.91% | 60.1% of 1,603 bets beat the closing line |
| Bankroll Sharpe ratio | +0.05 | +1.5% a year, against bills' +1.9% a year |
| Max drawdown | -39.5% | The harness's cap is 50% |
| Deflated Sharpe ratio | 0.12 | Level 0.95, over 3 trials |
| Mean gross exposure | 0.25% | A bet on 15% of the match dates |

The comparison that the thesis fixed has 20,438 bets that pass the price check with no signal. A replay of the rule on the same matches gives the harness's 1,603 bets, return and closing line value. The standard errors are clustered by match date.

| Bets | Number | Return per unit staked | Mean closing line value | Beat the closing line |
| --- | --- | --- | --- | --- |
| The rule | 1,603 | +1.18% (error 4.77%) | +1.91% (error 0.34%) | 60.1% |
| The price check alone | 20,438 | +0.41% (error 1.26%) | +0.80% (error 0.08%) | 54.5% |
| The price check, without the rule's bets | 18,835 | +0.35% (error 1.30%) | +0.70% (error 0.08%) | 54.1% |

- **The claim is refuted.** The return per unit staked is above 0, but its error is four times its size. The deflated Sharpe ratio and StepM do not pass, and the bankroll earned less than bills.
- **The mechanism is supported.** The rule's bets beat the rest of the control on the closing line by 1.21 points (t +3.45). The gap is 1.23 points (t +3.64) after a regression on the price, on its excess over fair, and on the venue. So a team whose price drifted out for a month does drift out again, and the counter-claim, that the price check does all the work, is wrong.
- **The return cannot confirm it.** The rule returned 0.83 points more per unit staked than the rest of the control (t +0.17). The median price is 3.40, and at such prices 1,603 bets give an error of 4.8 points. A gain of the closing line value's size, about 2%, would need about 23 times the bets for a t-statistic of 2.
- **The gap did not go away, but the level fell.** To 2017, the closing line value was +2.90% over 857 bets, against +1.43% for the rest. After 2017, it was +0.78% over 746 bets (error 0.57%), against -0.44%. The gap is similar in both parts, but a late soft price is worth less than it was.

These two splits were read after the test. They choose nothing here. The parent and the first revision keep their verdicts: both stay rejected, and their records now count 3 trials.

**What the family now says.** Pinnacle's moves away from a team repeat, and its moves toward a team do not. The repeat is about 1 point of closing line value, against a mean margin of 7.5%. So it is a small tilt for a rule that already has a price above fair, and not a rule of its own.

## What it did without

- **Few bets.** The files hold about 9 soft bookmakers' prices a match in 2012/13 and 3.4 in 2024/25 (`football-favourites-pinnacle-value-all-divisions`), so a price above Pinnacle's fair odds is rare.
- **Two prices a match.** The files give only the pre-closing odds, from the Friday or Tuesday afternoon, and the closing odds. A soft price above fair may be a stale quote, and the files cannot show whether a bettor could still take it. The spec records an odds history under `wanted`.
- **No stake limits.** The test assumes that each soft bookmaker takes each bet. Soft bookmakers limit bettors who beat the closing line.
- **Pinnacle only.** The move and the fair price come from one sharp bookmaker. From 23 July 2025 its odds are out of date, so the last season is not bet.
- **No source dates.** The rule is the family's own, so the backtest is not split at a source date.

## Literature

- No new issue. The one related paper, Moskowitz (2021), "Asset Pricing and Sports Betting", is already asked for in issue #1952.
