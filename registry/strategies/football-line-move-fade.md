# Bet against the team that the closing line moved away from, at a price above Pinnacle's fair odds

Draw `draw-1223133204`: a revise draw for a monthly strategy in the sports betting market, on `football-line-move-momentum`. This thesis was written before any test. It is the third trial in the family `football-line-move-momentum`. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the rule's clock: it reads each team's matches in the last 31 days.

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
