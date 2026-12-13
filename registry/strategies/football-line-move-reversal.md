# Back the team that the closing line moved away from over the last month

Draw `draw-1213033310`: a revise draw for a monthly strategy in the sports betting market, on `football-line-move-momentum`. This thesis was written before any test. It is the second trial in the family `football-line-move-momentum`. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the rule's clock: it reads each team's matches in the last 31 days.

## The claim

When Pinnacle's price on a team lengthened from its pre-closing odds to its closing odds in the team's league matches of the last 31 days, by a mean of at least 2 percentage points of win probability, the team's next pre-closing price is too long. So back that team, one unit, at the best pre-closing price among the individual bookmakers. Over the twelve registered divisions, the return per unit staked is above 0, and the bets beat the closing line on average.

## What failed in the parent, and what this changes

`football-line-move-momentum` backed the team whose price shortened over the last month. It was rejected: +0.06% per unit staked, a bankroll Sharpe ratio of +0.01, and a deflated Sharpe ratio of 0.51. Its mechanism was refuted too. The backed team's price did not keep shortening before kick-off: the bets lost 0.23% on the closing line, and only 47.4% of them beat it. So the slow-adjustment story is wrong, at least for a team with a good month of line moves.

The parent's result points the other way: the next pre-closing price of a team with a good month of moves was a little too short, so it drifted out before kick-off. This revision tests the mirror of that, on the other tail: a team whose price drifted out, match after match. The idea is taken from the parent's result, so it carries hindsight. It is a new trial in the same family, and the deflated Sharpe ratio counts both trials. The parent's result stays published.

## The mechanism

The bookmakers set each pre-closing price days before a match. If they lean on the last closing prices when they set it, and the informed money in the last days moved too far, the opening price takes in that overshoot. Then the opening price of a team whose price kept lengthening is too long, and the informed bettors bring it back in before kick-off. The public adds to this: a team whose price drifts reads as a team in trouble, and the public backs its opponent. The ones who lose to the rule are the bettors who back the opponent at the pre-closing price, and the bookmakers who post the overshot price.

The counter-claim is that the parent's negative closing line value was noise (it was 0.23%, on about 9,300 bets), and that the pre-closing price already holds the past line moves in both directions. Then the rule pays the margin for nothing, and loses about what the best-price bets on random teams lose.

## The sources

- `football-line-move-momentum` (this family's root): the move, the momentum, the window and the bet, and the result that this revision reads. Its rule is the unit's own. It gives no `source`, so neither does this spec, and the backtest is not split at a source date.
- Moskowitz, T. J., "Asset Pricing and Sports Betting", *Journal of Finance* 76(6), 2021: momentum and reversal in the movement of betting lines in American sports. Its page refused a fetch for the parent, and this run reads no web pages, so its sample end and its publication date are not given. Issue #1952 asks for a copy.
- `football-rest-advantage`: the same best-price bet. A side at the best price loses about 2% to 5% per unit staked, so the rule must beat that cost.

## What the dependency graph says

Nothing. `registry/graphs/all.json` has no edge into or out of a football division: the graph reads daily series, and a match table is not one (`docs/tickers/D1.md`, `docs/tickers/I1.md`, `docs/tickers/SP1.md`, section 4). The thesis uses no edge.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk.
- Move of a team in a past match: Pinnacle's closing win probability for the team less its pre-closing win probability. Each is Pinnacle's home, draw and away odds as probabilities scaled to sum to 1. A match with no full set of Pinnacle pre-closing and closing odds has no move. Pinnacle has closing odds from 2012/13. This is the parent's move, unchanged.
- Momentum of a team: the mean move over its league matches in the same division in the `window_days: 31` days before the match date. The team needs at least `min_matches: 2` matches with a move, else it has no momentum. This is the parent's momentum, unchanged.
- Bet: when one team's momentum is at most `-min_move`, with `min_move: 0.02`, and the other team's is not, bet one unit, 1% of the bankroll, on that team to win, home or away, at the best pre-closing price among the individual bookmakers (the books of `football-favourites-best-price`: not the `Avg` or `Max` summaries and not the Betfair exchange). When both teams or neither team pass, there is no bet. The draw is not bet.
- No bet on a match from 23 July 2025 on, when football-data says Pinnacle's odds are out of date (`PINNACLE_STALE_FROM`).
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window_days: 31`, `min_matches: 2`, `min_move: 0.02`, `unit_stake: 0.01`, the parent's values. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 on the backed team, and a mean closing line value above 0, because its price shortens before kick-off.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. The mechanism is refuted if the mean closing line value is at or below 0. It is weakened, but the mechanism supported, if the bets beat the closing line on average and still lose: then the overshoot is real, but smaller than the margin.
